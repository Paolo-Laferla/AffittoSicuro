<!--
  The whole page. A .svelte file has three parts:
  1. <script>: the logic, in TypeScript.
  2. The HTML in the middle, with {curly braces} to show values.
  3. <style>: CSS that only applies to this file.
  $state(...) marks a value that, when it changes, updates the page by itself.
-->
<script lang="ts">
  import { checkListing } from './lib/rules/check';
  import type { CheckResult, PaymentMethod } from './lib/rules/types';
  import { FINDING_TEXT, PAYMENT_OPTIONS, UI, type Lang } from './lib/i18n';

  let lang: Lang = $state(navigator.language.startsWith('it') ? 'it' : 'en');
  let text = $state('');
  let payment: PaymentMethod = $state('unknown');
  let paymentBeforeVisit = $state(false);
  let offeredCall = $state(true);
  let result: CheckResult | null = $state(null);

  function runCheck(event: SubmitEvent) {
    event.preventDefault(); // stop the browser from reloading the page
    result = checkListing({ text, payment, paymentBeforeVisit, offeredCall });
  }

  const t = (key: string) => UI[key][lang];
</script>

<main>
  <header>
    <h1>{t('title')}</h1>
    <button class="lang" onclick={() => (lang = lang === 'it' ? 'en' : 'it')}>
      {lang === 'it' ? 'English' : 'Italiano'}
    </button>
  </header>
  <p>{t('tagline')}</p>

  <form onsubmit={runCheck}>
    <label>
      {t('textLabel')}
      <textarea bind:value={text} rows="8" required></textarea>
    </label>

    <label>
      {t('paymentLabel')}
      <select bind:value={payment}>
        {#each PAYMENT_OPTIONS as option}
          <option value={option.value}>{option.label[lang]}</option>
        {/each}
      </select>
    </label>

    <label class="inline"><input type="checkbox" bind:checked={paymentBeforeVisit} /> {t('beforeVisitLabel')}</label>
    <label class="inline"><input type="checkbox" bind:checked={offeredCall} /> {t('callLabel')}</label>

    <button type="submit">{t('check')}</button>
  </form>

  {#if result}
    <section class="result {result.level}" aria-live="polite">
      <h2>{t(result.level)}</h2>
      <ul>
        {#each result.findings as finding}
          <li>
            {FINDING_TEXT[finding.id][lang]}
            {#each finding.matches as match}
              <mark>"{match.text}"</mark>
            {/each}
          </li>
        {/each}
      </ul>
    </section>

    <section>
      <h2>{t('nextSteps')}</h2>
      <ol>
        <li>{t('step1')}</li>
        <li>{t('step2')}</li>
        <li>{t('step3')}</li>
        <li>
          {t('step4')}
          <a href="https://lens.google.com/" target="_blank" rel="noopener">Google Lens</a> /
          <a href="https://tineye.com/" target="_blank" rel="noopener">TinEye</a>.
        </li>
      </ol>
      <p>
        {t('report')}
        <a href="https://www.commissariatodips.it/" target="_blank" rel="noopener">commissariatodips.it</a>
      </p>
    </section>
  {/if}

  <footer>{t('disclaimer')}</footer>
</main>

<style>
  main { max-width: 40rem; margin: 0 auto; padding: 1rem; text-align: left; }
  header { display: flex; justify-content: space-between; align-items: center; }
  h1 { font-size: 2rem; margin: 0.5rem 0; }
  form { display: grid; gap: 0.8rem; }
  label { display: grid; gap: 0.3rem; }
  label.inline { display: flex; gap: 0.5rem; align-items: center; }
  textarea, select { font: inherit; padding: 0.5rem; width: 100%; box-sizing: border-box; }
  button { font: inherit; padding: 0.6rem 1rem; cursor: pointer; }
  .lang { padding: 0.3rem 0.6rem; font-size: 0.9rem; }
  .result { margin-top: 1.5rem; padding: 1rem; border-radius: 0.5rem; }
  .high { background: #fde2e1; color: #7a1410; }
  .medium { background: #fff1cc; color: #6b4b00; }
  .low { background: #e3f3e6; color: #1d5a2b; }
  mark { margin-left: 0.3rem; }
  footer { margin-top: 2rem; font-size: 0.85rem; opacity: 0.8; }
</style>
