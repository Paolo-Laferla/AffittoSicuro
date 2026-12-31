<script lang="ts">
  import { checkListing } from "./lib/rules/check";
  import type { CheckResult, PaymentMethod } from "./lib/rules/types";
  import { FINDING_TEXT, PAYMENT_OPTIONS, UI, type Lang } from "./lib/i18n";
  import { CITIES, marketRangeFor } from "./lib/omi";
  import { MODEL_ID, scamProbability } from "./lib/model";

  let lang: Lang = $state(navigator.language.startsWith("it") ? "it" : "en");
  let text = $state("");
  let payment: PaymentMethod = $state("unknown");
  let paymentBeforeVisit = $state(false);
  let offeredCall = $state(true);
  let isRoom = $state(false);
  let city = $state("");
  let zone = $state("");
  let rentEur: number | undefined = $state();
  let sizeM2: number | undefined = $state();
  let zones = $derived(CITIES.find((c) => c.city === city)?.zones ?? []);
  let result: CheckResult | null = $state(null);
  let ai: "idle" | "loading" | "done" | "error" = $state("idle");
  let aiPercent = $state(0);
  let aiScore = $state(0);

  async function askModel() {
    ai = "loading";
    try {
      aiScore = await scamProbability(text, (p) => (aiPercent = p));
      ai = "done";
    } catch (error) {
      console.error(error);
      ai = "error";
    }
  }

  function runCheck(event: SubmitEvent) {
    event.preventDefault();
    ai = "idle";
    result = checkListing({
      text,
      payment,
      paymentBeforeVisit,
      offeredCall,
      isRoom,
      rentEur,
      sizeM2,
      marketRange: marketRangeFor(city, zone),
    });
  }

  const t = (key: string) => UI[key][lang];
</script>

<main>
  <header>
    <h1>{t("title")}</h1>
    <button class="lang" onclick={() => (lang = lang === "it" ? "en" : "it")}>
      {lang === "it" ? "English" : "Italiano"}
    </button>
  </header>
  <p>{t("tagline")}</p>

  <form onsubmit={runCheck}>
    <label>
      {t("textLabel")}
      <textarea bind:value={text} rows="8" required></textarea>
    </label>

    <label>
      {t("cityLabel")}
      <select bind:value={city} onchange={() => (zone = "")}>
        <option value="">{t("noCity")}</option>
        {#each CITIES as c}<option value={c.city}>{c.city}</option>{/each}
      </select>
    </label>
    {#if zones.length}
      <label>
        {t("zoneLabel")}
        <select bind:value={zone}>
          <option value="">—</option>
          {#each zones as z}<option value={z.code}>
              {z.name} ({z.code})
            </option>{/each}
        </select>
      </label>
    {/if}
    <label class="inline">
      <input type="checkbox" bind:checked={isRoom} />
      {t("roomLabel")}
    </label>
    <label>
      {t("rentLabel")} <input type="number" min="1" bind:value={rentEur} />
    </label>
    <label>
      {t("sizeLabel")} <input type="number" min="1" bind:value={sizeM2} />
    </label>

    <label>
      {t("paymentLabel")}
      <select bind:value={payment}>
        {#each PAYMENT_OPTIONS as option}
          <option value={option.value}>{option.label[lang]}</option>
        {/each}
      </select>
    </label>

    <label class="inline">
      <input type="checkbox" bind:checked={paymentBeforeVisit} />
      {t("beforeVisitLabel")}
    </label>
    <label class="inline">
      <input type="checkbox" bind:checked={offeredCall} />
      {t("callLabel")}
    </label>

    <button type="submit">{t("check")}</button>
  </form>

  {#if result}
    <section class="result {result.level}" aria-live="polite">
      <h2>
        {t(result.level === "low" && result.findings.length > 0 ? "lowWithNotes" : result.level)}
      </h2>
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

    {#if MODEL_ID}
      <section class="ai">
        <h2>{t("aiTitle")}</h2>
        {#if ai === "idle"}
          <p>{t("aiIntro")}</p>
          <button onclick={askModel}>{t("aiButton")}</button>
        {:else if ai === "loading"}
          <p>{t("aiLoading")} {aiPercent}%</p>
        {:else if ai === "done"}
          <p>
            <strong>{Math.round(aiScore * 100)}%</strong>
            {t("aiResult")}
          </p>
        {:else}
          <p>{t("aiError")}</p>
          <button onclick={askModel}>{t("aiButton")}</button>
        {/if}
      </section>
    {/if}

    <section>
      <h2>{t("nextSteps")}</h2>
      <ol>
        <li>{t("step1")}</li>
        <li>{t("step2")}</li>
        <li>{t("step3")}</li>
        <li>
          {t("step4")}
          <a href="https://lens.google.com/" target="_blank" rel="noopener">
            Google Lens
          </a>
          /
          <a href="https://tineye.com/" target="_blank" rel="noopener">
            TinEye
          </a>.
        </li>
      </ol>
      <p>
        {t("report")}
        <a
          href="https://www.commissariatodips.it/"
          target="_blank"
          rel="noopener"
        >
          commissariatodips.it
        </a>
      </p>
    </section>
  {/if}

  <footer>{t("disclaimer")}</footer>
</main>

<style>
  main {
    max-width: 40rem;
    margin: 0 auto;
    padding: 1rem;
    text-align: left;
  }
  header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  h1 {
    font-size: 2rem;
    margin: 0.5rem 0;
  }
  form {
    display: grid;
    gap: 0.8rem;
  }
  label {
    display: grid;
    gap: 0.3rem;
  }
  label.inline {
    display: flex;
    gap: 0.5rem;
    align-items: center;
  }
  textarea,
  select,
  input[type="number"] {
    font: inherit;
    padding: 0.5rem;
    width: 100%;
    box-sizing: border-box;
  }
  button {
    font: inherit;
    padding: 0.6rem 1rem;
    cursor: pointer;
  }
  .lang {
    padding: 0.3rem 0.6rem;
    font-size: 0.9rem;
  }
  .result {
    margin-top: 1.5rem;
    padding: 1rem;
    border-radius: 0.5rem;
  }
  .high {
    background: #fde2e1;
    color: #7a1410;
  }
  .medium {
    background: #fff1cc;
    color: #6b4b00;
  }
  .low {
    background: #e3f3e6;
    color: #1d5a2b;
  }
  .ai {
    margin-top: 1.5rem;
    padding: 1rem;
    border: 1px dashed currentColor;
    border-radius: 0.5rem;
  }
  mark {
    margin-left: 0.3rem;
  }
  footer {
    margin-top: 2rem;
    font-size: 0.85rem;
    opacity: 0.8;
  }
</style>
