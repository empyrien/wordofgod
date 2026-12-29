#!/usr/bin/env python3
"""Cross-check for repeat.py: which commands are chosen, and what marks an edge.

Usage: python3 -B compare.py RAW OUT        (writes to OUT/compare-dev)

Offline, Python 3.9 standard library only. See review.md. It does not import
repeat.py or repeat its three tests. Word lists copied from repeat.py are
marked "listed". The rest were chosen without access to RAW.

Text after a command is examined only for the families in PART and for the
known example. For other commands only the words up to the command are shown.
"""
import csv
import hashlib
import json
import math
import re
import statistics
import sys
import unicodedata
from array import array
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path

PART = 'dev'        # splits 0-2. Use 'holdout' once, after the lists are final
AUTHORS = ('BH', 'BB')      # commands counted. Reuse is sought in every record
NEAR = 6            # verb, object and "again" this close: a clear command
RUN = 12            # consecutive equal words that count as reuse
LEAD = 40           # reuse must start this soon after the command
REACH = 100         # words after a command searched for a closing expression
MIN_FAMILIES = 8    # fewer than this on either side: no test
KNOWN_HOST, KNOWN_PAR, KNOWN_SOURCE = 'BH00653', 11, 'BH00223'

# ------------------------------------------------------------------- spelling
SAME = {'ء': '', 'ـ': '', 'ٴ': '', 'ۥ': '', 'ۦ': '',
        'ٱ': 'ا', 'ى': 'ي', 'ی': 'ي', 'ے': 'ي', 'ک': 'ك', 'ة': 'ه',
        'ە': 'ه', 'ہ': 'ه', 'ھ': 'ه', 'ۃ': 'ه'}


def norm(word):
    """Same search spelling as repeat.py: no marks, no hamza."""
    out = []
    for ch in unicodedata.normalize('NFKD', word):
        ch = SAME.get(ch, ch)
        if ch and ch.isalnum():
            out.append(ch)
    return ''.join(out)


def bare(word):
    return word[1:] if len(word) > 3 and word[0] in 'وف' else word


def letters(written):
    """Letters of an original form, with hamza kept and vowel marks dropped."""
    out = [c for c in unicodedata.normalize('NFC', written) if c.isalnum()]
    return out[1:] if len(out) > 3 and out[0] in 'وف' else out


def late_hamza(written):
    """A written hamza after the ra: 'read', not 'acknowledge'."""
    w = unicodedata.normalize('NFC', written)
    k = w.find('ر', max(0, w.find('ق')))
    return k >= 0 and any(c in 'ءأإؤئٕٔ' for c in w[k + 1:])


# ----------------------------------------------------- lists, search spelling
def words(text):
    return frozenset(text.split())


def phrase(*options):
    return re.compile(' [وف]?(?:' + '|'.join(options) + ')(?= )')


# Listed in repeat.py
KINDS = (
    ('read', words('اقرا اقر اقروا اقرووا اقراوا اقريوا اقراي اقريي رتل رتلوا '
                   'رتلي اتل اتلوا تغن تغنوا')),
    ('read_it', words('اقراها اقراه اقريها اقريه اقرها اقره اقروها اقروه '
                      'اقرووها اقرووه رتلها رتله رتلوها رتلوه اتلها اتله '
                      'اتلوها اتلوه')),
    ('call', words('بخوان بخوانيد')),
    ('noun', words('تلاوت قرايت قرات ترتيل تكرار')),
    ('repeat', words('كرر كرروا')),
    ('repeat_it', words('كررها كرره كرروها كرروه')),
    ('redo', words('اعد اعيدوا')),
    # Not in repeat.py: commands that do not ask for recitation
    ('other', words('انظر انظروا اشكر اشكروا تفكر تفكروا')),
    ('look', words('ملاحظه مشاهده')),
)
NEEDS_HAMZA = words('اقر اقروا اقرها اقره اقروها اقروه')
LIGHT = words('نما نماي نماييد بنما بنماييد كن كنيد بكن فرما فرماي فرماييد')
REDO_NOUNS = words('قراه قرايه قرايت تلاوه تلاوت ترتيل')
REVEALED = words('نزل نزلنا نزلناه نزله انزل انزلنا انزلناه انزله سبق ذكرناه '
                 'ارسلناه القيناك القيناه تلوناه قراناه')
SPEECH = words('قل فقل قال فقال قوله بقوله يقول ميفرمايد فرموده فرمودند')
PERSIAN = words('از در كه را است اين شد شود بود براي هر تا چه مي باشد اند گشت '
                'نمود نمايد انچه بر با')
OBJECT = re.compile(
    '[وف]?(?:بال|ال|لل|ب|ل)?(?:ايات(?:ه|ي|نا|ك)?|ايه|كلمات(?:ه|ي)?|لوح|الواح|'
    'سوره|بيانات|مناجات|مناجاه|دعا|ادعيه|زياره|زيارت|اذكار|كتاب)')
AGAIN = phrase(
    '(?:مره|كره|تاره|دفعه|مرتبه) اخري', '(?:مره|كره) ثانيه', 'ثاني مره',
    'مرتين', 'كرتين', 'ثانيا', 'مجددا?', 'من جديد', 'دوباره',
    '(?:بار|مرتبه|دفعه|نوبت) ديگر', 'بار دگر', 'ديگر بار', 'بارديگر')
OFTEN = phrase(
    'مكررا?', 'مرارا', 'كرات', 'دايما', 'هميشه', 'همواره', 'مره بعد مره',
    'كره بعد كره', 'كل (?:يوم|حين|الاحيان|الايام|صباح|ليل|ليله)',
    'هر (?:روز|صبح|شب|يوم)', 'صباحا? و?مسا', 'الصباح و?المسا',
    '(?:ال)?بكور و?(?:ال)?اصيل', '(?:ال)?ليالي و?(?:ال)?ايام', 'انا الليل',
    'اطراف النهار')

# Not listed in repeat.py
POLITE = words('نمايند بنمايند فرمايند بفرمايند كنند بكنند شود گردد')
REDO_FORM = re.compile('(?:ال)?(?:قراه|قرات|قرايت|تلاوه|تلاوت|ترتيل)'
                       '(?:ه|ها|هم|هن)?')
EXTRA = phrase(
    '(?:مره|كره|تاره|دفعه|مرتبه) (?:بعد|غب) (?:ال)?اخري', 'ايضا', 'از نو',
    'از سر', 'بارها', 'من (?:الاول|اوله|اولها)', 'از (?:اول|ابتدا)')
NUMBER = ('(?:ثلاث|ثلاثه|ثلث|اربع|اربعه|خمس|خمسه|ست|سته|سبع|سبعه|ثمان|ثماني|'
          'ثمانيه|تسع|تسعه|عشر|عشره|عشرين|ثلاثين|اربعين|خمسين|ستين|سبعين|'
          'ثمانين|تسعين|مايه|ميه|الف|سه|چهار|پنج|شش|هفت|هشت|نه|ده|نوزده|'
          'بيست|سي|چهل|پنجاه|شصت|هفتاد|هشتاد|نود|صد|هزار|[0-9٠-٩۰-۹]+)ا?')
COUNT = phrase(NUMBER + '(?:(?: و)? و?' + NUMBER + '){0,3}'
               ' (?:مره|مرات|كره|كرات|مرتبه|بار|دفعه|نوبت)')
START = words('بسم بسمه قوله بقوله قل قال يقول فرموده ميفرمايد ميفرمايند '
              'الهي سبحانك اللهم')
STOP = phrase('انتهي', '(?:الي|تا) اخر(?:ه|ها)?', 'الي قوله')
NEGATIVE = words('ما وما فما لم ولم فلم لن ولن فلن لا ولا فلا')


# --------------------------------------------------------------------- corpus
class Corpus:
    """All tokens in one array of word classes. Class 0 has no letters."""

    def __init__(self):
        self.words, self.ids = ['_'], {}
        self.A, self.S, self.E = array('I'), [0], []
        self.pin, self.fam, self.panel, self.split = [], [], [], []

    def word_class(self, word):
        if not word:
            return 0
        if word not in self.ids:
            self.ids[word] = len(self.words)
            self.words.append(word)
        return self.ids[word]

    def add(self, pin, fam, panel, split, ends, classes):
        self.pin.append(pin)
        self.fam.append(fam)
        self.panel.append(panel)
        self.split.append(split)
        self.E.append(ends)
        self.A.extend(classes)
        self.S.append(len(self.A))

    def finish(self):
        if self.A.itemsize != 4:
            sys.exit('This Python build has no four-byte array type')
        self.B = self.A.tobytes()
        self.index = {pin: r for r, pin in enumerate(self.pin)}
        names = {KNOWN_HOST, KNOWN_SOURCE}
        self.known = {f for p, f in zip(self.pin, self.fam) if {p, f} & names}

    def part(self, r):
        if self.fam[r] in self.known:
            return 'known'
        return 'dev' if self.split[r] in (0, 1, 2) else 'holdout'

    def text(self, a, b):
        return [self.words[c] for c in self.A[a:b]]

    def rec(self, p):
        return bisect_right(self.S, p) - 1

    def par(self, p):
        """Paragraph slot (from 0) holding p, and its global start and end."""
        r = self.rec(p)
        ends, s = self.E[r], self.S[r]
        k = bisect_right(ends, p - s)
        return k, s + (ends[k - 1] if k else 0), s + ends[k]

    def where(self, p):
        k, start, _ = self.par(p)
        return k + 1, p - start + 1


def load(raw, notes):
    C = Corpus()
    with open(raw / 'records.csv', encoding='utf-8-sig', newline='') as f:
        panel = {row['pin']: row['panel'] for row in csv.DictReader(f)}
    classes = {}
    with open(raw / 'forms-index.tsv', encoding='utf-8-sig', newline='\n') as f:
        for line in f:
            cell = line.rstrip('\r\n').split('\t')
            if len(cell) >= 3:
                classes[int(cell[0])] = C.word_class(norm(cell[2]))
    with open(raw / 'records.tsv', encoding='utf-8-sig', newline='\n') as f:
        for line in f:
            t = line.split()
            if not t:
                continue
            n = int(t[4])
            ends = [int(x) for x in t[5:5 + n]]
            tokens = [int(x) for x in t[6 + n:]]
            if (len(tokens) != int(t[5 + n]) or ends != sorted(ends)
                    or (ends[-1] if ends else 0) != len(tokens)):
                notes['records_skipped'] += 1
                continue
            notes['unknown_word_ids'] += sum(x not in classes for x in tokens)
            C.add(t[0], t[1], panel.get(t[0], t[0][:2]), int(t[3]), ends,
                  [classes.get(x, 0) for x in tokens])
    C.finish()
    return C


def want(C, wanted, a, b):
    """Ask for the written paragraphs that hold words a to b."""
    while a < b:
        k, _, end = C.par(a)
        wanted.add((C.rec(a), k))
        a = end


def read_written(path, C, wanted, notes):
    rows = {}
    with open(path, encoding='utf-8-sig', newline='\n') as f:
        for line in f:
            cell = line.rstrip('\r\n').split('\t')
            r = C.index.get(cell[0])
            if r is None or len(cell) < 3:
                continue
            key = (r, int(cell[1]) - 1)
            if key not in wanted:
                continue
            tokens = [w for w in cell[2:] if w]
            ends, k = C.E[r], key[1]
            if tokens and len(tokens) == ends[k] - (ends[k - 1] if k else 0):
                rows[key] = tokens
    notes['written_paragraphs_wanted'] = len(wanted)
    notes['written_paragraphs_not_aligned'] = len(wanted) - len(rows)
    return rows


def form(C, rows, p):
    k, start, _ = C.par(p)
    row = rows.get((C.rec(p), k))
    return row[p - start] if row else None


def shown(C, rows, a, b):
    """Original forms. The search spelling is in brackets where unaligned."""
    return ' '.join(form(C, rows, p) or '[%s]' % C.words[C.A[p]]
                    for p in range(a, b))


# ----------------------------------------------------------------- selection
def phrases(win, pattern):
    """Word positions [a, b) of a pattern in a list of words."""
    text = ' ' + ' '.join(win) + ' '
    return [(text.count(' ', 0, m.start()), text.count(' ', 0, m.end()))
            for m in pattern.finditer(text)]


def look(C, name, i, s, e):
    """Interpret one verb, with the same reach as repeat.py."""
    lo, hi = max(s, i - 12), min(e, i + 15)
    win = C.text(lo, hi)
    v, end, rule, light = i - lo, i - lo + 1, '', ''
    after = range(v + 1, min(v + 4, len(win)))
    if name in ('noun', 'look'):
        q = next((q for q in after if win[q] in LIGHT), None)
        if q is None and name == 'noun':
            q = next((q for q in after if win[q] in POLITE), None)
            rule = 'polite_persian'
        if q is None:
            return None
        end, light = q + 1, win[q]
    elif name == 'redo':
        q = next((q for q in after if win[q] in REDO_NOUNS), None)
        if q is None:
            q = next((q for q in after if REDO_FORM.fullmatch(win[q])), None)
            rule = 'redo_form'
        if q is None:
            return None
        end = q + 1

    def gap(span):
        return max(0, span[0] - end, v - span[1])

    def nearest(spans):
        return min(spans, key=lambda x: (gap(x), x)) if spans else None

    def marked(pattern):
        return [x for x in phrases(win, pattern) if x[0] >= v - 8]

    obj = mark = None
    if name in ('other', 'look'):
        group = 'other'
    else:
        persian = name in ('call', 'noun')
        with_it = name in ('read_it', 'repeat_it')
        spans = []
        for q in range(len(win)):
            if q == v or (q < v and not persian):
                continue
            if OBJECT.fullmatch(win[q]):
                spans.append((q, q + 1))
            elif (win[q] in ('ما', 'بما', 'انچه') and q + 1 < len(win)
                  and win[q + 1] in REVEALED):
                spans.append((q, q + 2))
        obj = None if with_it else nearest(spans)
        again = marked(AGAIN)
        if persian:
            again += [(q, q + 1) for q in range(max(0, v - 3), v)
                      if win[q] == 'باز']
        again, counted = nearest(again), nearest(marked(COUNT))
        often, extra = nearest(marked(OFTEN)), nearest(marked(EXTRA))
        if rule:
            group, mark = 'missed', again or counted or often
            if rule == 'polite_persian' and not (obj and mark):
                return None
        elif not (with_it or obj):
            return None
        elif again:
            group, mark = 'again', again
        elif counted:
            group, mark = 'counted', counted
        elif often:
            group, mark = 'often', often
        elif (name in ('repeat', 'repeat_it', 'redo')
              or bare(win[v]) == 'تكرار'):
            group = 'again'
        elif extra:
            group, mark, rule = 'missed', extra, 'marker'
        else:
            group = 'plain'
    parts = [(v, end)] + [x for x in (obj, mark) if x]
    return {'group': group, 'rule': rule, 'light': light, 'i': i,
            'cs': lo + min(a for a, _ in parts),
            'cut': lo + max(b for _, b in parts),
            'object_gap': gap(obj) if obj else '',
            'mark_gap': gap(mark) if mark else '',
            'mark': lo + mark[0] if mark else None,
            'near': all(gap(x) <= NEAR for x in parts[1:])}


def find_spots(C):
    code = bytearray(len(C.words))
    for c, w in enumerate(C.words):
        for n, (_, group) in enumerate(KINDS):
            if w in group or bare(w) in group:
                code[c] = n + 1
                break
    spots, missed = [], []
    for r in range(len(C.pin)):
        s, e = C.S[r], C.S[r + 1]
        for i in range(s, e):
            n = code[C.A[i]]
            x = look(C, KINDS[n - 1][0], i, s, e) if n else None
            if x:
                x.update(r=r, part=C.part(r), doubts=[],
                         id='%s:%d' % (C.pin[r], i - s + 1),
                         persian=sum(w in PERSIAN for w in C.text(
                             max(s, x['cut'] - 20), x['cut'])) >= 2)
                (missed if x['group'] == 'missed' else spots).append(x)
    return spots, missed


def thin(spots):
    """One place within 15 words: spelled 'read' first, then most explicit."""
    order = ('again', 'counted', 'often', 'plain', 'other')
    kept, taken = [], defaultdict(list)
    for x in sorted(spots, key=lambda x: (
            'no_hamza' in x['doubts'], order.index(x['group']), x['i'])):
        if all(abs(x['i'] - p) >= 15 for p in taken[x['r']]):
            taken[x['r']].append(x['i'])
            kept.append(x)
    return sorted(kept, key=lambda x: x['i'])


def doubts(C, rows, x):
    """Named reasons why a selected place may not be a command to read again."""
    out, i, s = [], x['i'], C.S[x['r']]
    w = bare(C.words[C.A[i]])
    written = form(C, rows, i)
    if w in NEEDS_HAMZA:
        if written is None:
            out.append('spelling_not_seen')
        elif not late_hamza(written):
            out.append('no_hamza')
    elif written and w.startswith(('اقرا', 'اتل')):
        if letters(written)[:1] == ['أ']:      # alif with hamza above
            out.append('first_person_spelling')
    before = C.text(max(s, i - 2), i)
    if w in ('تغن', 'تغنوا') and before and before[-1] in NEGATIVE:
        out.append('avail_not_chant')
    if w == 'بخوان' and ('مرا' in before or C.text(i + 1, i + 2) in (
            ['نعمت'], ['كرم'], ['احسان'])):
        out.append('call_or_table')
    if w == 'قرات' and x['light'] == 'كن' and not x['persian']:
        out.append('arabic_i_read_and_be')
    if x['mark'] is not None:
        m = x['mark']
        first = bare(C.words[C.A[m]])
        if first == 'ثانيا' and 'اولا' in map(bare, C.text(max(s, m - 60), m)):
            out.append('secondly')
        if first == 'تاره' and {'نخرجكم', 'نعيدكم'} & set(
                map(bare, C.text(max(s, m - 4), m))):
            out.append('quran_20_55')
        if x['mark_gap'] > NEAR:
            out.append('marker_far')
    return out


def local_cover(C, x):
    """Share of earlier starts that repeat.py's same-record places would hit.

    Those places are chosen from position alone. A high share means that a
    repetition inside the record counts as named almost wherever it starts.
    """
    lo, cs = C.S[x['r']], x['cs']
    last = cs - RUN
    if last < lo:
        return None
    places = [lo]
    for i in range(cs - 2, max(lo, cs - 200) - 1, -1):
        if bare(C.words[C.A[i]]) in SPEECH:
            places.append(i + 1)
            break
    start = C.par(cs)[1]
    if cs - start >= 5:
        places.append(start)
    for _ in range(2):
        if start > lo:
            start = C.par(start - 1)[1]
            places.append(start)
    hit = set()
    for q in places:
        hit.update(range(max(lo, q - 40), min(last, q + 40) + 1))
    return len(hit) / (last - lo + 1)


# -------------------------------------------------- words that mark an edge
def digest(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def one_per_family(C, spots):
    """One place per family, and one per wording around the command's end."""
    seen, out = set(), []
    for x in spots:
        keys = {C.fam[x['r']],
                C.B[4 * max(0, x['cut'] - 6):4 * (x['cut'] + 6)]}
        if not keys & seen:
            seen |= keys
            out.append(x)
    return out


def upper_tail(rows):
    """Exact one-sided comparison within strata: (stratum, in_group, flag)."""
    strata = defaultdict(list)
    for stratum, mine, flag in rows:
        strata[stratum].append((bool(mine), bool(flag)))
    dist, hits, ours, theirs = [1.0], 0, 0, 0
    for group in strata.values():
        n, a, m = len(group), sum(g for g, _ in group), sum(f for _, f in group)
        if a in (0, n):
            continue
        pmf = [math.comb(a, k) * math.comb(n - a, m - k) / math.comb(n, m)
               if m >= k else 0.0 for k in range(a + 1)]
        new = [0.0] * (len(dist) + a)
        for j, p in enumerate(dist):
            for k, q in enumerate(pmf):
                new[j + k] += p * q
        dist = new
        hits += sum(g and f for g, f in group)
        ours, theirs = ours + a, theirs + n - a
    enough = min(ours, theirs) >= MIN_FAMILIES
    return {'again_families': ours, 'comparison_families': theirs,
            'p': min(1.0, sum(dist[hits:])) if enough else None}


def signals(C, spots):
    """Do opening words or closing expressions follow a command?"""
    order = ('again', 'counted', 'plain', 'other')
    ready = [x for x in spots if x['part'] == PART and x['group'] in order
             and x['near'] and not x['doubts']
             and C.panel[x['r']] in AUTHORS
             and C.S[x['r'] + 1] - x['cut'] >= REACH]
    ready.sort(key=lambda x: (order.index(x['group']), digest(x['id'])))
    rows = {group: [] for group in order}
    for x in one_per_family(C, ready):
        following = C.text(x['cut'], x['cut'] + REACH)
        rows[x['group']].append((
            (C.panel[x['r']], x['persian']),
            any(w in START or bare(w) in START for w in following[:6]),
            bool(phrases(following, STOP))))
    out = {'families': {
        group: {'number': len(rows[group]),
                'opening_word_within_6': sum(x[1] for x in rows[group]),
                'closing_expression_within_%d' % REACH: sum(
                    x[2] for x in rows[group])} for group in order}}
    for column, name in ((1, 'opening'), (2, 'closing')):
        for group in ('plain', 'other'):
            out['%s_more_after_again_than_%s' % (name, group)] = upper_tail(
                [(x[0], True, x[column]) for x in rows['again']]
                + [(x[0], False, x[column]) for x in rows[group]])
    return out


# --------------------------------------------------- where shared text ends
def resumes(C, he, hhi, se, shi):
    """True if the two texts agree again soon after an exact match breaks."""
    tail = {C.B[4 * j:4 * j + 20] for j in range(se, min(se + 15, shi - 4))}
    return any(C.B[4 * j:4 * j + 20] in tail
               for j in range(he, min(he + 12, hhi - 4)))


def shared_before(C, x, q):
    """How many of the 400 words before the command are also in record q."""
    ours, hit = defaultdict(list), set()
    lo = max(C.S[x['r']], x['cs'] - 400)
    for i in range(lo, x['cs'] - 7):
        ours[C.B[4 * i:4 * i + 32]].append(i)
    for j in range(C.S[q], C.S[q + 1] - 7):
        for i in ours.get(C.B[4 * j:4 * j + 32], ()):
            hit.update(range(i, i + 8))
    return len(hit), x['cs'] - lo


def reuse(C, spots):
    """Exact shared runs after each command, one per other work, unfiltered."""
    A, B, width, places = C.A, C.B, 4 * RUN, {}
    for x in spots:
        hi = C.S[x['r'] + 1]
        x['tries'] = [i for i in range(
            x['cut'], min(hi - RUN, x['cut'] + LEAD) + 1)
            if 0 not in A[i:i + RUN]]
        for i in x['tries']:
            places[B[4 * i:4 * i + width]] = []
    for r in range(len(C.pin)):
        for i in range(C.S[r], C.S[r + 1] - RUN + 1):
            found = places.get(B[4 * i:4 * i + width])
            if found is not None and len(found) < 500:
                found.append(i)
    rows = []
    for x in spots:
        r, cs, cut, hi = x['r'], x['cs'], x['cut'], C.S[x['r'] + 1]
        best, done = {}, {}
        for i in x['tries']:
            for p in places[B[4 * i:4 * i + width]]:
                q = C.rec(p)
                if i < done.get(p - i, -1):
                    continue
                if q == r and p + RUN > cs:         # only earlier text
                    continue
                if q != r and C.fam[q] == C.fam[r]:
                    continue
                shi = cs if q == r else C.S[q + 1]
                a, b = i, i + RUN
                while (a > C.S[r] and a + p - i > C.S[q]
                       and A[a - 1] == A[a + p - i - 1] != 0):
                    a -= 1
                while b < hi and b + p - i < shi and A[b] == A[b + p - i] != 0:
                    b += 1
                done[p - i] = b
                start = max(a, cut)
                run = {'q': q, 'start': start, 'stop': b, 'shift': p - i,
                       'words': b - start, 'lead': start - cut,
                       'place': 'here' if q == r else 'elsewhere',
                       'with_command': a < cut - 2,
                       'clean_stop': not resumes(C, b, hi, b + p - i, shi)}
                old = best.get(C.fam[q])
                if old is None or run['words'] > old['words']:
                    best[C.fam[q]] = run
        x['runs'] = sorted(best.values(),
                           key=lambda y: (-y['words'], y['start'], y['q']))
        others = sum(y['place'] == 'elsewhere' for y in x['runs'])
        for y in x['runs'][:5]:
            q, a, b, d = y['q'], y['start'], y['stop'], y['shift']
            row = {k: x[k] for k in ('id', 'part', 'near')}
            row.update({k: y[k] for k in ('place', 'words', 'lead',
                                          'with_command', 'clean_stop')})
            row.update(doubts=' '.join(x['doubts']), other_families=others,
                       source_pin=C.pin[q],
                       closing_word_next=bool(phrases(
                           C.text(b, min(hi, b + 4)), STOP)))
            for side, p1, p2 in (('host', a, b - 1),
                                 ('source', a + d, b + d - 1)):
                row[side + '_par'], row[side + '_word'] = C.where(p1)
                row[side + '_par_end'], row[side + '_word_end'] = C.where(p2)
                row[side + '_words_left_in_par'] = C.par(p2)[2] - p2 - 1
            if y['place'] == 'elsewhere':
                (row['before_shared'],
                 row['before_examined']) = shared_before(C, x, q)
            rows.append(row)
    return rows


def edges(spots):
    """Counts for commands that were followed by reuse. One per family."""
    out = Counter(commands=len(spots))
    for x in spots:
        runs = [y for y in x['runs'] if not y['with_command']]
        if not runs:
            continue
        out['with_reuse'] += 1
        out['starts_within_2_words'] += runs[0]['lead'] <= 2
        out['clean_stop'] += runs[0]['clean_stop']
        away = [y for y in runs if y['place'] == 'elsewhere']
        out['in_more_than_12_other_families'] += len(away) > 12
        if len(away) >= 2:
            out['in_two_or_more_other_works'] += 1
            out['two_works_same_start'] += abs(
                away[0]['start'] - away[1]['start']) <= 2
            out['two_works_same_stop'] += abs(
                away[0]['stop'] - away[1]['stop']) <= 2
    return dict(out)


def known_runs(C):
    """Every maximal exact run of 8 or more words between the two works."""
    def records(name):
        return [r for r in range(len(C.pin)) if name in (C.pin[r], C.fam[r])]

    A, B, rows = C.A, C.B, []
    for q in records(KNOWN_SOURCE):
        index = defaultdict(list)
        for p in range(C.S[q], C.S[q + 1] - 7):
            if 0 not in A[p:p + 8]:
                index[B[4 * p:4 * p + 32]].append(p)
        for r in records(KNOWN_HOST):
            for i in range(C.S[r], C.S[r + 1] - 7):
                for p in index.get(B[4 * i:4 * i + 32], ()):
                    if (i > C.S[r] and p > C.S[q]
                            and A[i - 1] == A[p - 1] != 0):
                        continue                    # inside a longer run
                    n = 8
                    while (i + n < C.S[r + 1] and p + n < C.S[q + 1]
                           and A[i + n] == A[p + n] != 0):
                        n += 1
                    row = {'words': n, 'host_pin': C.pin[r],
                           'source_pin': C.pin[q]}
                    for side, a in (('host', i), ('source', p)):
                        row[side + '_par'], row[side + '_word'] = C.where(a)
                        (row[side + '_par_end'],
                         row[side + '_word_end']) = C.where(a + n - 1)
                    rows.append(row)
    return sorted(rows, key=lambda x: (x['host_pin'], x['host_par'],
                                       x['host_word'], x['source_par']))


# --------------------------------------------------------------------- output
def write_csv(path, rows, fields):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        out = csv.DictWriter(f, fields, restval='', extrasaction='ignore',
                             lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def selfcheck():
    """A small invented case worked out by hand. Failures are reported."""
    failed = []

    def check(name, got, expected):
        if got != expected:
            failed.append('%s: got %r, expected %r' % (name, got, expected))

    check('spelling', norm('أُخْرىٰ'), 'اخري')
    check('hamza', [late_hamza('اقرء'), late_hamza('أقرّ')], [True, False])
    check('again', phrases('ا ب مره اخري ج'.split(), AGAIN), [(2, 4)])
    check('count', phrases('اقرا خمس وتسعين مره'.split(), COUNT), [(1, 4)])
    check('tail', round(upper_tail(
        [(0, True, True)] * 8 + [(0, False, False)] * 8)['p'], 9),
        round(1 / 12870, 9))
    C = Corpus()
    shared = ['v%d' % n for n in range(20)]
    host = (['a%d' % n for n in range(30)] + 'اقرا هذه الايات مره اخري'.split()
            + shared + ['z%d' % n for n in range(9)])
    source = (['b%d' % n for n in range(10)] + shared
              + ['c%d' % n for n in range(10)])
    for name, text, ends in (('T1', host, [35, 64]), ('T2', source, [22, 40])):
        C.add(name, name, 'BH', 0, ends, [C.word_class(norm(w)) for w in text])
    C.finish()
    spots, _ = find_spots(C)
    check('command', [(x['group'], x['cs'], x['cut'], x['near'])
                      for x in spots], [('again', 30, 35, True)])
    if not failed:
        check('cover', local_cover(C, spots[0]), 1.0)
        check('reuse', [[row[k] for k in (
            'words', 'lead', 'host_par', 'host_word', 'source_par',
            'source_word', 'source_par_end', 'clean_stop', 'before_shared')]
            for row in reuse(C, spots)], [[20, 0, 2, 1, 1, 11, 2, True, 0]])
    return failed


def main():
    if len(sys.argv) != 3:
        sys.exit('usage: python3 -B compare.py RAW OUT')
    raw, out = Path(sys.argv[1]), Path(sys.argv[2]) / ('compare-' + PART)
    if out.exists():
        sys.exit('%s already exists. Choose another OUT.' % out)
    failed, notes = selfcheck(), Counter()
    C = load(raw, notes)
    spots, missed = find_spots(C)

    # Original spellings: every reading verb, and the context of listed rows.
    listed = [x for x in spots if x['group'] in ('again', 'counted')]
    wanted = set()
    for x in spots:
        if x['group'] != 'other':
            want(C, wanted, x['i'], x['i'] + 1)
    for x in listed + missed:
        x['from'] = max(C.S[x['r']], x['cs'] - 15)
        x['to'] = x['cut']
        if x['group'] != 'missed' and x['part'] in (PART, 'known'):
            x['to'] = min(C.S[x['r'] + 1], x['cut'] + 25)
        want(C, wanted, x['from'], x['to'])
    host = C.index.get(KNOWN_HOST)
    paragraph = None
    if host is not None and len(C.E[host]) >= KNOWN_PAR:
        ends = C.E[host]
        paragraph = (C.S[host] + ends[KNOWN_PAR - 2],
                     C.S[host] + ends[KNOWN_PAR - 1])
        want(C, wanted, *paragraph)
    rows = read_written(raw / 'forms.tsv', C, wanted, notes)

    for x in spots:
        if x['group'] != 'other':
            x['doubts'] = doubts(C, rows, x)
    spots = thin(spots)
    listed = [x for x in spots if x['group'] in ('again', 'counted')]
    again = [x for x in spots if x['group'] == 'again']
    clear = [x for x in again if x['near'] and not x['doubts']
             and C.panel[x['r']] in AUTHORS]
    for x in listed:
        x['local_cover'] = local_cover(C, x)
    traced = [x for x in again if x['part'] in (PART, 'known')]
    runs = reuse(C, traced)

    out.mkdir(parents=True)
    table = []
    for x in listed + missed:
        row = {k: x.get(k) for k in ('id', 'part', 'group', 'rule', 'near',
                                     'object_gap', 'mark_gap')}
        row['par'], row['word'] = C.where(x['i'])
        cover = x.get('local_cover')
        row.update(doubts=' '.join(x['doubts']),
                   local_cover='' if cover is None else round(cover, 3),
                   before=shown(C, rows, x['from'], x['cs']),
                   command=shown(C, rows, x['cs'], x['cut']),
                   after=shown(C, rows, x['cut'], x['to']))
        table.append(row)
    write_csv(out / 'commands.csv',
              [x for x in table if x['group'] != 'missed'],
              ['id', 'part', 'group', 'near', 'object_gap', 'mark_gap',
               'doubts', 'local_cover', 'par', 'word', 'before', 'command',
               'after'])
    write_csv(out / 'missed.csv', [x for x in table if x['group'] == 'missed'],
              ['id', 'part', 'rule', 'object_gap', 'mark_gap', 'par', 'word',
               'before', 'command'])
    span = ['_par', '_word', '_par_end', '_word_end', '_words_left_in_par']
    write_csv(out / 'reuse.csv', runs,
              ['id', 'part', 'near', 'doubts', 'place', 'words', 'lead',
               'clean_stop', 'closing_word_next', 'with_command',
               'other_families']
              + ['host' + k for k in span] + ['source_pin']
              + ['source' + k for k in span]
              + ['before_shared', 'before_examined'])
    pair = known_runs(C)
    write_csv(out / 'known.csv', pair,
              ['words', 'host_pin'] + ['host' + k for k in span[:4]]
              + ['source_pin'] + ['source' + k for k in span[:4]])

    covers = [x['local_cover'] for x in clear
              if x['part'] != 'known' and x['local_cover'] is not None]
    mine = one_per_family(C, sorted(
        (x for x in clear if x['part'] == PART), key=lambda x: digest(x['id'])))
    groups = Counter((x['part'], x['group'], 'near' if x['near'] else 'far')
                     for x in spots)
    summary = {
        'part_examined_after_the_command': PART,
        'selfcheck_failures': failed,
        'input': dict(notes, records=len(C.pin), tokens=len(C.A)),
        'places': {' '.join(k): n for k, n in sorted(groups.items())},
        'again_by_author': dict(sorted(Counter(
            C.panel[x['r']] for x in again).items())),
        'doubts_about_again': dict(sorted(Counter(
            d for x in again for d in x['doubts']).items())),
        'clear_again_commands': dict(sorted(Counter(
            x['part'] for x in clear).items())),
        'possible_commands_missed': dict(sorted(Counter(
            x['rule'] for x in missed).items())),
        'earlier_text_hit_by_position_alone': {
            'commands': len(covers),
            'median_share': statistics.median(covers) if covers else None,
            'half_or_more': sum(c >= 0.5 for c in covers)},
        'edge_words': signals(C, spots),
        'edges_of_exact_reuse': edges(mine),
        'known_example': {
            'paragraph': shown(C, rows, *paragraph) if paragraph else None,
            'commands_there': [
                {'id': x['id'], 'group': x['group'], 'near': x['near'],
                 'doubts': x['doubts']} for x in spots + missed
                if x['r'] == host and C.where(x['i'])[0] == KNOWN_PAR],
            'exact_runs_of_8_or_more': len(pair),
            'longest': max((x['words'] for x in pair), default=0)}}
    with open(out / 'summary.json', 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)
        f.write('\n')


if __name__ == '__main__':
    main()
