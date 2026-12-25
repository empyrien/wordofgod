#!/usr/bin/env python3
"""Who or what? Infer the role of an unstated term from grammar alone.

Usage: python3 -B test.py RAW OUT

Reads RAW/records.csv and RAW/forms.tsv. Writes only inside the directory OUT.
Offline, Python 3.9 standard library. The rules are explained in plan.md.
"""
import csv
import json
import math
import random
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

SEED = 20261224
FLIPS = 9999
SHUFFLES = 99
K = 10.0            # weight of the broader cell when a narrow cell is sparse
ALPHA = 0.005       # .01 divided between the Arabic and Persian tests
MIN_FAMILIES = 30
MIN_PER_ROLE = 100
NEAR = 12           # words around an explicit refusal kept out of the scores

# Every record cited in the supplied notes. Their whole families are left out.
PRIOR = """BB00004 BB00005 BB00011 BB00029 BB00032 BB00038 BB00046 BB00170
BH00012 BH00132 BH00603 BH00843 BH01442 BH02150 BH03676 BH03895 BH04088
BH08342 BH11719""".split()

# ---------------------------------------------------------------- spelling

LETTERS = set('ءابتثجحخدذرزسشصضطظعغفقكلمنهويپچژگ')
FOLD = {'ى': 'ي', 'ی': 'ي', 'ک': 'ك', 'ة': 'ه',
        'ٱ': 'ا', 'ہ': 'ه', 'ە': 'ه', 'ھ': 'ه'}
CACHE = {}


def norm(raw):
    """Search spelling. A free-standing hamza stays, so water is not 'what'."""
    if raw not in CACHE:
        out = []
        for c in unicodedata.normalize('NFKD', raw):
            c = FOLD.get(c, c)
            if c in LETTERS:
                out.append(c)
        CACHE[raw] = ''.join(out)
    return CACHE[raw]


def final_dotless(raw):
    """True if the last letter can be read as the final alif of على or الى."""
    s = unicodedata.normalize('NFKD', raw)
    letters = [c for c in s if c in LETTERS or c in FOLD]
    return bool(letters) and letters[-1] in 'ىی' and 'ّ' not in s


def mim_vowel(raw):
    s = unicodedata.normalize('NFKD', raw)
    if 'مِ' in s:
        return 'i'
    if 'مَ' in s:
        return 'a'
    return ''


def peel(w, table):
    """Return the entry itself, or the entry left after an initial و or ف."""
    if w in table:
        return w
    if len(w) > 1 and w[0] in 'وف' and w[1:] in table:
        return w[1:]
    return None


# ------------------------------------------------- places with an unstated term

FUSED = {'بمن': ('ب', 'who'), 'بما': ('ب', 'what'),
         'ممن': ('من', 'who'), 'مما': ('من', 'what'),
         'عمن': ('عن', 'who'), 'عما': ('عن', 'what'),
         'فيمن': ('في', 'who'), 'فيما': ('في', 'what')}
PLAIN = {'كل': 'كل', 'بكل': 'كل', 'لكل': 'كل',
         'جميع': 'جميع', 'بجميع': 'جميع', 'لجميع': 'جميع',
         'في': 'في', 'عن': 'عن'}
DOTLESS = {'علي', 'الي'}
OPEN_GOVERNORS = {'علي', 'الي', 'في', 'عن'}


def governor(tok):
    _, raw, w = tok
    k = peel(w, PLAIN)
    if k:
        return PLAIN[k]
    k = peel(w, DOTLESS)
    if k and final_dotless(raw):
        return k
    return None


def arabic_slots(toks):
    """Yield first index, last index, governor, role. Role None means الذي."""
    for i, (_, raw, w) in enumerate(toks):
        k = peel(w, FUSED)
        if k:
            yield i, i, FUSED[k][0], FUSED[k][1]
        elif peel(w, {'بالذي'}):
            yield i, i, 'ب', None
        elif i and w in ('من', 'ما', 'الذي'):
            g = governor(toks[i - 1])
            if not g:
                continue
            if w == 'الذي':
                if g in OPEN_GOVERNORS:
                    yield i, i, g, None
            elif w == 'ما':
                yield i, i, g, 'what'
            elif mim_vowel(raw) != 'i':
                yield i, i, g, 'who'


FA_FORMS = {
    ('كسي', 'را', 'كه'): ('ي را', 'who'), ('چيزي', 'را', 'كه'): ('ي را', 'what'),
    ('كسيرا', 'كه'): ('ي را', 'who'), ('چيزيرا', 'كه'): ('ي را', 'what'),
    ('كسي', 'كه'): ('ي', 'who'), ('چيزي', 'كه'): ('ي', 'what'),
    ('كسيكه',): ('ي', 'who'), ('چيزيكه',): ('ي', 'what'),
    ('هر', 'كه'): ('هر', 'who'), ('هر', 'چه'): ('هر', 'what'),
    ('هركه',): ('هر', 'who'), ('هرچه',): ('هر', 'what'),
    ('بهر', 'كه'): ('به هر', 'who'), ('بهر', 'چه'): ('به هر', 'what'),
    ('بهركه',): ('به هر', 'who'), ('بهرچه',): ('به هر', 'what')}
FA_LEFT = {'از', 'به', 'بر', 'در', 'با', 'براي'}


def persian_slots(toks):
    w = [t[2] for t in toks]
    i = 0
    while i < len(w):
        step = 1
        for size in (3, 2, 1):
            hit = FA_FORMS.get(tuple(w[i:i + size]))
            if hit and i + size <= len(w):
                left = w[i - 1] if i and w[i - 1] in FA_LEFT else '-'
                yield i, i + size - 1, hit[0] + ':' + left, hit[1]
                step = size
                break
        i += step


# ------------------------------------------------------------ shapes of words

FUNC_AR = set('''في علي الي من عن لا ما لم لن قد كان كانت كانوا يكون تكون هو هي
هم انت انا نحن انه انها ان اذا لو الا غير بين عند لدي له لها لهم لك لي لنا به
بها بهم بك فيه فيها فيهم عليه عليها عليهم عليك منه منها منهم اليه اليها اليهم
اليك عنه عنها ليس سوي سواه دون دونه قبل بعد كل يا'''.split())
FUNC_FA = set('''را در از به بر با تا كه و اين ان او ايشان ما شما من است هست بود
باشد شد شود نيست اند هم نه يا اگر چون جز غير دون'''.split())
SUF_AR = 'ناكم ناهم ناها ناه ناك نا وا ون ين ات هم ها كم ه ك ت ي'.split()
SUF_FA = 'اند ند يم يد ام ست ده ها ان ش د ه ت ي'.split()
DIVINE = {'الله', 'والله', 'بالله', 'لله'}


def ending(w, endings):
    for s in endings:
        if w.endswith(s) and len(w) - len(s) >= 2:
            return s
    return '-'


def shape_ar(w):
    if w in FUNC_AR:
        return 'F:' + w
    if w in DIVINE:
        return 'AL'
    # Short nouns are missed here; the length rule protects words like الهي.
    for p in ('وال', 'بال', 'لل', 'ال'):
        if w.startswith(p) and len(w) >= len(p) + 3:
            return 'AL'
    first = w[0] if len(w) >= 4 and w[0] in 'يتنا' else '-'
    return first + '|' + ending(w, SUF_AR)


def shape_fa(w):
    if w in FUNC_FA:
        return 'F:' + w
    first = 'نمي' if w.startswith('نمي') else 'مي' if w.startswith('مي') else '-'
    return first + '|' + ending(w, SUF_FA)


def coarse(shape):
    if shape.startswith('F:'):
        return 'F'
    return shape if shape == 'AL' else shape.split('|')[1]


# ------------------------------------------ explicit statements of not naming

NEG = {'لا', 'ما', 'لم', 'لن', 'ولا', 'وما', 'ولم', 'ولن', 'فلا', 'فما',
       'فلم', 'فلن'}
SAY = {'اذكر', 'نذكر', 'ذكرت', 'ذكرنا', 'اسمي', 'نسمي', 'سميت', 'سمينا',
       'اصرح', 'نصرح', 'صرحت', 'صرحنا', 'اظهر', 'نظهر', 'اظهرت', 'اظهرنا'}
CALL = {a + b for a in ('اسمي', 'نسمي', 'سميت', 'سمينا')
        for b in ('ه', 'ها', 'هم')} | {'سميناه', 'سميناها', 'سميناهم'}
HIDE = {'سترنا', 'سترت', 'نستر', 'استر', 'كتمنا', 'كتمت', 'تركنا', 'تركت'}
NAME = {'اسمه', 'اسمها', 'اسمهم', 'اسمهما', 'اسمك', 'اسمكم', 'باسمه',
        'باسمها', 'باسمهم', 'باسمك', 'اسماءهم', 'اسمايهم', 'اسماوهم',
        'اسماءكم'}
FA_NAME = {'اسم', 'نام', 'اسمش', 'نامش', 'اسمشان', 'نامشان', 'اسامي'}
FA_NOT = {'نشد', 'نشده', 'نمي', 'نميشود', 'ننموديم', 'ننمودم', 'نكرديم',
          'نكردم', 'نميكنم', 'نميكنيم', 'نمينمايم', 'نمينماييم'}
FA_NOT_TAKE = {'نبرديم', 'نبردم', 'نميبرم', 'نميبريم'}
FA_WHOSE = {'او': 'third singular', 'ايشان': 'third plural',
            'شما': 'second plural', 'تو': 'second singular'}


def whose(form):
    for s, label in (('هما', 'third dual'), ('هم', 'third plural'),
                     ('كم', 'second plural'), ('شان', 'third plural'),
                     ('ها', 'third feminine singular or nonhuman plural'),
                     ('ش', 'third singular'),
                     ('ه', 'third masculine singular'),
                     ('ك', 'second singular')):
        if form.endswith(s):
            return label
    return 'not marked on this word'


def refusals(toks):
    """Return (first, last, pattern, whose) for candidate statements."""
    w = [t[2] for t in toks]
    n = len(w)
    found = []

    def at(i):
        if w[i] in NEG:
            # After a preposition or 'all', ما is 'what', not 'not'.
            if w[i] == 'ما' and i and governor(toks[i - 1]):
                return None
            for j in range(i + 1, min(n, i + 5)):
                if w[j] in CALL:
                    return i, j, 'not + call', whose(w[j])
                if w[j] in SAY:
                    for k in range(j + 1, min(n, j + 3)):
                        if w[k] == 'الا':
                            break
                        if w[k] in NAME:
                            return i, k, 'not + mention + name', whose(w[k])
        if peel(w[i], HIDE):
            for k in range(i + 1, min(n, i + 3)):
                if w[k] in NAME:
                    return i, k, 'hide or leave + name', whose(w[k])
        if w[i] in FA_NAME:
            for k in range(i + 1, min(n, i + 6)):
                said = 'ذكر' in w[max(0, i - 1):k + 1]
                if w[k] in FA_NOT_TAKE or (w[k] in FA_NOT and said):
                    label = whose(w[i])
                    if w[i] in ('اسم', 'نام', 'اسامي'):
                        label = FA_WHOSE.get(w[i + 1], label)
                    return i, k, 'Persian name + not mentioned', label
        return None

    end = -1
    for i in range(n):
        if i <= end:
            continue
        hit = at(i)
        if hit:
            found.append(hit)
            end = hit[1]
    return found


# --------------------------------------------------------------- the rule

class Table:
    """Shares of 'who' in nested cells, each pulled toward the broader cell."""

    def __init__(self, rows):
        self.c = defaultdict(lambda: [0, 0])
        for x in rows:
            for key in self.keys(x):
                self.c[key][0] += x['role'] == 'who'
                self.c[key][1] += 1

    @staticmethod
    def keys(x):
        g, a, b = x['g'], x['s1'], x['s2']
        return (('all',), ('g', g), ('1', g, a), ('2', g, a, b),
                ('word', g, x['window'][1]))

    def share(self, key, parent):
        who, n = self.c.get(key, (0, 0))
        return (who + K * parent) / (n + K)

    def prob(self, x):
        k = self.keys(x)
        who, n = self.c.get(k[0], (0, 0))
        base = (who + 1.0) / (n + 2.0)
        gov = self.share(k[1], base)
        first = self.share(k[2], gov)
        frame = self.share(k[3], first)
        word = self.share(k[4], gov)
        return {'governor': gov, 'first': first, 'frame': frame, 'word': word}


def distinct(sites):
    seen, out = set(), []
    for x in sites:
        key = (x['role'], x['window'])
        if key not in seen:
            seen.add(key)
            out.append(x)
    return out


def mean(v):
    v = list(v)
    return sum(v) / len(v) if v else 0.0


def log_score(p, who):
    return math.log(p if who else 1.0 - p)


def family_gains(scored, table, rule='frame'):
    by = defaultdict(list)
    for x in scored:
        p, who = table.prob(x), x['role'] == 'who'
        by[x['family']].append(log_score(p[rule], who)
                               - log_score(p['governor'], who))
    return [mean(by[f]) for f in sorted(by)]


def sign_flip(values, rng):
    observed = sum(values)
    hits = 0
    for _ in range(FLIPS):
        s = 0.0
        for v in values:
            s += v if rng.random() < 0.5 else -v
        hits += s >= observed - 1e-12
    return (hits + 1) / (FLIPS + 1)


def doer_contrast(scored):
    """Is 'what' commoner when the next word ends in a first-plural form?"""
    cells = defaultdict(lambda: [[0, 0], [0, 0]])
    for x in scored:
        supplied = x['s1'].split('|')[-1].startswith('نا')
        cell = cells[x['g']][supplied]
        cell[0] += x['role'] == 'what'
        cell[1] += 1
    top = weight = 0.0
    rows = {}
    for g in sorted(cells):
        other, supplied = cells[g]
        rows[g] = {'first_plural_ending': {'what': supplied[0], 'all': supplied[1]},
                   'other': {'what': other[0], 'all': other[1]}}
        if other[1] and supplied[1]:
            m = other[1] * supplied[1] / (other[1] + supplied[1])
            top += m * (supplied[0] / supplied[1] - other[0] / other[1])
            weight += m
    return {'difference_in_share_what': round(top / weight, 4) if weight else None,
            'by_governor': rows}


def evaluate(train, test, seed):
    rng = random.Random(seed)
    rows = distinct(train)
    table = Table(rows)
    known = {x['window'] for x in rows}
    fresh = [x for x in test if x['window'] not in known]
    scored = distinct(fresh)
    roles = Counter(x['role'] for x in scored)
    families = {x['family'] for x in scored}
    result = {
        'training_places': len(train), 'training_distinct': len(rows),
        'training_roles': dict(Counter(x['role'] for x in rows)),
        'test_places': len(test),
        'test_dropped_window_in_training': len(test) - len(fresh),
        'test_dropped_repeat': len(fresh) - len(scored),
        'test_scored': len(scored), 'test_roles': dict(roles),
        'test_families': len(families)}
    if (len(families) < MIN_FAMILIES or not rows
            or min(roles['who'], roles['what']) < MIN_PER_ROLE):
        result['outcome'] = 'too few cases'
        return result, table, known, scored

    right = {r: defaultdict(list) for r in ('governor', 'first', 'frame', 'word')}
    confusion = Counter()
    for x in scored:
        p = table.prob(x)
        for r in right:
            call = 'who' if p[r] >= 0.5 else 'what'
            right[r][x['family']].append(call == x['role'])
            confusion[r + ': says ' + call + ', text has ' + x['role']] += 1
    accuracy = {r: mean(mean(v) for v in right[r].values()) for r in right}
    gains = family_gains(scored, table)
    p_value = sign_flip(gains, rng)

    by_g = defaultdict(list)
    for x in rows:
        by_g[x['g']].append(x)
    shuffled = []
    for _ in range(SHUFFLES):
        fake = []
        for g in sorted(by_g):
            labels = [x['role'] for x in by_g[g]]
            rng.shuffle(labels)
            fake += [dict(x, role=r) for x, r in zip(by_g[g], labels)]
        shuffled.append(mean(family_gains(scored, Table(fake))))

    fewer = 1.0 - accuracy['frame'] <= 0.9 * (1.0 - accuracy['governor'])
    beats = mean(gains) > max(shuffled)
    result.update({
        'mean_family_log_gain': round(mean(gains), 5),
        'families_better_worse_same': [sum(v > 0 for v in gains),
                                       sum(v < 0 for v in gains),
                                       sum(v == 0 for v in gains)],
        'sign_flip_p': p_value,
        'largest_gain_after_shuffling_training_roles': round(max(shuffled), 5),
        'family_accuracy': {r: round(accuracy[r], 4) for r in accuracy},
        'first_shape_only_log_gain':
            round(mean(family_gains(scored, table, 'first')), 5),
        'exact_next_word_log_gain':
            round(mean(family_gains(scored, table, 'word')), 5),
        'counts': dict(sorted(confusion.items())),
        'checks': {'p_below_.005': p_value < ALPHA,
                   'beats_all_shuffles': beats,
                   'removes_a_tenth_of_governor_errors': fewer},
        'outcome': 'passes' if p_value < ALPHA and beats and fewer
                   else 'does not pass'})
    return result, table, known, scored


# --------------------------------------------------------------- reading files

def tokens(words):
    return [(k, w, norm(w)) for k, w in enumerate(words, 1) if norm(w)]


def excerpt(words, toks, first, last, width=12):
    a, b = toks[first][0] - 1, toks[last][0]
    parts = words[max(0, a - width):a] + ['⟦' + ' '.join(words[a:b]) + '⟧']
    return ' '.join(parts + words[b:b + width])


PERSIAN_WORDS = {'است', 'را', 'كه', 'از'}


def has_persian(toks):
    return any(w in PERSIAN_WORDS or any(c in 'پچژگ' for c in w)
               for _, _, w in toks)


def slots(toks, lang):
    if lang == 'ar' and not has_persian(toks):
        return arabic_slots(toks)
    if lang == 'fa':
        return persian_slots(toks)
    return ()


def describe(toks, last, g, lang):
    """Return (window, first shape, second shape), or None near a paragraph end."""
    right = [t[2] for t in toks[last + 1:last + 4]]
    if len(right) < 2:
        return None
    right += [''] * (3 - len(right))
    shape = shape_fa if lang == 'fa' else shape_ar
    return (g,) + tuple(right), shape(right[0]), coarse(shape(right[1]))


def self_check():
    def roles(text, lang='ar'):
        return [(g, r) for _, _, g, r in slots(tokens(text.split()), lang)]
    assert roles('الى من امن بالله وحده') == [('الي', 'who')]
    assert roles('بما كتبنا في الدفتر') == [('ب', 'what')]
    assert roles('وعلى الذي كتب الدفتر') == [('علي', None)]
    assert roles('على ماء بارد') == []
    assert roles('يا علي من البيت') == []
    assert roles('الى مِن') == []
    assert roles('از هر که در باغ نشسته بود', 'fa') == [('هر:از', 'who')]
    assert roles('بما در باغ گفت', 'fa') == []
    assert shape_ar('كتبنا') == '-|نا' and shape_ar('الدفتر') == 'AL'
    assert len(refusals(tokens('ما ذكرنا اسمه'.split()))) == 1
    assert refusals(tokens('لا نذكر الا اسمك'.split())) == []
    assert refusals(tokens('كل ما ذكرنا اسمه'.split())) == []
    assert len(refusals(tokens('نام او در دفتر ذکر نشد'.split()))) == 1


def write_tsv(path, header, rows):
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\t'.join(header) + '\n')
        for r in rows:
            f.write('\t'.join(str(v) for v in r) + '\n')


def main():
    if len(sys.argv) != 3:
        sys.exit('usage: python3 -B test.py RAW OUT')
    raw, out = Path(sys.argv[1]), Path(sys.argv[2])
    self_check()
    out.mkdir(parents=True, exist_ok=True)

    with open(raw / 'records.csv', encoding='utf-8-sig', newline='') as f:
        meta = {r['pin']: r for r in csv.DictReader(f)}
    prior_families = {meta[p]['family'] for p in PRIOR if p in meta}

    sites, refused = [], []
    counted = Counter()
    skipped = Counter()
    with open(raw / 'forms.tsv', encoding='utf-8', newline='\n') as f:
        for line in f:
            parts = line.rstrip('\r\n').split('\t')
            if len(parts) < 3 or not any(parts[2:]):
                continue
            pin, para, words = parts[0], int(parts[1]), parts[2:]
            counted[pin] += len(words)
            m = meta.get(pin)
            if m is None:
                skipped['paragraphs with a pin missing from records.csv'] += 1
                continue
            if m['family'] in prior_families:
                skipped['paragraphs in families cited by the notes'] += 1
                continue
            toks = tokens(words)
            near = refusals(toks)
            here = []
            for first, last, g, role in slots(toks, m['lang']):
                d = describe(toks, last, g, m['lang'])
                if d is None:
                    skipped['places too close to a paragraph end'] += 1
                    continue
                x = {'panel': m['panel'], 'family': m['family'], 'pin': pin,
                     'lang': m['lang'], 'split': int(m['split']), 'para': para,
                     'word': toks[first][0], 'g': g, 'role': role,
                     'window': d[0], 's1': d[1], 's2': d[2],
                     'vowel': (mim_vowel(toks[first][1])
                               if toks[first][2] == 'من' else ''),
                     'text': excerpt(words, toks, first, last)}
                beside = [r for r in near
                          if r[0] - NEAR <= first <= r[1] + NEAR]
                if beside:
                    skipped['places beside a candidate refusal'] += 1
                    here.append((first, x))
                else:
                    sites.append(x)
            for a, b, pattern, label in near:
                refused.append({
                    'm': m, 'para': para, 'word': toks[a][0],
                    'pattern': pattern, 'whose': label,
                    'text': excerpt(words, toks, a, b),
                    'slots': [x for i, x in here if a - NEAR <= i <= b + NEAR]})

    sites.sort(key=lambda x: (x['pin'], x['para'], x['word']))
    known_role = [x for x in sites if x['role']]
    open_role = [x for x in sites if x['role'] is None]

    def pick(lang, panels, splits, pool=known_role):
        return [x for x in pool if x['lang'] == lang and x['panel'] in panels
                and x['split'] in splits]

    train_splits, test_splits, every = {0, 1, 2}, {3, 4}, {0, 1, 2, 3, 4}
    results, main_runs = {}, {}
    for offset, lang in enumerate(('ar', 'fa')):
        train = pick(lang, {'BB', 'BH'}, train_splits)
        test = pick(lang, {'BH'}, test_splits)
        run = evaluate(train, test, SEED + offset)
        main_runs[lang] = run
        results['primary ' + lang] = run[0]
    results['primary ar']['first_plural_contrast'] = \
        doer_contrast(main_runs['ar'][3])
    results['secondary ar, learned from the Bab only'] = evaluate(
        pick('ar', {'BB'}, every), pick('ar', {'BH'}, test_splits), SEED + 2)[0]
    results["secondary ar, tested on 'Abdu'l-Baha"] = evaluate(
        pick('ar', {'BB', 'BH'}, train_splits), pick('ar', {'AB'}, every),
        SEED + 3)[0]

    # Scored places, learned cells and a sample for checking the labels.
    rows, cells, audit = [], [], []
    rng = random.Random(SEED + 4)
    for lang in ('ar', 'fa'):
        _, table, _, scored = main_runs[lang]
        for x in scored:
            p = table.prob(x)
            rows.append([lang, x['family'], x['pin'], x['para'], x['word'],
                         x['g'], x['s1'], x['s2'], x['role'], x['vowel'],
                         '%.4f' % p['governor'], '%.4f' % p['frame'], x['text']])
        for key in sorted(k for k in table.c if k[0] == '1'):
            who, n = table.c[key]
            if n >= 20:
                cells.append([lang, key[1], key[2], who, n - who])
        for role in ('who', 'what'):
            pool = [x for x in scored if x['role'] == role]
            for x in rng.sample(pool, min(30, len(pool))):
                audit.append([lang, x['pin'], x['para'], x['word'], role,
                              x['text'], ''])
    write_tsv(out / 'scored.tsv',
              ['lang', 'family', 'pin', 'paragraph', 'word', 'governor',
               'first_shape', 'second_shape', 'text_has', 'mim_vowel',
               'p_who_governor', 'p_who_frame', 'original'], rows)
    write_tsv(out / 'cells.tsv',
              ['lang', 'governor', 'first_shape', 'who', 'what'], cells)
    write_tsv(out / 'audit.tsv',
              ['lang', 'pin', 'paragraph', 'word', 'coded_as', 'original',
               'reader_agrees'], audit)

    # Blind packet: الذي does not say who or what, so readers must decide.
    _, table, known, _ = main_runs['ar']
    pool, seen = [], set()
    for x in pick('ar', {'BH'}, test_splits, open_role):
        if x['window'] in known or x['window'] in seen:
            continue
        seen.add(x['window'])
        p = table.prob(x)
        shift = (math.log(p['frame'] / (1 - p['frame']))
                 - math.log(p['governor'] / (1 - p['governor'])))
        pool.append((shift, x))
    pool.sort(key=lambda t: (-t[0], t[1]['pin'], t[1]['para'], t[1]['word']))
    used, chosen = set(), []
    for call, order in (('who', pool), ('what', pool[::-1])):
        n = 0
        for shift, x in order:
            wanted = shift > 0 if call == 'who' else shift < 0
            if n < 20 and wanted and x['family'] not in used:
                used.add(x['family'])
                chosen.append((call, shift, x))
                n += 1
    calls = Counter(c for c, _, _ in chosen)
    ready = calls['who'] == calls['what'] == 20
    if ready:
        random.Random(SEED + 5).shuffle(chosen)
        write_tsv(out / 'packet.tsv',
                  ['item', 'original', 'who_what_or_cannot_tell',
                   'who_or_what_is_meant', 'words_that_decided_it'],
                  [[i, x['text'], '', '', '']
                   for i, (_, _, x) in enumerate(chosen, 1)])
        write_tsv(out / 'packet_key.tsv',
                  ['item', 'frame_call', 'shift', 'pin', 'paragraph', 'word'],
                  [[i, c, '%.4f' % s, x['pin'], x['para'], x['word']]
                   for i, (c, s, x) in enumerate(chosen, 1)])

    # Candidate statements of not naming. Listed for reading, never scored.
    listing = []
    for r in refused:
        notes = []
        for x in r['slots']:
            t = main_runs.get(x['lang'], main_runs['ar'])[1]
            notes.append('word %d: text has %s, frame p(who)=%.3f' % (
                x['word'], x['role'] or 'الذي', t.prob(x)['frame']))
        listing.append([r['m']['panel'], r['m']['family'], r['m']['pin'],
                        r['para'], r['word'], r['pattern'], r['whose'],
                        '; '.join(notes), r['text'], ''])
    listing.sort(key=lambda v: (v[0], v[2], v[3], v[4]))
    write_tsv(out / 'refusals.tsv',
              ['panel', 'family', 'pin', 'paragraph', 'word', 'pattern',
               'pronoun_on_name', 'nearby_placeholder', 'original',
               'reader_confirms_refusal'], listing)

    # Places where a separate من is written with i ('from') were not collected.
    vowels = Counter(x['vowel'] or 'unmarked or fused' for x in known_role
                     if x['lang'] == 'ar' and x['role'] == 'who')
    summary = {
        'results': results,
        'inputs': {
            'records': len(meta), 'tokens': sum(counted.values()),
            'records_whose_word_count_differs': sum(
                counted[p] != int(meta[p]['words']) for p in meta),
            'cited_pins_not_found': [p for p in PRIOR if p not in meta],
            'families_left_out': len(prior_families),
            'skipped': dict(skipped)},
        'arabic_who_vowel_on_mim': dict(vowels),
        'open_places_in_test_families': len(pool),
        'blind_packet': 'written' if ready else 'not written, too few places',
        'candidate_refusals': dict(Counter(r['m']['panel'] for r in refused))}
    with open(out / 'summary.json', 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print(json.dumps(summary, ensure_ascii=True, indent=1))


if __name__ == '__main__':
    main()
