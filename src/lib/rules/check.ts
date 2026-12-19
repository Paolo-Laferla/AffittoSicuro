// The rules engine: takes what the user told us about a listing and returns
// a risk level with the reasons. It is a "pure function": same input, same
// output, no network, no storage. That makes it easy to test and to trust.

import { findIbans, ibanCountry, isValidIban } from './iban';
import { PHRASE_SIGNALS } from './phrases';
import type { CheckResult, Finding, ListingInput, PaymentMethod, RiskLevel, TextMatch, Weight } from './types';

/** Payment methods that are hard or impossible to reverse. */
const UNTRACEABLE: PaymentMethod[] = ['prepaid_card', 'money_transfer', 'crypto', 'gift_card'];

/** Rent this far below the zone's minimum market value counts as suspicious. */
export const PRICE_TOLERANCE = 0.7; // 30% below the minimum

/** IBAN country codes that are normal for an Italian rental. */
const LOCAL_IBAN_COUNTRIES = ['IT', 'SM', 'VA'];

export function checkListing(input: ListingInput): CheckResult {
  // A Map keeps one finding per signal id, so two reasons for the same
  // signal (a phrase and a form answer) show up once, not twice.
  const findings = new Map<string, Finding>();

  const add = (id: string, weight: Weight, matches: TextMatch[] = []) => {
    const existing = findings.get(id);
    if (existing) existing.matches.push(...matches);
    else findings.set(id, { id, weight, matches });
  };

  // 1. Phrases in the pasted text.
  for (const signal of PHRASE_SIGNALS) {
    const matches = findPhrases(input.text, signal.patterns);
    if (matches.length > 0) add(signal.id, signal.weight, matches);
  }

  // 2. Answers from the form.
  if (input.paymentBeforeVisit) add('upfront_deposit', 'high');
  if (input.payment && UNTRACEABLE.includes(input.payment)) add('untraceable_payment', 'high');
  if (input.offeredCall === false) add('chat_only', 'medium');
  if (input.source === 'social' || input.source === 'classifieds') add('unverified_source', 'low');

  // 3. Rent compared with the market.
  if (isPriceTooLow(input)) add('price_too_low', 'high');

  // 4. Bank account details in the text.
  for (const match of findIbans(input.text)) {
    if (!isValidIban(match.text)) add('iban_invalid', 'medium', [match]);
    else if (!LOCAL_IBAN_COUNTRIES.includes(ibanCountry(match.text))) add('iban_foreign', 'medium', [match]);
  }

  const list = [...findings.values()].sort((a, b) => rank(b.weight) - rank(a.weight));
  return { level: overallLevel(list), findings: list };
}

/** Rent per m² more than 30% below the zone's minimum. */
export function isPriceTooLow({ rentEur, sizeM2, marketRange }: ListingInput): boolean {
  if (!rentEur || !sizeM2 || !marketRange) return false;
  return rentEur / sizeM2 < marketRange.min * PRICE_TOLERANCE;
}

/**
 * Any high signal makes the listing high risk. Medium signals, or two low
 * ones together, make it medium. We never say "safe": low only means we
 * found no warning signs.
 */
export function overallLevel(findings: Finding[]): RiskLevel {
  if (findings.some((f) => f.weight === 'high')) return 'high';
  if (findings.some((f) => f.weight === 'medium')) return 'medium';
  if (findings.filter((f) => f.weight === 'low').length >= 2) return 'medium';
  return 'low';
}

function findPhrases(text: string, patterns: RegExp[]): TextMatch[] {
  const matches: TextMatch[] = [];
  for (const pattern of patterns) {
    // The "g" flag lets matchAll find every occurrence, not just the first.
    const global = new RegExp(pattern.source, pattern.flags.includes('g') ? pattern.flags : pattern.flags + 'g');
    for (const m of text.matchAll(global)) {
      // Patterns often stop mid-word ("interessat" catches "interessate" and
      // "interessati"), so extend the highlight to the end of the word.
      let end = m.index + m[0].length;
      while (end < text.length && /\p{L}/u.test(text[end])) end++;
      matches.push({ start: m.index, end, text: text.slice(m.index, end) });
    }
  }
  return matches;
}

function rank(weight: Weight): number {
  return { high: 3, medium: 2, low: 1 }[weight];
}
