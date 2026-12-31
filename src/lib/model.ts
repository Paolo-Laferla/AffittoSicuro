// The trained scam classifier, run in the browser with Transformers.js.
// The text never leaves the device: only the model files are downloaded (once, then cached by the browser).
// The ONNX Runtime engine files are served from this site, so no third-party CDN is involved.
import ortWasm from '../../node_modules/onnxruntime-web/dist/ort-wasm-simd-threaded.asyncify.wasm?url';
import ortMjs from '../../node_modules/onnxruntime-web/dist/ort-wasm-simd-threaded.asyncify.mjs?url';

/** Hugging Face repo with the exported model (see ml/export_onnx.py). Empty = feature hidden. */
export const MODEL_ID = 'paololl/affittosicuro-scam-classifier';

type Classifier = (text: string, options: { top_k: null }) => Promise<{ label: string; score: number }[]>;

let loading: Promise<Classifier> | null = null;

function load(onProgress: (percent: number) => void): Promise<Classifier> {
  // Imported on demand, so people who never press the button don't download the library either.
  loading ??= import('@huggingface/transformers').then(async ({ pipeline, env }) => {
    env.backends.onnx.wasm!.wasmPaths = { mjs: ortMjs, wasm: ortWasm };
    const classifier = await pipeline('text-classification', MODEL_ID, {
      dtype: 'q8', // the 8-bit file, onnx/model_quantized.onnx
      progress_callback: (info) => {
        if (info.status === 'progress_total') onProgress(Math.round(info.progress));
      },
    });
    return classifier as unknown as Classifier;
  });
  loading.catch(() => (loading = null)); // a failed download can be retried
  return loading;
}

/** Probability (0 to 1) that the text is a scam, according to the model. */
export async function scamProbability(text: string, onProgress: (percent: number) => void = () => {}): Promise<number> {
  const classifier = await load(onProgress);
  const scores = await classifier(text, { top_k: null });
  return scores.find((s) => s.label === 'scam')?.score ?? 0;
}
