// Types shared by the rules engine.
// A "type" in TypeScript describes the shape of a value. The compiler checks
// that every object we pass around has these fields, so typos become errors
// before the code ever runs.

/** How strongly a signal points to a scam. */
export type Weight = 'high' | 'medium' | 'low';

/** How the landlord wants to be paid, as answered by the user in the form. */
export type PaymentMethod =
  | 'bank_transfer' // bonifico
  | 'prepaid_card' // ricarica PostePay or similar
  | 'money_transfer' // Western Union, MoneyGram, ...
  | 'crypto'
  | 'gift_card'
  | 'cash_at_signing'
  | 'unknown';

/** Where the user found the listing. */
export type ListingSource =
  | 'portal' // Idealista, Immobiliare.it, ...
  | 'agency'
  | 'university' // university housing board
  | 'social' // Facebook groups, Instagram, Telegram
  | 'classifieds' // Subito, Kijiji, ...
  | 'word_of_mouth'
  | 'unknown';

/** Everything the user gives us about one listing. Only `text` is required. */
export interface ListingInput {
  /** The listing text, plus any messages from the landlord pasted below it. */
  text: string;
  /** Monthly rent in euros. */
  rentEur?: number;
  /** Size of the room or flat in square metres. */
  sizeM2?: number;
  /** Market rent range for the zone, in EUR per m² per month (from OMI data). */
  marketRange?: { min: number; max: number };
  source?: ListingSource;
  payment?: PaymentMethod;
  /** Did the landlord ask for money before a visit or a signed contract? */
  paymentBeforeVisit?: boolean;
  /** Did the landlord offer a phone or video call? */
  offeredCall?: boolean;
}

/** A piece of the pasted text that triggered a signal, for highlighting. */
export interface TextMatch {
  start: number;
  end: number;
  text: string;
}

/** One signal that fired. */
export interface Finding {
  id: string;
  weight: Weight;
  matches: TextMatch[];
}

export type RiskLevel = 'high' | 'medium' | 'low';

export interface CheckResult {
  level: RiskLevel;
  findings: Finding[];
}
