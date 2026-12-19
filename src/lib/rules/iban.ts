// IBAN helpers. An IBAN is a bank account number: two letters for the country
// (IT for Italy), two check digits, then the account. The check digits let us
// spot a mistyped or invented IBAN with the "mod 97" rule from ISO 13616.

import type { TextMatch } from './types';

// Two capital letters, two digits, then groups of up to 4 letters/digits,
// with or without single spaces between them ("IT60 X054 2811 ...").
const IBAN_PATTERN = /\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]{4}){2,7}(?: ?[A-Z0-9]{1,3})?\b/g;

/** Finds IBAN-looking strings in a text. */
export function findIbans(text: string): TextMatch[] {
  return [...text.matchAll(IBAN_PATTERN)].map((m) => ({
    start: m.index,
    end: m.index + m[0].length,
    text: m[0],
  }));
}

/** True when the IBAN's check digits are correct. */
export function isValidIban(raw: string): boolean {
  const iban = raw.replace(/\s+/g, '').toUpperCase();
  if (!/^[A-Z]{2}\d{2}[A-Z0-9]{11,30}$/.test(iban)) return false;
  // Move the first 4 characters to the end, turn letters into numbers
  // (A=10 ... Z=35), and the remainder of dividing by 97 must be 1.
  const rearranged = iban.slice(4) + iban.slice(0, 4);
  let remainder = 0;
  for (const ch of rearranged) {
    const value = ch >= 'A' ? (ch.charCodeAt(0) - 55).toString() : ch;
    for (const digit of value) {
      remainder = (remainder * 10 + Number(digit)) % 97;
    }
  }
  return remainder === 1;
}

/** The two-letter country code at the start of an IBAN. */
export function ibanCountry(raw: string): string {
  return raw.replace(/\s+/g, '').slice(0, 2).toUpperCase();
}
