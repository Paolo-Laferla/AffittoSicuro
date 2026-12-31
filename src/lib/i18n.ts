// All text shown on the page, in Italian and English.

export type Lang = 'it' | 'en';

type Text = Record<Lang, string>;

/** Explanation shown for each signal id produced by the rules engine. */
export const FINDING_TEXT: Record<string, Text> = {
  upfront_deposit: {
    it: 'Chiede soldi prima di una visita o di un contratto firmato. È la truffa più comune: non pagare nulla prima di aver visto la casa.',
    en: 'Asks for money before a viewing or a signed contract. This is the most common scam: pay nothing before you have seen the place.',
  },
  absent_landlord: {
    it: 'Il proprietario dice di essere all\'estero o di non poter mostrare la casa, o promette di spedire le chiavi.',
    en: 'The landlord says they are abroad or cannot show the flat, or offers to send the keys by post.',
  },
  untraceable_payment: {
    it: 'Il metodo di pagamento (ricarica, money transfer, crypto, gift card) non si può annullare né rintracciare.',
    en: 'The payment method (prepaid top-up, money transfer, crypto, gift card) cannot be reversed or traced.',
  },
  price_too_low: {
    it: 'L\'affitto è molto più basso dei valori di mercato della zona. I prezzi troppo belli attirano le vittime.',
    en: 'The rent is far below market values for the area. Prices that look too good are bait.',
  },
  price_below_range: {
    it: 'L\'affitto è sotto i valori ufficiali minimi della zona. Può essere un buon affare, ma controlla bene prima di pagare.',
    en: 'The rent is below the official minimum for the area. It may be a good deal, but check carefully before paying.',
  },
  pressure: {
    it: 'Ti mette fretta ("tante persone interessate", "solo oggi"). Serve a non farti ragionare.',
    en: 'Pushes you to hurry ("many people interested", "today only"). It is meant to stop you thinking it through.',
  },
  documents_early: {
    it: 'Chiede i tuoi documenti prima di una visita. Possono essere usati per furti d\'identità.',
    en: 'Asks for your ID before a viewing. It can be used for identity theft.',
  },
  chat_only: {
    it: 'Nessuna telefonata o videochiamata offerta: solo chat o email.',
    en: 'No phone or video call offered: chat or email only.',
  },
  iban_foreign: {
    it: 'L\'IBAN è di una banca estera, insolito per un affitto in Italia.',
    en: 'The IBAN belongs to a foreign bank, unusual for a rental in Italy.',
  },
  iban_invalid: {
    it: 'L\'IBAN non è valido (le cifre di controllo non tornano).',
    en: 'The IBAN is not valid (its check digits are wrong).',
  },
  unverified_source: {
    it: 'L\'annuncio viene da social o siti di annunci senza verifica degli inserzionisti.',
    en: 'The listing comes from social media or a classifieds site that does not verify advertisers.',
  },
  access_fee: {
    it: 'Chiede di pagare per vedere gli annunci, iscriversi o avere i contatti del proprietario. Le agenzie serie si pagano solo dopo la firma del contratto.',
    en: "Asks for a fee to see listings, register, or get the owner's contacts. Real agencies are paid only after the contract is signed.",
  },
  no_contract: {
    it: 'Affitto senza contratto registrato: è illegale e ti lascia senza tutele (e senza detrazione fiscale).',
    en: 'Renting without a registered contract is illegal and leaves you unprotected (and without the tax deduction).',
  },
};

export const UI: Record<string, Text> = {
  title: { it: 'AffittoSicuro', en: 'AffittoSicuro' },
  tagline: {
    it: 'Incolla un annuncio di affitto e i messaggi del proprietario: ti diciamo quali segnali di truffa ci sono.',
    en: "Paste a rental listing and the landlord's messages: we'll show you any scam warning signs.",
  },
  textLabel: { it: 'Testo dell\'annuncio e messaggi', en: 'Listing text and messages' },
  rentLabel: { it: 'Affitto mensile (€)', en: 'Monthly rent (€)' },
  paymentLabel: { it: 'Come vuole essere pagato?', en: 'How do they want to be paid?' },
  beforeVisitLabel: { it: 'Chiede soldi prima di una visita o del contratto', en: 'Asks for money before a viewing or contract' },
  callLabel: { it: 'Ha offerto una telefonata o videochiamata', en: 'Offered a phone or video call' },
  check: { it: 'Controlla', en: 'Check' },
  high: { it: 'Rischio alto: non pagare', en: 'High risk: do not pay' },
  medium: { it: 'Attenzione: verifica prima di pagare', en: 'Be careful: verify before paying' },
  low: {
    it: 'Nessun segnale trovato. Non vuol dire che sia sicuro: segui comunque i passi qui sotto.',
    en: 'No warning signs found. That does not mean it is safe: still follow the steps below.',
  },
  lowWithNotes: {
    it: 'Nessun segnale grave, solo qualche dettaglio da verificare. Segui comunque i passi qui sotto.',
    en: 'No serious warning signs, only a detail to check. Still follow the steps below.',
  },
  nextSteps: { it: 'Prima di pagare', en: 'Before you pay' },
  step1: { it: 'Visita la casa di persona, o almeno in videochiamata dal vivo.', en: 'Visit in person, or at least on a live video call.' },
  step2: { it: 'Paga solo alla firma di un contratto, con bonifico tracciabile.', en: 'Pay only when signing a contract, by traceable bank transfer.' },
  step3: { it: 'Chiedi che il contratto sia registrato all\'Agenzia delle Entrate.', en: 'Ask for the contract to be registered with the Agenzia delle Entrate.' },
  step4: { it: 'Cerca le foto dell\'annuncio con', en: "Search the listing's photos with" },
  report: {
    it: 'Pensi sia una truffa? Segnalala alla Polizia Postale:',
    en: 'Think it is a scam? Report it to the Polizia Postale:',
  },
  disclaimer: {
    it: 'Il testo non viene salvato né inviato: il controllo avviene nel tuo browser.',
    en: 'Your text is not saved or sent anywhere: the check runs in your browser.',
  },
  roomLabel: { it: 'Affitto una stanza, non l\'intero appartamento', en: 'I am renting a room, not the whole flat' },
  cityLabel: { it: 'Città', en: 'City' },
  noCity: { it: 'Altra città / non so', en: 'Other city / not sure' },
  zoneLabel: { it: 'Zona (come da annuncio)', en: 'Area (as in the listing)' },
  sizeLabel: { it: 'Superficie (m²)', en: 'Size (m²)' },
  aiTitle: { it: 'Secondo parere: modello AI (sperimentale)', en: 'Second opinion: AI model (experimental)' },
  aiIntro: {
    it: 'Un modello addestrato su messaggi di truffa e annunci veri legge il testo. Gira nel tuo browser: la prima volta scarica circa 135 MB.',
    en: 'A model trained on scam messages and genuine ads reads the text. It runs in your browser: the first time it downloads about 135 MB.',
  },
  aiButton: { it: 'Chiedi al modello', en: 'Ask the model' },
  aiLoading: { it: 'Scarico il modello…', en: 'Downloading the model…' },
  aiResult: {
    it: 'di probabilità che sia una truffa, secondo il modello. È un modello sperimentale: conta di più l\'elenco dei segnali qui sopra.',
    en: 'chance that this is a scam, according to the model. It is experimental: the list of signs above matters more.',
  },
  aiError: { it: 'Non sono riuscito a caricare il modello. Riprova più tardi.', en: 'Could not load the model. Try again later.' },
};

export const PAYMENT_OPTIONS: { value: string; label: Text }[] = [
  { value: 'unknown', label: { it: 'Non so / non detto', en: "Don't know / not said" } },
  { value: 'bank_transfer', label: { it: 'Bonifico', en: 'Bank transfer' } },
  { value: 'cash_at_signing', label: { it: 'Contanti alla firma', en: 'Cash at signing' } },
  { value: 'prepaid_card', label: { it: 'Ricarica carta prepagata (es. PostePay)', en: 'Prepaid card top-up (e.g. PostePay)' } },
  { value: 'money_transfer', label: { it: 'Money transfer (Western Union, MoneyGram…)', en: 'Money transfer (Western Union, MoneyGram…)' } },
  { value: 'crypto', label: { it: 'Criptovalute', en: 'Crypto' } },
  { value: 'gift_card', label: { it: 'Gift card / buoni', en: 'Gift cards / vouchers' } },
];
