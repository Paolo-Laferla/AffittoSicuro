"""Fine-tune a small multilingual transformer to tell scam from genuine rental messages.

Three separate sets, each with its own job:
  - train:      the model learns from these (synthetic data, 80%)
  - validation: we watch these while training to pick the best epoch (synthetic data, 20%)
  - test:       real messages, used once at the very end for the final score

Runs on a free Kaggle GPU in a few minutes. On a laptop CPU it works too, just slower.
Usage: python ml/train_transformer.py [--test path/to/test-real.jsonl] [--out models/scam-classifier]
"""
import argparse, json, random
from pathlib import Path

import torch
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support
from sklearn.model_selection import train_test_split
from torch.utils.data import DataLoader
from transformers import AutoModelForSequenceClassification, AutoTokenizer, get_linear_schedule_with_warmup

ROOT = Path(__file__).resolve().parent.parent
BASE_MODEL = 'distilbert-base-multilingual-cased'  # knows Italian and English; small enough to run in a browser later
MAX_TOKENS = 256    # longer messages are cut; enough for a chat or the start of an ad
EPOCHS = 4
BATCH = 16
LEARNING_RATE = 3e-5
SEED = 42


def load(path):
    return [json.loads(line) for line in open(path, encoding='utf-8') if line.strip()]


def scores(labels, preds):
    p, r, f, _ = precision_recall_fscore_support(labels, preds, average='binary', zero_division=0)
    tn, fp, fn, tp = confusion_matrix(labels, preds, labels=[0, 1]).ravel()
    return f'precision {p:.2f}  recall {r:.2f}  F1 {f:.2f}  caught {tp}/{tp + fn} scams, {fp} false alarms on {tn + fp} genuine'


def main():
    args = argparse.ArgumentParser()
    args.add_argument('--test', default=str(ROOT / 'data/private/test-real.jsonl'))
    args.add_argument('--out', default=str(ROOT / 'models/scam-classifier'))
    args = args.parse_args()

    random.seed(SEED); torch.manual_seed(SEED)
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    print('Running on', device)

    # 1. Data. The real news cases in seed.jsonl belong to the test set, so they are left out here.
    rows = [r for r in load(ROOT / 'data/seed.jsonl') if r['origin'] != 'reconstructed_from_news']
    for batch in sorted((ROOT / 'data').glob('synthetic-batch*.jsonl')):
        rows += load(batch)
    labels = [int(r['label'] == 'scam') for r in rows]
    train_rows, val_rows = train_test_split(rows, test_size=0.2, random_state=SEED, stratify=labels)
    test_rows = load(args.test) if Path(args.test).exists() else []
    print(f'train {len(train_rows)}  validation {len(val_rows)}  test {len(test_rows)}')

    # 2. Tokenizer: turns text into the numbered word pieces the model understands.
    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL)

    def batches(subset, shuffle):
        def collate(items):
            enc = tokenizer([r['text'] for r in items], truncation=True, max_length=MAX_TOKENS, padding=True, return_tensors='pt')
            enc['labels'] = torch.tensor([int(r['label'] == 'scam') for r in items])
            return enc
        return DataLoader(subset, batch_size=BATCH, shuffle=shuffle, collate_fn=collate)

    # 3. Model: the pretrained transformer plus a new, untrained two-way output (genuine / scam).
    model = AutoModelForSequenceClassification.from_pretrained(
        BASE_MODEL, num_labels=2, id2label={0: 'genuine', 1: 'scam'}, label2id={'genuine': 0, 'scam': 1}).to(device)

    train_loader = batches(train_rows, shuffle=True)
    optimizer = torch.optim.AdamW(model.parameters(), lr=LEARNING_RATE, weight_decay=0.01)
    steps = len(train_loader) * EPOCHS
    scheduler = get_linear_schedule_with_warmup(optimizer, num_warmup_steps=steps // 10, num_training_steps=steps)

    def predict(subset):
        model.eval(); preds, probs = [], []
        with torch.no_grad():
            for enc in batches(subset, shuffle=False):
                enc = {k: v.to(device) for k, v in enc.items() if k != 'labels'}
                p = torch.softmax(model(**enc).logits, dim=-1)[:, 1].cpu()
                probs += p.tolist(); preds += (p > 0.5).int().tolist()
        return preds, probs

    # 4. Training loop: show a batch, measure the error (loss), nudge the weights, repeat.
    best_f1, out = -1.0, Path(args.out)
    for epoch in range(1, EPOCHS + 1):
        model.train(); total = 0.0
        for enc in train_loader:
            enc = {k: v.to(device) for k, v in enc.items()}
            loss = model(**enc).loss
            loss.backward()
            optimizer.step(); scheduler.step(); optimizer.zero_grad()
            total += loss.item()
        val_preds, _ = predict(val_rows)
        val_labels = [int(r['label'] == 'scam') for r in val_rows]
        f1 = precision_recall_fscore_support(val_labels, val_preds, average='binary', zero_division=0)[2]
        print(f'epoch {epoch}: training loss {total / len(train_loader):.3f}   validation {scores(val_labels, val_preds)}')
        if f1 > best_f1:  # keep the epoch that does best on validation, never on test
            best_f1 = f1
            out.mkdir(parents=True, exist_ok=True)
            model.save_pretrained(out); tokenizer.save_pretrained(out)

    # 5. Final exam: reload the best epoch and score it once on the real messages.
    if test_rows:
        model = AutoModelForSequenceClassification.from_pretrained(out).to(device)
        preds, probs = predict(test_rows)
        test_labels = [int(r['label'] == 'scam') for r in test_rows]
        print(f'\nReal test set: {scores(test_labels, preds)}')
        for r, y, pr, pb in zip(test_rows, test_labels, preds, probs):
            if pr != y:
                print(f"  wrong: {r['id']:<14} {r['label']:<8} scam-score {pb:.2f} | {r['text'][:70]}")
    print(f'\nBest model saved to {out}')


if __name__ == '__main__':
    main()
