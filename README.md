# AffittoSicuro

**Check a rental listing for scam warning signs before you pay.**
Paste the listing and the landlord's messages, and AffittoSicuro tells you which warning signs it found and what to verify next. Built for students and young people renting in Milan, Rome and Bologna, in Italian and English.

Live site: https://paolo-laferla.github.io/AffittoSicuro/

## What it checks

| Signal | Weight |
| --- | --- |
| Money asked before a viewing or a signed contract | High |
| Landlord abroad, can't show the flat, keys by courier | High |
| Untraceable payment (prepaid top-up, money transfer, crypto, gift cards) | High |
| Rent far below the area's market value (official OMI data) | High |
| Rent below the area's official minimum | Low |
| Pressure to decide fast | Medium |
| ID documents asked before a viewing | Medium |
| No phone or video call offered | Medium |
| Foreign or invalid IBAN | Medium |
| Listing from social media or unverified classifieds | Low |
| No registered contract | Low |

Any high signal gives a high-risk verdict. A low verdict never means "safe": it only means no warning signs were found.

## Privacy

The check runs entirely in your browser. Nothing you paste is stored or sent anywhere. The optional AI model is downloaded
to your browser and runs there too.

## Development

Requires Node.js 22.

```sh
npm install
npm run dev     # local site at http://localhost:5173/AffittoSicuro/
npm test        # rules engine tests
npm run check   # type check
npm run build   # production build in dist/
```

## Project layout

```
src/lib/rules/   the rules engine (pure TypeScript, no UI)
  phrases.ts     scam phrases in Italian and English: add new ones here
  check.ts       combines all signals into a verdict
  iban.ts        IBAN validation
src/lib/omi.ts   official rent ranges per zone (data in src/lib/data/omi/)
src/lib/i18n.ts  all text shown on the page, in Italian and English
src/lib/model.ts the optional AI model (see below)
src/App.svelte   the page
tests/           tests for the rules engine
```

## Roadmap

1. Rules engine with tests (done)
2. Price check against official OMI rent values for Milan, Rome and Bologna (done)
3. Own scam classifier running in the browser (done, experimental)
4. Better training data, then a fine-tuned language model that explains its verdict in words
5. Share with students, collect feedback through an opt-in "verdict is wrong" button

## The AI model

Alongside the rules, the page offers a second opinion from a text classifier trained for this project:
[paololl/affittosicuro-scam-classifier](https://huggingface.co/paololl/affittosicuro-scam-classifier).
It gives the probability that a message is a scam. It runs in the browser with Transformers.js, so the text never leaves the device.
The model (136 MB) is downloaded only if you press "Ask the model", and then cached.

**How it was built**

- **Data.** 612 labelled messages in Italian and English: hand-written examples plus 600 generated chats and listing ads
  (`data/`, scripts in `ml/`). The rules were tuned on the same patterns, so the training data and the rules overlap.
- **Model.** `distilbert-base-multilingual-cased` fine-tuned for two classes (genuine / scam). The training loop is plain PyTorch,
  with 4 epochs and an 80/20 train/validation split. The best epoch is chosen on validation (epoch 2; epoch 4 was already overfitting).
- **Test set.** 21 real messages kept out of training and out of the repo: 11 real listing ads from Bologna and Milan,
  and 10 scams reconstructed from news reports.
- **Browser.** Exported to ONNX and quantized to 8-bit (per-channel, reduced range). On 103 check messages, scores
  changed by 0.011 on average and no verdict flipped. Full-range 8-bit flipped 57 of 103 because of integer overflow.

**Results on the 21 real messages**

| | Scams caught | False alarms | Precision | Recall | F1 |
| --- | --- | --- | --- | --- | --- |
| Rules engine | 10 / 10 | 0 / 11 | 1.00 | 1.00 | 1.00 |
| Transformer (this model) | 9 / 10 | 2 / 11 | 0.82 | 0.90 | 0.86 |
| Baseline: TF-IDF + logistic regression | 9 / 10 | 3 / 11 | 0.75 | 0.90 | 0.82 |

The rules score best, but they were written with these news cases in view, so their result is optimistic. The test set is
small: each mistake moves the scores by about 5 points. The model's errors show where the data is thin. It missed a scam
phrased in a way the generated examples never use ("mi sono trasferito all'estero"), and it flagged two long, formal
genuine ads. This is why the rules decide the verdict and the model is shown as an experimental second opinion.

**Next:** more varied and more real training data, with an opt-in "this verdict is wrong" button once the tool is shared.

### Files

```
data/seed.jsonl               hand-written examples
data/synthetic-batch1.jsonl   300 generated chat messages (ml/generate_batch1.py)
data/synthetic-batch2.jsonl   300 generated listing ads and very short chats (ml/generate_batch2.py)
ml/baseline.py                TF-IDF + logistic regression, scored against the rules
ml/rules_predict.ts           runs the rules engine over a JSONL file
ml/train_transformer.py       fine-tunes the transformer (train / validation / test)
ml/export_onnx.py             exports it to 8-bit ONNX, checks it, uploads it to Hugging Face
src/lib/model.ts              loads and runs the model in the browser
```

### Reproducing it (Google Colab, free GPU)

1. New notebook on colab.research.google.com; Runtime → Change runtime type → T4 GPU.
2. Upload `test-real.jsonl` with the folder icon (it lands in `/content/`).
3. Train:

```
!git clone https://github.com/Paolo-Laferla/AffittoSicuro.git
%cd AffittoSicuro
!python ml/train_transformer.py --test /content/test-real.jsonl --out /content/scam-classifier
```

4. Export and upload to the Hugging Face Hub (free account; `notebook_login()` signs you in):

```
!pip install -q onnx onnxruntime
from huggingface_hub import notebook_login; notebook_login()
!python ml/export_onnx.py --model /content/scam-classifier --out /content/scam-classifier-onnx --push <hf-user>/affittosicuro-scam-classifier
```

5. Point `MODEL_ID` in `src/lib/model.ts` at that repo.

The test set of real messages is kept out of the repo (`data/private/`), because listing texts belong to their authors.
The baseline runs locally:

```sh
python -m venv .venv && .venv/bin/pip install -r ml/requirements.txt
.venv/bin/python ml/baseline.py data/private/test-real.jsonl
```

## Data

Rent ranges: Agenzia Entrate, Osservatorio del Mercato Immobiliare (OMI), first half of 2026. Residential rent per m² per month, by OMI zone.

## Licence

MIT
