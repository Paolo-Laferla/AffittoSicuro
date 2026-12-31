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

The check runs entirely in your browser. Nothing you paste is stored or sent anywhere.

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
src/App.svelte   the page
tests/           tests for the rules engine
```

## Roadmap

1. Rules engine with tests (done)
2. Price check against official OMI rent values for Milan, Rome and Bologna
3. Polished page, first public release
4. AI reading of long chats with Cloudflare Workers AI (free tier)
5. Share with students, collect feedback, tune the rules

## Machine learning (work in progress)

A text classifier that learns scam patterns from examples, to sit alongside the rules.

```
data/seed.jsonl               hand-written examples
data/synthetic-batch1.jsonl   300 generated chat messages (ml/generate_batch1.py)
data/synthetic-batch2.jsonl   300 generated listing ads and very short chats (ml/generate_batch2.py)
ml/baseline.py                TF-IDF + logistic regression, scored against the rules
ml/rules_predict.ts           runs the rules engine over a JSONL file
ml/train_transformer.py       fine-tunes a multilingual transformer (train / validation / test)
ml/export_onnx.py             exports it to an 8-bit ONNX model for the browser
```

### Training the transformer and putting it on the site (Google Colab, free GPU)

1. New notebook on colab.research.google.com; Runtime → Change runtime type → T4 GPU.
2. Upload `test-real.jsonl` with the folder icon (it lands in `/content/`).
3. Train:

```
!git clone https://github.com/Paolo-Laferla/AffittoSicuro.git
%cd AffittoSicuro
!python ml/train_transformer.py --test /content/test-real.jsonl --out /content/scam-classifier
```

4. Export to an 8-bit ONNX file and upload it to the Hugging Face Hub (needs a free account; `notebook_login()` signs you in):

```
!pip install -q onnx onnxruntime
from huggingface_hub import notebook_login; notebook_login()
!python ml/export_onnx.py --model /content/scam-classifier --out /content/scam-classifier-onnx --push <hf-user>/affittosicuro-scam-classifier
```

5. Set `MODEL_ID` in `src/lib/model.ts` to that repo name. The page then shows an "Ask the model" button,
   which downloads the model once (about 135 MB) and runs it in the browser with Transformers.js.

The test set of real messages is kept out of the repo (`data/private/`), because listing texts belong to their authors.

```sh
python -m venv .venv && .venv/bin/pip install -r ml/requirements.txt
.venv/bin/python ml/baseline.py data/private/test-real.jsonl
```

## Data

Rent ranges: Agenzia Entrate, Osservatorio del Mercato Immobiliare (OMI), first half of 2026. Residential rent per m² per month, by OMI zone.

## Licence

MIT
