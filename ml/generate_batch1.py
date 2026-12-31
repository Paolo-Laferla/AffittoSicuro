"""Batch 1 of synthetic rental messages for the AffittoSicuro classifier.

Each message is built from hand-written fragments: a greeting, the property,
2-3 "tactics" (scam) or practical details (genuine), and a closing. Hard cases
are included on purpose: genuine messages that mention deposits, transfers or
being abroad, and scams with no obvious keyword.
"""
import json, random

random.seed(20261230)

CITIES = {
    'Bologna': ['via Zamboni', 'via Mascarella', 'via San Vitale', 'via Saragozza', 'via Andrea Costa', 'Bolognina', 'via Massarenti', 'via del Pratello', 'via Irnerio', 'San Donato'],
    'Milano': ['zona Città Studi', 'via Padova', 'Porta Romana', 'Navigli', 'zona Bicocca', 'Lambrate', 'via Lorenteggio', 'NoLo', 'Isola', 'piazzale Loreto'],
    'Roma': ['San Lorenzo', 'Pigneto', 'Trastevere', 'Monteverde', 'zona Tiburtina', 'Ostiense', 'Garbatella', 'Prati', 'Centocelle', 'piazza Bologna'],
}
NAMES = ['Marco', 'Giulia', 'Luca', 'Francesca', 'Andrea', 'Chiara', 'Stefano', 'Elena', 'Paolo', 'Sara', 'Davide', 'Martina', 'Roberto', 'Anna', 'Michele', 'Laura', 'John', 'Sophie', 'Thomas', 'Maria']
PRICE = {('room', 'genuine'): (380, 650), ('room', 'scam'): (220, 380), ('flat', 'genuine'): (750, 1500), ('flat', 'scam'): (380, 650)}

IT = {
    'greet': ['Ciao!', 'Ciao,', 'Buongiorno,', 'Salve,', 'Buonasera,', 'Ciao {you} 😊', 'Gentile {you},', 'Ehi ciao!', ''],
    'room': ['la stanza singola in {street}', 'la camera doppia in {street}', 'la singola in {street}', 'la stanza in {street}'],
    'flat': ['il bilocale in {street}', 'il monolocale in {street}', 'il trilocale in {street}', "l'appartamento in {street}"],
    'intro': ['{prop} è ancora disponibile, {price}€ al mese{extra}.', 'ti confermo che {prop} è disponibile da febbraio, {price}€ al mese{extra}.',
              'grazie per il messaggio! Per {prop} il canone è {price}€{extra}.', 'sì, {prop} c\'è ancora. Costa {price}€ al mese{extra}.',
              'ho visto che ti interessa {prop}: {price}€ mensili{extra}.'],
    'extra': ['', ' spese incluse', ' più spese condominiali', ' + utenze', ', spese circa 60€', ' tutto compreso'],
    'scam': [
        'Purtroppo vivo all\'estero per lavoro e non posso fartela vedere di persona.',
        'Al momento mi trovo in Germania con la famiglia, quindi la visita non è possibile.',
        'Sono un medico e lavoro in Inghilterra, torno in Italia solo d\'estate.',
        'Non abito più a {city_name}, mi sono trasferito a Londra.',
        'Ti mando le chiavi con il corriere appena ricevo la caparra.',
        'Le chiavi te le spedisco tramite DHL, così entri quando vuoi.',
        'Per bloccare l\'appartamento serve un anticipo di {deposit}€ con bonifico.',
        'Per non perdere la stanza basta un acconto di {deposit}€ entro stasera.',
        'Prima della visita chiedo una caparra di {deposit}€, poi ti do l\'indirizzo esatto.',
        'Accetto solo ricarica PostePay, è più veloce.',
        'Il pagamento si fa con Western Union intestato a mio cugino.',
        'Puoi pagare anche in USDT se ti è più comodo.',
        'Ci sono tante persone interessate, devo decidere entro oggi.',
        'Ho altre 5 richieste, quindi se non confermi subito la do a qualcun altro.',
        'Mandami una foto della carta d\'identità e del codice fiscale per preparare il contratto.',
        'Ti mando il contratto via email: firmalo, fai il bonifico e la stanza è tua.',
        'Usiamo il servizio di pagamento sicuro di Airbnb: versi lì e i soldi restano bloccati finché non entri.',
        'Il mio avvocato ha già preparato il contratto firmato, il conto è il suo in Spagna.',
        'Per accedere alla lista degli appartamenti c\'è una quota di iscrizione di 50€.',
        'Preferisco scrivere solo qui su WhatsApp, non riesco a fare chiamate dal lavoro.',
        'Firmiamo il contratto quando torno, intanto serve il primo mese.',
        'La casa è di mia madre, che è in ospedale, quindi gestisco tutto io a distanza.',
        'Il prezzo è basso perché voglio solo una persona seria che tenga pulito.',
        'Le foto sono recenti. Purtroppo non posso fare videochiamate, la connessione qui è pessima.',
    ],
    'genuine': [
        'Possiamo vederla giovedì alle 18 o sabato mattina, come ti va meglio?',
        'Se vuoi passa domani verso le 17:30, ci sono io a farti vedere tutto.',
        'Il contratto è transitorio per studenti, registrato all\'Agenzia delle Entrate.',
        'Contratto 4+4 con cedolare secca, registrato.',
        'Il contratto è un 3+2 a canone concordato.',
        'La caparra è di due mensilità, da versare alla firma del contratto.',
        'Il deposito cauzionale si paga alla firma, con bonifico sul conto intestato a me.',
        'Dopo la visita, se ti piace, ti chiedo un documento e una busta paga o il garante.',
        'Al momento sono fuori città fino a venerdì, ma mia sorella ti può far vedere la casa domani.',
        'In casa ci sono altri due ragazzi, studenti di ingegneria.',
        'Riscaldamento centralizzato, classe energetica D.',
        'È al terzo piano con ascensore, a 5 minuti dalla fermata della metro.',
        'Se preferisci ti chiamo così ti spiego meglio, mi lasci un numero?',
        'Sono dell\'agenzia Casa {city_name} Centro, ti allego il nostro numero REA.',
        'La provvigione d\'agenzia è una mensilità più IVA, si paga solo alla firma.',
        'Arredata, lavatrice e lavastoviglie incluse, internet fibra già attivo.',
        'Non accettiamo animali, mi dispiace.',
        'Per la visita porta pure un amico o un genitore se vuoi.',
        'Ti faccio una videochiamata stasera se non riesci a venire di persona, poi la visita la facciamo appena torni.',
        'Le utenze sono a parte, in media 80€ al mese a testa d\'inverno.',
        'Il condominio è tranquillo, c\'è anche una cantina.',
        'Disponibile dal 1° marzo, durata minima un anno.',
    ],
    'close': ['Fammi sapere!', 'A presto.', 'Grazie, {name}', 'Saluti, {name}', 'Aspetto tue notizie.', 'Ciao!', '{name}', 'Buona giornata.', ''],
}
EN = {
    'greet': ['Hi!', 'Hello,', 'Hi {you},', 'Dear {you},', 'Good morning,', 'Hey!', ''],
    'room': ['the single room in {street}', 'the double room in {street}', 'the room near {street}'],
    'flat': ['the one-bedroom flat in {street}', 'the studio in {street}', 'the two-bedroom apartment in {street}'],
    'intro': ['{prop} is still available, €{price} per month{extra}.', 'thanks for your message about {prop}. Rent is €{price}{extra}.',
              'yes, {prop} is free from February, €{price} a month{extra}.', 'I saw you asked about {prop}: it is €{price} monthly{extra}.'],
    'extra': ['', ' bills included', ' plus bills', ', utilities about €60', ' all inclusive'],
    'scam': [
        'Unfortunately I live abroad for work so I cannot show it in person.',
        'I am currently in Ireland with my family, so a viewing is not possible.',
        'I will send you the keys by courier as soon as I receive the deposit.',
        'To reserve it you need to send {deposit}€ by bank transfer today.',
        'I only accept payment by prepaid card top-up.',
        'You can pay through Western Union or MoneyGram.',
        'Many people are interested, I need an answer today.',
        'Please send me a photo of your passport so I can prepare the contract.',
        'I will email you the contract, sign it and transfer the first month and it is yours.',
        'We will use Airbnb secure payment: you pay there and the money is held until you move in.',
        'My lawyer will handle the contract, the account is in his name in Germany.',
        'There is a small registration fee of €40 to access the full list of rooms.',
        'I prefer to chat only here on WhatsApp, I cannot take calls at work.',
        'The price is low because I just want a tidy, serious person.',
        'Sorry, no video calls possible, my connection here is very bad.',
    ],
    'genuine': [
        'We can do a viewing on Thursday at 6pm or Saturday morning, which suits you?',
        'Come by tomorrow around 5:30pm and I will show you everything.',
        'It is a student contract, registered with the tax office.',
        'The deposit is two months, paid when we sign the contract.',
        'After the viewing, if you like it, I will ask for an ID and proof of income or a guarantor.',
        'I am away until Friday but my sister can show you around tomorrow.',
        'Two other students live in the flat, both Erasmus.',
        'Happy to do a video call tonight and an in-person viewing when you arrive.',
        'The agency fee is one month plus VAT, paid only at signing.',
        'Bills are separate, about €80 per person in winter.',
        'Fully furnished, washing machine and fibre internet included.',
        'Call me if you prefer, it is easier to explain on the phone.',
    ],
    'close': ['Let me know!', 'Best, {name}', 'Thanks, {name}', 'Talk soon.', 'Cheers!', '{name}', ''],
}

def typos(text):
    # Occasionally drop accents or lowercase, as real chats do.
    if random.random() < 0.15: text = text.replace('à', "a'").replace('è', "e'")
    if random.random() < 0.1: text = text.lower()
    return text

def fits(fragment, intro, price, kind):
    """Drop fragments that would contradict the opening line."""
    low = intro.lower()
    if ('prezzo è basso' in fragment or 'price is low' in fragment) and price > PRICE[(kind, 'scam')][1]:
        return False
    if ('utenze sono a parte' in fragment or 'Bills are separate' in fragment) and any(w in low for w in ('compreso', 'incluse', 'included', 'inclusive')):
        return False
    if ('1° marzo' in fragment) and 'febbraio' in low:
        return False
    return True

def make(label, lang_pool, lang, idx):
    city = random.choice(list(CITIES)); kind = random.choice(['room', 'flat'])
    lo, hi = PRICE[(kind, label)]
    # Hard cases: some scams at normal prices, some genuine at low prices.
    if random.random() < 0.25: lo, hi = PRICE[(kind, 'genuine' if label == 'scam' else 'scam')]
    price = random.randrange(lo, hi, 10)
    fill = dict(street=random.choice(CITIES[city]), city_name=city, you=random.choice(NAMES), name=random.choice(NAMES),
                deposit=random.choice([150, 200, 250, 300, 400, price]))
    prop = random.choice(lang_pool[kind]).format(**fill)
    parts = [random.choice(lang_pool['greet']).format(**fill),
             random.choice(lang_pool['intro']).format(prop=prop, price=price, extra=random.choice(lang_pool['extra']))]
    intro = random.choice(lang_pool['intro']).format(prop=prop, price=price, extra=random.choice(lang_pool['extra']))
    parts[1] = intro
    n = random.choice([1, 2, 2, 3]) if label == 'scam' else random.choice([2, 2, 3])
    parts += [s.format(**fill) for s in random.sample([f for f in lang_pool[label] if fits(f, intro, price, kind)], n)]
    if label == 'scam' and random.random() < 0.2:  # mix in a normal-sounding detail
        parts.insert(2, random.choice([f for f in lang_pool['genuine'][9:] if fits(f, intro, price, kind)]).format(**fill))
    parts.append(random.choice(lang_pool['close']).format(**fill))
    parts = [p for p in parts if p]
    # Capitalise each sentence start (the intro follows a greeting).
    for k in range(len(parts)):
        if k == 0 or parts[k - 1][-1] in '.!?😊':
            parts[k] = parts[k][0].upper() + parts[k][1:]
    text = typos(' '.join(parts).strip())
    return {'id': f'B1-{idx:03d}', 'text': text, 'label': label, 'lang': lang, 'origin': 'synthetic_batch1', 'city': city, 'kind': kind}

rows, seen, i = [], set(), 0
plan = [('scam', IT, 'it', 105), ('genuine', IT, 'it', 105), ('scam', EN, 'en', 45), ('genuine', EN, 'en', 45)]
for label, pool, lang, count in plan:
    made = 0
    while made < count:
        r = make(label, pool, lang, i + 1)
        if r['text'] in seen: continue
        seen.add(r['text']); rows.append(r); i += 1; made += 1
random.shuffle(rows)
with open('data/synthetic-batch1.jsonl', 'w') as f:
    for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
print(len(rows), 'examples written')
