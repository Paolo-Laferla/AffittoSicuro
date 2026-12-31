"""Turn the trained model into a small ONNX file that runs in the browser with Transformers.js.

Steps:
  1. export:   PyTorch model -> ONNX, a standard format that many runtimes (including browsers) can run
  2. shrink:   store each weight as an 8-bit integer instead of a 32-bit float (about 4x smaller)
  3. check:    run a few messages through both versions and make sure the scam scores agree
  4. upload:   optionally push the folder to the Hugging Face Hub, where the web page downloads it from

Usage (in Colab, after train_transformer.py):
  python ml/export_onnx.py --model /content/scam-classifier --out /content/scam-classifier-onnx [--push user/repo-name]
"""
import argparse
from pathlib import Path

import numpy as np
import onnxruntime as ort
import torch
from onnxruntime.quantization import QuantType, quantize_dynamic
from transformers import AutoModelForSequenceClassification, AutoTokenizer

CHECKS = [
    'Ciao, sono il proprietario ma vivo a Londra. Mandami la caparra con bonifico e ti spedisco le chiavi.',
    'Bilocale in zona Bolognina, contratto 4+4, visite il sabato mattina con l\'agenzia.',
    'Hi, the flat is still available. You can visit it on Thursday at 6pm, see you there.',
]


def main():
    args = argparse.ArgumentParser()
    args.add_argument('--model', required=True, help='folder written by train_transformer.py')
    args.add_argument('--out', required=True, help='folder for the browser-ready model')
    args.add_argument('--push', help='Hugging Face repo to upload to, e.g. your-name/affittosicuro-scam-classifier')
    args = args.parse_args()

    out = Path(args.out); (out / 'onnx').mkdir(parents=True, exist_ok=True)
    model = AutoModelForSequenceClassification.from_pretrained(args.model).eval()
    tokenizer = AutoTokenizer.from_pretrained(args.model)

    # 1. Export. The sample input only shows the exporter the shapes; batch size and length stay flexible.
    sample = tokenizer(CHECKS, padding=True, return_tensors='pt')
    full = out / 'model_fp32.onnx'
    torch.onnx.export(
        model, (sample['input_ids'], sample['attention_mask']), str(full),
        input_names=['input_ids', 'attention_mask'], output_names=['logits'],
        dynamic_axes={'input_ids': {0: 'batch', 1: 'sequence'}, 'attention_mask': {0: 'batch', 1: 'sequence'},
                      'logits': {0: 'batch'}},
        opset_version=17, dynamo=False)

    # 2. Shrink. Transformers.js looks for this exact file name when asked for 8-bit weights.
    small = out / 'onnx' / 'model_quantized.onnx'
    quantize_dynamic(str(full), str(small), weight_type=QuantType.QInt8)

    # 3. Check that the small version gives (almost) the same scam score as the original.
    with torch.no_grad():
        expected = torch.softmax(model(**sample).logits, dim=-1)[:, 1].numpy()
    session = ort.InferenceSession(str(small))
    logits = session.run(None, {k: sample[k].numpy() for k in ('input_ids', 'attention_mask')})[0]
    got = np.exp(logits) / np.exp(logits).sum(axis=-1, keepdims=True)
    for text, e, g in zip(CHECKS, expected, got[:, 1]):
        print(f'scam-score  PyTorch {e:.2f}  8-bit ONNX {g:.2f} | {text[:60]}')
    worst = float(np.abs(expected - got[:, 1]).max())
    print(f'largest difference {worst:.3f}' + ('  (fine)' if worst < 0.05 else '  (TOO BIG, do not use this export)'))

    # The browser also needs the model settings (labels) and the tokenizer files, next to the onnx/ folder.
    full.unlink()  # the 32-bit file is ~540 MB and not needed in the browser
    tokenizer.model_max_length = 256  # same cut-off as in training
    model.config.save_pretrained(out); tokenizer.save_pretrained(out)
    print(f'size of onnx/model_quantized.onnx: {small.stat().st_size / 1e6:.0f} MB')

    if args.push:
        from huggingface_hub import HfApi
        HfApi().create_repo(args.push, exist_ok=True)
        HfApi().upload_folder(repo_id=args.push, folder_path=str(out))
        print(f'Uploaded to https://huggingface.co/{args.push}')


if __name__ == '__main__':
    main()
