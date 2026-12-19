# Learning guide

This guide explains the tools used in AffittoSicuro, assuming you can program but have not used TypeScript, Svelte or Vite before. Each milestone adds a section.

## The big picture

AffittoSicuro is a **static website**: a few HTML, CSS and JavaScript files that GitHub Pages serves as they are. There is no server of ours running anywhere. When someone presses "Controlla", the check runs inside their browser.

```
you write                 the build turns it into          GitHub Pages serves
TypeScript + Svelte  -->  plain JavaScript + CSS + HTML -->  paolo-laferla.github.io/AffittoSicuro
     (src/)                       (dist/)
```

| Tool | What it is | Where you see it |
| --- | --- | --- |
| **Node.js** | Runs JavaScript outside the browser. We only use it on your computer and in CI, to build and test. | `node`, `npm` commands |
| **npm** | Node's package manager, like pip for Python. `package.json` lists the packages; `package-lock.json` pins their exact versions. | `npm install`, `npm test` |
| **TypeScript** | JavaScript plus types. The types are checked, then removed, before the code runs. | `.ts` files, `<script lang="ts">` |
| **Svelte** | A UI framework: you write components that mix HTML, logic and CSS, and the page updates itself when data changes. | `.svelte` files |
| **Vite** | The build tool and development server. Compiles TypeScript and Svelte, reloads the page as you save. | `npm run dev`, `npm run build` |
| **Vitest** | The test runner, like pytest. | `npm test`, `tests/` |

## Why it is built this way

Every choice below was made for this project's constraints: zero cost, a solo developer, a usable product fast, and a portfolio that shows good engineering.

| Decision | Why | Alternative not taken |
| --- | --- | --- |
| Static website, no server | Free to host forever, nothing to keep running, and users' text never leaves their browser (a privacy promise we can actually keep) | A Python backend (Flask/FastAPI): needs hosting, costs money or sleeps on free tiers |
| GitHub Pages | Free, deploys from the same repo, already used for portfolio work | Netlify or Vercel: also free, but one more account to manage |
| TypeScript, not plain JavaScript | Catches typos and wrong shapes before users see them; widely asked for in job ads | JavaScript: faster to start, more bugs later |
| Svelte | Less code than React for the same page, easy to read for a beginner, compiles to small files (this page is about 23 kB) | React: more jobs ask for it, but more concepts to learn at once |
| Vite | The standard build tool for modern front ends; starts in milliseconds | Webpack: older and slower to configure |
| Rules (regular expressions), not machine learning, as the core | No training data exists yet, rules are explainable ("we flagged this sentence"), and police warnings already list the signals | A trained model: needs thousands of labelled scam listings we don't have |
| AI step later, on Cloudflare Workers AI | Reads long chats the rules miss; the free plan blocks extra requests instead of charging, and Cloudflare doesn't train on inputs | Gemini or OpenAI APIs: free tiers may use inputs for training, or cost money |
| Vitest for tests | Works with Vite out of the box, same syntax as the popular Jest | Jest: needs extra setup for TypeScript |
| MIT licence | Lets employers and others read and reuse the code freely | No licence: legally, nobody may reuse it |

## Milestone 1: the rules engine

### TypeScript in five minutes

If you know Python with type hints, TypeScript will feel familiar.

```ts
// Python: def price_per_m2(rent: float, size: float) -> float:
function pricePerM2(rent: number, size: number): number {
  return rent / size;
}

const x = 5;        // a constant: cannot be reassigned
let y = 5;          // a variable: can change
```

Types describe the **shape** of objects. Open `src/lib/rules/types.ts`:

```ts
export interface ListingInput {
  text: string;          // required
  rentEur?: number;      // the ? means optional: it may be missing (undefined)
  payment?: PaymentMethod;
}

export type Weight = 'high' | 'medium' | 'low';  // only these three strings are allowed
```

If you write `weight: 'hihg'`, the editor and `npm run check` flag it before anything runs. That is the main reason to use TypeScript: whole classes of typos never reach users.

Other things you will meet:

- `export` makes something usable from other files; `import { checkListing } from './check'` uses it.
- `(a, b) => a + b` is a short function ("arrow function"), like Python's `lambda`.
- `[...a, ...b]` joins two arrays; `{ ...obj, x: 1 }` copies an object and changes one field.
- `obj?.field` reads `field` only if `obj` exists; otherwise gives `undefined` instead of crashing.

### How the engine works

Read the files in this order:

1. `src/lib/rules/types.ts`: the input (`ListingInput`) and output (`CheckResult`).
2. `src/lib/rules/phrases.ts`: the scam phrases, as regular expressions, grouped by signal.
3. `src/lib/rules/iban.ts`: finds IBANs in the text and validates their check digits.
4. `src/lib/rules/check.ts`: `checkListing()` runs every check, collects the findings, and picks the overall level.

`checkListing()` is a **pure function**: same input, same output, no network or storage. Pure functions are easy to test and easy to trust, so we keep all the important logic in them and keep the UI thin.

### Tests

Open `tests/rules.test.ts`. Each test looks like this:

```ts
it('pressure to decide today', () => {
  expect(ids('Ci sono tante persone interessate, devi decidere entro oggi.')).toContain('pressure');
});
```

`it` names one example, `expect(...).toContain(...)` states what must be true. Run all tests with `npm test`; add `-- --watch` to rerun them on every save.

### Exercise: catch a new scam phrase

A common line is *"ti mando il contratto via email, firmalo e paga"* ("I'll email the contract, sign it and pay"), used to make an advance payment feel official.

1. Add a test in `tests/rules.test.ts` expecting `upfront_deposit` for that sentence. Run `npm test` and watch it fail.
2. Add a pattern to the `upfront_deposit` list in `src/lib/rules/phrases.ts`. A start: `/contratto.{0,40}(email|mail|pdf).{0,60}pag/i`
3. Run `npm test` until it passes, and check the genuine-listing tests still pass too.

## Milestone 3 preview: Svelte

Open `src/App.svelte`. A Svelte file has three parts:

```svelte
<script lang="ts">
  let text = $state('');              // reactive: the page updates when it changes
</script>

<textarea bind:value={text}></textarea>  <!-- bind: keeps the variable and the box in sync -->
{#if text.length > 0}
  <p>You typed {text.length} characters</p>
{/if}

<style>
  p { color: gray; }                  /* only affects this component */
</style>
```

- `{value}` prints a value into the HTML.
- `{#if}`, `{#each list as item}` are conditions and loops.
- `onclick={() => ...}` and `onsubmit={...}` attach event handlers.

Try it: run `npm run dev`, open the address it prints, change a word in `src/lib/i18n.ts`, and save. The page updates without reloading.

## File by file

| File | What it does |
| --- | --- |
| `index.html` | The single HTML page. It only has an empty `<div id="app">` and loads `src/main.ts`. |
| `src/main.ts` | Starts the app: mounts `App.svelte` into that div. |
| `src/App.svelte` | The page: form, result, next steps. Calls `checkListing()` when you press the button. |
| `src/app.css` | Page-wide styles (font, colours). |
| `src/lib/i18n.ts` | Every sentence shown on the page, in Italian and English. |
| `src/lib/rules/*.ts` | The rules engine (see Milestone 1). |
| `tests/rules.test.ts` | Examples of scam and genuine listings with the expected verdict. |
| `package.json` | Project name, the npm commands (`dev`, `build`, `test`, `check`) and the packages used. |
| `package-lock.json` | Exact versions of every package, so everyone installs the same thing. Never edit by hand. |
| `vite.config.ts` | Build settings. `base` is the address prefix GitHub Pages uses. |
| `svelte.config.js`, `tsconfig*.json` | Settings for the Svelte compiler and the type checker. Rarely touched. |
| `.github/workflows/ci.yml` | The CI recipe GitHub runs on every push (see Deployment). |
| `public/favicon.svg` | The tab icon. Files in `public/` are copied as they are. |

## Deployment

`.github/workflows/ci.yml` runs on every push: type check, tests, build. On `main`, it then publishes `dist/` to GitHub Pages. If a test fails, nothing is published.
