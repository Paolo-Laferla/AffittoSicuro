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

  it('rent a little under the minimum is a mild warning only', () => {
    // 40 m² at 600 € = 15 €/m², under the 16 minimum but above 11.2 (70%).
    const result = checkListing({ text: 'Bilocale centro', rentEur: 600, sizeM2: 40, marketRange: { min: 16, max: 22 } });
    expect(result.findings.map((f) => f.id)).toEqual(['price_below_range']);
    expect(result.level).toBe('low');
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
    const formIds = ['untraceable_payment', 'chat_only', 'unverified_source', 'price_too_low', 'price_below_range', 'iban_foreign', 'iban_invalid'];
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

describe('real reports (reconstructed from news, fake names and IBANs)', () => {
  // Source: milanotoday.it, Milan, Lima area. Owner abroad, video, keys after paying, Dutch account.
  it('R1 Milan: owner abroad, keys after advance payment', () => {
    const text = "Buongiorno, sono Vincenzo, il proprietario del trilocale in zona Lima. Al momento mi trovo all'estero per lavoro quindi non posso farvelo vedere, ma vi mando un video dell'interno. Le chiavi ve le consegno dopo il pagamento anticipato del primo mese e del deposito. Potete fare un bonifico a questo conto: NL91 ABNA 0417 1643 00.";
    expect(checkListing({ text, payment: 'bank_transfer', offeredCall: true }).level).toBe('high');
  });

  // Source: secoloditalia.it, Rome, Tiburtina. Video call, ID photo to build trust, prepaid top-up.
  it('R2 Rome: room blocked with a prepaid card top-up', () => {
    const text = "Ciao, ho una stanza singola al sesto piano in zona Tiburtina. Se vuoi facciamo una videochiamata. Ti giro anche una foto del mio documento così stai tranquilla. Per bloccarla mi servono 350€ con ricarica sulla mia carta prepagata, perché ci sono tante altre richieste.";
    expect(checkListing({ text, payment: 'prepaid_card', offeredCall: true }).level).toBe('high');
  });

  // Source: thelocal.it, Milan. Owner in Berlin, no virtual tour, deposit before any viewing.
  it('R7 Milan: owner in Berlin, deposit before viewing', () => {
    const text = "Hi, thanks for your message. I'm living in Berlin at the moment so I can't show you the apartment and a virtual tour is not possible. I need the security deposit of 1000 euros first, then I can arrange the viewing and the keys.";
    expect(checkListing({ text, payment: 'bank_transfer', offeredCall: false }).level).toBe('high');
  });

  // Source: laprimalinea.it, Aosta. Owner outside the region, contract to sign, bank transfer to a PostePay IBAN.
  it('R4 Aosta: bonifico to a PostePay IBAN, owner outside the region', () => {
    const text = "Buongiorno, l'alloggio con box e cantina è ancora libero. Io purtroppo non abito in Valle d'Aosta e non posso venire a mostrarlo, ma le mando le foto. Se le piace le invio il contratto da rimandarmi firmato insieme al pagamento del primo mese più il deposito con bonifico sull'IBAN della mia Postepay.";
    expect(checkListing({ text, payment: 'bank_transfer', offeredCall: true }).level).toBe('high');
  });

  // Source: thelocal.it, Florence. Agency fee to access a database of properties.
  it('R6 Florence: fee to access an agency database', () => {
    const text = "Hello, yes the apartment is still available. To get the owner's contact details you need to register with our agency: the fee is 250 euros and gives you access to our database of properties.";
    expect(checkListing({ text, payment: 'bank_transfer', offeredCall: true }).level).toBe('high');
  });
});
describe('OMI rent data', () => {
  it('has zones for Bologna, Milano and Roma', async () => {
    const { CITIES } = await import('../src/lib/omi');
    expect(CITIES.map((c) => [c.city, c.zones.length])).toEqual([['Bologna', 28], ['Milano', 42], ['Roma', 212]]);
  });

  it('every zone has a sensible range', async () => {
    const { CITIES } = await import('../src/lib/omi');
    for (const zone of CITIES.flatMap((c) => c.zones)) {
      expect(zone.min, zone.code).toBeGreaterThan(0);
      expect(zone.max, zone.code).toBeGreaterThanOrEqual(zone.min);
    }
  });

  it('finds the range for a zone', async () => {
    const { marketRangeFor } = await import('../src/lib/omi');
    expect(marketRangeFor('Bologna', 'B1')).toEqual({ min: 10.5, max: 15.5 });
    expect(marketRangeFor('Bologna', 'XX')).toBeUndefined();
  });
});

describe('price check with real zone data', () => {
  // Bologna B1 Centro storico: official minimum 10.5 €/m², 70% of it is 7.35.
  const bilocale = async (rentEur: number) => {
    const { marketRangeFor } = await import('../src/lib/omi');
    return checkListing({ text: 'Bilocale', rentEur, sizeM2: 60, marketRange: marketRangeFor('Bologna', 'B1') });
  };

  it('60 m² in central Bologna for 350 € is a strong warning', async () => {
    const result = await bilocale(350); // 5.83 €/m²
    expect(result.findings.map((f) => f.id)).toContain('price_too_low');
    expect(result.level).toBe('high');
  });

  it('550 € is only a mild warning', async () => {
    const result = await bilocale(550); // 9.17 €/m²
    expect(result.findings.map((f) => f.id)).toEqual(['price_below_range']);
    expect(result.level).toBe('low');
  });

  it('a room is never compared with whole-flat prices', async () => {
    const { marketRangeFor } = await import('../src/lib/omi');
    const result = checkListing({ text: 'Stanza singola', rentEur: 350, sizeM2: 60, isRoom: true, marketRange: marketRangeFor('Bologna', 'B1') });
    expect(result.findings).toEqual([]);
  });

  it('900 € raises no price warning', async () => {
    const result = await bilocale(900); // 15 €/m²
    expect(result.findings).toEqual([]);
  });
});
