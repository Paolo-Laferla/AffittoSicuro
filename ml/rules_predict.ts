// Runs the current rules engine over a JSONL file and prints one verdict per line,
// so the rules can be scored on the same test set as the model.
// Usage: npx tsx ml/rules_predict.ts data/private/test-real.jsonl
import { readFileSync } from 'node:fs';
import { checkListing } from '../src/lib/rules/check';

const path = process.argv[2];
for (const line of readFileSync(path, 'utf8').split('\n')) {
  if (!line.trim()) continue;
  const { id, text } = JSON.parse(line);
  const { level } = checkListing({ text });
  console.log(JSON.stringify({ id, level }));
}
