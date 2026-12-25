#!/usr/bin/env python3
"""Does a command to read verses again point to text we can identify beforehand?

Usage: python3 -B repeat.py RAW OUT

Offline, Python 3.9 standard library only. Reads records.csv, records.tsv,
forms-index.tsv and forms.tsv in RAW. Writes only to OUT. See repeat.md.
Written without access to RAW. Every rule below was fixed before any result.
"""
import csv
import hashlib
import json
import math
import random
import sys
import unicodedata
from array import array
from bisect import bisect_right
from collections import Counter
from pathlib import Path

# ---------------------------------------------------------------- fixed rules
SEED = 5             # equal consecutive words that start a match
MAX_FAMILIES = 12    # a seed in more other families than this is a formula
MAX_PLACES = 60      # so is a seed at more places than this
LITERAL = 12         # matched words needed to call following text known
LEAD = 40            # the known text must start this soon after the command
BEFORE = 120         # words before the command searched for shared wording
AFTER = 200          # words after the command searched for shared wording
MIN_AFTER = 12       # fewer words than this after the command: no text
PRECISE = 40         # a named place is right if within this many words
REFRAIN = 3          # more places than this in one record: a refrain
PARALLEL_GAP = 60    # source runs on from what precedes to what follows
BLOCK = 30           # rare-word windows are two blocks long
RARE = 200           # stems this rare elsewhere can retrieve a window
COMMON = 5000        # stems up to this count enter the ordered comparison
CONTROLS = 8         # comparison places per command, up to half in the host
MIN_CONTROLS = 4
CAP = 300            # ordinary and habitual reading commands sampled, each
PLANTS = 40          # invented cases of each type
MIN_UNITS = 8        # fewer independent units than this: NO_DATA
ALPHA = 0.05 / 3
DEV = {0, 1, 2}      # splits 3 and 4 are the holdout
BACK, AHEAD, BACK_MARK = 12, 15, 8
KNOWN_HOST, KNOWN_HOST_PAR = 'BH00653', 11
KNOWN_SOURCE, KNOWN_SOURCE_PAR = 'BH00223', 16
SETTINGS = {k: (sorted(v) if isinstance(v, set) else v)
            for k, v in list(globals().items())
            if k.isupper() and isinstance(v, (int, float, str, set))}

# ------------------------------------------------------------------- spelling
MAP = {'ـ': '', 'ء': '', 'ٴ': '', 'ۥ': '', 'ۦ': '',
       'ٱ': 'ا', 'ى': 'ي', 'ی': 'ي', 'ے': 'ي', 'ک': 'ك',
       'ة': 'ه', 'ە': 'ه', 'ہ': 'ه', 'ھ': 'ه', 'ۃ': 'ه'}


def norm(word):
    """Search spelling: no marks or hamza, one form each of alif, ya, kaf, ha."""
    out = []
    for ch in unicodedata.normalize('NFKD', word):
        ch = MAP.get(ch, ch)
        if ch and ch.isalnum():
            out.append(ch)
    return ''.join(out)


def bare(word):
    """Drop a joined 'and' or 'then'."""
    return word[1:] if len(word) > 3 and word[0] in 'وف' else word


def stem(word):
    """A rough stem, used only for paraphrase and subject matter."""
    if len(word) > 4 and word[0] in 'وف':
        word = word[1:]
    for p in ('بال', 'كال', 'لل', 'ال'):
        if word.startswith(p) and len(word) - len(p) >= 3:
            word = word[len(p):]
            break
    for s in ('كما', 'هما', 'كم', 'هم', 'ها', 'نا', 'ون', 'ين', 'ات', 'ان',
              'ه', 'ك', 'ي'):
        if word.endswith(s) and len(word) - len(s) >= 3:
            word = word[:-len(s)]
            break
    return word


def late_hamza(written):
    """True for a written hamza after the ra of 'read', unlike 'acknowledge'."""
    w = unicodedata.normalize('NFC', written)
    q = w.find('ق')
    k = w.find('ر', q + 1) if q >= 0 else -1
    return k >= 0 and any(ch in 'ءأإؤئٕٔ' for ch in w[k + 1:])


# ------------------------------------------- word lists, in the search spelling
READ, READ_IT, READ_FA, RECITAL, REPEAT, REPEAT_IT, MAY_READ, REDO = range(1, 9)
GROUPS = (
    (READ, set('اقرا اقر اقروا اقرووا اقراوا اقريوا اقراي اقريي رتل رتلوا '
               'رتلي اتل اتلوا تغن تغنوا'.split())),
    (READ_IT, set('اقراها اقراه اقريها اقريه اقرها اقره اقروها اقروه '
                  'اقرووها اقرووه رتلها رتله رتلوها رتلوه اتلها اتله اتلوها '
                  'اتلوه'.split())),
    (READ_FA, set('بخوان بخوانيد'.split())),
    (RECITAL, set('تلاوت قرايت قرات ترتيل تكرار'.split())),
    (REPEAT, set('كرر كرروا'.split())),
    (REPEAT_IT, set('كررها كرره كرروها كرروه'.split())),
    (MAY_READ, set('تقرا تقر تقروا تقراوا يقرا يقر يقروا ليقرا لتقرا ليقروا '
                   'لتقروا تتلو تتلوا يتلو يتلوا ترتل يرتل بخواند بخوانند '
                   'بخوانيم'.split())),
    (REDO, {'اعد', 'اعيدوا'}),
)
NEEDS_HAMZA = set('اقر اقروا اقرها اقره اقروها اقروه تقر تقروا يقر '
                  'يقروا'.split())
LIGHT = set('نما نماي نماييد بنما بنماييد كن كنيد بكن فرما فرماي '
            'فرماييد'.split())
REDO_NOUNS = set('قراه قرايه قرايت تلاوه تلاوت ترتيل'.split())
OBJECTS = set('ايات ايه اياته اياتي اياتنا اياتك كلمات كلماته كلماتي لوح '
              'الواح سوره بيانات مناجات مناجاه دعا ادعيه زياره زيارت اذكار '
              'كتاب'.split())
REVEALED = set('نزل نزلنا نزلناه نزله انزل انزلنا انزلناه انزله سبق ذكرناه '
               'ارسلناه القيناك القيناه تلوناه قراناه'.split())
AGAIN = tuple(tuple(x.split()) for x in (
    'مره اخري|كره اخري|تاره اخري|دفعه اخري|مرتبه اخري|مره ثانيه|كره ثانيه|'
    'ثاني مره|مرتين|كرتين|ثانيا|مجددا|مجدد|من جديد|دوباره|بار ديگر|بار دگر|'
    'ديگر بار|بارديگر|مرتبه ديگر|دفعه ديگر|نوبت ديگر').split('|'))
OFTEN = tuple(tuple(x.split()) for x in (
    'مكرر|مكررا|مرارا|كرات|دايما|هميشه|همواره|مره بعد مره|كره بعد كره|'
    'كل يوم|كل حين|كل الاحيان|كل الايام|كل صباح|كل ليل|كل ليله|هر روز|هر صبح|'
    'هر شب|هر يوم|صباح مسا|صباحا مسا|الصباح المسا|بكور اصيل|البكور الاصيل|'
    'الليالي الايام|ليالي ايام|انا الليل|اطراف النهار').split('|'))
POINTING = set('هذه هذا تلك ذلك اين همين مذكوره المذكوره'.split())
SPEECH = set('قل فقل قال فقال قوله بقوله يقول ميفرمايد فرموده '
             'فرمودند'.split())
PERSIAN = set('از در كه را است اين شد شود بود براي هر تا چه مي باشد اند گشت '
              'نمود نمايد انچه بر با'.split())


def is_object(word):
    forms = {word, bare(word)}
    for x in list(forms):
        for p in ('ال', 'بال', 'لل', 'ب', 'ل'):
            if x.startswith(p) and len(x) - len(p) >= 3:
                forms.add(x[len(p):])
    return bool(forms & OBJECTS)


# --------------------------------------------------------------------- corpus
class Corpus:
    """All records as one array of word classes. Positions are global."""

    def __init__(self):
        self.words, self.cls = [''], {'': 0}
        self.A, self.S, self.E = array('I'), [0], []
        self.pin, self.fam, self.panel, self.split, self.lang = [], [], [], [], []

    def word_class(self, word):
        c = self.cls.get(word)
        if c is None:
            c = self.cls[word] = len(self.words)
            self.words.append(word)
        return c

    def add(self, pin, fam, panel, lang, split, ends, classes):
        self.pin.append(pin)
        self.fam.append(fam)
        self.panel.append(panel)
        self.lang.append(lang)
        self.split.append(split)
        self.E.append(ends)
        self.A.extend(classes)
        self.S.append(len(self.A))

    def finish(self):
        if self.A.itemsize != 4:
            sys.exit('This Python build has no four-byte array type')
        self.R, self.N = len(self.pin), len(self.A)
        self.B = self.A.tobytes()
        ids, self.sid = {'': 0}, []
        for w in self.words:
            self.sid.append(ids.setdefault(stem(w), len(ids)))
        self.scount = [0] * len(ids)
        for c, n in Counter(self.A).items():
            self.scount[self.sid[c]] += n
        self.base = [0]
        for r in range(self.R):
            blocks = (self.S[r + 1] - self.S[r] + BLOCK - 1) // BLOCK
            self.base.append(self.base[-1] + blocks + 1)

    def rec(self, p):
        return bisect_right(self.S, p) - 1

    def size(self, r, k):
        return self.E[r][k] - (self.E[r][k - 1] if k else 0)

    def par(self, p):
        """Paragraph slot (from 0) holding p, and its global start and end."""
        r = self.rec(p)
        ends, s = self.E[r], self.S[r]
        k = bisect_right(ends, p - s)
        return k, s + (ends[k - 1] if k else 0), s + ends[k]

    def where(self, p):
        k, start, _ = self.par(p)
        return self.pin[self.rec(p)], k + 1, p - start + 1

    def units(self, a, b):
        """Coordinates of [a, b) and how much lies past its first paragraph."""
        r = self.rec(a)
        k, _, end = self.par(a)
        k2 = self.par(b - 1)[0]
        pin, par, word = self.where(a)
        _, par2, word2 = self.where(b - 1)
        return {'pin': pin, 'par': par, 'word': word, 'par_end': par2,
                'word_end': word2, 'breaks': len(set(self.E[r][k:k2])),
                'words_first_unit': min(b, end) - a,
                'words_beyond': max(0, b - end)}

    def place(self, p):
        """Position in the paragraph, used to match comparison places."""
        _, start, end = self.par(p)
        if p - start <= 3:
            return 'start', p - start
        if end - p <= 3:
            return 'end', end - p
        return 'mid', 0

    def window(self, b):
        r = bisect_right(self.base, b) - 1
        if b < 0 or r >= self.R:
            return None
        k = b - self.base[r]
        if k >= self.base[r + 1] - self.base[r] - 1:
            return None
        return r, self.S[r] + BLOCK * k

    def is_persian(self, p, lo):
        return sum(self.words[c] in PERSIAN
                   for c in self.A[max(lo, p - 20):p]) >= 2


def load(raw, problems):
    meta = {}
    with open(raw / 'records.csv', encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            meta[row['pin']] = row
    C = Corpus()
    ids = {}
    with open(raw / 'forms-index.tsv', encoding='utf-8-sig', newline='\n') as f:
        for line in f:
            part = line.rstrip('\r\n').split('\t')
            if len(part) < 3:
                if line.strip():
                    problems.append('forms-index row: %r' % line[:60])
                continue
            try:
                ids[int(part[0])] = C.word_class(norm(part[2]))
            except ValueError:
                problems.append('forms-index id: %r' % line[:60])
    missing = 0
    with open(raw / 'records.tsv', encoding='utf-8-sig', newline='\n') as f:
        for line in f:
            t = line.split()
            if not t:
                continue
            try:
                pin, fam, lang, split, n = t[0], t[1], t[2], int(t[3]), int(t[4])
                ends = [int(x) for x in t[5:5 + n]]
                total = int(t[5 + n])
                tokens = [int(x) for x in t[6 + n:]]
            except (ValueError, IndexError):
                problems.append('records.tsv row cannot be read: %s' % t[0])
                continue
            if (len(ends) != n or len(tokens) != total
                    or (ends[-1] if ends else 0) != total
                    or any(b < a for a, b in zip(ends, ends[1:]))):
                problems.append('records.tsv counts disagree: %s' % pin)
                continue
            row = meta.get(pin)
            if row is None:
                problems.append('not in records.csv: %s' % pin)
                row = {}
            elif row.get('family') != fam:
                problems.append('family differs between files: %s' % pin)
            classes = []
            for x in tokens:
                c = ids.get(x)
                if c is None:
                    missing += 1
                    c = 0
                classes.append(c)
            C.add(pin, fam, row.get('panel') or pin[:2], lang, split, ends,
                  classes)
    if missing:
        problems.append('%d word ids are not in forms-index.tsv' % missing)
    C.finish()
    return C


def want(C, wanted, a, b):
    while a < b:
        k, _, end = C.par(a)
        wanted.setdefault(C.rec(a), set()).add(k)
        a = end


def read_forms(path, C, wanted):
    """Check every row against records.tsv and keep the wanted paragraphs."""
    index = {pin: r for r, pin in enumerate(C.pin)}
    text, bad, total, unknown = {}, set(), Counter(), 0
    with open(path, encoding='utf-8-sig', newline='\n') as f:
        for line in f:
            part = line.rstrip('\r\n').split('\t')
            tokens = [w for w in part[2:] if w]
            if not tokens:
                continue
            r = index.get(part[0])
            if r is None:
                unknown += 1
                continue
            total[r] += len(tokens)
            try:
                k = int(part[1]) - 1
            except ValueError:
                bad.add(r)
                continue
            if not 0 <= k < len(C.E[r]) or C.size(r, k) != len(tokens):
                bad.add(r)
            elif k in wanted.get(r, ()):
                text[r, k] = tokens
    for r in range(C.R):
        if total[r] != C.S[r + 1] - C.S[r]:
            bad.add(r)
    return text, bad, unknown


def written(C, text, bad, a, b):
    """Original forms, or the search spelling in brackets if not aligned."""
    out = []
    for p in range(a, b):
        r = C.rec(p)
        k, start, _ = C.par(p)
        row = None if r in bad else text.get((r, k))
        out.append(row[p - start] if row else '[%s]' % C.words[C.A[p]])
    return ' '.join(out)


# ------------------------------------------------------------------- commands
def marks(win, sequences):
    out = []
    for q in range(len(win)):
        for seq in sequences:
            if q + len(seq) <= len(win) and all(
                    win[q + t] == x or bare(win[q + t]) == x
                    for t, x in enumerate(seq)):
                out.append((q, q + len(seq)))
    return out


def read_cue(C, objects, code, i, s, e):
    """Interpret one reading verb. Paragraph breaks are ignored on purpose."""
    lo, hi = max(s, i - BACK), min(e, i + AHEAD)
    win = [C.words[c] for c in C.A[lo:hi]]
    v = i - lo
    end = v + 1
    repeat = code in (REPEAT, REPEAT_IT)
    persian = code in (READ_FA, RECITAL) or bare(win[v]).startswith('بخوان')
    if code in (RECITAL, REDO):
        helpers = LIGHT if code == RECITAL else REDO_NOUNS
        for q in range(v + 1, min(v + 4, len(win))):
            if win[q] in helpers:
                end = q + 1
                break
        else:
            return None
        repeat = code == REDO or bare(win[v]) == 'تكرار'

    def nearest(spans):
        spans = [(max(0, a - end, v - b), a, b) for a, b in spans]
        return min(spans)[1:] if spans else None

    found = []
    for q in range(len(win)):
        if q == v or (q < v and not persian):
            continue
        if objects[C.A[lo + q]]:
            found.append((q, q + 1))
        elif (win[q] in ('ما', 'بما', 'انچه') and q + 1 < len(win)
              and win[q + 1] in REVEALED):
            found.append((q, q + 2))
    with_pronoun = code in (READ_IT, REPEAT_IT)
    obj = None if with_pronoun else nearest(found)
    has_object = with_pronoun or obj is not None
    again = [x for x in marks(win, AGAIN) if x[0] >= v - BACK_MARK]
    if persian:
        again += [(q, q + 1) for q in range(max(0, v - 3), v)
                  if win[q] == 'باز']
    again = nearest(again)
    often = nearest([x for x in marks(win, OFTEN) if x[0] >= v - BACK_MARK])
    if code == MAY_READ:
        kind = 'loose' if has_object and again else None
    elif again:
        kind = 'again' if has_object else 'loose'
    elif not has_object:
        kind = None
    elif often:
        kind = 'often'
    else:
        kind = 'again' if repeat else 'plain'
    if kind is None:
        return None
    parts = [(v, end)]
    if obj:
        parts.append(obj)
    if again:
        parts.append(again)
    elif often:
        parts.append(often)
    a, b = min(x[0] for x in parts), max(x[1] for x in parts)
    return {'r': C.rec(i), 'i': i, 'cs': lo + a, 'cut': lo + b, 'kind': kind,
            'check': bare(win[v]) in NEEDS_HAMZA or win[v] in NEEDS_HAMZA,
            'pointing': any(w in POINTING for w in win[a:b]),
            'slack': b - end}


def lexicon(C):
    code, objects = bytearray(len(C.words)), bytearray(len(C.words))
    for c, w in enumerate(C.words):
        if w:
            for number, group in GROUPS:
                if w in group or bare(w) in group:
                    code[c] = number
                    break
            objects[c] = is_object(w)
    return code, objects


def detect(C):
    code, objects = lexicon(C)
    out = []
    for r in range(C.R):
        s, e = C.S[r], C.S[r + 1]
        for i in range(s, e):
            if code[C.A[i]]:
                cue = read_cue(C, objects, code[C.A[i]], i, s, e)
                if cue:
                    out.append(cue)
    return out


def thin(cues):
    """Keep one command within 15 words, the most explicit first."""
    order = {'again': 0, 'loose': 1, 'often': 2, 'plain': 3}
    keep, near = [], {}
    for c in sorted(cues, key=lambda c: (order[c['kind']], c['i'])):
        seen = near.setdefault(c['r'], [])
        if all(abs(c['i'] - x) >= 15 for x in seen):
            seen.append(c['i'])
            keep.append(c)
    return sorted(keep, key=lambda c: c['i'])


def digest(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def assign_units(C, cues, known):
    """Join commands sharing a family or eight words. One unit counts once."""
    parent = list(range(len(cues)))

    def root(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    first = {}
    for n, c in enumerate(cues):
        r = c['r']
        lo, hi = max(C.S[r], c['cs'] - 20), min(C.S[r + 1], c['cut'] + 20)
        keys = [('family', C.fam[r])]
        keys += [C.B[4 * i:4 * i + 32] for i in range(lo, hi - 7)]
        for k in keys:
            m = first.setdefault(k, n)
            if m != n:
                a, b = root(m), root(n)
                parent[max(a, b)] = min(a, b)
    members = {}
    for n in range(len(cues)):
        members.setdefault(root(n), []).append(cues[n])
    for group in members.values():
        if any(C.fam[c['r']] in known for c in group):
            part = 'known'
        elif any(C.split[c['r']] in DEV for c in group):
            part = 'dev'
        else:
            part = 'holdout'
        usable = [c for c in group if C.S[c['r'] + 1] - c['cut'] >= MIN_AFTER]
        rep = min(usable or group, key=lambda c: digest(c['id']))
        for c in group:
            c.update(unit=rep['id'], part=part, rep=c is rep,
                     unit_size=len(group))


# ---------------------------------------------------------------------- cases
def make_case(C, name, role, kind, r, cs, cut, **more):
    lo, hi = C.S[r], C.S[r + 1]
    case = {'id': name, 'role': role, 'kind': kind, 'r': r, 'fam': C.fam[r],
            'cs': cs, 'cut': cut, 'lo': lo, 'hi': hi, 'H': C.A, 'b': C.B,
            'real': True, 'persian': C.is_persian(cut, lo), 'after': hi - cut}
    case.update(more)
    return case


def add_controls(C, cue, near, pools, known):
    """Places like the command's, in the same record and in similar ones."""
    rng = random.Random('repeat|' + cue['id'])
    size = cue['cut'] - cue['cs']
    before = max(size, min(cue['cut'] - cue['lo'], 100))
    after = min(cue['after'], 100)
    kind, offset = C.place(cue['cut'])
    chosen = []

    def draw(r):
        s, e = C.S[r], C.S[r + 1]
        if e - s < before + after:
            return
        if kind == 'mid':
            p = rng.randrange(s + before, e - after + 1)
        else:
            k = rng.randrange(len(C.E[r]))
            end = s + C.E[r][k]
            start = end - C.size(r, k)
            p = start + offset if kind == 'start' else end - offset
            if not start <= p < end:
                return
        if p - s < before or e - p < after or C.place(p) != (kind, offset):
            return
        if C.is_persian(p, s) != cue['persian']:
            return
        if any(abs(p - q) < 60 for q in near.get(r, ())):
            return
        if any(abs(p - q) < 30 for q in chosen):
            return
        chosen.append(p)

    for _ in range(300):
        if len(chosen) >= CONTROLS // 2:
            break
        draw(cue['r'])
    inside = len(chosen)
    length = C.S[cue['r'] + 1] - C.S[cue['r']]
    pool = pools.get((C.panel[cue['r']], length.bit_length()), [])
    for _ in range(2000):
        if len(chosen) >= CONTROLS or not pool:
            break
        r = pool[rng.randrange(len(pool))]
        if C.fam[r] != cue['fam'] and C.fam[r] not in known:
            draw(r)
    return [make_case(C, '%s/c%d' % (cue['id'], n + 1), 'control', cue['kind'],
                      C.rec(p), p - size, p, part=cue['part'],
                      unit=cue['unit'], inside=n < inside)
            for n, p in enumerate(chosen)]


PLANT_TYPES = ('exact', 'edit15', 'edit35', 'shuffled', 'requote', 'topic')


def plants(C, known):
    """Invented cases with a known answer. They show what the search misses."""
    rng = random.Random('repeat|plants')
    pool = [r for r in range(C.R) if C.panel[r] in ('BH', 'BB')
            and C.S[r + 1] - C.S[r] >= 300 and C.fam[r] not in known]
    if len({C.fam[r] for r in pool}) < 2:
        return []
    command = [C.cls.get(w, 0) for w in 'اقرا هذه الايات مره اخري'.split()]
    out = []
    for kind in PLANT_TYPES:
        for n in range(PLANTS):
            host = pool[rng.randrange(len(pool))]
            source = host
            while C.fam[source] == C.fam[host]:
                source = pool[rng.randrange(len(pool))]
            h = rng.randrange(C.S[host] + 150, C.S[host + 1] - 100 + 1)
            q = rng.randrange(C.S[source] + 20, C.S[source + 1] - 80 + 1)
            passage = list(C.A[q:q + 60])
            lead = list(C.A[h - 150:h])
            if kind.startswith('edit'):
                rate, text = int(kind[4:]) / 100, []
                for w in passage:
                    if rng.random() >= rate:
                        text.append(w)
                        continue
                    change = rng.randrange(3)
                    other = C.A[rng.randrange(C.N)]
                    if change == 1:
                        text.append(other)
                    elif change == 2:
                        text += [w, other]
            elif kind == 'shuffled':
                pieces = [passage[k:k + 4] for k in range(0, 60, 4)]
                rng.shuffle(pieces)
                text = [w for piece in pieces for w in piece]
            else:
                text = passage
            if kind == 'requote':
                lead += passage[:30]
            elif kind == 'topic':
                lead += rng.sample(passage, 30)
            H = array('I', lead + command + text + list(C.A[h:h + 100]))
            cs = len(lead)
            cut = cs + len(command)
            out.append({'id': 'plant/%s/%d' % (kind, n + 1), 'role': 'plant',
                        'kind': kind, 'r': host, 'fam': C.fam[host], 'cs': cs,
                        'cut': cut, 'lo': 0, 'hi': len(H), 'H': H,
                        'b': H.tobytes(), 'real': False, 'persian': None,
                        'after': len(H) - cut, 'part': 'plant',
                        'truth': (source, q)})
    return out


# ------------------------------------------------------------ literal wording
def key(case, i):
    return case['b'][4 * i:4 * (i + SEED)]


def scan(C, cases):
    """Every place in the collection of every five-word run we ask about."""
    hits = {}
    for c in cases:
        for a, b in ((max(c['lo'], c['cs'] - BEFORE), c['cs']),
                     (c['cut'], min(c['hi'], c['cut'] + AFTER))):
            for i in range(a, b - SEED + 1):
                if 0 not in c['H'][i:i + SEED]:
                    hits[key(c, i)] = None
    B, width = C.B, 4 * SEED
    for r in range(C.R):
        for i in range(C.S[r], C.S[r + 1] - SEED + 1):
            k = B[4 * i:4 * i + width]
            if k in hits:
                v = hits[k]
                if v is None:
                    hits[k] = [i]
                elif len(v) <= MAX_PLACES:
                    v.append(i)
    return hits


def places(C, hits, case, i):
    """Places of the run at i, and whether it is too common to locate text."""
    v = hits.get(key(case, i))
    if not v:
        return (), False
    if len(v) > MAX_PLACES:
        return (), True
    if len(v) > MAX_FAMILIES:
        families = {C.fam[C.rec(p)] for p in v}
        families.discard(case['fam'])
        if len(families) > MAX_FAMILIES:
            return (), True
    return v, False


GAPS = ((1, 1), (0, 1), (1, 0), (1, 2), (2, 1), (2, 2), (0, 2), (2, 0))


def extend(H, i, A, p, hlo, hhi, slo, shi):
    """Grow a match, passing up to two differing words if three then agree."""
    hs, ss, he, se, n = i, p, i + SEED, p + SEED, SEED
    while True:
        if he < hhi and se < shi and H[he] == A[se] != 0:
            he, se, n = he + 1, se + 1, n + 1
            continue
        for a, b in GAPS:
            if he + a + 3 <= hhi and se + b + 3 <= shi and all(
                    H[he + a + t] == A[se + b + t] != 0 for t in range(3)):
                he, se = he + a, se + b
                break
        else:
            break
    while True:
        if hs > hlo and ss > slo and H[hs - 1] == A[ss - 1] != 0:
            hs, ss, n = hs - 1, ss - 1, n + 1
            continue
        for a, b in GAPS:
            if hs - a - 3 >= hlo and ss - b - 3 >= slo and all(
                    H[hs - a - 1 - t] == A[ss - b - 1 - t] != 0
                    for t in range(3)):
                hs, ss = hs - a, ss - b
                break
        else:
            break
    return {'hs': hs, 'he': he, 'ss': ss, 'se': se, 'n': n}


def trace(C, hits, case, first, last, limit):
    """Shared runs with a seed in [first, last). The host is read to limit."""
    runs, by = [], {}
    for i in range(first, min(last, limit) - SEED + 1):
        found, _ = places(C, hits, case, i)
        records = [C.rec(p) for p in found]
        counts = Counter(records)
        for p, r in zip(found, records):
            slo, shi = C.S[r], C.S[r + 1]
            if r == case['r']:
                shi = min(i, case['cs'])        # only text before the command
                if not case['real'] or p + SEED > shi:
                    continue
            for x in by.get(r, ()):
                if x['hs'] <= i < x['he'] and x['ss'] <= p < x['se']:
                    x['times'] = min(x['times'], counts[r])
                    break
            else:
                x = extend(case['H'], i, C.A, p, case['lo'], limit, slo, shi)
                x.update(r=r, times=counts[r])
                by.setdefault(r, []).append(x)
                runs.append(x)
    return runs


# ------------------------------------------------- rare words, a second search
def choose_stems(C, cases):
    """Rare stems on each side. Counts leave out the host record entirely."""
    last, own = None, Counter()
    for c in sorted(cases, key=lambda c: (c['r'], c['id'])):
        if c['r'] != last:
            last = c['r']
            own = Counter(C.sid[x] for x in C.A[C.S[last]:C.S[last + 1]])
        for name, a, b in (
                ('pre_stems', max(c['lo'], c['cs'] - 60), c['cut']),
                ('suf_stems', c['cut'], min(c['hi'], c['cut'] + 60))):
            seen = {}
            for x in c['H'][a:b]:
                s = C.sid[x]
                if s:
                    n = max(1, C.scount[s] - own[s])
                    if n <= RARE:
                        seen[s] = n
            pick = sorted(seen, key=lambda s: (seen[s], s))[:15]
            c[name] = [(s, math.log(C.N / seen[s])) for s in pick]


def postings(C, cases):
    post = {}
    for c in cases:
        for s, _ in c['pre_stems'] + c['suf_stems']:
            if s not in post:
                post[s] = array('I')
    look = [post.get(s) for s in C.sid]
    for r in range(C.R):
        s, base = C.S[r], C.base[r]
        for n in range(s, C.S[r + 1]):
            p = look[C.A[n]]
            if p is not None:
                b = base + (n - s) // BLOCK
                if not p or p[-1] != b:
                    p.append(b)
    return post


def windows(C, post, case, stems, limit, drop, here):
    """Best 60-word windows by rare stems, without the host's own copies."""
    score = {}
    for s, w in stems:
        seen = set()
        for b in post.get(s, ()):
            seen.add(b)
            seen.add(b - 1)
        for b in seen:
            score[b] = score.get(b, 0.0) + w
    out = []
    for b, _ in sorted(score.items(), key=lambda x: (-x[1], x[0])):
        got = C.window(b)
        if got is None:
            continue
        r, p = got
        if r == case['r']:
            if not here or not case['real'] or p + 2 * BLOCK > case['cs']:
                continue
        elif C.fam[r] == case['fam'] or r in drop:
            continue
        if any(r == r2 and abs(p - p2) < 2 * BLOCK for r2, p2 in out):
            continue
        out.append((r, p))
        if len(out) == limit:
            break
    return out


def ordered_share(C, case, found):
    """Largest share, by rarity, of the next 60 words kept in order elsewhere."""
    a = []
    for x in case['H'][case['cut']:min(case['hi'], case['cut'] + 60)]:
        s = C.sid[x]
        if s and C.scount[s] <= COMMON:
            a.append((s, math.log(C.N / max(1, C.scount[s]))))
    total = sum(w for _, w in a)
    if len(a) < 10 or total <= 0:
        return None
    ours = {s for s, _ in a}
    best = (0.0, None, None)
    for r, p in found:
        hi = min(C.S[r + 1], p + 90)
        if r == case['r']:
            hi = min(hi, case['cs'])
        b = [C.sid[x] for x in C.A[max(C.S[r], p - 15):hi]]
        b = [t for t in b if t in ours]
        prev = [(0.0, 0)] * (len(b) + 1)
        for s, w in a:
            row = [(0.0, 0)]
            for j, t in enumerate(b):
                cell = max(prev[j + 1], row[j])
                if s == t:
                    cell = max(cell, (prev[j][0] + w, prev[j][1] + 1))
                row.append(cell)
            prev = row
        weight, count = prev[-1]
        if count >= 5 and weight / total > best[0]:
            best = (weight / total, r, p)
    return best


# ------------------------------------------- name the place, then look onwards
def predict(C, hits, post, case):
    """Shortlist of places using only words up to the end of the command."""
    cs, cut, lo = case['cs'], case['cut'], case['lo']
    runs = trace(C, hits, case, max(lo, cs - BEFORE), cs, cut)
    copies = {x['r'] for x in runs if x['he'] > cs + 2 and x['r'] != case['r']}
    runs = [x for x in runs if x['r'] not in copies and x['he'] <= cs + 2
            and (x['r'] == case['r'] or C.fam[x['r']] != case['fam'])]
    case['pre'], case['copies'] = runs, copies
    names = []
    for x in sorted((x for x in runs if x['n'] >= 8),
                    key=lambda x: (-x['n'], -x['he'], x['ss']))[:3]:
        names.append(('shared_start', x['r'], x['ss']))
        names.append(('shared_end', x['r'], min(x['se'], C.S[x['r'] + 1] - 1)))
    if case['real']:
        r = case['r']
        for i in range(cs - 1, max(lo, cs - 200) - 1, -1):
            if bare(C.words[C.A[i]]) in SPEECH and i + 1 < cs:
                names.append(('after_speech_word', r, i + 1))
                break
        start = C.par(cs)[1]
        if cs - start >= 5:
            names.append(('this_paragraph', r, start))
        for route in ('paragraph_before', 'two_paragraphs_before'):
            if start > lo:
                start = C.par(start - 1)[1]
                names.append((route, r, start))
        if cs - lo >= 5:
            names.append(('record_start', r, lo))
    for r, p in windows(C, post, case, case['pre_stems'], 2, copies, False):
        names.append(('rare_words', r, min(p + BLOCK, C.S[r + 1] - 1)))
    seen = set()
    case['names'] = [x for x in names
                     if not (x[1:] in seen or seen.add(x[1:]))]


def named(case, run, exact=True):
    if not run:
        return []
    return [route for route, r, p in case['names'] if r == run['r']
            and (not exact or abs(p - run['ss']) <= PRECISE)]


def follow(C, hits, post, case):
    """Look at what follows. Runs only after all shortlists are on disk."""
    cs, cut, hi = case['cs'], case['cut'], case['hi']
    runs = trace(C, hits, case, cut, cut + AFTER, hi)
    copies = case['copies'] | {x['r'] for x in runs if x['hs'] < cut - 2
                               and x['r'] != case['r']}
    literal = parallel = None
    for x in sorted(runs, key=lambda x: (-x['n'], x['hs'], x['ss'])):
        x['lead'] = max(x['hs'], cut) - cut
        if x['r'] in copies or x['hs'] < cut - 2:
            x['type'] = 'copy'
        elif x['r'] != case['r'] and C.fam[x['r']] == case['fam']:
            x['type'] = 'same_family'
        elif x['r'] == case['r'] and x['times'] > REFRAIN:
            x['type'] = 'refrain'
        elif any(q['r'] == x['r'] and -2 <= x['ss'] - q['se'] <= PARALLEL_GAP
                 and x['hs'] - q['he'] <= PARALLEL_GAP + cut - cs
                 for q in case['pre']):
            x['type'] = 'parallel'
        else:
            x['type'] = 'here' if x['r'] == case['r'] else 'elsewhere'
        if x['n'] >= LITERAL and x['lead'] <= LEAD:
            if x['type'] in ('here', 'elsewhere'):
                literal = literal or x
            elif x['type'] == 'parallel':
                parallel = parallel or x
    covered = set()
    stop = min(hi, cut + 30)
    for i in range(cut, stop - SEED + 1):
        if places(C, hits, case, i)[1]:
            covered.update(range(i, i + SEED))
    found = windows(C, post, case, case['suf_stems'], 5, copies, True)
    case.update(runs=runs, copies=copies, literal=literal, parallel=parallel,
                formula=len(covered) / max(1, stop - cut),
                near=ordered_share(C, case, found))
    case['second'] = bool(literal) and any(
        r == literal['r'] and abs(p - literal['ss']) <= 2 * BLOCK
        for r, p in found)


def label(case, limit):
    if case['after'] < MIN_AFTER:
        return 'NO_TEXT'
    if case['literal']:
        here = case['literal']['r'] == case['r']
        return 'LITERAL_HERE' if here else 'LITERAL_ELSEWHERE'
    if case['parallel']:
        return 'PARALLEL'
    if case['formula'] >= 0.5:
        return 'GENERIC'
    if limit is not None and case['near'] and case['near'][0] > limit:
        return 'NEAR'
    return 'NOT_FOUND'


# ---------------------------------------------------------------------- tests
def convolve(a, b):
    out = [0.0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out


def exchange(sets):
    """Exact upper tail if the command could be any member of its own set."""
    n, hits = len(sets), sum(x for x, _ in sets)
    result = {'units': n, 'command_hits': hits,
              'expected_from_sets': None, 'control_rate': None, 'p': None,
              'verdict': 'NO_DATA'}
    if n:
        result['control_rate'] = sum(sum(xs) / len(xs) for _, xs in sets) / n
    if n < MIN_UNITS:
        return result
    dist, expected = [1.0], 0.0
    for x, xs in sets:
        p = (x + sum(xs)) / (1 + len(xs))
        expected += p
        dist = convolve(dist, [1 - p, p])
    result['expected_from_sets'] = expected
    result['p'] = min(1.0, sum(dist[hits:]))
    result['verdict'] = 'SHOWN' if result['p'] < ALPHA else 'NOT_SHOWN'
    return result


def stratified(rows):
    """Exact comparison of 'again' with ordinary commands within strata."""
    strata = {}
    for stratum, is_again, flag in rows:
        strata.setdefault(stratum, []).append((is_again, flag))
    dist, obs, n1, n2, x2 = [1.0], 0, 0, 0, 0
    for _, group in sorted(strata.items()):
        a = [f for g, f in group if g]
        b = [f for g, f in group if not g]
        if not a or not b:
            continue
        m, total = sum(a) + sum(b), len(a) + len(b)
        dist = convolve(dist, [
            math.comb(len(a), x) * math.comb(len(b), m - x)
            / math.comb(total, m) if m - x >= 0 else 0.0
            for x in range(len(a) + 1)])
        obs, n1, n2, x2 = obs + sum(a), n1 + len(a), n2 + len(b), x2 + sum(b)
    result = {'again_units': n1, 'again_literal': obs, 'plain_units': n2,
              'plain_literal': x2, 'p': None, 'verdict': 'NO_DATA'}
    if min(n1, n2) >= MIN_UNITS:
        result['p'] = min(1.0, sum(dist[obs:]))
        result['verdict'] = 'SHOWN' if result['p'] < ALPHA else 'NOT_SHOWN'
    return result


def is_literal(c):
    return int(bool(c['literal']))


def is_named(c):
    return int(bool(named(c, c['literal'])))


def assess(C, part, cues, controls):
    reps = [c for c in cues if c['part'] == part and c['rep']]
    again = [c for c in reps if c['kind'] == 'again']
    ready = [c for c in again if c['after'] >= MIN_AFTER]
    full = [c for c in ready if len(controls.get(c['id'], ())) >= MIN_CONTROLS]

    def sets(flag, subset=full, inside=False):
        out = []
        for c in subset:
            xs = [flag(x) for x in controls[c['id']]
                  if x['inside'] or not inside]
            if len(xs) >= (2 if inside else MIN_CONTROLS):
                out.append((flag(c), xs))
        return out

    def crossing(cases):
        runs = [(C.units(max(c['cut'], c['literal']['hs']), c['literal']['he']),
                 C.units(c['literal']['ss'], c['literal']['se']))
                for c in cases if c['literal']]
        return {'literal': len(runs),
                'cross_a_break_in_host': sum(h['breaks'] > 0 for h, _ in runs),
                'cross_a_break_in_source': sum(s['breaks'] > 0 for _, s in runs),
                'words_beyond_first_unit_host': sum(h['words_beyond']
                                                    for h, _ in runs),
                'words_beyond_first_unit_source': sum(s['words_beyond']
                                                      for _, s in runs)}

    everyone = [x for c in ready for x in controls.get(c['id'], ())]
    t1, t3 = exchange(sets(is_literal)), exchange(sets(is_named))
    t2 = stratified([((C.panel[c['r']], c['persian']), c['kind'] == 'again',
                      is_literal(c)) for c in reps
                     if c['kind'] in ('again', 'plain')
                     and c['after'] >= MIN_AFTER])
    literal = sum(map(is_literal, full))
    if t3['verdict'] == 'NO_DATA':
        answer = 'NO_DATA'
    elif t3['verdict'] == 'SHOWN':
        answer = ('NAMED_IN_ADVANCE' if 2 * t3['command_hits'] >= literal
                  else 'BETTER_THAN_CONTROLS_BUT_NOT_PRECISE')
    elif t1['verdict'] == 'SHOWN':
        answer = 'KNOWN_TEXT_FOLLOWS_BUT_IS_NOT_NAMED'
    else:
        answer = 'NOT_SHOWN'
    away = [c for c in ready
            if c['literal'] and c['literal']['r'] != c['r']]
    pairs = [(a, b) for a in ready for b in away if a is not b]
    wide = lambda c: int(bool(named(c, c['literal'] or c['parallel'])))
    return {
        'answer': answer,
        'units': dict(sorted(Counter(c['kind'] for c in reps).items())),
        'again_units_without_following_text': len(again) - len(ready),
        'again_units_with_too_few_controls': len(ready) - len(full),
        'labels': {kind: dict(sorted(Counter(
            c['label'] for c in reps if c['kind'] == kind).items()))
            for kind in ('again', 'loose', 'often', 'plain')},
        'labels_controls': dict(sorted(Counter(
            c['label'] for c in everyone).items())),
        'T1_known_text_follows': t1,
        'T2_more_than_after_ordinary_reading_commands': t2,
        'T3_place_named_before_looking': t3,
        'named_by_route': dict(sorted(Counter(
            route for c in ready for route in named(c, c['literal'])).items())),
        'described_only': {
            'T3_right_record_any_place': exchange(sets(
                lambda c: int(bool(named(c, c['literal'], False))))),
            'T3_counting_parallels': exchange(sets(wide)),
            'T1_controls_in_same_record': exchange(sets(is_literal, full, True)),
            'T3_controls_in_same_record': exchange(sets(is_named, full, True)),
            'T3_command_ends_within_6_words': exchange(sets(
                is_named, [c for c in full if c['slack'] <= 6])),
            'shortlist_length': {
                'commands': sum(len(c['names']) for c in ready)
                / max(1, len(ready)),
                'controls': sum(len(c['names']) for c in everyone)
                / max(1, len(everyone))},
            'shortlists_of_other_commands': {
                'pairs': len(pairs),
                'right': sum(bool([1 for route, r, p in a['names']
                                   if r == b['literal']['r'] and abs(
                                       p - b['literal']['ss']) <= PRECISE])
                             for a, b in pairs)},
            'second_search_agrees': sum(c['second'] for c in ready),
            'next_unit_commands': crossing(ready),
            'next_unit_controls': crossing(everyone)}}


def assess_plants(cases):
    out = {}
    for kind in PLANT_TYPES:
        group = [c for c in cases if c['kind'] == kind]
        right = []
        for c in group:
            x, (r, q) = c['literal'], c['truth']
            right.append(bool(x) and x['r'] == r and abs(x['ss'] - q) <= 15)
        out[kind] = {
            'cases': len(group),
            'called_literal': sum(bool(c['literal']) for c in group),
            'literal_at_right_place': sum(right),
            'called_near': sum(c['label'] == 'NEAR' for c in group),
            'place_named_beforehand': sum(any(
                r == c['truth'][0] and abs(p - c['truth'][1]) <= PRECISE
                for _, r, p in c['names']) for c in group)}
    return out


# --------------------------------------------------------- the known example
def known_example(C, found, cues):
    """Compare the two named works directly, without any command or formula rule."""
    def records(name):
        return [r for r in range(C.R) if name in (C.pin[r], C.fam[r])]

    hosts, sources = records(KNOWN_HOST), records(KNOWN_SOURCE)
    rows = []
    for r2 in sources:
        index = {}
        for i in range(C.S[r2], C.S[r2 + 1] - SEED + 1):
            if 0 not in C.A[i:i + SEED]:
                index.setdefault(C.B[4 * i:4 * (i + SEED)], []).append(i)
        for r1 in hosts:
            runs = []
            for i in range(C.S[r1], C.S[r1 + 1] - SEED + 1):
                for p in index.get(C.B[4 * i:4 * (i + SEED)], ()):
                    if not any(x['hs'] <= i < x['he'] and x['ss'] <= p < x['se']
                               for x in runs):
                        runs.append(extend(C.A, i, C.A, p, C.S[r1],
                                           C.S[r1 + 1], C.S[r2], C.S[r2 + 1]))
            for x in runs:
                row = {'matched': x['n']}
                for side, a, b in (('host_', x['hs'], x['he']),
                                   ('source_', x['ss'], x['se'])):
                    for k, v in C.units(a, b).items():
                        row[side + k] = v
                rows.append(row)
    rows.sort(key=lambda x: (-x['matched'], x['host_pin'], x['host_par'],
                             x['host_word'], x['source_par'], x['source_word']))
    fits = [x for x in rows if x['matched'] >= LITERAL
            and x['host_par'] <= KNOWN_HOST_PAR <= x['host_par_end']
            and x['source_par_end'] >= KNOWN_SOURCE_PAR]
    later = [x for x in rows if x['matched'] >= LITERAL
             and x['host_par'] > KNOWN_HOST_PAR
             and x['source_par_end'] >= KNOWN_SOURCE_PAR]
    code, objects = lexicon(C)
    seen = []
    for r in hosts:
        if len(C.E[r]) < KNOWN_HOST_PAR:
            continue
        k = KNOWN_HOST_PAR - 1
        end = C.S[r] + C.E[r][k]
        start = end - C.size(r, k)
        win = [C.words[c] for c in C.A[start:end]]
        for n, c in enumerate(C.A[start:end]):
            if code[c] or objects[c]:
                seen.append({'pin': C.pin[r], 'word': n + 1,
                             'search_spelling': C.words[c],
                             'as': 'reading verb' if code[c] else 'object'})
        for name, group in (('again', AGAIN), ('often', OFTEN)):
            for a, b in marks(win, group):
                seen.append({'pin': C.pin[r], 'word': a + 1, 'as': name,
                             'search_spelling': ' '.join(win[a:b])})

    def inside(c):
        return c['r'] in hosts and KNOWN_HOST_PAR in (
            C.where(c['cs'])[1], C.where(c['cut'] - 1)[1])

    commands = []
    for c in cues:
        if inside(c) and 'label' in c:
            x = c['literal'] or c['parallel']
            commands.append({
                'id': c['id'], 'kind': c['kind'], 'label': c['label'],
                'source': C.units(x['ss'], x['se']) if x else None,
                'source_is_expected_work': bool(x) and x['r'] in sources,
                'named_beforehand_by': named(c, x),
                'expected_work_on_shortlist': any(
                    r in sources for _, r, _ in c['names'])})
    summary = {
        'host_records': [C.pin[r] for r in hosts],
        'source_records': [C.pin[r] for r in sources],
        'candidates_in_paragraph_before_checks': sum(map(inside, found)),
        'commands_in_paragraph': commands,
        'list_words_in_paragraph': seen,
        'shared_runs': len(rows),
        'runs_from_paragraph_%d_to_%d_or_later' % (
            KNOWN_HOST_PAR, KNOWN_SOURCE_PAR): fits,
        'runs_after_that_paragraph': later,
        'command_found': any(c['kind'] == 'again' for c in commands),
        'reuse_found': bool(fits or later),
        'command_led_to_expected_work': any(
            c['kind'] == 'again' and c['source_is_expected_work']
            for c in commands)}
    return summary, rows


# --------------------------------------------------------------------- output
def write_csv(path, rows, fields=None, delimiter=','):
    fields = fields or sorted({k for row in rows for k in row})
    with open(path, 'w', encoding='utf-8', newline='') as f:
        out = csv.DictWriter(f, fields, restval='', delimiter=delimiter,
                             lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def write_json(path, value):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(value, f, ensure_ascii=False, indent=1)
        f.write('\n')


SPAN = ('pin', 'par', 'word', 'par_end', 'word_end', 'breaks',
        'words_first_unit', 'words_beyond')
ROW = (['id', 'role', 'kind', 'part', 'unit', 'unit_size', 'rep', 'inside',
        'pin', 'family', 'panel', 'lang', 'split', 'persian', 'command_par',
        'command_word', 'next_par', 'next_word', 'words_after', 'next_record',
        'pointing', 'slack', 'command', 'label', 'named_exactly', 'named_record',
        'matched', 'lead', 'starts_in_unit']
       + ['host_' + k for k in SPAN] + ['source_' + k for k in SPAN]
       + ['source_ends_first', 'host_ends_first', 'then_matched', 'then_pin',
          'then_par', 'then_word', 'second_search_agrees', 'copies',
          'formula_share', 'near_share', 'near_pin', 'near_par', 'near_word'])


def describe(C, c, command=''):
    r = c['r']
    pin, par, word = C.where(c['cs'])
    row = {k: c[k] for k in ('id', 'role', 'kind', 'part', 'unit', 'unit_size',
                             'rep', 'inside', 'pointing', 'slack', 'persian',
                             'label') if k in c}
    row.update(pin=pin, family=C.fam[r], panel=C.panel[r], lang=C.lang[r],
               split=C.split[r], command_par=par, command_word=word,
               words_after=c['after'], command=command, copies=len(c['copies']),
               formula_share=round(c['formula'], 3))
    if c['after']:
        row['next_par'], row['next_word'] = C.where(c['cut'])[1:]
    if c['after'] < MIN_AFTER and r + 1 < C.R:
        row['next_record'] = C.pin[r + 1]      # a lead only, never counted
    x = c['literal'] or c['parallel']
    if x:
        a = max(x['hs'], c['cut'])
        host, source = C.units(a, x['he']), C.units(x['ss'], x['se'])
        row.update({'host_' + k: v for k, v in host.items()})
        row.update({'source_' + k: v for k, v in source.items()})
        row.update(
            matched=x['n'], lead=x['lead'],
            starts_in_unit=host['par'] - C.where(c['cut'] - 1)[1],
            named_exactly=' '.join(named(c, x)),
            named_record=' '.join(named(c, x, False)),
            second_search_agrees=c['second'],
            source_ends_first=(C.S[x['r'] + 1] - x['se'] <= 2
                               and c['hi'] - x['he'] > 2),
            host_ends_first=(c['hi'] - x['he'] <= 2
                             and C.S[x['r'] + 1] - x['se'] > 2))
        onward = [y for y in c['runs'] if y is not x and y['type'] != 'copy'
                  and x['he'] - 2 <= y['hs'] <= x['he'] + 10]
        if onward:
            y = max(onward, key=lambda y: (y['n'], -y['ss']))
            row['then_matched'] = y['n']
            row['then_pin'], row['then_par'], row['then_word'] = C.where(y['ss'])
    if c['near']:
        row['near_share'] = round(c['near'][0], 3)
        if c['near'][1] is not None:
            (row['near_pin'], row['near_par'],
             row['near_word']) = C.where(c['near'][2])
    return row


def run_rows(C, cases):
    out = []
    for c in cases:
        for x in sorted(c['runs'], key=lambda x: (x['hs'], x['ss'])):
            if x['n'] < 8:
                continue
            row = {'id': c['id'], 'type': x['type'], 'matched': x['n'],
                   'lead': x['lead'], 'places_in_source_record': x['times']}
            for side, a, b in (('host_', x['hs'], x['he']),
                               ('source_', x['ss'], x['se'])):
                row.update({side + k: v for k, v in C.units(a, b).items()})
            out.append(row)
    return out


RUN = (['id', 'type', 'matched', 'lead', 'places_in_source_record']
       + ['host_' + k for k in SPAN] + ['source_' + k for k in SPAN])


# ------------------------------------------------------------------ self-check
def selftest():
    """A small invented case worked out by hand. Failures are reported."""
    failed = []

    def check(name, got, expected):
        if got != expected:
            failed.append('%s: got %r, expected %r' % (name, got, expected))

    check('read', norm('اقْرَأْ'), 'اقرا')
    check('again', [norm('مرّةً'), norm('أُخْرىٰ')], ['مره', 'اخري'])
    check('hamza', [late_hamza('اقرء'), late_hamza('أقرّ')], [True, False])
    check('exact tail', exchange([(1, [0, 0, 0])] * 8)['p'], 0.25 ** 8)
    C = Corpus()
    shared = ['v%d' % n for n in range(20)]
    command = 'اقرأ هذه الآيات مرة أخرى'.split()
    texts = (
        (['a%d' % n for n in range(30)] + command + shared
         + ['z%d' % n for n in range(5)], [35, 60]),
        (['b%d' % n for n in range(10)] + shared
         + ['c%d' % n for n in range(10)], [22, 22, 40]),
        (['m%d' % n for n in range(40)], [40]))
    for n, (words, ends) in enumerate(texts):
        C.add('T%d' % n, 'T%d' % n, 'BH', 'ar', 0, ends,
              [C.word_class(norm(w)) for w in words])
    C.finish()
    cues = detect(C)
    check('commands', [(c['kind'], c['cs'], c['cut']) for c in cues],
          [('again', 30, 35)])
    if not failed:
        case = make_case(C, 't', 'cue', 'again', 0, 30, 35)
        hits = scan(C, [case])
        choose_stems(C, [case])
        post = postings(C, [case])
        predict(C, hits, post, case)
        follow(C, hits, post, case)
        check('label', label(case, None), 'LITERAL_ELSEWHERE')
        if case['literal']:
            x = case['literal']
            check('matched and lead', (x['n'], x['lead']), (20, 0))
            check('host', [C.units(x['hs'], x['he'])[k] for k in SPAN],
                  ['T0', 2, 1, 2, 20, 0, 20, 0])
            check('source', [C.units(x['ss'], x['se'])[k] for k in SPAN],
                  ['T1', 1, 11, 3, 8, 1, 12, 8])
    return failed


# ----------------------------------------------------------------------- main
def main():
    if len(sys.argv) != 3:
        sys.exit('usage: python3 -B repeat.py RAW OUT')
    raw, out = Path(sys.argv[1]), Path(sys.argv[2])
    if any((out / name).exists() for name in
           ('summary.json', 'predictions.csv', 'known', 'dev', 'holdout')):
        sys.exit('OUT already holds results. Choose an empty folder.')
    failed, problems = selftest(), []
    C = load(raw, problems)
    if not C.N:
        sys.exit('No tokens could be read from records.tsv')
    out.mkdir(parents=True, exist_ok=True)

    # 1. Find the commands. Written hamza separates 'read' from 'acknowledge'.
    found, wanted = detect(C), {}
    for c in found:
        if c['check']:
            want(C, wanted, c['i'], c['i'] + 1)
    text, bad, unknown = read_forms(raw / 'forms.tsv', C, wanted)
    kept, hamza = [], Counter()
    for c in found:
        if c['check']:
            k, start, _ = C.par(c['i'])
            row = None if c['r'] in bad else text.get((c['r'], k))
            verdict = ('not checked' if row is None else 'read'
                       if late_hamza(row[c['i'] - start]) else 'acknowledge')
            hamza[verdict] += 1
            if verdict != 'read':
                continue
        kept.append(c)
    marked = thin(kept)
    known = {C.fam[r] for r in range(C.R)
             if {C.pin[r], C.fam[r]} & {KNOWN_HOST, KNOWN_SOURCE}}
    for c in marked:
        c['id'] = '%s:%d' % (C.pin[c['r']], c['i'] - C.S[c['r']] + 1)
    chosen = []
    for kind in ('again', 'loose', 'often', 'plain'):
        group = [c for c in marked if c['kind'] == kind]
        assign_units(C, group, known)
        if kind in ('often', 'plain'):
            # Sample these, but always trace the commands of the known works.
            sample = sorted((c for c in group
                             if c['rep'] and c['part'] != 'known'),
                            key=lambda c: digest(c['id']))[:CAP]
            group = [c for c in group if C.fam[c['r']] in known] + sample
        chosen += group
    cues = [make_case(C, c['id'], 'cue', c['kind'], c['r'], c['cs'], c['cut'],
                      **{k: c[k] for k in ('unit', 'unit_size', 'rep', 'part',
                                           'pointing', 'slack')})
            for c in chosen]

    # 2. Comparison places and invented cases.
    near, pools, controls = {}, {}, {}
    for c in marked:
        near.setdefault(c['r'], []).append(c['cut'])
    for r in range(C.R):
        length = C.S[r + 1] - C.S[r]
        pools.setdefault((C.panel[r], length.bit_length()), []).append(r)
    for c in cues:
        if (c['kind'] == 'again' and c['rep'] and c['part'] != 'known'
                and c['after'] >= MIN_AFTER):
            controls[c['id']] = add_controls(C, c, near, pools, known)
    planted = plants(C, known)
    cases = cues + [x for c in cues for x in controls.get(c['id'], ())] + planted

    # 3. Name places from the words up to each command. Save before looking on.
    hits = scan(C, cases)
    choose_stems(C, cases)
    post = postings(C, cases)
    rows = []
    for c in cases:
        predict(C, hits, post, c)
        for n, (route, r, p) in enumerate(c['names']):
            pin, par, word = C.where(p)
            rows.append({'id': c['id'], 'rank': n + 1, 'route': route,
                         'pin': pin, 'par': par, 'word': word})
    write_csv(out / 'predictions.csv', rows,
              ['id', 'rank', 'route', 'pin', 'par', 'word'])
    frozen = hashlib.sha256((out / 'predictions.csv').read_bytes()).hexdigest()

    # 4. Look at what follows. The near-wording limit comes from dev controls.
    for c in cases:
        follow(C, hits, post, c)
    shares = sorted(c['near'][0] for c in cases
                    if c['role'] == 'control' and c['part'] == 'dev'
                    and c['near'] and label(c, None) == 'NOT_FOUND')
    limit = shares[math.ceil(0.99 * len(shares)) - 1] if len(shares) >= 100 else None
    for c in cases:
        c['label'] = label(c, limit)

    # 5. Original spellings for the commands and the reading packets.
    wanted, packets = {}, {}
    for c in cues:
        want(C, wanted, c['cs'], c['cut'])
    for part in ('known', 'dev', 'holdout'):
        items = []
        for c in cues:
            if c['part'] == part and c['kind'] == 'again' and c['rep']:
                items += [c] + controls.get(c['id'], [])[:1]
        items.sort(key=lambda c: digest('reading|' + c['id']))
        packets[part] = items
        for c in items:
            want(C, wanted, max(c['lo'], c['cut'] - 60),
                 min(c['hi'], c['cut'] + 40))
    text, bad, _ = read_forms(raw / 'forms.tsv', C, wanted)

    # 6. Results. The holdout has a folder of its own.
    for part in ('known', 'dev', 'holdout'):
        folder = out / part
        folder.mkdir()
        mine = [c for c in cues if c['part'] == part]
        write_csv(folder / 'commands.csv', [
            describe(C, c, written(C, text, bad, c['cs'], c['cut']))
            for c in mine], ROW)
        write_csv(folder / 'runs.csv', run_rows(
            C, [c for c in mine if c['kind'] in ('again', 'loose')]), RUN)
        before, after, answers = [], [], []
        for n, c in enumerate(packets[part]):
            before.append({'item': n + 1, 'text': written(
                C, text, bad, max(c['lo'], c['cut'] - 60), c['cut'])})
            after.append({'item': n + 1, 'text': written(
                C, text, bad, c['cut'], min(c['hi'], c['cut'] + 40))})
            answers.append({'item': n + 1, 'id': c['id'], 'role': c['role'],
                            'label': c['label']})
        write_csv(folder / 'reading-before.tsv', before, ['item', 'text'], '\t')
        write_csv(folder / 'reading-after.tsv', after, ['item', 'text'], '\t')
        write_csv(folder / 'reading-key.csv', answers,
                  ['item', 'id', 'role', 'label'])
        if part != 'known':
            write_csv(folder / 'controls.csv', [
                describe(C, x) for c in mine
                for x in controls.get(c['id'], ())], ROW)
            write_json(folder / 'tests.json', assess(C, part, cues, controls))
    example, pair = known_example(C, found, cues)
    write_csv(out / 'known' / 'shared.csv', pair,
              ['matched'] + ['host_' + k for k in SPAN]
              + ['source_' + k for k in SPAN])
    write_json(out / 'known' / 'example.json', example)
    write_json(out / 'summary.json', {
        'usable': not failed and not problems and not unknown,
        'selfcheck_failures': failed,
        'input_problems': len(problems), 'first_problems': problems[:20],
        'records': C.R, 'tokens': C.N,
        'tokens_without_letters_or_id': C.A.count(0),
        'records_where_written_forms_do_not_line_up': len(bad),
        'written_rows_with_unknown_pin': unknown,
        'commands_found': dict(sorted(Counter(
            c['kind'] for c in marked).items())),
        'reading_verbs_checked_for_hamza': dict(sorted(hamza.items())),
        'commands_traced': dict(sorted(Counter(
            c['kind'] for c in cues).items())),
        'near_limit_from_dev_controls': limit,
        'dev_controls_behind_limit': len(shares),
        'invented_cases': assess_plants(planted),
        'known_example': {k: example[k] for k in (
            'command_found', 'reuse_found', 'command_led_to_expected_work')},
        'predictions_sha256': frozen, 'settings': SETTINGS,
        'inputs_sha256': {name: file_digest(raw / name) for name in (
            'records.csv', 'records.tsv', 'forms-index.tsv', 'forms.tsv')}})


def file_digest(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


if __name__ == '__main__':
    main()
