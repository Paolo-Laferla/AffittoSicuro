"""Batch 2 of synthetic rental messages for the AffittoSicuro classifier.

Batch 1 was all short chat messages, so a model learned "long and formal =
genuine". Batch 2 fixes that with two styles for BOTH labels:
  - ads: long listing descriptions, like those on Immobiliare.it or Idealista
  - chats: very short replies, often with no greeting and no detail
Scam ads look as polished as real ones; the giveaway is one or two lines.
"""
import json, random

random.seed(20261231)

STREETS = {
    'Bologna': ['via Mazzini', 'via Murri', 'via Saffi', 'via Marco Polo', 'via Toscana', 'via Ferrarese', 'via Emilia Ponente', 'via Castiglione', 'via Santo Stefano', 'via Bentivogli'],
    'Milano': ['via Washington', 'viale Monza', 'via Ripamonti', 'corso Lodi', 'via Novara', 'via Giambellino', 'viale Fulvio Testi', 'via Mecenate', 'via Lessona', 'corso San Gottardo'],
    'Roma': ['via Tuscolana', 'viale Marconi', 'via Prenestina', 'via Nomentana', 'via Aurelia', 'viale Libia', 'via Appia Nuova', 'via Casilina', 'via Cassia', 'via Ostiense'],
}
LANDMARK = {'Bologna': ['Policlinico Sant\'Orsola', 'stazione Centrale', 'Giardini Margherita', 'zona universitaria', 'Ospedale Maggiore'],
            'Milano': ['Politecnico', 'fermata M2', 'Bocconi', 'fermata M1', 'Bicocca'],
            'Roma': ['La Sapienza', 'metro B', 'Roma Tre', 'metro A', 'Tor Vergata']}

AD_OPEN = [
    'Affittasi {kind_it} in {street}, a pochi minuti da {landmark}.',
    'In {street}, zona {city}, proponiamo in locazione {kind_it} di {size} mq.',
    '{KIND} - {STREET} - {city_up}. Disponibile da {month}.',
    'Si affitta direttamente dal proprietario {kind_it} situato al {floor} piano di una palazzina in {street}.',
    'A {city}, in posizione comoda a tutti i servizi e vicino a {landmark}, si affitta {kind_it} completamente arredato.',
    'Grazioso {kind_it} di {size} mq in {street}, ideale per studenti o giovani lavoratori.',
]
AD_BODY = [
    "L'immobile è composto da ingresso, soggiorno con angolo cottura, camera matrimoniale e bagno con doccia.",
    "L'appartamento è situato al {floor} piano di un edificio dotato di ascensore e dispone di un balcone.",
    "L'appartamento è stato ristrutturato di recente ed è dotato di climatizzazione e riscaldamento autonomo.",
    'Composto da due locali più servizi, con cucina abitabile separata e ripostiglio.',
    'La casa è luminosa e silenziosa, con doppi vetri e riscaldamento autonomo.',
    'Arredamento recente: lavatrice, frigorifero, forno, microonde e scrivania in camera.',
    'Il condominio è ben tenuto, con ascensore e deposito bici.',
    'Nelle vicinanze supermercati, farmacia, palestra e fermate degli autobus.',
    'Classe energetica {energy}.',
    'Spese condominiali circa {cond}€ al mese.',
    'Internet in fibra già attivo, basta trasferire il contratto.',
    'Balcone abitabile con vista sul cortile interno.',
    'Posto bici in cortile e cantina di pertinenza.',
]
AD_GENUINE = [
    'Contratto 4+4 con cedolare secca. Richiesti due mesi di deposito cauzionale alla firma.',
    'Contratto transitorio per studenti universitari, registrato. Possibilità di detrazione.',
    'Canone concordato 3+2. Si richiedono referenze e busta paga o garante.',
    'Visite su appuntamento dal lunedì al sabato, contattare l\'agenzia al numero in annuncio.',
    'Per informazioni o per fissare una visita con un nostro consulente, chiamare in orario d\'ufficio.',
    'Provvigione d\'agenzia pari a una mensilità più IVA, da corrispondere alla firma del contratto.',
    'Libero da {month}. No agenzie.',
    'Il proprietario abita nello stesso stabile ed è disponibile per le visite anche la sera.',
]
AD_SCAM = [
    'Il proprietario vive all\'estero per lavoro: le visite non sono possibili, ma le chiavi vengono spedite con corriere dopo il versamento della caparra.',
    'Per prenotare l\'appartamento è richiesto un deposito di {deposit}€ tramite bonifico prima della visita, che verrà restituito in caso di rinuncia.',
    'Le trattative avvengono esclusivamente via email: scrivere all\'indirizzo indicato per ricevere il contratto già firmato.',
    'Pagamento tramite piattaforma di pagamento sicuro: il denaro resta bloccato fino alla consegna delle chiavi.',
    'Prezzo vantaggioso per trasferimento urgente all\'estero, si richiede massima serietà e conferma entro 24 ore.',
    'Accettiamo pagamento della caparra solo con ricarica PostePay o carta prepagata.',
    'Per ricevere indirizzo e foto aggiuntive è richiesta una quota di registrazione di {fee}€.',
    'Si prega di inviare copia del documento d\'identità e codice fiscale per verificare la disponibilità.',
]
CHAT_GENUINE = [
    'ok, giovedì alle 18 va bene. citofono {surname}', 'sì è ancora libera, vuoi venire a vederla domani?', 'ciao! ti chiamo stasera così ti spiego',
    'la caparra si dà alla firma, tranquillo', 'perfetto, ci vediamo sabato davanti al portone', 'non ci sono, ma passa pure, ti apre la mia coinquilina',
    'le spese sono circa 50 al mese', 'il contratto lo registriamo noi in agenzia', 'mandami pure un vocale se è più comodo',
    'sì accettiamo anche studenti fuori sede', 'ti mando la planimetria su whatsapp', 'ci sentiamo dopo la visita per i documenti',
    'yes still available, want to see it tomorrow?', 'ok see you Saturday at 11', 'deposit is paid when we sign, no worries', 'I can call you tonight if you want',
]
CHAT_SCAM = [
    'sono all\'estero, ti mando le chiavi per posta', 'mandami {deposit} con ricarica e te la blocco', 'devi decidere ora, c\'è tanta gente',
    'non posso fare visite, sono fuori italia', 'paga su questo iban e ti mando il contratto', 'manda foto della carta d\'identità prima',
    'usiamo airbnb per pagare, è sicuro', 'non posso chiamare, scriviamo qui', 'ti spedisco le chiavi con dhl appena ricevo i soldi',
    'paga la caparra entro stasera o la do a un altro', 'il contratto te lo manda il mio avvocato, paghi a lui', 'serve una quota di {fee} euro per la lista',
    'I am abroad, I will post you the keys', 'send the deposit today or I give it to someone else', 'no viewing possible, I live in Ireland', 'pay with gift card please',
]
SIZES = {'stanza singola': (10, 14), 'camera doppia': (14, 20), 'monolocale': (20, 35), 'bilocale': (35, 60), 'trilocale': (60, 95)}
SURNAMES = ['Rossi', 'Bianchi', 'Ferrari', 'Esposito', 'Romano', 'Colombo', 'Ricci', 'Marino']
KINDS = [('room', 'stanza singola', 'Stanza singola'), ('room', 'camera doppia', 'Camera doppia'), ('flat', 'bilocale', 'Bilocale'), ('flat', 'monolocale', 'Monolocale'), ('flat', 'trilocale', 'Trilocale')]
PRICE = {('room', 'genuine'): (380, 700), ('room', 'scam'): (220, 420), ('flat', 'genuine'): (750, 1600), ('flat', 'scam'): (380, 800)}


def fill(t, **kw):
    return t.format(**kw)


def ad(label, idx):
    city = random.choice(list(STREETS)); kind, kind_it, KIND = random.choice(KINDS)
    lo, hi = PRICE[(kind, label)]
    if random.random() < 0.3: lo, hi = PRICE[(kind, 'scam' if label == 'genuine' else 'genuine')]
    kw = dict(kind_it=kind_it, KIND=KIND.upper(), street=random.choice(STREETS[city]), STREET=random.choice(STREETS[city]).upper(), city=city, city_up=city.upper(),
              landmark=random.choice(LANDMARK[city]), size=random.randint(*SIZES[kind_it]), floor=random.choice(['primo', 'secondo', 'terzo', 'quarto']),
              month=random.choice(['gennaio', 'febbraio', 'marzo', 'subito']), energy=random.choice('CDEFG'), cond=random.choice([30, 50, 80, 120]),
              deposit=random.choice([200, 300, 500]), fee=random.choice([30, 50, 90]))
    parts = [fill(random.choice(AD_OPEN), **kw)] + [fill(s, **kw) for s in random.sample(AD_BODY, random.randint(2, 5))]
    parts.append(f'Canone mensile {random.randrange(lo, hi, 10)}€.')
    # Many real ads say nothing about contract or visits, so genuine ads often end here.
    n_extra = random.choice([0, 0, 1, 2]) if label == 'genuine' else random.choice([1, 2])
    parts += [fill(s, **kw) for s in random.sample(AD_GENUINE if label == 'genuine' else AD_SCAM, n_extra)]
    if label == 'scam' and random.random() < 0.3:  # scams often borrow real-looking contract lines
        parts.insert(-1, random.choice(AD_GENUINE[:3]))
    text = ' '.join(parts)
    if random.random() < 0.15: text = text.upper()
    return {'id': f'B2-{idx:03d}', 'text': text, 'label': label, 'lang': 'it', 'origin': 'synthetic_batch2_ad', 'city': city, 'kind': kind}


def chat(label, idx):
    pool = CHAT_GENUINE if label == 'genuine' else CHAT_SCAM
    kw = dict(surname=random.choice(SURNAMES), deposit=random.choice([150, 200, 300]), fee=random.choice([30, 50]))
    text = ' '.join(fill(s, **kw) for s in random.sample(pool, random.choice([1, 1, 2])))
    lang = 'en' if any(w in text for w in ('the ', 'I ', 'you', 'please', 'deposit', 'see ', 'yes')) else 'it'
    return {'id': f'B2-{idx:03d}', 'text': text, 'label': label, 'lang': lang, 'origin': 'synthetic_batch2_chat', 'city': None, 'kind': None}


rows, seen, i = [], set(), 0
for maker, label, count in [(ad, 'genuine', 100), (ad, 'scam', 100), (chat, 'genuine', 50), (chat, 'scam', 50)]:
    made = 0
    while made < count:
        r = maker(label, i + 1)
        if r['text'] in seen: continue
        seen.add(r['text']); rows.append(r); i += 1; made += 1
random.shuffle(rows)
with open('data/synthetic-batch2.jsonl', 'w') as f:
    for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
print(len(rows), 'examples written')
