#!/usr/bin/env python3
"""Is a question about a named work followed by an answer in another Tablet?

Usage: python3 -B response.py RAW OUT

Offline, Python 3.9 standard library only. Reads catalog.csv, records.csv and
forms.tsv from RAW. Writes counts and coordinates to OUT, never source wording.
The rules are explained in response.md and were fixed without seeing the data.
"""
import bisect
import csv
import hashlib
import html
import itertools
import json
import math
import random
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from types import SimpleNamespace

RULES = {
    'near': 10,             # words either side of the title searched for cues
    'window': 25,           # words either side of the title compared for wording
    'answer_reach': 60,     # words after a question searched for an answer in place
    'copy_run': 8,          # a shared run this long marks a copy, not an answer
    'common_share': 0.05,   # words in more than this share of records are ignored
    'date_gap_years': 2,    # largest date difference between question and control
    'max_controls': 5,
    'min_sets': 10,
    'min_titles': 4,
    'alpha_each_side': 0.025,
    'max_unread_dates': 0.20,
    'draws': 20000,
    'seed': 20261224,
}
PANELS = ('BH', 'BB')
EXAMPLE = ('BH00085', 'BH00018')    # the motivating pair, never used in the test
OUTPUTS = ('result.json', 'titles.csv', 'passages.csv', 'answers.csv',
           'sets.csv', 'readers.csv')

# Title -> (spellings without the article, keys for the work's own catalogue title)
TITLES = {
    'aqdas': (['كتاب اقدس', 'كتابه اقدس', 'كتابي اقدس', 'كتابنا اقدس'],
              ['kitabiaqdas', 'kitabulaqdas']),
    'iqan': (['كتاب ايقان', 'رساله ايقان'], ['kitabiiqan', 'certitude']),
    'hidden_words': (['كلمات مكنونه', 'كلمات مكنونات', 'صحيفه مكنونه'],
                     ['hiddenwords', 'kalimatimaknun', 'kalimatulmaknun']),
    'bayan': (['كتاب بيان', 'بيان فارسي', 'بيان عربي'], ['bayan']),
    'qayyum_asma': (['قيوم اسماء', 'تفسير احسن القصص', 'كتاب احسن القصص'], ['qayyum']),
    'book_of_names': (['كتاب اسماء'], ['kitabulasma', 'kitabiasma', 'bookofnames']),
    'ishraqat': (['لوح اشراقات', 'صحيفه اشراقات'], ['ishraqat']),
    'tajalliyat': (['لوح تجليات', 'صحيفه تجليات'], ['tajalliyat']),
    'tarazat': (['لوح طرازات', 'صحيفه طرازات'], ['tarazat']),
    'bisharat': (['لوح بشارات', 'صحيفه بشارات'], ['bisharat']),
    'firdawsiyya': (['كلمات فردوسيه'], ['firdaws']),
    'hikmat': (['لوح حكمت', 'لوح حكمه'], ['lawhihikmat', 'tabletofwisdom']),
    'burhan': (['لوح برهان'], ['lawhiburhan']),
    'rais': (['لوح رئيس', 'سوره رئيس'], ['lawhirais', 'suriyirais', 'suratulrais']),
    'muluk': (['سوره ملوك'], ['muluk']),
    'ghusn': (['سوره غصن'], ['ghusn']),
    'naqus': (['لوح ناقوس'], ['naqus']),
    'seven_valleys': (['هفت وادي'], ['haftvadi', 'sevenvalleys']),
    'four_valleys': (['چهار وادي'], ['chaharvadi', 'chiharvadi', 'fourvalleys']),
    'seven_proofs': (['دلائل سبعه', 'دلائل سبع'], ['dalail', 'sevenproofs']),
    'adliyya': (['صحيفه عدليه'], ['adliyy', 'adliyi']),
    'haramayn': (['صحيفه بين حرمين'], ['haramayn']),
    'khasail': (['خصائل سبعه'], ['khasail']),
    'makhzuna': (['صحيفه مخزونه'], ['makhzun']),
    'five_modes': (['شؤون خمسه', 'شئون خمسه', 'پنج شأن'],
                   ['fivemodes', 'panjshan', 'shuunikhamsih']),
    'kawthar': (['تفسير كوثر', 'شرح كوثر', 'تفسير سوره كوثر', 'شرح سوره كوثر'],
                ['kawthar']),
    'fihrist': (['كتاب فهرست', 'صحيفه فهرست'], ['fihrist']),
}

# ---------------------------------------------------------------- spelling

FOLD = {'ى': 'ي', 'ی': 'ي', 'ې': 'ي',
        'ک': 'ك', 'ڪ': 'ك',
        'ہ': 'ه', 'ھ': 'ه', 'ە': 'ه',
        'ة': 'ه', 'ۃ': 'ه', 'ٱ': 'ا'}
_NORM = {}


def norm(word):
    """Search spelling: no marks, hamzas or joiners; one form of ya, kaf and ha."""
    got = _NORM.get(word)
    if got is None:
        kept = []
        for ch in unicodedata.normalize('NFKD', word):
            ch = FOLD.get(ch, ch)
            if ch not in 'ءـ' and unicodedata.category(ch)[0] in 'LN':
                kept.append(ch)
        got = _NORM[word] = ''.join(kept)
    return got


def forms(word, first):
    """Spellings of a title word, with the article and, if first, a particle."""
    w = norm(word)
    before = ('', 'و', 'ف', 'ب', 'ل', 'ك', 'وب', 'ول', 'فب', 'فل') if first else ('',)
    got = {p + a + w for p in before for a in ('', 'ال')}
    if first:
        got |= {p + 'لل' + w for p in ('', 'و', 'ف')}
    return got


def cue(text):
    return {p + norm(w) for w in text.split() for p in ('', 'و', 'ف', 'ال', 'وال', 'فال')}


START = defaultdict(list)
TITLE_WORDS = set()
for _title, (_spellings, _keys) in TITLES.items():
    for _spelling in _spellings:
        _parts = _spelling.split()
        _rest = [forms(w, False) for w in _parts[1:]]
        for _form in sorted(forms(_parts[0], True)):
            START[_form].append((_title, _rest))
            TITLE_WORDS.add(_form)
        for _allowed in _rest:
            TITLE_WORDS |= _allowed

HONORIFIC = set()
for _word in 'مستطاب مبارك مقدس شريف كريم حضرت'.split():
    HONORIFIC |= forms(_word, False)

STRONG = cue('مقصود مراد منظور مقصد')
MEANING = cue('معنى معناى')
THAT_IS = cue('يعنى')
LINK = {norm(w) for w in 'از من اين اينكه اينست آن آنكه آنست'.split()}
MIN = norm('من')
EPITHET = {norm(w) for w in 'فى على الملأ'.split()}   # "Desire of all who are in ..."
ASK_ONE = cue('آيا چيست كدام چگونه چرا هل ماذا لماذا')
CHIH = norm('چه')
AFTER_CHIH = {norm(w) for w in 'بوده بود است باشد چيز مقصود معنى'.split()}
MA = {norm(w) for w in 'ما وما فما'.split()}
ILLA = norm('إلّا')
PONDER = cue('تفكر تفكروا فكروا تدبر تدبروا تفكرون تتفكرون')
ASKED = cue('سؤال سئوال سؤالات سئلت سألت سئلتم سألتم سألوا يسئلونك يسألونك '
            'سائل سائلين پرسيد پرسيديد پرسيده پرسيدند استفسار')
YEARS = cue('سنه سنين سنوات سال سالها اعوام')
NUMBERS = cue('ثلاث ثلاثه اربع اربعه خمس خمسه ست سته سبع سبعه ثمان ثمانيه تسع تسعه '
              'عشر عشره عشرين عشرون ثلاثين اربعين خمسين ستين سبعين ثمانين تسعين مائه '
              'دو سه چهار پنج شش هفت هشت ده نوزده بيست سى چهل پنجاه شصت هفتاد هشتاد نود صد هزار')
TEMPLE = (norm('هيكل'), norm('هياكل'))
STOP = TITLE_WORDS | STRONG | MEANING | THAT_IS | ASK_ONE | PONDER | ASKED

# ---------------------------------------------------------------- passages


def match(toks, i, rest):
    """End of a title starting at i, or 0. One honorific may precede each later word."""
    j = i + 1
    for allowed in rest:
        if j < len(toks) and toks[j] in HONORIFIC and toks[j] not in allowed:
            j += 1
        if j >= len(toks) or toks[j] not in allowed:
            return 0
        j += 1
    return j


def find(toks):
    hits = []
    for i, tok in enumerate(toks):
        if tok not in START:
            continue
        done = set()
        for title, rest in START[tok]:
            if title in done:
                continue
            j = match(toks, i, rest)
            if j:
                done.add(title)
                hits.append((title, i, j))
    return hits


def at(toks, k):
    return toks[k] if 0 <= k < len(toks) else ''


def purpose_at(toks, k, title_at=-1):
    """Does word k introduce a purpose or meaning?"""
    w = toks[k]
    if w in THAT_IS:
        return True
    if w not in STRONG and w not in MEANING:
        return False
    if k + 1 == title_at:
        return True
    after = at(toks, k + 1)
    if after == MIN and at(toks, k + 2) in EPITHET:
        return False
    return w in STRONG and after in LINK


def asks_at(toks, k):
    """Is word k an interrogative? 'chih kih' (because) and 'ma ... illa' are not."""
    w = toks[k]
    if w in ASK_ONE:
        return True
    if w == CHIH:
        return at(toks, k + 1) in AFTER_CHIH
    if w in MA:
        after = at(toks, k + 1)
        return (after in STRONG or after in MEANING) and ILLA not in toks[k + 1:k + 10]
    return False


def classify(toks, i, j):
    """Role of the passage around a title at i..j-1, form, and answer in place."""
    span = range(max(0, i - RULES['near']), min(len(toks), j + RULES['near']))
    purpose = [k for k in span if purpose_at(toks, k, i)]
    asked = any(toks[k] in ASKED for k in span)
    asks = any(asks_at(toks, k) for k in span)
    ponder = any(toks[k] in PONDER for k in span)
    form = 'asks' if asks else 'points' if ponder else ''
    if asked:
        role = 'reported'
    elif purpose and form:
        role = 'own'
    elif purpose:
        role = 'explains'
    elif form:
        role = 'loose'
    else:
        role = 'plain'
    nearby = False
    if role in ('own', 'reported'):
        begin = max(j, purpose[0] + 1) if purpose else j
        stop = min(len(toks), begin + RULES['answer_reach'])
        nearby = any(purpose_at(toks, k) for k in range(begin, stop))
    return role, form, nearby


def has_span(toks, i, j):
    """A number within three words of a word for years, inside the window."""
    for k in range(max(0, i - RULES['window']), min(len(toks), j + RULES['window'])):
        if toks[k] in YEARS:
            for w in toks[max(0, k - 3):k + 4]:
                if w in NUMBERS or w.isdigit():
                    return True
    return False


def runs(near):
    n = RULES['copy_run']
    return {tuple(near[k:k + n]) for k in range(len(near) - n + 1)}

# ---------------------------------------------------------------- dates

MONTH = {m: n for n, m in enumerate(
    'jan feb mar apr may jun jul aug sep oct nov dec'.split(), 1)}
APPROX = re.compile(r'\bca?\.?\s?(?=\d{4})|\b(?:c|ca|circa|about|approx|approximately|around|'
                    r'probably|perhaps|possibly|early|mid|late)\b\.?|[?~]')
OPEN_ENDED = re.compile(r'\b(?:before|after|prior|since|until|post|pre)\b')


def clean(text):
    return ' '.join(html.unescape(re.sub(r'<[^>]*>', ' ', text or '')).split())


def one_date(text):
    t = re.sub(r'[\s.,;:\[\]()]+', ' ', text).strip(' -/')
    m = re.fullmatch(r'(\d{3})0s', t)
    if m:
        y = int(m.group(1)) * 10
        return (y, 1, 1), (y + 9, 12, 31)
    m = re.fullmatch(r'(\d{4})(?:[-/](\d{1,2})(?:[-/](\d{1,2}))?)?', t)
    if m:
        y, mo, d = m.group(1), m.group(2), m.group(3)
    else:
        m = re.fullmatch(r'(?:(\d{1,2})[ -])?([a-z]{3,9})[ -](?:(\d{1,2})[ -])?(\d{4})', t)
        if m:
            if m.group(1) and m.group(3):
                return None
            y, mo, d = m.group(4), MONTH.get(m.group(2)[:3]), m.group(1) or m.group(3)
        else:
            m = re.fullmatch(r'(\d{4})[ -]([a-z]{3,9})(?:[ -](\d{1,2}))?', t)
            if not m:
                return None
            y, mo, d = m.group(1), MONTH.get(m.group(2)[:3]), m.group(3)
        if mo is None:
            return None
    y = int(y)
    if mo is None:
        return (y, 1, 1), (y, 12, 31)
    mo = int(mo)
    if mo > 12 and d is None:                       # 1877-78
        end = y // 100 * 100 + mo
        return ((y, 1, 1), (end, 12, 31)) if end >= y else None
    if not 1 <= mo <= 12:
        return None
    if d is None:
        return (y, mo, 1), (y, mo, 31)
    d = int(d)
    return ((y, mo, d), (y, mo, d)) if 1 <= d <= 31 else None


def read_date(text):
    """(earliest, latest) and a reason: read, empty, open or unread."""
    t = clean(text).lower()
    for dash in '‐‑‒–—−':
        t = t.replace(dash, '-')
    if not t:
        return None, 'empty'
    if OPEN_ENDED.search(t):
        return None, 'open'
    loose = bool(APPROX.search(t))
    t = re.sub(r'\b(?:between|from)\b', ' ', APPROX.sub(' ', t)).strip(' -/')
    got = one_date(t)
    if got is None:
        ends = re.split(r'\s+(?:to|and|-)\s+|[-/](?=\d{4})', t)
        pair = [one_date(e) for e in ends]
        if len(pair) == 2 and all(pair):
            got = pair[0][0], pair[1][1]
    if got is None or got[0] > got[1] or got[0][0] < 1840 or got[1][0] > 1893:
        return None, 'unread'
    if loose:
        lo, hi = got
        got = (lo[0] - 1, lo[1], lo[2]), (hi[0] + 1, hi[1], hi[2])
    return got, 'read'


def shape(text):
    t = re.sub(r'[0-9]', '9', clean(text))
    return ''.join('a' if ch.isalpha() else ch for ch in t)[:40]


def relation(a, b):
    """1 if b is certainly later than a, -1 if earlier, 0 if the dates overlap."""
    return 1 if b[0] > a[1] else -1 if b[1] < a[0] else 0


def show(day):
    return '%04d-%02d-%02d' % day

# ---------------------------------------------------------------- comparison


def score(m, date, family, answers, weight):
    """Choose the explanation closest in wording, then see whether it is later.

    The value is the direction of the chosen explanation less the mean direction
    of all explanations of that title. None means the dates leave no choice.
    """
    mine, grams = {w for w in m.near if w in weight}, runs(m.near)
    rows, copies = [], 0
    for e in answers:
        if e.family == family or e.date is None:
            continue
        if any(grams & g for _, _, g in e.explained):
            copies += 1
            continue
        sim, n = max((math.fsum(weight[w] for w in mine & words), -n)
                     for n, (_, words, _) in enumerate(e.explained))
        rows.append((relation(date, e.date), sim, e, e.explained[-n][0]))
    if len({r[0] for r in rows}) < 2:
        return None
    base = sum(r[0] for r in rows) / len(rows)
    top = max(r[1] for r in rows)
    chosen = [r for r in rows if r[1] >= top - 1e-9] if top > 0 else []
    value = sum(r[0] for r in chosen) / len(chosen) - base if chosen else 0.0
    return SimpleNamespace(value=value, best=max(r[0] for r in rows) - base,
                           chosen=chosen, offered=len(rows), copies=copies)


def compare(sets):
    """Question (first in each set) against its controls, relabelled within sets."""
    effects = []
    for s in sets:
        total, k = math.fsum(s), len(s) - 1
        effects.append([x - (total - x) / k for x in s])
    n = len(effects)
    seen = math.fsum(e[0] for e in effects) / n
    size = 1
    for e in effects:
        size *= len(e)
    if size <= RULES['draws']:
        values = [math.fsum(c) / n for c in itertools.product(*effects)]
        extra = 0
    else:
        rng = random.Random(RULES['seed'])
        values = [math.fsum(rng.choice(e) for e in effects) / n for _ in range(RULES['draws'])]
        extra = 1
    up = sum(v >= seen - 1e-9 for v in values)
    down = sum(v <= seen + 1e-9 for v in values)
    whole = len(values) + extra
    return seen, (up + extra) / whole, (down + extra) / whole


def wilson(k, n):
    z = 1.959964
    mid = (k + z * z / 2) / (n + z * z)
    half = z * math.sqrt(k * (n - k) / n + z * z / 4) / (n + z * z)
    return max(0.0, mid - half), min(1.0, mid + half)


def key(*parts):
    return hashlib.sha256('|'.join(str(p) for p in parts).encode('utf-8')).hexdigest()


def self_check():
    """Invented sentences and numbers with answers worked out by hand."""
    bad = []
    sentences = [
        ('مقصود از كتاب ايقان چه بوده', 'iqan', 'own', False),
        ('مقصود از كتاب ايقان چه بوده مقصود اين بوده كه', 'iqan', 'own', True),
        ('مقصود از کتاب مستطاب ایقان اثبات است', 'iqan', 'explains', False),
        ('سؤال از كتاب ايقان نموده بوديد', 'iqan', 'reported', False),
        ('يا مقصود من في السموات قد نزل كتاب الايقان', 'iqan', 'plain', False),
        ('چه كه كتاب ايقان نازل شد', 'iqan', 'plain', False),
        ('ما المقصود من الكتاب الأقدس', 'aqdas', 'own', False),
        ('ما المقصود من الكتاب الأقدس إلّا الذكر', 'aqdas', 'explains', False),
        ('آيا كتاب اقدس رسيد', 'aqdas', 'loose', False),
    ]
    for n, (text, title, role, nearby) in enumerate(sentences, 1):
        toks = [norm(w) for w in text.split()]
        hits = find(toks)
        if len(hits) != 1 or hits[0][0] != title:
            bad.append('sentence %d: title' % n)
            continue
        got = classify(toks, hits[0][1], hits[0][2])
        if (got[0], got[2]) != (role, nearby):
            bad.append('sentence %d: %s' % (n, got[0]))
    dates = {
        '1889': ((1889, 1, 1), (1889, 12, 31)),
        'ca. 1889': ((1888, 1, 1), (1890, 12, 31)),
        '1873-03': ((1873, 3, 1), (1873, 3, 31)),
        '1877-78': ((1877, 1, 1), (1878, 12, 31)),
        '1863-1868': ((1863, 1, 1), (1868, 12, 31)),
        '15 Mar 1873': ((1873, 3, 15), (1873, 3, 15)),
        'before 1863': None, 'spring': None,
    }
    for text, want in dates.items():
        if read_date(text)[0] != want:
            bad.append('date: ' + text)

    def fake(year, words):
        day = (year, 1, 1), (year, 12, 31)
        return SimpleNamespace(family=str(year), date=day, explained=[(None, words, set())])
    asked = SimpleNamespace(near=('a', 'b'))
    weight = {w: 1.0 for w in 'abcd'}
    day = (1870, 1, 1), (1870, 12, 31)
    later = score(asked, day, 'q', [fake(1860, {'c'}), fake(1880, {'a', 'b'}),
                                    fake(1881, {'d'})], weight)
    earlier = score(asked, day, 'q', [fake(1860, {'a', 'b'}), fake(1880, {'c'}),
                                      fake(1859, {'d'})], weight)
    if later is None or abs(later.value - 2 / 3) > 1e-9:
        bad.append('later answer')
    if earlier is None or abs(earlier.value + 2 / 3) > 1e-9:
        bad.append('earlier answer')
    seen, up, down = compare([[1, 0], [1, 0], [1, 0]])
    if abs(seen - 1) > 1e-9 or abs(up - 1 / 8) > 1e-9 or abs(down - 1) > 1e-9:
        bad.append('relabelling')
    return bad

# ---------------------------------------------------------------- files


def read_csv(path, needed):
    csv.field_size_limit(2 ** 31 - 1)
    with open(path, encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        lost = [c for c in needed if c not in (reader.fieldnames or [])]
        if lost:
            sys.exit('%s lacks columns: %s' % (path.name, ', '.join(lost)))
        return list(reader)


def read_forms(path):
    """Yield pin, written words and (first word, paragraph number) for each record."""
    pin, words, starts = None, [], []
    with open(path, encoding='utf-8-sig') as f:
        for line in f:
            cells = line.rstrip('\r\n').split('\t')
            row = [w for w in cells[2:] if w.strip()]
            if not row:
                continue
            if cells[0] != pin:
                if pin is not None:
                    yield pin, words, starts
                pin, words, starts = cells[0], [], []
            starts.append((len(words), int(cells[1])))
            words.extend(row)
    if pin is not None:
        yield pin, words, starts


def table(path, header, rows):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


def digest(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def latin(text):
    return ''.join(c for c in unicodedata.normalize('NFKD', clean(text).lower()) if 'a' <= c <= 'z')

# ---------------------------------------------------------------- study


def main():
    if len(sys.argv) != 3:
        sys.exit('usage: python3 -B response.py RAW OUT')
    raw, out = Path(sys.argv[1]), Path(sys.argv[2])
    inputs = ('catalog.csv', 'records.csv', 'forms.tsv')
    absent = [n for n in inputs if not (raw / n).is_file()]
    if absent:
        sys.exit('missing from RAW: ' + ', '.join(absent))
    if any((out / n).exists() for n in OUTPUTS):
        sys.exit('OUT already holds results; choose an empty directory')
    out.mkdir(parents=True, exist_ok=True)
    problems = ['self-check, ' + b for b in self_check()]

    # Catalogue
    catalog, tally, unread = {}, Counter(), Counter()
    for row in read_csv(raw / 'catalog.csv',
                        ('PIN', 'Title', 'Date', 'Recipient', 'Manuscripts')):
        pin = clean(row['PIN'])
        if pin in catalog:
            tally['repeated_pin'] += 1
            continue
        date, reason = read_date(row['Date'])
        catalog[pin] = SimpleNamespace(date=date, title=latin(row['Title']),
                                       recipient=clean(row['Recipient']))
        if pin.startswith('BH'):
            tally['bh_rows'] += 1
            for column in ('Recipient', 'Manuscripts', 'Date', 'Title'):
                tally['bh_' + column.lower()] += bool(clean(row[column]))
        if pin.startswith(PANELS):
            tally['date_' + reason] += 1
            if reason == 'unread':
                unread[shape(row['Date'])] += 1
    nonempty = tally['date_read'] + tally['date_open'] + tally['date_unread']
    unread_share = tally['date_unread'] / nonempty if nonempty else 1.0
    itself = {t: {pin for pin, c in catalog.items() if any(k in c.title for k in keys)}
              for t, (_, keys) in TITLES.items()}

    # Text
    records = {r['pin'].strip(): r for r in read_csv(
        raw / 'records.csv', ('pin', 'family', 'panel', 'lang', 'words'))}
    df, mentions, seen, count, docs = Counter(), [], set(), Counter(), 0
    for pin, words, starts in read_forms(raw / 'forms.tsv'):
        rec = records.get(pin)
        if rec is None:
            count['text_without_record'] += 1
            continue
        if pin in seen:
            count['record_not_contiguous'] += 1
        seen.add(pin)
        if rec['panel'] not in PANELS:
            continue
        if int(rec['words']) != len(words):
            count['word_count_differs'] += 1
        toks = [norm(w) for w in words]
        df.update(set(toks))
        docs += 1
        family = rec['family'].strip()
        if pin in EXAMPLE or family in EXAMPLE:
            continue
        for title, i, j in find(toks):
            near = tuple(toks[max(0, i - RULES['window']):j + RULES['window']])
            if any(stem in w for w in near for stem in TEMPLE):
                count['near_temple_set_aside'] += 1
                continue
            if pin in itself[title] or family in itself[title]:
                count['inside_the_work_itself'] += 1
                continue
            role, form, nearby = classify(toks, i, j)
            first, paragraph = starts[bisect.bisect_right(starts, (i, float('inf'))) - 1]
            mentions.append(SimpleNamespace(
                title=title, panel=rec['panel'], family=family, pin=pin,
                lang=rec['lang'], words=len(words), paragraph=paragraph,
                word=i - first + 1, length=j - i, role=role, form=form,
                nearby=nearby, span=has_span(toks, i, j), near=near))
    for name in ('text_without_record', 'record_not_contiguous', 'word_count_differs'):
        if count[name]:
            problems.append('%s: %d' % (name, count[name]))
    if not docs:
        problems.append('no BH or BB text was read')
    missing = sum(r['panel'] in PANELS for p, r in records.items() if p not in seen)
    weight = {w: math.log(docs / n) for w, n in df.items()
              if len(w) > 2 and w not in STOP and n <= RULES['common_share'] * docs}

    # One unit for each title in each work
    grouped = defaultdict(list)
    for m in mentions:
        grouped[m.title, m.panel, m.family].append(m)
    units = []
    for (title, panel, family), ms in sorted(grouped.items()):
        ms.sort(key=lambda m: (m.pin, m.paragraph, m.word))
        own = [m for m in ms if m.role == 'own']
        explained = [m for m in ms if m.role == 'explains' or m.nearby]
        roles = {m.role for m in ms}
        state = ('explains' if explained else 'open' if own else
                 'reported' if 'reported' in roles else 'loose' if 'loose' in roles else 'plain')
        lead = own[0] if own else min(ms, key=lambda m: key(title, m.pin, m.paragraph, m.word))
        date = next((catalog[p].date for p in (family, lead.pin)
                     if p in catalog and catalog[p].date), None)
        units.append(SimpleNamespace(
            title=title, panel=panel, family=family, state=state, own=own, lead=lead, date=date,
            explained=[(m, {w for w in m.near if w in weight}, runs(m.near)) for m in explained]))
    answers = defaultdict(list)
    for u in units:
        if u.explained:
            answers[u.title, u.panel].append(u)

    # Where is each of the writer's own questions answered?
    places, place_rows = Counter(), []
    askers = [u for u in units if u.own]
    for u in askers:
        ask = u.own[0]
        here = [m for m, _, _ in u.explained]
        if any(m.pin == ask.pin and (m.paragraph, m.word) >= (ask.paragraph, ask.word) for m in here):
            place = 'same_text_after'
        elif any(m.pin == ask.pin for m in here):
            place = 'same_text_before'
        elif here:
            place = 'same_family'
        else:
            others = [e for e in answers[u.title, u.panel] if e.family != u.family]
            order = {relation(u.date, e.date) for e in others if u.date and e.date}
            place = ('none_found' if not others else 'other_both_sides' if {1, -1} <= order else
                     'other_later' if 1 in order else 'other_earlier' if -1 in order else
                     'other_not_ordered')
        places[place] += 1
        place_rows.append([u.title, u.panel, ask.pin, ask.paragraph, ask.word, ask.form, place])
    separate = places['other_later'] + places['other_both_sides']
    if len(askers) < RULES['min_sets'] or len({u.title for u in askers}) < RULES['min_titles']:
        often, interval = 'TOO_FEW', None
    else:
        interval = wilson(separate, len(askers))
        often = 'MOST' if interval[0] > 0.5 else 'MINORITY' if interval[1] < 0.5 else 'UNCLEAR'

    # Matched sets. Each work is used once at most.
    opened = sorted((u for u in units if u.state == 'open'), key=lambda u: key(u.title, u.family))
    reserved, used, sets, unused = {u.family for u in opened}, set(), [], Counter()
    plain = defaultdict(list)
    for u in units:
        if u.state == 'plain' and u.date:
            plain[u.title, u.panel, u.lead.lang].append(u)
    gap = RULES['date_gap_years']

    def rank(q, c):
        middle = abs(q.date[0][0] + q.date[1][0] - c.date[0][0] - c.date[1][0])
        return middle, abs(math.log(q.lead.words / c.lead.words)), key(c.title, c.family)

    for q in opened:
        if q.date is None:
            unused['undated'] += 1
            continue
        if q.family in used:
            unused['work_already_used'] += 1
            continue
        mine = score(q.lead, q.date, q.family, answers[q.title, q.panel], weight)
        if mine is None:
            unused['no_choice_of_dates'] += 1
            continue
        pool = [c for c in plain[q.title, q.panel, q.lead.lang]
                if c.family not in reserved and c.family not in used
                and abs(q.date[0][0] - c.date[0][0]) <= gap
                and abs(q.date[1][0] - c.date[1][0]) <= gap]
        members = [(q, mine)]
        for c in sorted(pool, key=lambda c: rank(q, c)):
            theirs = score(c.lead, c.date, c.family, answers[c.title, c.panel], weight)
            if theirs is not None:
                members.append((c, theirs))
            if len(members) > RULES['max_controls']:
                break
        if len(members) == 1:
            unused['no_control'] += 1
            continue
        used.update(u.family for u, _ in members)
        sets.append(members)

    # Test
    test = {'sets': len(sets), 'titles': len({s[0][0].title for s in sets}),
            'controls': sum(len(s) - 1 for s in sets),
            'copies_set_aside': sum(r.copies for s in sets for _, r in s)}
    status = 'TOO_FEW'
    if sets:
        values = [[r.value for _, r in s] for s in sets]
        effect, p_later, p_earlier = compare(values)
        _, p_best, _ = compare([[s[0][1].best] + v[1:] for s, v in zip(sets, values)])
        without = {}
        for t in sorted({s[0][0].title for s in sets}):
            rest = [v for s, v in zip(sets, values) if s[0][0].title != t]
            if rest:
                without[t] = math.fsum(v[0] - math.fsum(v[1:]) / (len(v) - 1) for v in rest) / len(rest)
        test.update(effect=effect, p_later=p_later, p_earlier=p_earlier,
                    p_if_every_answer_were_later=p_best, effect_without_title=without,
                    question_mean=math.fsum(v[0] for v in values) / len(values),
                    control_mean=math.fsum(math.fsum(v[1:]) / (len(v) - 1) for v in values) / len(values))
        alpha = RULES['alpha_each_side']
        if (len(sets) >= RULES['min_sets'] and test['titles'] >= RULES['min_titles']
                and p_best <= alpha):
            if p_later <= alpha and all(v > 0 for v in without.values()):
                status = 'FOLLOWED'
            elif p_earlier <= alpha and all(v < 0 for v in without.values()):
                status = 'PRECEDED'
            else:
                status = 'NO_CLEAR_ORDER'
    if unread_share > RULES['max_unread_dates']:
        status = 'DATES_UNREAD'

    # Tables
    title_rows = []
    for t in TITLES:
        for panel in PANELS:
            us = [u for u in units if u.title == t and u.panel == panel]
            states = Counter(u.state for u in us)
            title_rows.append([t, panel, len(itself[t]), len(us), sum(u.date is not None for u in us)]
                              + [states[s] for s in ('open', 'explains', 'reported', 'loose', 'plain')]
                              + [sum(bool(u.own) for u in us)])
    table(out / 'titles.csv', ['title', 'panel', 'catalogue_titles_matched', 'works', 'dated', 'open',
                               'explains', 'reported', 'loose', 'plain', 'with_own_question'], title_rows)
    table(out / 'passages.csv', ['title', 'panel', 'pin', 'family', 'paragraph', 'word', 'length',
                                 'role', 'form', 'answer_in_place', 'time_span'],
          [[m.title, m.panel, m.pin, m.family, m.paragraph, m.word, m.length, m.role, m.form,
            int(m.nearby), int(m.span)] for m in mentions])
    table(out / 'answers.csv', ['title', 'panel', 'pin', 'paragraph', 'word', 'form', 'place'], place_rows)

    def recipient(u):
        return next((catalog[p].recipient for p in (u.family, u.lead.pin)
                     if p in catalog and catalog[p].recipient), '')
    set_rows = []
    for n, s in enumerate(sets, 1):
        for u, r in s:
            line = [n, 'control' if u is not s[0][0] else 'question', u.title, u.panel, u.lead.pin,
                    u.lead.paragraph, u.lead.word, show(u.date[0]), show(u.date[1]),
                    round(r.value, 6), r.offered, len(r.chosen)]
            if r.chosen:
                order, _, e, m = min(r.chosen, key=lambda c: c[2].family)
                a, b = recipient(u), recipient(e)
                line += [m.pin, m.paragraph, m.word, {1: 'later', 0: 'overlap', -1: 'earlier'}[order],
                         ('yes' if a == b else 'no') if a and b else '']
            else:
                line += [''] * 5
            set_rows.append(line)
    table(out / 'sets.csv', ['set', 'member', 'title', 'panel', 'pin', 'paragraph', 'word', 'date_from',
                             'date_to', 'score', 'explanations_offered', 'tied_choices', 'choice_pin',
                             'choice_paragraph', 'choice_word', 'choice_order', 'same_recipient'], set_rows)
    sheet = []
    for role, limit in (('own', None), ('explains', 40), ('reported', 40), ('plain', 40)):
        rows = sorted((key('read', m.title, m.pin, m.paragraph, m.word), n)
                      for n, m in enumerate(mentions) if m.role == role)
        sheet += rows[:limit]
    table(out / 'readers.csv', ['code', 'pin', 'paragraph', 'word', 'length'],
          [[code[:10], mentions[n].pin, mentions[n].paragraph, mentions[n].word, mentions[n].length]
           for code, n in sorted(sheet)])

    dates = [catalog[p].date if p in catalog else None for p in EXAMPLE]
    example = ('undated' if None in dates else
               {1: 'later', 0: 'overlap', -1: 'earlier'}[relation(*dates)])
    spans = Counter(m.role for m in mentions if m.span)
    result = {
        'usable': not problems, 'problems': problems,
        'question_then_answer': status, 'answers_own_question_elsewhere_later': often,
        'test': test, 'questions_not_tested': dict(sorted(unused.items())),
        'own_questions': {'works': len(askers), 'later_elsewhere': separate,
                          'interval_95': interval, 'places': dict(sorted(places.items()))},
        'passages': dict(sorted(Counter(m.role for m in mentions).items())),
        'passages_with_time_span': dict(sorted(spans.items())),
        'set_aside': {k: count[k] for k in ('near_temple_set_aside', 'inside_the_work_itself')},
        'example_BH00018_relative_to_BH00085': example,
        'inventory': {'found': {k: v for k, v in sorted(tally.items())},
                      'stated': {'bh_rows': 11907, 'bh_recipient': 9210, 'bh_manuscripts': 10318,
                                 'bh_date': 8788, 'bh_title': 379},
                      'records_without_text': missing},
        'unread_date_share': unread_share, 'unread_date_shapes': unread.most_common(10),
        'rules': RULES, 'inputs': {n: digest(raw / n) for n in inputs},
    }
    with open(out / 'result.json', 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print(status, often, 'usable' if not problems else 'NOT USABLE: see problems')


if __name__ == '__main__':
    main()
