#!/usr/bin/env python3
"""Where an announced re-quotation stops, does the stopping place do anything?

  python3 -B junction.py RAW OUT                 development, splits 0-2 only
  python3 -B junction.py RAW OUT --holdout DEV   splits 3-4; DEV is the OUT of the first run
  python3 -B junction.py --check                 invented examples only

The rules are explained in junction.md. Text is written to OUT/reading only.
"""
import array
import csv
import hashlib
import itertools
import json
import math
import os
import random
import re
import sys
import unicodedata
import zlib
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict

KNOWN_HOST, KNOWN_SOURCE, KNOWN_PARAS = 'BH00018', 'BH01109', (55, 57)
DEV = (0, 1, 2)
GRAM = 8            # words in a seed match
CAP = 30            # a seed found at more places than this is a formula
MIN_QUOTE = 12      # shortest quotation
CUE_REACH = 40      # quotation starts at most this many words after the announcement
WIN, NEAR = 30, 10  # words read beyond a stop; the first NEAR are shown first
OWN, MIN_OWN = 60, 20   # the host's own words on each side; fewest accepted in all
MIN_ALT, MAX_ALT, REACH = 3, 8, 3000   # other stops in the same source
MATCHES = 5         # ordinary reuses compared with each announced one
RARE = 0.05         # words in more than this share of records carry no weight
MIN_UNITS, ALPHA, DRAWS, SEED = 8, 0.05, 19999, 71
PLAIN_LIMIT, MIN_PLANTED, PLANT_FLOOR, MAX_BLOCKS = 3000, 20, 0.65, 20
SETTINGS = {k: v for k, v in list(globals().items()) if k.isupper()}

# Spelling is folded, so each entry covers its hamza, ya and kaf variants.
LEX = {
    'before': 'قبل',
    'formerly': 'سابقا',
    'from': 'من از در الواح لوح',
    'god': 'الله ربك ربه ربهم ربكم الرحمن',      # "on the part of God", not "before"
    'said': 'نزل نزلنا نزلناه نزلناها نزلت انزل انزله انزلنا انزلناه انزلناها نازل '
            'قلنا قلناه قولنا قوله قال ذكر ذكرنا ذكرناه نطق نطقنا كتبنا كتبناه ارسلنا ارسلناه '
            'القينا تلونا فرموده فرموديم فرمودند گفته گفتيم نوشته نوشتيم مرقوم مذكور مسطور',
    'open': 'قل بگو يا ايها اي كذلك طوبي سبحان سبحانك لعمر لعمري تالله',
    'and': 'و',
    'to': 'الي تا',
    'last': 'اخر اخره اخرها',
    'his_words': 'قوله قولنا',
    'that': 'ان',
    'he_said': 'قال',
    'ended': 'انتهي انتهت',
}
SAME = str.maketrans({'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ٱ': 'ا', 'ى': 'ي', 'ی': 'ي', 'ئ': 'ي', 'ؤ': 'و',
                      'ک': 'ك', 'گ': 'ك', 'چ': 'ج', 'پ': 'ب', 'ژ': 'ز',
                      'ة': 'ه', 'ۀ': 'ه', 'ہ': 'ه', 'ە': 'ه'})
PREFIXES = ('وال', 'بال', 'فال', 'كال', 'لل', 'ال')
SUFFIXES = ('ها', 'هم', 'كم', 'نا', 'ات', 'ون', 'ين', 'ان', 'ه', 'ي', 'ك')
SKIPS = sorted(((a, b) for a in range(4) for b in range(4) if a + b),
               key=lambda s: (s[0] + s[1], abs(s[0] - s[1]), s))


def fold(word):
    word = unicodedata.normalize('NFKC', word).translate(SAME)
    return ''.join(ch for ch in word if ch.isalpha() and ch not in 'ءـ')


class Corpus:
    """All records as one list of word numbers. Positions are absolute; at() gives pin:paragraph:word."""

    def __init__(self, vocab):
        self.word = {n: w for w, n in vocab.items()}
        self.lex = {k: {vocab[fold(w)] for w in v.split() if fold(w) in vocab} for k, v in LEX.items()}
        for k in ('said', 'open'):              # "and" is sometimes written as part of the word
            self.lex[k] |= {vocab['و' + fold(w)] for w in LEX[k].split() if 'و' + fold(w) in vocab}
        self.tok, self.base, self.ends, self.meta = array.array('i'), [], [], []
        self._stem, self._edges, self._cues = {}, {}, {}
        self.records, self.df = 0, Counter()

    def add(self, meta, ends, ids):
        self.base.append(len(self.tok))
        self.ends.append(ends)
        self.meta.append(meta)
        self.tok.extend(ids)

    def span(self, r):
        return self.base[r], self.base[r + 1] if r + 1 < len(self.base) else len(self.tok)

    def rec(self, p):
        return bisect_right(self.base, p) - 1

    def para(self, r, n):
        ends = self.ends[r]
        return self.base[r] + (ends[n - 2] if n > 1 else 0), self.base[r] + ends[n - 1]

    def where(self, p):
        r = self.rec(p)
        n = bisect_right(self.ends[r], p - self.base[r]) + 1
        return self.meta[r]['pin'], n, p - self.para(r, n)[0] + 1

    def at(self, p):
        return '%s:%d:%d' % self.where(p)

    def edge(self, r, p):
        """What follows word p: P a paragraph break, O a usual sentence opener, M neither."""
        lo, hi = self.span(r)
        n = bisect_left(self.ends[r], p + 1 - lo)
        if p + 1 >= hi or (n < len(self.ends[r]) and self.ends[r][n] == p + 1 - lo):
            return 'P'
        q = p + 2 if self.tok[p + 1] in self.lex['and'] and p + 2 < hi else p + 1
        return 'O' if self.tok[q] in self.lex['open'] else 'M'

    def edges(self, r):
        if r not in self._edges:
            found = {'P': [], 'O': [], 'M': []}
            for p in range(*self.span(r)):
                found[self.edge(r, p)].append(p)
            self._edges[r] = found
        return self._edges[r]

    def cue_before(self, r, start):
        """Last word of the nearest 'said or revealed before' phrase within reach of start, or None."""
        if r not in self._cues:
            lex, tok, (lo, hi), out = self.lex, self.tok, self.span(r), []
            for p in range(lo, hi):
                if tok[p] in lex['formerly'] or (
                        tok[p] in lex['before'] and p > lo and tok[p - 1] in lex['from']
                        and not (p + 1 < hi and tok[p + 1] in lex['god'])):
                    later = [q for q in range(p + 1, min(hi, p + 7)) if tok[q] in lex['said']]
                    if any(tok[q] in lex['said'] for q in range(max(lo, p - 6), p)):
                        out.append(p)
                    elif later:
                        out.append(later[0])
            self._cues[r] = sorted(out)
        ends = self._cues[r]
        k = bisect_left(ends, start) - 1
        return ends[k] if k >= 0 and start - ends[k] <= CUE_REACH else None

    def stem(self, t):
        if t not in self._stem:
            w = self.word.get(t)
            if w:
                cut = next((a for a in PREFIXES if w.startswith(a) and len(w) - len(a) >= 3), '')
                w = w[len(cut):]
                cut = next((z for z in SUFFIXES if w.endswith(z) and len(w) - len(z) >= 3), '')
                w = w[:len(w) - len(cut)]
            self._stem[t] = w
        return self._stem[t]

    def count_words(self):
        """Word rarity comes from splits 0-2 in both runs."""
        for r, m in enumerate(self.meta):
            if m['split'] in DEV:
                lo, hi = self.span(r)
                self.records += 1
                self.df.update({self.stem(t) for t in set(self.tok[lo:hi])})

    def weight(self, stem):
        n = self.df[stem]
        return 0.0 if n > RARE * self.records else math.log(self.records / max(1, n))


# ---------------------------------------------------------------- shared passages

def gram(c, p):
    return hash(tuple(c.tok[p:p + GRAM]))       # numbers only, so the same in every run


def repeated(c):
    """Every place of every eight-word string that occurs more than once."""
    mask = (1 << 26) - 1
    seen, groups = bytearray(mask + 1), defaultdict(list)
    for first in (True, False):
        for r in range(len(c.base)):
            lo, hi = c.span(r)
            t = c.tok[lo:hi].tolist()
            for k in range(len(t) - GRAM + 1):
                h = hash(tuple(t[k:k + GRAM]))
                if first:
                    if seen[h & mask] < 2:
                        seen[h & mask] += 1
                elif seen[h & mask] > 1:
                    groups[h].append(lo + k)
    return {h: ps for h, ps in groups.items() if len(ps) > 1}


def grow(tok, i, j, stop_i, stop_j, d):
    """Follow two texts from a shared word. Up to 3 differing words a side are passed if 5 then agree."""
    def agree(p, q):
        return (stop_i - p) * d > 0 and (stop_j - q) * d > 0 and tok[p] == tok[q]
    changed = 0
    while True:
        while agree(i, j):
            i, j = i + d, j + d
        for a, b in SKIPS:
            if all(agree(i + d * (a + k), j + d * (b + k)) for k in range(5)):
                i, j, changed = i + d * a, j + d * b, changed + max(a, b)
                break
        else:
            return i - d, j - d, changed


def chains(c, groups):
    """Shared passages between different families: (rec, rec, start, end, start, end, changed words)."""
    tok, found = c.tok, defaultdict(dict)
    for ps in groups.values():
        if len(ps) > CAP:
            continue
        recs = [c.rec(p) for p in ps]
        for x, y in itertools.combinations(range(len(ps)), 2):
            p, q, a, b = ps[x], ps[y], recs[x], recs[y]
            if c.meta[a]['family'] == c.meta[b]['family'] or tok[p:p + GRAM] != tok[q:q + GRAM]:
                continue
            (la, ha), (lb, hb) = c.span(a), c.span(b)
            if (p > la and q > lb and tok[p - 1] == tok[q - 1]
                    and len(groups.get(gram(c, p - 1), ())) <= CAP):
                continue                        # reached from the previous word
            i0, j0, left = grow(tok, p, q, la - 1, lb - 1, -1)
            if (i0, j0) in found[a, b]:
                continue
            i1, j1, right = grow(tok, p, q, ha, hb, 1)
            if min(i1 - i0, j1 - j0) + 1 >= MIN_QUOTE:
                found[a, b][i0, j0] = (i0, i1, j0, j1, left + right)
    out = []
    for (a, b), runs in found.items():
        kept = []
        for run in sorted(runs.values()):
            if not any(k[0] <= run[0] <= k[1] and k[2] <= run[2] <= k[3] for k in kept):
                kept.append(run)
                out.append((a, b) + run)
    return out


def shared(c, groups, a0, a1, b0, b1):
    """First eight-word string of [a0,a1) that also stands in [b0,b1), formulas aside."""
    for p in range(a0, a1 - GRAM + 1):
        places = groups.get(gram(c, p), ())
        if len(places) <= CAP:
            for q in places:
                if b0 <= q <= b1 - GRAM and c.tok[p:p + GRAM] == c.tok[q:q + GRAM]:
                    return p, q
    return None


# ---------------------------------------------------------------- one junction

def case(c, host, source, changed, cue):
    """h0..h1 and s0..s1 are the first and last quoted words in the host and the source."""
    (rh, h0, h1), (rs, s0, s1) = host, source
    over = 0
    if c.edge(rs, s1) == 'M' and c.edge(rh, h1) != 'P':     # a word or two shared by chance after a real break
        over = next((k for k in (1, 2) if 'P' in (c.edge(rs, s1 - k), c.edge(rh, h1 - k))), 0)
    h1, s1 = h1 - over, s1 - over
    family = c.meta[rs]['family']
    label = '%s %d %s %d' % (c.meta[rh]['pin'], h0 - c.base[rh], c.meta[rs]['pin'], s0 - c.base[rs])
    return dict(host=rh, source=rs, h0=h0, h1=h1, s0=s0, s1=s1, words=h1 - h0 + 1, changed=changed,
                cue=cue, overrun=over, kind=c.edge(rs, s1), order=zlib.crc32(label.encode()),
                sources={family}, same_stop={family}, unit='', relevance_unit=0, rule_unit=0)


def one_source_each(c, cases):
    """Where several sources share a quoted passage, keep the one that agrees longest."""
    by_host, out = defaultdict(list), []
    for x in cases:
        by_host[x['host']].append(x)
    for r in sorted(by_host):
        kept = []
        for x in sorted(by_host[r], key=lambda x: (-x['words'], min(c.meta[x['source']]['years'] or [9999]),
                                                  c.meta[x['source']]['pin'], x['s0'])):
            hit = next((k for k in kept if x['h0'] <= k['h1'] and k['h0'] <= x['h1']), None)
            if hit is None:
                kept.append(x)
                continue
            hit['sources'] |= x['sources']
            if x['h1'] == hit['h1']:
                hit['same_stop'] |= x['sources']
        out.extend(sorted(kept, key=lambda x: x['h0']))
    return out


def direction(c, x):
    """Does the host say, within 8 words of the stop, which text to follow? No subject matter is used."""
    lex, tok, hh, sh = c.lex, c.tok, c.span(x['host'])[1], c.span(x['source'])[1]
    for p in range(x['h1'] + 1, min(hh, x['h1'] + 9)):
        a, b = (tok[q] if q < hh else 0 for q in (p + 1, p + 2))
        if tok[p] in lex['ended']:
            return 'CLOSE', p, None
        if tok[p] in lex['to'] and a in lex['last']:
            return 'TO_END', p, None
        if tok[p] in lex['to'] and (a in lex['his_words'] or (a in lex['that'] and b in lex['he_said'])):
            first = p + (2 if a in lex['his_words'] else 3)
            for j in range(first, min(first + 5, hh - 4)):      # an epithet may come between
                for q in range(x['s1'] + 1, sh - 4):
                    if tok[q:q + 5] == tok[j:j + 5]:
                        return 'TO_WORDS', p, (j, q)
            return 'TO_WORDS', p, None
    return 'NONE', None, None


def alternatives(c, x):
    """Nearest other places in the source, outside the quotation, that follow the same kind of edge."""
    hi, spots, ranked, chosen = c.span(x['source'])[1], c.edges(x['source'])[x['kind']], [], []
    for e in spots[bisect_left(spots, x['s0'] - REACH):bisect_right(spots, x['s1'] + REACH)]:
        if e + WIN < x['s0']:
            ranked.append((x['s0'] - e - WIN, e))
        elif e >= x['s1'] + WIN and e + WIN < hi:
            ranked.append((e + 1 - x['s1'], e))
    for _, e in sorted(ranked):
        if len(chosen) < MAX_ALT and all(abs(e - k) >= WIN for k in chosen):
            chosen.append(e)
    return chosen


def relevance(c, e, view):
    """Weight of rare words shared by the WIN words after e and the host's own words.

    Words of the quotation, and words standing in a shared four-word string, do not score.
    """
    own, quoted, strings = view
    t = c.tok[e + 1:e + 1 + WIN].tolist()
    literal = {k + d for k in range(len(t) - 3) if tuple(t[k:k + 4]) in strings for d in range(4)}
    stems = {c.stem(w) for k, w in enumerate(t) if k not in literal}
    total = math.fsum(c.weight(s) for s in stems if s and s in own and s not in quoted)
    return round(total, 9), len(literal)


def rank(score, others):
    below, ties = sum(o < score for o in others), sum(o == score for o in others)
    return (below + ties / 2) / len(others), below == len(others)


def judge(c, groups, x):
    tok, (hl, hh), (sl, sh) = c.tok, c.span(x['host']), c.span(x['source'])
    h0, h1, s0, s1 = x['h0'], x['h1'], x['s0'], x['s1']
    a0, b1 = max(hl, h0 - OWN), min(hh, h1 + 1 + OWN)
    x['way'], x['way_at'], x['named'] = direction(c, x)
    x['returns'] = shared(c, groups, h1 + 1, b1, s1 + 1, sh)
    hy, sy = c.meta[x['host']]['years'], c.meta[x['source']]['years']
    x['dates'] = ('unknown' if not hy or not sy else 'source_first' if max(sy) < min(hy)
                  else 'host_first' if max(hy) < min(sy) else 'overlap')
    x['alts'], x['alt_scores'], x['score'], x['literal'], x['u'], x['top'] = [], [], None, None, None, None
    if x['dates'] == 'host_first':
        x['status'] = 'DATED_OTHER_WAY'
    elif shared(c, groups, a0, h0, max(sl, s0 - OWN), s0):
        x['status'] = 'PARALLEL'
    elif x['returns']:
        x['status'] = 'RETURNS'
    elif s1 == sh - 1:
        x['status'] = 'SOURCE_ENDS'
    elif sh - 1 - s1 < WIN:
        x['status'] = 'SHORT_REMAINDER'
    elif (h0 - a0) + (b1 - h1 - 1) < MIN_OWN:
        x['status'] = 'LITTLE_HOST_TEXT'
    else:
        x['alts'] = alternatives(c, x)
        x['status'] = 'TESTABLE' if len(x['alts']) >= MIN_ALT else 'FEW_ALTERNATIVES'
    if x['alts']:
        own = tok[a0:h0].tolist() + [0] + tok[h1 + 1:b1].tolist()
        x['view'] = ({c.stem(t) for t in own}, {c.stem(t) for t in tok[h0:h1 + 1]},
                     {tuple(own[k:k + 4]) for k in range(len(own) - 3)})
        x['score'], x['literal'] = relevance(c, s1, x['view'])
        x['alt_scores'] = [relevance(c, e, x['view'])[0] for e in x['alts']]
        x['u'], x['top'] = rank(x['score'], x['alt_scores'])
    return x


# ---------------------------------------------------------------- independent units and comparison

def keys(c, groups, x):
    """Two cases with a key in common are not independent: same host family or same quoted words."""
    out = {('family', c.meta[x['host']]['family'])}
    for p in range(x['h0'], x['h1'] - GRAM + 2):
        h = gram(c, p)
        if len(groups.get(h, ())) <= CAP:
            out.add(h)
    return out


def cluster(c, groups, cases):
    head, seen = list(range(len(cases))), {}

    def find(i):
        while head[i] != i:
            head[i] = head[head[i]]
            i = head[i]
        return i
    for i, x in enumerate(cases):
        for k in keys(c, groups, x):
            if k in seen:
                a, b = find(i), find(seen[k])
                head[max(a, b)] = min(a, b)
            else:
                seen[k] = i
    for i, x in enumerate(cases):
        x['unit'] = find(i) + 1


def match(c, groups, units, pool):
    """Up to MATCHES ordinary reuses for each unit: same author, same edge, at most twice or half the length."""
    used, sets = set(), [[] for _ in units]
    pool = [(x, keys(c, groups, x)) for x in pool]
    for _ in range(MATCHES):
        for n, u in enumerate(units):
            best = None
            for x, k in pool:
                if x['kind'] != u['kind'] or c.meta[x['host']]['panel'] != c.meta[u['host']]['panel']:
                    continue
                gap = abs(math.log(x['words'] / u['words']))
                if gap <= math.log(2) + 1e-9 and (best is None or (gap, x['order']) < best[0]) and not k & used:
                    best = ((gap, x['order']), x, k)
            if best:
                sets[n].append(best[1])
                used |= best[2]
    return sets


def compare(units, sets):
    """How often would picking one member of each matched set at random do as well as the announced one?"""
    rows = [[u['u']] + [x['u'] for x in s] for u, s in zip(units, sets) if s]
    done = [u for u, s in zip(units, sets) if s]
    if not rows:
        return dict(units=0)
    rng, seen = random.Random(SEED), sum(r[0] for r in rows)
    hits = sum(sum(rng.choice(r) for r in rows) >= seen - 1e-9 for _ in range(DRAWS))
    return dict(units=len(rows), mean_rank_announced=round(seen / len(rows), 4),
                mean_rank_ordinary=round(sum(sum(r[1:]) / len(r[1:]) for r in rows) / len(rows), 4),
                stop_ranked_first=round(sum(u['top'] for u in done) / len(done), 4),
                p=round((1 + hits) / (1 + DRAWS), 5))


def planted(c, cases):
    """Can the score notice relevant words at all? Uses host words from just outside the scored context."""
    ranks, seen = [], set()
    for x in cases:
        family, (hl, hh) = c.meta[x['host']]['family'], c.span(x['host'])
        if x['h0'] - OWN - WIN >= hl:
            e = x['h0'] - OWN - WIN - 1
        elif x['h1'] + OWN + WIN < hh:
            e = x['h1'] + OWN
        else:
            continue
        if family not in seen:
            seen.add(family)
            ranks.append(rank(relevance(c, e, x['view'])[0], x['alt_scores'])[0])
    return dict(cases=len(ranks), mean_rank=round(sum(ranks) / len(ranks), 4) if ranks else None)


def ways(c, cases):
    """What the host says at the stop, and whether it comes back to the source."""
    n = len(cases)
    named = [x for x in cases if x['way'] == 'TO_WORDS']
    back = [x for x in cases if x['returns']]
    return dict(units=n, says=dict(sorted(Counter(x['way'] for x in cases).items())),
                share_with_a_direction=round(sum(x['way'] != 'NONE' for x in cases) / n, 4) if n else None,
                to_words=len(named), to_words_found_beyond_stop=sum(x['named'] is not None for x in named),
                returns_to_source=len(back), returns_without_a_direction=sum(x['way'] == 'NONE' for x in back),
                returns_at_the_very_next_word=sum(x['returns'][1] == x['s1'] + 1 for x in back))


def edges_at_stop(c, cases):
    if not cases:
        return dict(units=0)
    base = []
    for x in cases:
        e = c.edges(x['source'])
        base.append((len(e['P']) + len(e['O'])) / sum(map(len, e.values())))
    return dict(units=len(cases), stops=dict(sorted(Counter(x['kind'] for x in cases).items())),
                share_at_edge=round(sum(x['kind'] != 'M' for x in cases) / len(cases), 4),
                share_of_all_source_words_at_edge=round(sum(base) / len(base), 4))


# ---------------------------------------------------------------- files

def load_meta(raw):
    csv.field_size_limit(10 ** 9)
    years, meta = {}, {}
    with open(os.path.join(raw, 'catalog.csv'), encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            years[(row.get('PIN') or '').strip()] = [int(y) for y in re.findall(r'1[89]\d\d', row.get('Date') or '')]
    with open(os.path.join(raw, 'records.csv'), encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            pin = row['pin'].strip()
            meta[pin] = dict(pin=pin, family=row['family'].strip() or pin, panel=row['panel'].strip(),
                             split=int(row['split']), years=years.get(pin, []))
    return meta


def load_corpus(raw, meta, keep):
    vocab, number = {}, {}
    with open(os.path.join(raw, 'forms-index.tsv'), encoding='utf-8') as f:
        for line in f:
            part = line.rstrip('\r\n').split('\t')
            word = fold(part[2]) if len(part) > 2 else ''
            if word:
                number[int(part[0])] = vocab.setdefault(word, len(vocab) + 1)
    c, bad, unknown, loaded = Corpus(vocab), [], 0, set()
    with open(os.path.join(raw, 'records.tsv'), encoding='utf-8') as f:
        for line in f:
            if not line.strip():
                continue
            pin = line.split(None, 1)[0]
            if pin not in keep:
                continue                        # sealed records are never parsed
            part = line.split()
            try:
                n = int(part[4])
                ends = [int(v) for v in part[5:5 + n]]
                total = int(part[5 + n])
                ids = [int(v) for v in part[6 + n:] if v]
            except (ValueError, IndexError):
                bad.append(pin)
                continue
            if len(ids) != total or len(ends) != n or (ends[-1] if ends else 0) != total or ends != sorted(ends):
                bad.append(pin)
                continue
            row = []
            for i in ids:
                t = number.get(i)
                if t is None:                   # an unknown word never matches anything
                    unknown += 1
                    t = -unknown
                row.append(t)
            c.add(meta[pin], ends, row)
            loaded.add(pin)
    return c, dict(records_loaded=len(loaded), words_loaded=len(c.tok), records_rejected=sorted(bad)[:50],
                   records_rejected_count=len(bad), records_missing=len(keep - loaded - set(bad)),
                   unknown_words=unknown, listed_words_absent_from_index=sorted(
                       k + ':' + fold(w) for k, v in LEX.items() for w in v.split() if fold(w) not in vocab))


def written(c, raw, spots):
    """Original spelling at the same positions. The folded form in [brackets] marks a row that does not line up."""
    rows, text, missed = {}, {}, 0
    for p in spots:
        pin, n, _ = c.where(p)
        rows[pin, str(n)] = []
    with open(os.path.join(raw, 'forms.tsv'), encoding='utf-8') as f:
        for line in f:
            part = line.split('\t', 2)
            if len(part) == 3 and (part[0], part[1]) in rows:
                rows[part[0], part[1]].extend(w for w in part[2].rstrip('\r\n').split('\t') if w)
    for p in spots:
        pin, n, w = c.where(p)
        a, b = c.para(c.rec(p), n)
        if len(rows[pin, str(n)]) == b - a:
            text[p] = rows[pin, str(n)][w - 1]
        else:
            missed += 1
            text[p] = '[%s]' % c.word.get(c.tok[p], '?')
    return text, missed


def table(path, header, rows, tab=False):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        out = csv.writer(f, delimiter='\t' if tab else ',', lineterminator='\n')
        out.writerow(header)
        out.writerows(rows)


def packet(c, raw, out, blocks):
    """Text in reading/, roles and coordinates in key/. The quotation itself is not shown."""
    rng, order = random.Random(SEED + 1), list(blocks)
    rng.shuffle(order)
    plan, key = [], []
    for n, (group, x) in enumerate(order, 1):
        (hl, hh), sh = c.span(x['host']), c.span(x['source'])[1]
        options = [('source_next', x['s1'] + 1, min(sh, x['s1'] + 1 + WIN))]
        if x['alts']:
            options.append(('source_elsewhere', x['alts'][0] + 1, x['alts'][0] + 1 + WIN))
        other = [y for _, y in order[n:] + order[:n - 1]
                 if y['alts'] and c.meta[y['host']]['panel'] == c.meta[x['host']]['panel']
                 and c.meta[y['source']]['family'] != c.meta[x['source']]['family']]
        other.sort(key=lambda y: y['kind'] != x['kind'])
        if other:
            options.append(('other_source', other[0]['alts'][-1] + 1, other[0]['alts'][-1] + 1 + WIN))
        if hh - x['h1'] - 1 >= MIN_OWN:
            options.append(('host_next', x['h1'] + 1, min(hh, x['h1'] + 1 + WIN)))
        options = [o for o in options if o[1] < o[2]]
        rng.shuffle(options)
        plan.append((n, 'before', max(hl, x['h0'] - WIN), x['h0']))
        for letter, (role, a, b) in zip('ABCD', options):
            plan.append((n, letter, a, b))
            key.append((n, letter, role, group, x['id'], c.at(a), c.at(min(b, a + NEAR) - 1), c.at(b - 1)))
    text, missed = written(c, raw, {p for _, _, a, b in plan for p in range(a, b)})

    def words(a, b):
        return ' '.join(text[p] for p in range(a, b))
    near, beyond, answers = [], [], []
    for n, letter, a, b in plan:
        if letter == 'before':
            near.append((n, letter, words(a, b)))
            continue
        near.append((n, letter, words(a, min(b, a + NEAR))))
        beyond.append((n, letter, words(min(b, a + NEAR), b)))
        answers.extend((n, letter, stage, '', '', '', '') for stage in ('near', 'beyond'))
    table(os.path.join(out, 'reading', '1-near.tsv'), ('block', 'option', 'text'), near, True)
    table(os.path.join(out, 'reading', '2-beyond.tsv'), ('block', 'option', 'text'), beyond, True)
    table(os.path.join(out, 'reading', 'answers.tsv'),
          ('block', 'option', 'stage', 'connects_0_1_2', 'which_words_connect', 'literal_reading', 'recognized_text'),
          answers, True)
    table(os.path.join(out, 'key', 'key.tsv'),
          ('block', 'option', 'role', 'group', 'case', 'first_word', 'last_near_word', 'last_word'), key, True)
    return dict(blocks=len(order), words_shown_in_search_spelling=missed)


HEADER = ('case group unit relevance_unit rule_unit status author host_family source_family host_split source_split '
          'dates cue_end host_first host_last source_first source_last quoted_words changed_words overrun_trimmed '
          'edge host_next source_next source_window_end source_families source_families_same_stop says says_at '
          'named_in_host named_in_source returns_in_host returns_in_source score rank ranked_first literal_words '
          'alternative_stops alternative_scores').split()


def row(c, group, x):
    h, s = c.meta[x['host']], c.meta[x['source']]
    hh, sh = c.span(x['host'])[1], c.span(x['source'])[1]

    def at(p):
        return '' if p is None else c.at(p)

    def pair(v):
        return (at(v[0]), at(v[1])) if v else ('', '')
    return (x['id'], group, x['unit'], x['relevance_unit'], x['rule_unit'], x['status'], h['panel'], h['family'],
            s['family'], h['split'], s['split'], x['dates'], at(x['cue']), at(x['h0']), at(x['h1']), at(x['s0']),
            at(x['s1']), x['words'], x['changed'], x['overrun'], x['kind'],
            at(x['h1'] + 1 if x['h1'] + 1 < hh else None), at(x['s1'] + 1 if x['s1'] + 1 < sh else None),
            at(min(sh - 1, x['s1'] + WIN)), len(x['sources']), len(x['same_stop']), x['way'], at(x['way_at']),
            *pair(x['named']), *pair(x['returns']), '' if x['score'] is None else x['score'],
            '' if x['u'] is None else round(x['u'], 4), '' if x['top'] is None else int(x['top']),
            '' if x['literal'] is None else x['literal'], ' '.join(c.at(e) for e in x['alts']),
            ' '.join(str(v) for v in x['alt_scores']))


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for part in iter(lambda: f.read(1 << 20), b''):
            h.update(part)
    return h.hexdigest()


# ---------------------------------------------------------------- invented examples

def checks():
    vocab = {}

    def num(w):
        return vocab.setdefault(w, len(vocab) + 1)

    def many(name, n):
        return [name + str(k) for k in range(n)]
    for words in LEX.values():
        for w in words.split():
            num(fold(w))
    cue, quote, tail = [fold(w) for w in 'نزل من قبل'.split()], many('q', 20), many('s', 175)
    texts = {
        'X': [many('a', 30) + cue, quote, [fold('الي'), fold('قوله')] + tail[40:50] + many('b', 30)],
        'Y': [many('c', 30) + cue, quote, many('d', 30) + [tail[2], tail[5]] + many('e', 30)],
        'S': [many('t', 5), quote[:7] + ['z'] + quote[8:]] + [tail[k:k + 35] for k in range(0, 175, 35)]}
    for k in range(60):
        texts['F%d' % k] = [many('f%d_' % k, 12)]
    rows = [(p, [[num(w) for w in part] for part in parts]) for p, parts in texts.items()]
    c = Corpus(vocab)
    for pin, parts in rows:
        c.add(dict(pin=pin, family=pin, panel='T', split=0, years=[]),
              list(itertools.accumulate(map(len, parts))), [t for part in parts for t in part])
    c.count_words()
    groups = repeated(c)
    runs = {(c.meta[r[0]]['pin'], c.meta[r[1]]['pin']): r for r in chains(c, groups)}
    got = []
    for host in 'XY':
        a, b, h0, h1, s0, s1, changed = runs[host, 'S']
        x = judge(c, groups, case(c, (a, h0, h1), (b, s0, s1), changed, c.cue_before(a, h0)))
        got.append((c.at(x['cue']), c.at(x['h0']), c.at(x['h1']), c.at(x['s0']), c.at(x['s1']), x['changed'],
                    x['kind'], x['way'], x['status'], c.at(x['named'][1]) if x['named'] else None, x['u'], x['top']))
    want = [('X:1:33', 'X:2:1', 'X:2:20', 'S:2:1', 'S:2:20', 1, 'P', 'TO_WORDS', 'RETURNS', 'S:4:6', None, None),
            ('Y:1:33', 'Y:2:1', 'Y:2:20', 'S:2:1', 'S:2:20', 1, 'P', 'NONE', 'TESTABLE', None, 1.0, True)]
    if got != want:
        sys.exit('Invented examples failed.\n got %r\nwant %r' % (got, want))


# ---------------------------------------------------------------- the study

def main(argv):
    if argv == ['--check']:
        checks()
        print('invented examples passed')
        return
    if len(argv) not in (2, 4) or (len(argv) == 4 and argv[2] != '--holdout'):
        sys.exit(__doc__)
    raw, out, holdout = os.path.abspath(argv[0]), os.path.abspath(argv[1]), len(argv) == 4
    if os.path.exists(out) and (not os.path.isdir(out) or os.listdir(out)):
        sys.exit('OUT must be new or empty: ' + out)
    if os.path.commonpath([raw, out]) == raw:
        sys.exit('OUT must be outside RAW')
    checks()
    inputs = {n: sha(os.path.join(raw, n))
              for n in ('forms.tsv', 'forms-index.tsv', 'records.csv', 'records.tsv', 'catalog.csv')}
    script = sha(os.path.abspath(__file__))
    if holdout:
        with open(os.path.join(argv[3], 'summary.json'), encoding='utf-8') as f:
            dev = json.load(f)
        if dev.get('run') != 'development' or dev.get('script_sha256') != script or dev.get('inputs') != inputs:
            sys.exit('The development run used another script or other inputs. The holdout stays closed.')
        if not dev.get('usable'):
            sys.exit('The development run was not usable. The holdout stays closed.')

    meta = load_meta(raw)
    authors = {p for p, m in meta.items() if m['panel'] in ('BB', 'BH')}
    keep = {p for p in authors if holdout or meta[p]['split'] in DEV or p in (KNOWN_HOST, KNOWN_SOURCE)}
    c, loading = load_corpus(raw, meta, keep)
    if loading['records_rejected_count'] + loading['records_missing'] > 0.01 * len(keep):
        sys.exit('Too many unreadable records: ' + json.dumps(loading))
    sides = defaultdict(set)
    for p in authors:
        sides[meta[p]['family']].add(meta[p]['split'] in DEV)
    loading.update(records_sealed=len(authors - keep), families_on_both_sides=sum(len(v) > 1 for v in sides.values()))
    c.count_words()
    groups = repeated(c)
    runs = chains(c, groups)

    # The known example and everything related to it.
    recs = {m['pin']: r for r, m in enumerate(c.meta)}
    families = {meta[p]['family'] for p in (KNOWN_HOST, KNOWN_SOURCE) if p in meta}
    known_strings, known, example = set(), dict(stop_found=False), None
    first, last = KNOWN_PARAS
    if KNOWN_HOST in recs and len(c.ends[recs[KNOWN_HOST]]) >= last:
        r = recs[KNOWN_HOST]
        lo, hi = c.para(r, first)[0], c.para(r, last)[1]
        known_strings = {gram(c, p) for p in range(lo, hi - GRAM + 1)}
        for a, b, i0, i1, j0, j1, changed in runs:
            sides_ = {c.meta[a]['pin']: (a, i0, i1), c.meta[b]['pin']: (b, j0, j1)}
            if set(sides_) == {KNOWN_HOST, KNOWN_SOURCE}:
                h, s = sides_[KNOWN_HOST], sides_[KNOWN_SOURCE]
                if h[1] < hi and h[2] >= lo and (example is None or h[2] - h[1] + 1 > example['words']):
                    example = case(c, h, s, changed, c.cue_before(r, h[1]))
        if example:
            judge(c, groups, example)['id'] = 'known'
            known = dict(stop_found=example['h1'] == hi - 1, announcement_found=example['cue'] is not None,
                         host=[c.at(example['h0']), c.at(example['h1'])],
                         source=[c.at(example['s0']), c.at(example['s1'])], says=example['way'],
                         status=example['status'], rank=example['u'], ranked_first=example['top'])

    def is_known(x):
        return (c.meta[x['host']]['family'] in families or c.meta[x['source']]['family'] in families
                or any(k in known_strings for k in keys(c, groups, x)))

    announced, plain, skipped = [], [], Counter()
    for a, b, i0, i1, j0, j1, changed in runs:
        one, two = (a, i0, i1), (b, j0, j1)
        cue1, cue2 = c.cue_before(a, i0), c.cue_before(b, j0)
        if c.meta[a]['panel'] != c.meta[b]['panel']:
            skipped['two_authors_announced' if (cue1 is None) != (cue2 is None) else 'two_authors_other'] += 1
        elif cue1 is not None and cue2 is not None:
            skipped['announced_on_both_sides'] += 1
        elif cue1 is not None:
            announced.append(case(c, one, two, changed, cue1))
        elif cue2 is not None:
            announced.append(case(c, two, one, changed, cue2))
        else:
            x = case(c, one, two, changed, None)
            plain.append(x if x['order'] & 1 else case(c, two, one, changed, None))
    before = len(announced)
    announced = [x for x in announced if not is_known(x)]
    skipped['related_to_known_example'] = before - len(announced)
    announced = one_source_each(c, announced)
    for x in announced:
        judge(c, groups, x)
    cluster(c, groups, announced)
    used = set().union(*(keys(c, groups, x) for x in announced)) if announced else set()

    def on_this_side(x):
        return (c.meta[x['host']]['split'] not in DEV) == holdout
    if holdout:
        opened = {x['unit'] for x in announced if not on_this_side(x)}
        skipped['units_with_a_development_host'] = len(opened)
        announced = [x for x in announced if x['unit'] not in opened]

    units, rule_units = [], []
    for n in sorted({x['unit'] for x in announced}):
        group = [x for x in announced if x['unit'] == n]
        fit = [x for x in group if x['status'] == 'TESTABLE']
        if fit:
            best = min(fit, key=lambda x: (-x['words'], x['h0']))
            best['relevance_unit'] = 1
            units.append(best)
        stops = [x for x in group if x['status'] not in ('PARALLEL', 'DATED_OTHER_WAY', 'SOURCE_ENDS')]
        if stops:
            best = min(stops, key=lambda x: x['h0'])
            best['rule_unit'] = 1
            rule_units.append(best)

    pool = []
    for x in sorted(one_source_each(c, plain), key=lambda x: (x['order'], x['h0'])):
        if len(pool) < PLAIN_LIMIT and on_this_side(x) and not is_known(x) and not keys(c, groups, x) & used:
            pool.append(judge(c, groups, x))
    fit = [x for x in pool if x['status'] == 'TESTABLE']
    sets = match(c, groups, units, fit)
    ordinary, seen = [], set()
    for x in pool:
        family = c.meta[x['host']]['family']
        if x['status'] not in ('PARALLEL', 'DATED_OTHER_WAY', 'SOURCE_ENDS') and family not in seen:
            seen.add(family)
            ordinary.append(x)

    test, plant = compare(units, sets), planted(c, fit)
    sources = Counter(c.meta[u['source']]['family'] for u, s in zip(units, sets) if s)
    if sources:
        top = min(sources, key=lambda k: (-sources[k], k))
        left = [(u, s) for u, s in zip(units, sets) if c.meta[u['source']]['family'] != top]
        test['largest_source_family_units'] = sources[top]
        test['without_largest_source_family'] = compare([u for u, _ in left], [s for _, s in left])
    rule = ways(c, rule_units)
    usable = bool(known['stop_found'] and plant['cases'] >= MIN_PLANTED and plant['mean_rank'] >= PLANT_FLOOR)

    if test['units'] < MIN_UNITS:
        stop_answer = 'NO_DATA'
    else:
        rest = test['without_largest_source_family']
        steady = rest['units'] > 0 and rest['mean_rank_announced'] > rest['mean_rank_ordinary']
        if test['p'] >= ALPHA or test['mean_rank_announced'] <= test['mean_rank_ordinary'] or not steady:
            stop_answer = 'NOT_SHOWN'
        else:
            stop_answer = 'PRECISE' if test['stop_ranked_first'] >= 0.5 else 'RELEVANT_NOT_PRECISE'
    stated = rule['units'] - rule['says'].get('NONE', 0)
    if rule['units'] < MIN_UNITS:
        rule_answer = 'NO_DATA'
    elif stated * 2 >= rule['units'] and rule['to_words_found_beyond_stop'] >= 0.8 * rule['to_words']:
        rule_answer = 'USUALLY_STATED'
    else:
        rule_answer = 'SOMETIMES_STATED' if stated >= 3 else 'NOT_STATED'

    for n, x in enumerate(announced, 1):
        x['id'] = 'a%04d' % n
    controls = [x for s in sets for x in s]
    for n, x in enumerate(controls, 1):
        x['id'] = 'o%04d' % n
    os.makedirs(os.path.join(out, 'reading'))
    os.makedirs(os.path.join(out, 'key'))
    chosen = [(u, s[0]) for u, s in zip(units, sets) if s]
    random.Random(SEED + 2).shuffle(chosen)
    blocks = [b for u, o in chosen[:MAX_BLOCKS] for b in (('announced', u), ('ordinary', o))]
    if example and not holdout:
        blocks.append(('known_not_counted', example))
    reading = packet(c, raw, out, blocks)
    table(os.path.join(out, 'junctions.csv'), HEADER,
          [row(c, 'announced', x) for x in announced] + [row(c, 'ordinary', x) for x in controls]
          + ([row(c, 'known_not_counted', example)] if example else []))
    summary = dict(
        run='holdout' if holdout else 'development', usable=usable,
        answer=dict(stop=stop_answer if holdout else 'DEVELOPMENT_ONLY: ' + stop_answer,
                    rule=rule_answer if holdout else 'DEVELOPMENT_ONLY: ' + rule_answer),
        known_example=known, planted_relevance=plant, relevance=test, direction=rule,
        direction_in_ordinary_reuse=ways(c, ordinary),
        editorial_edges=dict(announced=edges_at_stop(c, rule_units), ordinary=edges_at_stop(c, ordinary)),
        counts=dict(shared_passages=len(runs), announced=len(announced), units=len({x['unit'] for x in announced}),
                    announced_status=dict(sorted(Counter(x['status'] for x in announced).items())),
                    ordinary_judged=len(pool), ordinary_status=dict(sorted(Counter(x['status'] for x in pool).items())),
                    set_aside=dict(sorted(skipped.items()))),
        reading=reading, loading=loading, settings=SETTINGS, word_lists_sha256=hashlib.sha256(
            json.dumps(LEX, sort_keys=True).encode()).hexdigest(), script_sha256=script, inputs=inputs)
    with open(os.path.join(out, 'summary.json'), 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=1)
        f.write('\n')
    print('%s run written to %s' % (summary['run'], out))


if __name__ == '__main__':
    main(sys.argv[1:])
