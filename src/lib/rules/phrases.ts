// Phrase lists for the text-based signals, in Italian and English.
//
// To catch a new scam wording, add a regular expression here and a test case
// in tests/rules.test.ts. Patterns are case-insensitive; `.{0,40}` keeps two
// words near each other.

import type { Weight } from './types';

export interface PhraseSignal {
  id: string;
  weight: Weight;
  patterns: RegExp[];
}

export const PHRASE_SIGNALS: PhraseSignal[] = [
  {
    // Money asked up front to "hold" or "reserve" the place.
    id: 'upfront_deposit',
    weight: 'high',
    patterns: [
      /(caparra|anticipo|deposito|acconto).{0,40}(bloccar|riservar|prenotar|tener)/i,
      /(bloccar|riservar|prenotar)\w*.{0,40}(caparra|anticipo|deposito|acconto)/i,
      /(deposit|advance|first month).{0,40}(reserve|hold|secure|book)/i,
      /(reserve|hold|secure|book)\w*.{0,40}(deposit|advance payment)/i,
      /(pagare|pay)\w*.{0,30}(prima (della|di) (visita|vedere)|before (the )?(viewing|visit))/i,
      /per non perdere.{0,60}(anticipo|caparra|bonifico|acconto)/i,
      /contratto.{0,40}(email|mail|pdf).{0,60}pag/i,
    ],
  },
  {
    // Owner "abroad" or unable to show the flat; keys sent by post or courier.
    id: 'absent_landlord',
    weight: 'high',
    patterns: [
      /(sono|è|viv\w*|lavor\w*|mi trovo|si trova|abit\w*)\s+(all'?\s?estero|fuori (dall'?\s?)?italia|in (inghilterra|francia|germania|spagna|svizzera|olanda|irlanda|belgio))/i,
      /(i am|i'm|i live|i work|currently)\s+.{0,20}(abroad|out of (the )?country|outside italy)/i,
      /chiavi.{0,40}(corriere|posta|spedi|dhl|ups|airbnb)/i,
      /(keys?).{0,40}(courier|by post|mail(ed)?|ship|dhl|ups|airbnb)/i,
      /non (posso|riesco a) (mostrar|far vedere|farti vedere)/i,
      /(can'?t|cannot|unable to) show (you )?(the )?(flat|apartment|room|house)/i,
    ],
  },
  {
    // Rush: many people interested, decide today.
    id: 'pressure',
    weight: 'medium',
    patterns: [
      /(tant[ei]|molt[ei])\s+(persone\s+)?(interessat|richiest|ragazz)/i,
      /(entro|solo)\s+(oggi|domani|stasera|24\s?ore)/i,
      /(many|lots of|a lot of) (people|students|requests|interest)/i,
      /(only|by|until) (today|tonight|tomorrow)|within 24 ?h/i,
      /first (come|to pay),? first served|chi (prima )?arriva prima/i,
    ],
  },
  {
    // ID documents asked early in the conversation.
    id: 'documents_early',
    weight: 'medium',
    patterns: [
      /(mandami|inviami|manda|invia|send( me)?)\s+.{0,30}(documento|carta d'?\s?identit[aà]|passaporto|codice fiscale|passport|id card|identity card)/i,
      /(foto|copia|scan|photo|copy) (del|della|of (your)?)\s*(documento|carta d'?\s?identit[aà]|passaporto|passport|id)/i,
    ],
  },
  {
    // Text says the money goes to a prepaid card, even if the user picked "bank transfer".
    id: 'untraceable_payment',
    weight: 'high',
    patterns: [
      /(poste\s?pay|ricaric\w*|carta prepagata|prepaid card|western union|moneygram|gift ?card|bitcoin|usdt|crypto\w*)/i,
    ],
  },
  {
    // A fee just to see listings, register, or get the owner's contacts.
    id: 'access_fee',
    weight: 'high',
    patterns: [
      /(fee|quota|costo|tassa|versamento)\b.{0,80}(access|accesso|database|banca dati|lista|elenco|contatt|iscrizione|register|registration)/i,
      /(register|iscri\w*|registrar\w*).{0,60}(fee|quota|euro|€)/i,
    ],
  },
  {
    // No contract or unregistered contract. A legal risk more than a scam.
    id: 'no_contract',
    weight: 'low',
    patterns: [
      /senza\s+(regolare\s+)?contratto/i,
      /(in nero|contratto non registrato|non (lo )?registr)/i,
      /(no|without( a)?) (contract|lease|registration)/i,
    ],
  },
];
