"""Baseline scam classifier: TF-IDF features + logistic regression.

Trains on data/seed.jsonl (minus the real news cases, which are test data)
and every data/synthetic-batch*.jsonl, then scores the model and the rules engine
on a held-out test set of real messages.

Usage: python ml/baseline.py [path/to/test.jsonl]
"""
import json, subprocess, sys
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline, make_union

ROOT = Path(__file__).resolve().parent.parent
TEST = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'data/private/test-real.jsonl'


# Common Italian and English words that say nothing about scams.
STOP = ('di a da in con su per tra fra il lo la i gli le un uno una e ed o che non è sono del della dei delle al alla ai '
        'nel nella si ci mi ti vi l un\' all dell the a an and or of to in on for is are it this that with').split()


def load(path):
    return [json.loads(line) for line in open(path, encoding='utf-8') if line.strip()]


train = [r for r in load(ROOT / 'data/seed.jsonl') if r['origin'] != 'reconstructed_from_news']
for batch in sorted((ROOT / 'data').glob('synthetic-batch*.jsonl')):
    train += load(batch)
test = load(TEST)
X_train, y_train = [r['text'] for r in train], [r['label'] == 'scam' for r in train]
X_test, y_test = [r['text'] for r in test], [r['label'] == 'scam' for r in test]

model = make_pipeline(
    make_union(
        TfidfVectorizer(lowercase=True, ngram_range=(1, 2), min_df=2, sublinear_tf=True, stop_words=STOP),  # words and word pairs
        TfidfVectorizer(lowercase=True, analyzer='char_wb', ngram_range=(4, 5), min_df=2, sublinear_tf=True),  # word pieces: catch "vive"/"vivo"
    ),
    LogisticRegression(max_iter=2000, class_weight='balanced'),
)

cv = cross_val_score(model, X_train, y_train, cv=5, scoring='f1')
print(f'Train set: {len(train)} examples. 5-fold cross-validation F1 on synthetic data: {cv.mean():.2f}')

model.fit(X_train, y_train)
p_model = model.predict(X_test)

rules_out = subprocess.run(['npx', 'tsx', 'ml/rules_predict.ts', str(TEST)], cwd=ROOT, capture_output=True, text=True, check=True).stdout
levels = {json.loads(l)['id']: json.loads(l)['level'] for l in rules_out.splitlines()}
p_rules = [levels[r['id']] in ('high', 'medium') for r in test]


def report(name, pred):
    p, r, f, _ = precision_recall_fscore_support(y_test, pred, average='binary', zero_division=0)
    tn, fp, fn, tp = confusion_matrix(y_test, pred, labels=[False, True]).ravel()
    print(f'{name:<8} precision {p:.2f}  recall {r:.2f}  F1 {f:.2f}   caught {tp}/{tp + fn} scams, {fp} false alarms on {tn + fp} genuine')


print(f'\nReal test set: {len(test)} messages ({sum(y_test)} scam, {len(y_test) - sum(y_test)} genuine)')
report('Model', p_model)
report('Rules', p_rules)

print('\nMistakes:')
proba = model.predict_proba(X_test)[:, 1]
for r, y, pm, pr, pb in zip(test, y_test, p_model, p_rules, proba):
    if pm != y or pr != y:
        who = ', '.join(n for n, p in (('model', pm), ('rules', pr)) if p != y)
        print(f"  {r['id']:<14} {r['label']:<8} scam-score {pb:.2f}  wrong: {who}  | {r['text'][:70]}")
