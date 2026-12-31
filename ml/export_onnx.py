"""Turn the trained model into a small ONNX file that runs in the browser with Transformers.js.

Steps:
  1. export:   PyTorch model -> ONNX, a standard format that many runtimes (including browsers) can run
  2. shrink:   store each weight as an 8-bit integer instead of a 32-bit float (about 4x smaller)
  3. check:    run ~100 dataset messages through both versions; keep the first shrinking recipe whose
               8-bit scores stay close to the original and never flip a verdict
  4. upload:   only if the check passed, push the folder to the Hugging Face Hub (the web page downloads it from there)

Usage (in Colab, after train_transformer.py):
  python ml/export_onnx.py --model /content/scam-classifier --out /content/scam-classifier-onnx [--push user/repo-name]
"""
import argparse, json, random
from pathlib import Path

import numpy as np
import onnx
import onnxruntime as ort
import torch
from onnxruntime.quantization import QuantType, quantize_dynamic
from onnxruntime.quantization.shape_inference import quant_pre_process
from transformers import AutoModelForSequenceClassification, AutoTokenizer

ROOT = Path(__file__).resolve().parent.parent
MAX_MEAN_DIFF = 0.03  # average change in scam score that we accept from shrinking
CHECKS = [
    'Ciao, sono il proprietario ma vivo a Londra. Mandami la caparra con bonifico e ti spedisco le chiavi.',
    'Bilocale in zona Bolognina, contratto 4+4, visite il sabato mattina con l\'agenzia.',
    'Hi, the flat is still available. You can visit it on Thursday at 6pm, see you there.',
]


def check_texts(n=100):
    """Hand-written checks plus a random sample of the training data (both labels)."""
    rows = []
    for path in sorted((ROOT / 'data').glob('*.jsonl')):
        rows += [json.loads(line) for line in open(path, encoding='utf-8') if line.strip()]
    random.Random(0).shuffle(rows)
    return CHECKS + [r['text'] for r in rows[:n]]


def main():
    args = argparse.ArgumentParser()
    args.add_argument('--model', required=True, help='folder written by train_transformer.py')
    args.add_argument('--out', required=True, help='folder for the browser-ready model')
    args.add_argument('--push', help='Hugging Face repo to upload to, e.g. your-name/affittosicuro-scam-classifier')
    args = args.parse_args()

    out = Path(args.out); (out / 'onnx').mkdir(parents=True, exist_ok=True)
    model = AutoModelForSequenceClassification.from_pretrained(args.model).eval()
    tokenizer = AutoTokenizer.from_pretrained(args.model)
    texts = check_texts()
    enc = tokenizer(texts, padding=True, truncation=True, max_length=256, return_tensors='pt')

    # 1. Export. The sample input only shows the exporter the shapes; batch size and length stay flexible.
    full, prepared = out / 'model_fp32.onnx', out / 'model_prepared.onnx'
    torch.onnx.export(
        model, (enc['input_ids'][:2], enc['attention_mask'][:2]), str(full),
        input_names=['input_ids', 'attention_mask'], output_names=['logits'],
        dynamic_axes={'input_ids': {0: 'batch', 1: 'sequence'}, 'attention_mask': {0: 'batch', 1: 'sequence'},
                      'logits': {0: 'batch'}},
        opset_version=17, dynamo=False)
    # Tidy the graph (merge small operations, record tensor shapes): this makes 8-bit rounding more accurate.
    quant_pre_process(str(full), str(prepared), skip_symbolic_shape=True)

    with torch.no_grad():
        expected = torch.softmax(model(**enc).logits, dim=-1)[:, 1].numpy()

    def scores(path):
        session = ort.InferenceSession(str(path))
        logits = session.run(None, {k: enc[k].numpy() for k in ('input_ids', 'attention_mask')})[0]
        e = np.exp(logits - logits.max(axis=-1, keepdims=True))
        return (e / e.sum(axis=-1, keepdims=True))[:, 1]

    # 2 + 3. Shrink, then check. Recipes from smallest change to most careful:
    #   per channel: each row of a weight matrix gets its own 8-bit scale, instead of one scale per matrix
    #   head kept:   the final genuine/scam layers stay 32-bit (they are tiny, and they decide the verdict)
    #   reduce range: 7-bit values, which avoids overflow on some CPUs
    head = [n.name for n in onnx.load(str(prepared), load_external_data=False).graph.node
            if 'classifier' in n.name]
    recipes = [
        ('8-bit, per channel', dict(per_channel=True)),
        ('8-bit, per channel, head kept 32-bit', dict(per_channel=True, nodes_to_exclude=head)),
        ('8-bit, per channel, head kept, reduced range', dict(per_channel=True, nodes_to_exclude=head, reduce_range=True)),
    ]
    small = out / 'onnx' / 'model_quantized.onnx'  # Transformers.js looks for this exact name for 8-bit weights
    passed = False
    for name, options in recipes:
        quantize_dynamic(str(prepared), str(small), weight_type=QuantType.QInt8, **options)
        got = scores(small)
        diff = np.abs(expected - got)
        flips = int(((expected > 0.5) != (got > 0.5)).sum())
        print(f'{name:<46} mean difference {diff.mean():.3f}  largest {diff.max():.3f}  '
              f'verdicts flipped {flips}/{len(texts)}  size {small.stat().st_size / 1e6:.0f} MB')
        if diff.mean() <= MAX_MEAN_DIFF and flips == 0:
            passed = True
            break
    for e, g, text in list(zip(expected, got, texts))[:len(CHECKS)]:
        print(f'  scam-score  PyTorch {e:.2f}  8-bit ONNX {g:.2f} | {text[:60]}')

    # The browser also needs the model settings (labels) and the tokenizer files, next to the onnx/ folder.
    full.unlink(); prepared.unlink()  # the 32-bit files are ~540 MB and not needed in the browser
    tokenizer.model_max_length = 256  # same cut-off as in training
    model.config.save_pretrained(out); tokenizer.save_pretrained(out)

    if not passed:
        print('\nNo recipe kept the scores close enough: NOT uploading. Paste this output to Claude.')
        return
    print(f'\nCheck passed with "{name}".')
    if args.push:
        from huggingface_hub import HfApi
        HfApi().create_repo(args.push, exist_ok=True)
        HfApi().upload_folder(repo_id=args.push, folder_path=str(out))
        print(f'Uploaded to https://huggingface.co/{args.push}')


if __name__ == '__main__':
    main()
