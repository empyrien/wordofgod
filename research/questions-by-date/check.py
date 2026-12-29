#!/usr/bin/env python3
"""Does a question that names a work point to a later explanation of it?

Usage: python3 -B check.py RAW OUT

An independent check on response.py, which it neither imports nor changes.
Offline, Python 3.9 standard library only. Reads catalog.csv, records.csv and
forms.tsv from RAW. Writes counts and coordinates to OUT, never source wording.
The rules are explained in review.md and were fixed without seeing the data.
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
from types import SimpleNamespace as NS

RULES = {
    'held_out_splits': ['4'],   # never scored or described; change only when told to
    'near': 12,                 # words either side of the title read for markers
    'window': 25,               # words either side of the title compared for wording
    'reach': 60,                # words searched for an explanation in the same text
    'copy_run': 8,              # a shared run this long marks a repeated excerpt
    'phrase': 4,                # length of the phrases used to tell echo from formula
    'formula_families': 3,      # a phrase in more families than this is a formula
    'common_share': 0.05,       # words in more than this share of families are ignored
    'date_gap_years': 2,        # largest date difference between question and control
    'rough_years': 2,           # years added on each side of an approximate date
    'max_controls': 5,
    'min_sets': 10,
    'min_titles': 4,
    'alpha_each_side': 0.025,
    'max_unread_dates': 0.20,
    'draws': 20000,
    'seed': 20261225,
}
PANELS = ('BH', 'BB')
EXPOSED = ('BH00085', 'BH00018')    # the pair that suggested the study
OUTPUTS = ('result.json', 'titles.csv', 'passages.csv', 'sets.csv', 'pairs.csv', 'readers.csv')

# Title: (a year safely before the work existed, spellings, keys in the catalogue title).
# The years come from general knowledge and are deliberately early.
TITLES = {
    'aqdas': (1868, 'كتاب اقدس|كتابي اقدس|كتابنا اقدس', 'aqdas'),
    'iqan': (1860, 'كتاب ايقان|رساله ايقان', 'kitabiiqan|certitude'),
    'hidden_words': (1856, 'كلمات مكنونه|كلمات مكنونات|صحيفه مكنونه', 'hiddenwords|maknun'),
    'bayan': (1846, 'كتاب بيان', 'bayan'),
    'qayyum_asma': (1844, 'قيوم اسماء', 'qayyum'),
    'ishraqat': (1880, 'لوح اشراقات|صحيفه اشراقات', 'ishraqat'),
    'tajalliyat': (1880, 'لوح تجليات|صحيفه تجليات', 'tajalliyat'),
    'tarazat': (1880, 'لوح طرازات|صحيفه طرازات', 'tarazat'),
    'bisharat': (1880, 'لوح بشارات|صحيفه بشارات', 'bisharat'),
    'firdawsiyya': (1880, 'كلمات فردوسيه', 'firdaws'),
    'hikmat': (1870, 'لوح حكمت|لوح حكمه', 'hikmat'),
    'burhan': (1877, 'لوح برهان', 'burhan'),
    'rais': (1867, 'لوح رئيس|سوره رئيس', 'rais'),
    'muluk': (1866, 'سوره ملوك', 'muluk'),
    'ghusn': (1863, 'سوره غصن', 'ghusn'),
    'naqus': (1862, 'لوح ناقوس', 'naqus'),
    'seven_valleys': (1855, 'هفت وادي', 'haftvadi|sevenvalleys'),
    'four_valleys': (1855, 'چهار وادي', 'chaharvadi|chiharvadi|fourvalleys'),
    'seven_proofs': (1846, 'دلائل سبعه|دلائل سبع', 'dalail|sevenproofs'),
    'adliyya': (1844, 'صحيفه عدليه', 'adli'),
    'haramayn': (1844, 'صحيفه بين حرمين', 'haramayn'),
    'five_modes': (1848, 'شؤون خمسه|شئون خمسه', 'shuun|fivemodes|panjshan'),
}

# ---------------------------------------------------------------- spelling

FOLD = str.maketrans({
    'ى': 'ي', 'ی': 'ي', 'ې': 'ي',     # ya
    'ک': 'ك', 'ڪ': 'ك',                         # kaf
    'ہ': 'ه', 'ھ': 'ه', 'ە': 'ه',     # ha
    'ة': 'ه', 'ۃ': 'ه', 'ٱ': 'ا'})    # ta marbuta, alif wasla
_PLAIN = {}


def plain(word):
    """Search spelling: letters and digits only, without marks or hamzas."""
    got = _PLAIN.get(word)
    if got is None:
        text = unicodedata.normalize('NFKD', word).translate(FOLD)
        got = _PLAIN[word] = ''.join(c for c in text if c not in 'ءـ'
                                     and unicodedata.category(c)[0] in 'LN')
    return got


def hamza(word, letters='أ'):
    """Is the word written with one of these letters? The default is alif with hamza above."""
    return any(c in letters for c in unicodedata.normalize('NFC', word))


def listed(text, heads=('',)):
    return {h + plain(w) for w in text.split() for h in heads}


AND = ('', 'و', 'ف')
THE = AND + ('ال', 'وال', 'فال')
START, TITLE_WORDS = defaultdict(list), set()
for _title, (_year, _spellings, _key) in TITLES.items():
    for _spelling in _spellings.split('|'):
        _first, *_rest = [plain(w) for w in _spelling.split()]
        _rest = [{w, 'ال' + w} for w in _rest]
        _heads = {p + a for p in ('', 'و', 'ف', 'ب', 'ل', 'ك', 'وب', 'ول', 'فب', 'فل')
                  for a in ('', 'ال')} | {'لل', 'ولل', 'فلل'}
        for _head in sorted(_heads):
            START[_head + _first].append((_title, _rest))
            TITLE_WORDS.add(_head + _first)
        for _allowed in _rest:
            TITLE_WORDS |= _allowed
HONORIFIC = listed('مستطاب مبارك مقدس شريف كريم حضرت', ('', 'ال'))
BAYAN = plain('بيان')
# "bayan" followed by one of these is the verb "to explain", not the Book of the Bayan
VERB = listed('نموده فرموده كرده شده گشته نمود فرمود كرد شد نمايد فرمايد ميفرمايد مينمايد '
              'ميشود شود نمودند فرمودند كردند نموديم فرموديم كنيم مى')

# Explanatory markers
PURPOSE = listed('مقصود مراد منظور مقصد', THE)
MEANING = listed('معنى معناى', THE)
THAT_IS = listed('يعنى أعنى', AND)
CONSISTS = listed('عبارت عبارتست', AND)
POINTER = listed('اين اينكه اينست آن آنكه آنست')
MIN, AZ = plain('من'), plain('از')
LINK = POINTER | {MIN, AZ}
EPITHET = listed('فى على')                  # "Desire of those in the heavens"
OPENER = listed('اعلم اعلموا بدان بدانكه بدانيد جواب', THE)

# Questions
DIRECT = listed('چيست چگونه هل ماذا لماذا', AND)
WHICH, WHY, AYA = listed('كدام كدامست', AND), listed('چرا', AND), listed('آيا', AND)
EACH, KIH, CHIH, CHIST = listed('هر هيچ'), plain('كه'), plain('چه'), plain('چيست')
AFTER_CHIH = listed('بوده بود است باشد چيز مقصود معنى')
BEFORE_CHIH = listed('هر اگر گر آن چنان')   # "whatever", "although", "that which"
MA, ILLA = listed('ما وما فما'), plain('إلّا')
ASKED = listed('سؤال سئوال سؤالى سؤالات سئوالات سألت سئلت سألتم سئلتم سألوا سئلوا يسألونك '
               'يسئلونك پرسيد پرسيدى پرسيديد پرسيده پرسيدند استفسار', THE)
ABOUT = listed('از عن در فى باره درباره باب خصوص')
PETITIONER = listed('سائل سائلين سائلون', THE)
DIRECTS = listed('تفكر تفكروا تدبر تدبروا فكروا انظر انظروا ملاحظه رجوع مراجعه', AND)

TEMPLE = (plain('هيكل'), plain('هياكل'))
STOP = (TITLE_WORDS | PURPOSE | MEANING | THAT_IS | CONSISTS | OPENER | DIRECT | WHICH | WHY
        | AYA | ASKED | PETITIONER | DIRECTS)

# ---------------------------------------------------------------- reading a passage


def at(toks, k):
    return toks[k] if 0 <= k < len(toks) else ''


def find(toks):
    """(title, first word, word after the last) for each naming of a listed work."""
    hits, done = [], {}
    for i, w in enumerate(toks):
        for title, rest in START.get(w, ()):
            if i < done.get(title, 0):
                continue
            j = i + 1
            for allowed in rest:
                if at(toks, j) in HONORIFIC and at(toks, j) not in allowed:
                    j += 1
                if at(toks, j) not in allowed:
                    break
                j += 1
            else:
                if toks[j - 1] == BAYAN and at(toks, j) in VERB:
                    continue
                done[title] = j
                hits.append((title, i, j))
    return hits


def gloss(toks, k, start=-1):
    """Name of the explanatory marker at word k, or ''. start is where a title begins."""
    w, after = toks[k], at(toks, k + 1)
    if w in PURPOSE:
        if after == MIN and at(toks, k + 2) in EPITHET:
            return ''
        return 'purpose' if after in LINK or k + 1 == start else ''
    if w in MEANING:
        return 'meaning' if after in POINTER or k + 1 == start else ''
    if w in THAT_IS:
        return 'that_is'
    if w in CONSISTS:
        return 'consists' if AZ in toks[k + 1:k + 3] else ''
    return ''


def explains(words, toks, k):
    """A marker, or an opening such as "know that". Written a'lam ("knows best") is not one."""
    return gloss(toks, k) or ('opener' if toks[k] in OPENER and not hamza(words[k]) else '')


def asks(words, toks, k):
    """Is word k a question word here, and not part of a relative or causal phrase?"""
    w, before, after = toks[k], at(toks, k - 1), at(toks, k + 1)
    if w in DIRECT:
        return True
    if w in WHICH:
        return before not in EACH
    if w in WHY:
        return after != KIH
    if w in AYA:
        return not hamza(words[k], 'أإ')
    if w == CHIH:
        return after in AFTER_CHIH and before not in BEFORE_CHIH
    if w in MA and (after in PURPOSE or after in MEANING):
        stop = min(len(toks), k + 10)       # illa ("except") undoes it, ala ("lo") does not
        return not any(toks[n] == ILLA and not hamza(words[n]) for n in range(k + 1, stop))
    return False


def reported(toks, i, j):
    """ "You asked about X" or "about X you asked"."""
    near = RULES['near']
    for k in range(max(0, i - near), i):
        if toks[k] in ASKED and any(w in ABOUT for w in toks[k + 1:i]):
            return True
    return (any(w in ABOUT for w in toks[max(0, i - 3):i])
            and any(w in ASKED for w in toks[j:j + near]))


def read_role(words, toks, i, j):
    """Role of the passage naming a work at i..j-1, kind of question, marker and its place."""
    zone = range(max(0, i - RULES['near']), min(len(toks), j + RULES['near']))
    marks = [k for k in zone if gloss(toks, k, i)]
    questions = [k for k in zone if asks(words, toks, k)]
    about_meaning = marks or any(toks[k] in PURPOSE | MEANING
                                 and at(toks, k + 1) in (CHIH, CHIST) for k in zone)
    own = bool(questions) and bool(about_meaning or any(j <= k < j + 3 for k in questions))
    asked = reported(toks, i, j)
    if own or asked:
        begin = max([j] + [k + 1 for k in questions]) if own else j
        kind = 'reported' if asked else 'own'
        for k in range(begin, min(len(toks), begin + RULES['reach'])):
            name = explains(words, toks, k)
            if name:
                return 'answered', kind, name, k
        return 'question', kind, '', None
    if marks:
        k = min(marks, key=lambda n: (abs(n - i), n))
        return 'explains', '', gloss(toks, k, i), k
    if questions:
        return 'other_question', '', '', None
    if any(toks[k] in DIRECTS for k in zone):
        return 'directs', '', '', None
    return 'mention', '', '', None


def ring(words, toks, i, j):
    """Markers in equal stretches before and after, leaving out the words that set the role."""
    near, reach = RULES['near'], RULES['reach']
    if i - reach < 0 or j + reach > len(toks):
        return None
    return (any(explains(words, toks, k) for k in range(i - reach, i - near)),
            any(explains(words, toks, k) for k in range(j + near, j + reach)))


def runs(near, size):
    return {tuple(near[k:k + size]) for k in range(len(near) - size + 1)}


def covers(x, e):
    """Does x contain e's explanatory marker inside a copied run? Then e repeats x."""
    size = RULES['copy_run']
    if e.mark is None:
        return False
    return any(tuple(e.near[a:a + size]) in x.runs for a in
               range(max(0, e.mark - size + 1), min(e.mark, len(e.near) - size) + 1))


def audit_passage(toks, i, j, audit):
    """Count wording that response.py would misread, within its own ten words."""
    zone = range(max(0, i - 10), min(len(toks), j + 10))
    audit['relative_chih_read_as_question'] += any(
        toks[k] == CHIH and at(toks, k + 1) in AFTER_CHIH
        and at(toks, k - 1) in BEFORE_CHIH for k in zone)
    audit['each_read_as_which'] += any(
        toks[k] in WHICH and at(toks, k - 1) in EACH for k in zone)
    audit['because_read_as_why'] += any(
        toks[k] in WHY and at(toks, k + 1) == KIH for k in zone)
    audit['petitioner_read_as_questioner'] += (
        any(toks[k] in PETITIONER for k in zone) and not any(toks[k] in ASKED for k in zone))

# ---------------------------------------------------------------- dates


MONTHS = {m: n for n, m in enumerate(
    'jan feb mar apr may jun jul aug sep oct nov dec'.split(), 1)}
ROUGH = re.compile(r'\bca?\.?(?=\s?\d)|\b(?:c|ca|circa|about|approx|approximately|around|probably|'
                   r'perhaps|possibly|early|mid|late)\b\.?|[?~]')
OPEN = re.compile(r'\b(?:before|after|prior|since|until|post|pre)\b')


def clean(text):
    return ' '.join(html.unescape(re.sub(r'<[^>]*>', ' ', text or '')).split())


def point(text):
    t = text.strip(' -')
    m = re.fullmatch(r'(\d{3})0s', t)
    if m:
        y = int(m.group(1)) * 10
        return (y, 1, 1), (y + 9, 12, 31)
    m = re.fullmatch(r'(\d{4})(?:-(\d{1,2})(?:-(\d{1,2}))?)?', t)
    if m:
        y, mo, d = (int(g) if g else None for g in m.groups())
    else:
        m = re.fullmatch(r'(?:(\d{1,2}) )?([a-z]{3,9}) (\d{4})', t)
        if not m or m.group(2)[:3] not in MONTHS:
            return None
        y, mo, d = int(m.group(3)), MONTHS[m.group(2)[:3]], int(m.group(1)) if m.group(1) else None
    if mo is None:
        return (y, 1, 1), (y, 12, 31)
    if mo > 12 and d is None:                       # 1877-78
        end = y - y % 100 + mo
        return ((y, 1, 1), (end, 12, 31)) if end > y else None
    if not 1 <= mo <= 12 or (d is not None and not 1 <= d <= 31):
        return None
    return (y, mo, d or 1), (y, mo, d or 31)


def read_date(text):
    """(earliest, latest) or None, and exact, rough, absent, open or unread."""
    t = clean(text).lower().replace('/', '-')
    for dash in '‐‑‒–—−':
        t = t.replace(dash, '-')
    if not t:
        return None, 'absent'
    if OPEN.search(t):
        return None, 'open'
    rough = bool(ROUGH.search(t))
    t = re.sub(r'\b(?:between|from)\b', ' ', ROUGH.sub(' ', t))
    t = re.sub(r'[\s.,;:()\[\]]+', ' ', t).strip(' -')
    got = point(t)
    if got is None:
        ends = [point(e) for e in re.split(r' (?:to|and|-) |-(?=\d{4})', t)]
        if len(ends) == 2 and all(ends):
            got = ends[0][0], ends[1][1]
    if got is None or got[0] > got[1] or got[0][0] < 1840 or got[1][0] > 1893:
        return None, 'unread'
    if rough:
        n, (lo, hi) = RULES['rough_years'], got
        return ((lo[0] - n,) + lo[1:], (hi[0] + n,) + hi[1:]), 'rough'
    return got, 'exact'


def relation(a, b):
    """1 if b is certainly later than a, -1 if earlier, 0 if the dates overlap."""
    return 1 if b[0] > a[1] else -1 if b[1] < a[0] else 0

# ---------------------------------------------------------------- the test


def code(m):
    return hashlib.sha256(('%s|%s|%d|%d' % ((m.title, m.pin) + m.at)).encode()).hexdigest()


def early(m):
    """Dated passages first, then by the end of the date range."""
    return m.date is None, m.date[1] if m.date else (), m.pin, m.at


def distinct(items):
    """Keep the first of any passages on the same title that share a copied run."""
    kept, seen = [], set()
    for m in items:
        mine = {(m.title, m.panel) + r for r in m.runs}
        if not mine & seen:
            kept.append(m)
        seen |= mine
    return kept


def dice(a, b, weight):
    total = math.fsum(weight[w] for w in a) + math.fsum(weight[w] for w in b)
    return 2 * math.fsum(weight[w] for w in a & b) / total if total else 0.0


def lean(m, pool, weight, words=None):
    """Closest later explanation less closest earlier one. None if either side is empty."""
    words = m.words if words is None else words
    sides = {1: [], -1: []}
    for e in pool:
        if e.family == m.family:
            continue
        order = relation(m.date, e.date)
        if order and not covers(m, e):
            sides[order].append((dice(words, e.words, weight), e.pin, e.at, e))
    if not sides[1] or not sides[-1]:
        return None
    later, earlier = (max(sides[s], key=lambda r: r[:3]) for s in (1, -1))
    return NS(value=later[0] - earlier[0], later=later[3], earlier=earlier[3])


def relabel(rows):
    """Mean of question less controls, and its place among all relabellings within sets."""
    effects = [[x - (math.fsum(r) - x) / (len(r) - 1) for x in r] for r in rows]
    n = len(effects)
    seen = math.fsum(e[0] for e in effects) / n
    if math.prod(len(e) for e in effects) <= RULES['draws']:
        values, extra = [math.fsum(c) / n for c in itertools.product(*effects)], 0
    else:
        rng = random.Random(RULES['seed'])
        values = [math.fsum(rng.choice(e) for e in effects) / n for _ in range(RULES['draws'])]
        extra = 1
    whole = len(values) + extra
    return (seen, (sum(v >= seen - 1e-9 for v in values) + extra) / whole,
            (sum(v <= seen + 1e-9 for v in values) + extra) / whole)


def experiment(questions, mentions, explained, weight):
    """Match each dated question to passing mentions, then compare their leans."""
    pool, near, lost = defaultdict(list), defaultdict(list), Counter()
    for e in explained:
        if e.date:
            pool[e.title, e.panel].append(e)
    for m in mentions:
        if m.date:
            near[m.title, m.panel, m.lang].append(m)
    asking, used, sets, gap = {q.family for q in questions}, set(), [], RULES['date_gap_years']
    for q in sorted(questions, key=code):
        if not q.date:
            lost['undated'] += 1
            continue
        if q.family in used:
            lost['work_already_used'] += 1
            continue
        mine = lean(q, pool[q.title, q.panel], weight)
        if mine is None:
            lost['no_dated_explanation_on_both_sides'] += 1
            continue
        choices = [c for c in near[q.title, q.panel, q.lang]
                   if c.family not in asking and c.family not in used
                   and all(abs(q.date[s][0] - c.date[s][0]) <= gap for s in (0, 1))]
        choices.sort(key=lambda c: (sum(abs(q.date[s][0] - c.date[s][0]) for s in (0, 1)),
                                    abs(math.log(q.size / c.size)), code(c)))
        controls, taken = [], set()
        for c in choices:
            theirs = lean(c, pool[c.title, c.panel], weight)
            if theirs and c.family not in taken:
                controls.append((c, theirs))
                taken.add(c.family)
            if len(controls) == RULES['max_controls']:
                break
        if not controls:
            lost['no_matched_mention'] += 1
            continue
        used |= taken | {q.family}
        sets.append(NS(q=q, mine=mine, controls=controls))
    return sets, pool, lost


def half(words):
    return set(sorted(words)[::2])


def analyse(sets, pool, weight):
    info = {'sets': len(sets), 'titles': len({s.q.title for s in sets}),
            'controls': sum(len(s.controls) for s in sets)}
    if not sets:
        return 'TOO_FEW', info
    rows = [[s.mine.value] + [r.value for _, r in s.controls] for s in sets]
    effect, up, down = relabel(rows)
    # Would the test notice an answer that took over half of the question's own words?
    planted = [[lean(s.q, pool[s.q.title, s.q.panel], weight,
                     half(s.q.words) | half(s.mine.later.words)).value] + r[1:]
               for s, r in zip(sets, rows)]
    p_planted = relabel(planted)[1]
    without = {}
    for t in sorted({s.q.title for s in sets}):
        rest = [r for s, r in zip(sets, rows) if s.q.title != t]
        if rest:
            without[t] = math.fsum(r[0] - math.fsum(r[1:]) / (len(r) - 1) for r in rest) / len(rest)
    info.update(effect=effect, p_later=up, p_earlier=down, p_with_planted_answers=p_planted,
                effect_without_title=without)
    alpha = RULES['alpha_each_side']
    if len(sets) < RULES['min_sets'] or info['titles'] < RULES['min_titles']:
        return 'TOO_FEW', info
    if up <= alpha and all(v > 0 for v in without.values()):
        return 'LATER', info
    if down <= alpha and all(v < 0 for v in without.values()):
        return 'EARLIER', info
    return ('TOO_WEAK' if p_planted > alpha else 'NO_ORDER'), info


def in_text(ms):
    full = [m.ring for m in ms if m.ring]
    after = sum(a and not b for b, a in full)
    before = sum(b and not a for b, a in full)
    n = after + before
    tail = sum(math.comb(n, k) for k in range(max(after, before), n + 1)) / 2 ** n
    return {'passages': len(full), 'after_only': after, 'before_only': before,
            'both': sum(a and b for b, a in full), 'share_after': after / n if n else None,
            'p_two_sided': min(1.0, 2 * tail)}


def in_text_status(q, m):
    if q['after_only'] + q['before_only'] < RULES['min_sets']:
        return 'TOO_FEW'
    base = m['share_after'] if m['share_after'] is not None else 0.5
    if q['p_two_sided'] <= 2 * RULES['alpha_each_side']:
        if q['share_after'] > max(0.5, base):
            return 'AFTER'
        if q['share_after'] < min(0.5, base):
            return 'BEFORE'
    return 'NO_ORDER'


def self_check():
    """Invented sentences and numbers with answers worked out by hand."""
    bad = []
    for n, (text, title, role) in enumerate([
            ('مقصود از كتاب ايقان چه بوده', 'iqan', 'question'),
            ('مقصود از كتاب ايقان چه بوده معنى آن اينست كه', 'iqan', 'answered'),
            ('مقصود از كتاب ايقان هر چه باشد', 'iqan', 'explains'),
            ('كتاب ايقان چيست', 'iqan', 'question'),
            ('از كتاب اقدس سؤال نموده بوديد', 'aqdas', 'question'),
            ('سألت عن الكتاب الأقدس فاعلم', 'aqdas', 'answered'),
            ('يا مقصود من في السموات قد نزل كتاب الايقان', 'iqan', 'mention'),
            ('ما المقصود من الكتاب الأقدس إلّا الذكر', 'aqdas', 'explains'),
            ('ما المقصود من الكتاب الأقدس ألا انه ذكر', 'aqdas', 'question'),
            ('هذا سائل يذكر الكتاب الأقدس', 'aqdas', 'mention'),
            ('چرا كه كتاب ايقان نازل شد', 'iqan', 'mention'),
            ('در كتاب اقدس تفكر نمائيد', 'aqdas', 'directs'),
            ('در كتاب بيان نازل شده', 'bayan', 'mention'),
            ('در كتاب بيان فرموده', None, None)], 1):
        words = text.split()
        toks = [plain(w) for w in words]
        hits = find(toks)
        if [h[0] for h in hits] != ([title] if title else []):
            bad.append('sentence %d: title' % n)
        elif title and read_role(words, toks, *hits[0][1:])[0] != role:
            bad.append('sentence %d: %s' % (n, read_role(words, toks, *hits[0][1:])[0]))
    for text, want in {
            '1889': ((1889, 1, 1), (1889, 12, 31)), 'ca. 1889': ((1887, 1, 1), (1891, 12, 31)),
            '1873-03': ((1873, 3, 1), (1873, 3, 31)), '1877-78': ((1877, 1, 1), (1878, 12, 31)),
            '1863-1868': ((1863, 1, 1), (1868, 12, 31)), '15 Mar 1873': ((1873, 3, 15), (1873, 3, 15)),
            '1863-04-21 to 1863-05-02': ((1863, 4, 21), (1863, 5, 2)),
            'after 1863': None, '1298': None, '': None}.items():
        if read_date(text)[0] != want:
            bad.append('date: ' + text)

    letters = tuple('abcdefgh')
    source = NS(runs=runs(letters, RULES['copy_run']))
    if not covers(source, NS(near=letters, mark=3)):
        bad.append('copied explanation')
    if covers(source, NS(near=letters + ('y', 'z'), mark=9)):
        bad.append('quoted question')

    def fake(year, words):
        return NS(family=str(year), pin=str(year), at=(1, 1), near=(), runs=set(), mark=None,
                  date=((year, 1, 1), (year, 12, 31)), words=set(words))
    weight, asked = {w: 1.0 for w in 'abc'}, fake(1870, 'ab')
    for years, want in (((1880, 1860), 1), ((1860, 1880), -1)):
        got = lean(asked, [fake(years[0], 'ab'), fake(years[1], 'c')], weight)
        if got is None or abs(got.value - want) > 1e-9:
            bad.append('lean %d' % want)
    if lean(asked, [fake(1880, 'ab'), fake(1870, 'c')], weight) is not None:
        bad.append('overlapping dates')
    effect, up, down = relabel([[1, 0]] * 3)
    if abs(effect - 1) > 1e-9 or abs(up - 1 / 8) > 1e-9 or abs(down - 1) > 1e-9:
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


def texts(path):
    """Yield pin, written words and [(index of first word, paragraph number)]."""
    pin, words, places = None, [], []
    with open(path, encoding='utf-8-sig') as f:
        for line in f:
            cells = line.rstrip('\r\n').split('\t')
            row = [w for w in cells[2:] if w.strip()]
            if not row:
                continue
            if cells[0] != pin:
                if pin is not None:
                    yield pin, words, places
                pin, words, places = cells[0], [], []
            places.append((len(words), int(cells[1])))
            words.extend(row)
    if pin is not None:
        yield pin, words, places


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


def shape(text):
    return re.sub(r'[^\W\d_]', 'a', re.sub(r'\d', '9', clean(text)))[:40]


def spread_of(path, wanted, records, held):
    """For each phrase, the open families that contain it, up to one past the formula limit."""
    spread, heads, limit = {g: set() for g in wanted}, {g[0] for g in wanted}, RULES['formula_families']
    size = RULES['phrase']
    for pin, words, _ in texts(path):
        rec = records.get(pin)
        if rec is None or rec.family in held:
            continue
        toks = [plain(w) for w in words]
        for k in range(len(toks) - size + 1):
            if toks[k] in heads:
                got = spread.get(tuple(toks[k:k + size]))
                if got is not None and len(got) <= limit:
                    got.add(rec.family)
    return spread


def main():
    if len(sys.argv) != 3:
        sys.exit('usage: python3 -B check.py RAW OUT')
    raw, out = Path(sys.argv[1]), Path(sys.argv[2])
    inputs = ('catalog.csv', 'records.csv', 'forms.tsv')
    absent = [n for n in inputs if not (raw / n).is_file()]
    if absent:
        sys.exit('missing from RAW: ' + ', '.join(absent))
    if any((out / n).exists() for n in OUTPUTS):
        sys.exit('OUT already holds results; choose an empty directory')
    out.mkdir(parents=True, exist_ok=True)
    problems = ['self-check, ' + b for b in self_check()]

    # Records, with the held-out families closed first
    records = {}
    for r in read_csv(raw / 'records.csv', ('pin', 'family', 'panel', 'lang', 'split', 'words')):
        pin = r['pin'].strip()
        records[pin] = NS(family=r['family'].strip() or pin, panel=r['panel'].strip(),
                          lang=r['lang'].strip(), split=r['split'].strip(), size=int(r['words']))
    held = {r.family for r in records.values() if r.split in RULES['held_out_splits']}
    odd = sum(r.split not in ('0', '1', '2', '3', '4') for r in records.values())
    if odd:
        problems.append('records with an unexpected split: %d' % odd)
    mine = {p: r for p, r in records.items() if r.family not in held and r.panel in PANELS}
    exposed = {records[p].family for p in EXPOSED if p in records}

    # Catalogue. A date belongs to its own record and is never borrowed from another.
    dates, sure, names, recipient, reasons, shapes = {}, set(), {}, {}, Counter(), Counter()
    for row in read_csv(raw / 'catalog.csv', ('PIN', 'Title', 'Date', 'Recipient')):
        pin = clean(row['PIN'])
        if not pin or pin in names:
            continue
        date, reason = read_date(row['Date'])
        names[pin], recipient[pin] = latin(row['Title']), clean(row['Recipient'])
        if date:
            dates[pin] = date
        if reason == 'exact':
            sure.add(pin)
        if pin in mine:
            reasons[reason] += 1
            if reason == 'unread':
                shapes[shape(row['Date'])] += 1
    reasons['not_in_catalogue'] = sum(p not in names for p in mine)
    stated = sum(reasons[k] for k in ('exact', 'rough', 'open', 'unread'))
    unread = reasons['unread'] / stated if stated else 1.0
    itself = {t: {p for p, name in names.items() if any(k in name for k in keys.split('|'))}
              for t, (_, _, keys) in TITLES.items()}
    own_family = {t: {records[p].family for p in ps if p in records} for t, ps in itself.items()}

    # What response.py would do with dates
    audit = Counter()
    for pin, r in mine.items():
        if r.family not in names:
            audit['records_whose_family_label_is_not_a_pin'] += 1
        elif r.family != pin and r.family in dates:
            if pin not in dates:
                audit['records_given_a_borrowed_date'] += 1
            elif dates[pin] != dates[r.family]:
                audit['records_given_a_different_date'] += 1
                audit['records_moved_to_a_certainly_different_time'] += bool(
                    relation(dates[pin], dates[r.family]))

    # Text
    count, seen, found = Counter(), set(), []
    members = Counter(r.family for r in mine.values())
    pooled, df, families = defaultdict(set), Counter(), 0
    for pin, words, places in texts(raw / 'forms.tsv'):
        if pin not in records:
            count['text_without_record'] += 1
            continue
        if pin not in mine:
            continue
        rec = mine[pin]
        count['record_not_contiguous'] += pin in seen
        seen.add(pin)
        count['word_count_differs'] += rec.size != len(words)
        toks = [plain(w) for w in words]
        if members[rec.family] > 1:
            pooled[rec.family].update(toks)
        else:
            df.update(set(toks))
            families += 1
        for k in range(len(toks) - 2):
            if toks[k + 1] == BAYAN and toks[k + 2] in VERB and any(
                    t == 'bayan' for t, _ in START.get(toks[k], ())):
                audit['verb_read_as_the_bayan'] += 1
        if rec.family in exposed:
            continue
        firsts = [first for first, _ in places]
        for title, i, j in find(toks):
            lo = max(0, i - RULES['window'])
            near = tuple(toks[lo:j + RULES['window']])
            if any(stem in w for w in near for stem in TEMPLE):
                count['temple_set_aside'] += 1
                continue
            if rec.family in own_family[title]:
                count['inside_the_work_itself'] += 1
                if pin not in itself[title] and rec.family not in itself[title]:
                    audit['other_versions_of_the_work_kept'] += 1
                continue
            date = dates.get(pin)
            if date and date[1][0] < TITLES[title][0]:
                count['dated_before_the_work_existed'] += 1
                continue
            audit_passage(toks, i, j, audit)
            role, kind, marker, k = read_role(words, toks, i, j)
            n = bisect.bisect_right(firsts, i) - 1
            found.append(NS(
                title=title, panel=rec.panel, family=rec.family, pin=pin, lang=rec.lang,
                size=len(words), at=(places[n][1], i - firsts[n] + 1), length=j - i, date=date,
                sure=pin in sure, role=role, kind=kind, marker=marker,
                mark=None if k is None else k - lo, near=near, runs=runs(near, RULES['copy_run']),
                ring=ring(words, toks, i, j)))
    for name in ('text_without_record', 'record_not_contiguous', 'word_count_differs'):
        if count[name]:
            problems.append('%s: %d' % (name, count[name]))
    if not seen:
        problems.append('no open BH or BB text was read')
    families += len(pooled)
    for got in pooled.values():
        df.update(got)
    weight = {w: math.log(families / n) for w, n in df.items()
              if len(w) > 2 and w not in STOP and n <= RULES['common_share'] * families}
    for m in found:
        m.words = {w for w in m.near if w in weight}

    # One passage for each title in each family, then one for each repeated excerpt
    groups = defaultdict(list)
    for m in found:
        groups[m.title, m.panel, m.family].append(m)
    explained, talk = [], []
    first_question, first_mention = [], []
    for _, ms in sorted(groups.items()):
        in_order = sorted(ms, key=lambda m: (m.pin, m.at))
        for roles, into in ((('question', 'answered'), first_question), (('mention',), first_mention)):
            into += [m for m in in_order if m.role in roles][:1]
        ms.sort(key=early)
        answers = [m for m in ms if m.role in ('explains', 'answered')]
        questions = [m for m in ms if m.role == 'question']
        if answers:
            explained.append(answers[0])
        elif questions:
            talk.append(questions[0])
        elif all(m.role == 'mention' for m in ms):
            talk.append(ms[0])
    before = Counter(m.role for m in talk)
    before['explanation'] = len(explained)
    explained = distinct(sorted(explained, key=early))
    talk = distinct(sorted(talk, key=lambda m: (m.role != 'question',) + early(m)))
    questions = [m for m in talk if m.role == 'question']
    mentions = [m for m in talk if m.role == 'mention']

    # Same text, later Tablet, and later Tablet with certain dates only
    asked_here = in_text(distinct(first_question))
    named_here = in_text(distinct(first_mention))
    sets, pool, lost = experiment(questions, mentions, explained, weight)
    status, test = analyse(sets, pool, weight)
    if unread > RULES['max_unread_dates']:
        status = 'DATES_UNREAD'
    strict = [[m for m in ms if m.date and m.sure] for ms in (questions, mentions, explained)]
    sets2, pool2, lost2 = experiment(*strict, weight)
    status2, test2 = analyse(sets2, pool2, weight)

    # The closest explanation on each side of every open question: echo, formula or new?
    by_title = defaultdict(list)
    for e in explained:
        by_title[e.title, e.panel].append(e)
    pairs = []
    for q in sorted(questions, key=code):
        top = {}
        for e in by_title[q.title, q.panel]:
            if e.family == q.family or covers(q, e):
                continue
            order = relation(q.date, e.date) if q.date and e.date else 0
            row = (dice(q.words, e.words, weight), e.pin, e.at, e)
            if order not in top or row[:3] > top[order][:3]:
                top[order] = row
        pairs += [(q, order, row[0], row[3]) for order, row in sorted(top.items())]
    size, limit = RULES['phrase'], RULES['formula_families']
    spread = spread_of(raw / 'forms.tsv', {g for *_, e in pairs for g in runs(e.near, size)},
                       records, held) if pairs else {}
    pair_rows, sheet, kinds = [], [], defaultdict(Counter)
    label = {1: 'later', 0: 'not_ordered', -1: 'earlier'}
    for q, order, close, e in pairs:
        theirs = runs(e.near, size)
        # Both passages were chosen for naming the work, so phrases with title words do not count
        shared = {g for g in theirs & runs(q.near, size) if not TITLE_WORDS & set(g)}
        rare = sum(len(spread[g]) <= limit for g in shared)
        only = sum(spread[g] <= {e.family} for g in theirs)
        kind = ('quotes' if q.runs & e.runs else 'echoes' if rare else 'formula' if shared else 'none')
        kinds[label[order]][kind] += 1
        a, b = recipient.get(q.pin, ''), recipient.get(e.pin, '')
        pair_rows.append([q.title, q.panel, q.kind, q.pin, *q.at, e.pin, *e.at, e.marker, label[order],
                          round(close, 6), kind, rare, len(shared) - rare,
                          round(only / len(theirs), 4) if theirs else '',
                          ('yes' if a == b else 'no') if a and b else ''])
        sheet.append([code(q)[:10], *q_place(q), code(e)[:10], *q_place(e)])

    # Tables
    def day(d):
        return '%04d-%02d-%02d' % d
    names_of_roles = ('question', 'answered', 'explains', 'other_question', 'directs', 'mention')
    title_rows = []
    for t in TITLES:
        for panel in PANELS:
            ms = [m for m in found if m.title == t and m.panel == panel]
            roles = Counter(m.role for m in ms)
            title_rows.append([t, panel, TITLES[t][0], len(itself[t]), len(ms), len({m.family for m in ms}),
                               sum(m.date is not None for m in ms)] + [roles[r] for r in names_of_roles]
                              + [sum(m.title == t and m.panel == panel for m in kept)
                                 for kept in (questions, explained, mentions)])
    table(out / 'titles.csv', ['title', 'panel', 'not_before', 'catalogue_titles_matched', 'passages',
                               'families', 'dated'] + list(names_of_roles)
          + ['distinct_questions', 'distinct_explanations', 'distinct_mentions'], title_rows)
    table(out / 'passages.csv', ['title', 'panel', 'pin', 'family', 'paragraph', 'word', 'length', 'role',
                                 'question_kind', 'marker', 'date_from', 'date_to', 'date_exact'],
          [[m.title, m.panel, m.pin, m.family, *m.at, m.length, m.role, m.kind, m.marker,
            day(m.date[0]) if m.date else '', day(m.date[1]) if m.date else '', int(m.sure)]
           for m in found])
    table(out / 'sets.csv', ['set', 'member', 'title', 'panel', 'pin', 'paragraph', 'word', 'date_from',
                             'date_to', 'lean', 'closest_later', 'closest_earlier'],
          [[n, who, m.title, m.panel, m.pin, *m.at, day(m.date[0]), day(m.date[1]),
            round(r.value, 6), r.later.pin, r.earlier.pin]
           for n, s in enumerate(sets, 1)
           for who, m, r in [('question', s.q, s.mine)] + [('control', c, r) for c, r in s.controls]])
    table(out / 'pairs.csv', ['title', 'panel', 'question_kind', 'question_pin', 'question_paragraph',
                              'question_word', 'explanation_pin', 'explanation_paragraph',
                              'explanation_word', 'marker', 'order', 'closeness', 'wording',
                              'rare_phrases_shared', 'formulas_shared', 'phrases_found_nowhere_else',
                              'same_recipient'], pair_rows)
    table(out / 'readers.csv', ['question', 'question_pin', 'question_paragraph', 'question_word',
                                'candidate', 'candidate_pin', 'candidate_paragraph', 'candidate_word'],
          sorted(sheet))

    result = {
        'usable': not problems, 'problems': problems,
        'explained_in_a_later_tablet': status, 'test': test, 'questions_not_tested': dict(sorted(lost.items())),
        'certain_dates_only': {'status': status2, 'test': test2, 'not_tested': dict(sorted(lost2.items()))},
        'explained_in_the_same_text': in_text_status(asked_here, named_here),
        'same_text': {'questions': asked_here, 'mentions': named_here},
        'wording_of_closest_explanations': {k: dict(sorted(v.items())) for k, v in sorted(kinds.items())},
        'passages': dict(sorted(Counter(m.role for m in found).items())),
        'markers': dict(sorted(Counter(m.marker for m in found if m.marker).items())),
        'families_before_removing_repeats': dict(sorted(before.items())),
        'families_after_removing_repeats': {'explanation': len(explained), 'question': len(questions),
                                            'mention': len(mentions)},
        'set_aside': {k: count[k] for k in ('temple_set_aside', 'inside_the_work_itself',
                                            'dated_before_the_work_existed')},
        'audit_of_response_py': {k: audit[k] for k in (
            'records_whose_family_label_is_not_a_pin', 'records_given_a_borrowed_date',
            'records_given_a_different_date', 'records_moved_to_a_certainly_different_time',
            'other_versions_of_the_work_kept', 'verb_read_as_the_bayan',
            'relative_chih_read_as_question', 'each_read_as_which', 'because_read_as_why',
            'petitioner_read_as_questioner')},
        'dates': dict(sorted(reasons.items())), 'unread_date_share': unread,
        'unread_date_shapes': shapes.most_common(10),
        'held_out': {'splits': RULES['held_out_splits'],
                     'records': sum(r.family in held for r in records.values())},
        'open_records_without_text': sum(p not in seen for p in mine),
        'rules': RULES, 'inputs': {n: digest(raw / n) for n in inputs},
    }
    with open(out / 'result.json', 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print(status, result['explained_in_the_same_text'],
          'usable' if not problems else 'NOT USABLE: see problems')


def q_place(m):
    return (m.pin,) + m.at


if __name__ == '__main__':
    main()
