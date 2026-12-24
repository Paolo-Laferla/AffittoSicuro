// Tests for the rules engine. When a real scam slips through, add it here first.

import { describe, expect, it } from 'vitest';
import { checkListing, isPriceTooLow } from '../src/lib/rules/check';
import { isValidIban } from '../src/lib/rules/iban';

const ids = (text: string, extra = {}) => checkListing({ text, ...extra }).findings.map((f) => f.id);

describe('scam listings are high risk', () => {
  it('deposit to hold the room, landlord abroad, keys by courier (IT)', () => {
    const text =
      'Ciao, la stanza è ancora libera. Purtroppo sono all\'estero per lavoro, ' +
      'ti mando le chiavi con il corriere dopo che mi invii la caparra per bloccare la stanza.';
    const result = checkListing({ text });
    expect(result.level).toBe('high');
    expect(result.findings.map((f) => f.id)).toEqual(expect.arrayContaining(['absent_landlord', 'upfront_deposit']));
  });

  it('deposit to reserve, working abroad (EN)', () => {
    const text =
      "Hi! I'm currently working abroad in London so I can't show you the apartment. " +
      'Please send the first month as a deposit to reserve it, many students are asking.';
    const result = checkListing({ text });
    expect(result.level).toBe('high');
    expect(result.findings.map((f) => f.id)).toEqual(
      expect.arrayContaining(['absent_landlord', 'upfront_deposit', 'pressure']),
    );
  });

  it('untraceable payment from the form is high on its own', () => {
    expect(checkListing({ text: 'Bella stanza in zona Navigli.', payment: 'prepaid_card' }).level).toBe('high');
  });

  it('payment before visit from the form is high on its own', () => {
    expect(checkListing({ text: 'Monolocale arredato.', paymentBeforeVisit: true }).level).toBe('high');
  });

  it('rent far below market is high', () => {
    // 40 m² for 300 EUR = 7.5 EUR/m², zone minimum 16 → 47% of the minimum.
    const result = checkListing({ text: 'Bilocale centro', rentEur: 300, sizeM2: 40, marketRange: { min: 16, max: 22 } });
    expect(result.level).toBe('high');
    expect(result.findings[0].id).toBe('price_too_low');
  });
});

describe('medium-risk signals', () => {
  it('pressure to decide today', () => {
    expect(ids('Ci sono tante persone interessate, devi decidere entro oggi.')).toContain('pressure');
  });

  it('ID documents asked early', () => {
    expect(ids('Prima di tutto mandami una foto della carta d\'identità.')).toContain('documents_early');
    expect(ids('Send me a copy of your passport please')).toContain('documents_early');
  });

  it('no call offered is medium', () => {
    expect(checkListing({ text: 'Stanza singola', offeredCall: false }).level).toBe('medium');
  });

  it('foreign IBAN is flagged, Italian IBAN is not', () => {
    // GB82 WEST 1234 5698 7654 32 is the standard example of a valid UK IBAN.
    expect(ids('Bonifico su GB82 WEST 1234 5698 7654 32')).toContain('iban_foreign');
    expect(ids('Bonifico su IT60 X054 2811 1010 0000 0123 456')).not.toContain('iban_foreign');
  });

  it('an IBAN with wrong check digits is flagged', () => {
    expect(ids('Bonifico su IT61 X054 2811 1010 0000 0123 456')).toContain('iban_invalid');
  });

  it('two low signals together make medium', () => {
    expect(checkListing({ text: 'Affitto senza contratto', source: 'social' }).level).toBe('medium');
  });
});

describe('ordinary listings are low risk', () => {
  const genuine = [
    'Affittasi stanza singola in appartamento di 4 persone, zona Città Studi. 550 euro al mese spese escluse. ' +
      'Contratto 4+4 registrato. Visite su appuntamento, chiamare dopo le 18.',
    'Bright one-bedroom flat near Bologna Centrale, 850 EUR per month plus bills. ' +
      'Registered contract, viewing available this weekend. Deposit of two months at signing.',
    'Posto letto in doppia a Roma San Lorenzo, 380€. Possibilità di videochiamata per vedere la casa.',
  ];

  for (const text of genuine) {
    it(text.slice(0, 50) + '…', () => {
      const result = checkListing({ text, source: 'portal', payment: 'bank_transfer', offeredCall: true });
      expect(result.level).toBe('low');
      expect(result.findings).toEqual([]);
    });
  }

  it('fair price is not flagged', () => {
    expect(isPriceTooLow({ text: '', rentEur: 800, sizeM2: 45, marketRange: { min: 16, max: 22 } })).toBe(false);
  });

  it('missing price data skips the price check', () => {
    expect(isPriceTooLow({ text: '', rentEur: 100 })).toBe(false);
  });
});

describe('highlighting', () => {
  it('returns the exact text that triggered a signal', () => {
    const text = 'Ok. Sono all\'estero fino a marzo.';
    const finding = checkListing({ text }).findings.find((f) => f.id === 'absent_landlord')!;
    const m = finding.matches[0];
    expect(text.slice(m.start, m.end)).toBe(m.text);
    expect(m.text.toLowerCase()).toContain('estero');
  });
});

describe('IBAN check digits', () => {
  it('accepts valid IBANs with or without spaces', () => {
    expect(isValidIban('IT60X0542811101000000123456')).toBe(true);
    expect(isValidIban('GB82 WEST 1234 5698 7654 32')).toBe(true);
  });
  it('rejects a changed digit', () => {
    expect(isValidIban('IT60X0542811101000000123457')).toBe(false);
  });
});

describe('every signal has an explanation in both languages', () => {
  it('FINDING_TEXT covers all ids', async () => {
    const { FINDING_TEXT } = await import('../src/lib/i18n');
    const { PHRASE_SIGNALS } = await import('../src/lib/rules/phrases');
    const formIds = ['untraceable_payment', 'chat_only', 'unverified_source', 'price_too_low', 'iban_foreign', 'iban_invalid'];
    for (const id of [...PHRASE_SIGNALS.map((s) => s.id), ...formIds]) {
      expect(FINDING_TEXT[id]?.it, id).toBeTruthy();
      expect(FINDING_TEXT[id]?.en, id).toBeTruthy();
    }
  });
});

describe('real misses', () => {
  it('S3: advance to keep the room, contract by email', () => {
    const text = 'Sono fuori città per lavoro. Per non perdere la stanza basta un bonifico di 380€ come anticipo. Ti mando il contratto via email, firmalo e paga.';
    expect(ids(text)).toContain('upfront_deposit');
  });
  it('S7: owner lives abroad, third person', () => {
    expect(ids('Affitto trilocale in zona Brera. Il proprietario vive in Spagna, la gestione è tutta online.')).toContain('absent_landlord');
  });
});