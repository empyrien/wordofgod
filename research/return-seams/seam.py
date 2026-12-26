#!/usr/bin/env python3
"""Does an author's return to interrupted wording show which pieces belong together?

Usage: python3 -B seam.py RAW OUT

Reads catalog.csv, records.csv, records.tsv, forms-index.tsv and forms.tsv in RAW.
Writes summary.json, returns.csv, witnesses.csv, grid.csv, packet.csv and
packet-key.csv in OUT. No source wording is written. See seam.md for the method.

Shape of a seam, in reading order:

    A | phrase | D1 ... D2 | phrase | B

A and B are the words outside the two copies of the phrase. D1 and D2 are the
first and last words of what stands between them. Offline, Python 3.9, standard
library only. All settings were fixed before any data were seen.
"""

import csv
import html
import json
import math
import random
import re
import sys
import unicodedata
from array import array
from bisect import bisect_right
from collections import namedtuple
from itertools import groupby
from pathlib import Path

RUN = 4                        # consecutive words that must recur
MERGE = 3                      # changed words tolerated inside a repeated phrase
PHRASE_MAX = 20                # longest phrase, in words
GAP_MAX = 600                  # longest interruption, in words
LENGTH = 20                    # words read on each side (primary)
LENGTHS = (12, 20, 30)         # sensitivity
CEILING = 0.10                 # a content word is in at most this share of families
CEILINGS = (0.05, 0.10, 0.20)  # sensitivity
DISTINCTIVE = 5                # phrase in at most this many families
STOCK = 50                     # phrase in at least this many families
DUMMIES = 4                    # matched places without a repeated phrase, per seam
CLEAN = 2                      # shared words needed for a listed return
BLOCK = 40                     # words per block when learning which words go together
ASSOC_SEAMS = 4000             # largest number of seams per kind in that check
ASSOC_PER_FAMILY = 3
ASSOC_FAMILIES = 5             # a word must be in this many families to be used there
ASSOC_TOGETHER = 3             # blocks in which two words must meet
ASSOC_RATIO = 4                # and how many times more often than chance
EDGE = 3                       # words on each side in the search for shorter copies
PACKET = 20                    # matched triples for readers
FAMILIES_MIN = 100             # needed in each part
FOCUS = ('BH', 'BB')
PARTS = {0: 'one', 1: 'one', 2: 'one', 3: 'two', 4: 'two'}


def stop(message):
    raise SystemExit('seam.py: ' + message)


class Rec:
    __slots__ = ('pin', 'family', 'panel', 'lang', 'split', 'start', 'n', 'ends')


class Seam:
    """s1:e1 and s2:e2 are the two copies, counted from 0 within the record."""
    __slots__ = ('rec', 's1', 'e1', 's2', 'e2', 'keys', 'families', 'kind')


Row = namedtuple('Row', 'm place counts deltas dummy planted planted_counts')


# ---------------------------------------------------------------- reading files

def load_index(path):
    words = {}
    with open(path, encoding='utf-8-sig', newline='\n') as f:
        for line in f:
            line = line.rstrip('\r\n')
            if not line:
                continue
            cells = line.split('\t')
            if len(cells) < 3:
                stop('forms-index.tsv has a row with fewer than three cells')
            words[int(cells[0])] = cells[2]
    return words


def load_records(raw):
    listed = {}
    with open(raw / 'records.csv', encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            listed[row['pin']] = row
    recs, toks = [], array('I')
    notes = {'empty_records': 0, 'not_in_records_csv': 0, 'family_or_split_differs': 0}
    with open(raw / 'records.tsv', encoding='utf-8-sig', newline='\n') as f:
        for line in f:
            c = line.split()
            if not c:
                continue
            n = int(c[4])
            ends = [int(x) for x in c[5:5 + n]]
            total = int(c[5 + n])
            ids = c[6 + n:]
            if len(ids) != total or (ends[-1] if ends else 0) != total:
                stop('token counts disagree in records.tsv for ' + c[0])
            if not total:
                notes['empty_records'] += 1
                continue
            r = Rec()
            r.pin, r.family, r.lang, r.split = c[0], c[1], c[2], int(c[3])
            if r.split not in PARTS:
                stop('split outside 0..4 for ' + r.pin)
            row = listed.get(r.pin)
            if row is None:
                notes['not_in_records_csv'] += 1
                r.panel = r.pin[:2]
            else:
                r.panel = row['panel']
                if row['family'] != r.family or row['split'].strip() != c[3]:
                    notes['family_or_split_differs'] += 1
            r.start, r.n, r.ends = len(toks), total, ends
            toks.extend(map(int, ids))
            recs.append(r)
    recs.sort(key=lambda r: (r.family, r.pin))
    return recs, toks, notes


def manuscript_counts(path):
    csv.field_size_limit(2 ** 31 - 1)
    out = {}
    with open(path, encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            pin = re.sub(r'<[^>]*>', '', row.get('PIN') or '').strip()
            text = html.unescape(re.sub(r'<[^>]*>', '', row.get('Manuscripts') or ''))
            out[pin] = sum(1 for x in re.split('[,;]', text)
                           if any(ch.isalnum() for ch in x))
    return out


# ----------------------------------------------------------------- word handling

LETTERS = str.maketrans({'ى': 'ي', 'ی': 'ي', 'ک': 'ك', 'ة': 'ه', 'ە': 'ه', 'ہ': 'ه',
                         'ٱ': 'ا', 'ء': None, 'ـ': None})
PREFIXES = ('وال', 'بال', 'كال', 'فال', 'لل', 'ال')
SUFFIXES = ('ها', 'هم', 'كم', 'نا', 'ان', 'ات', 'ون', 'ين', 'يه', 'ه', 'ي', 'ك')


def stem(word):
    """Remove marks, one common prefix and one common ending, keeping 3 letters."""
    w = ''.join(ch for ch in unicodedata.normalize('NFKD', word)
                if unicodedata.category(ch) not in ('Mn', 'Cf')).translate(LETTERS)
    for p in PREFIXES:
        if w.startswith(p) and len(w) - len(p) >= 3:
            w = w[len(p):]
            break
    else:
        if w.startswith('و') and len(w) >= 4:
            w = w[1:]
    for s in SUFFIXES:
        if w.endswith(s) and len(w) - len(s) >= 3:
            return w[:-len(s)]
    return w


def stem_tokens(words, toks):
    missing = [x for x in set(toks) if x not in words]
    if missing:
        stop('%d identifiers are absent from forms-index.tsv' % len(missing))
    number, stems, table = {}, [], [0] * (max(words) + 1)
    for i, w in words.items():
        s = stem(w)
        if s not in number:
            number[s] = len(stems)
            stems.append(s)
        table[i] = number[s]
    return stems, array('I', map(table.__getitem__, toks))


def families_per_stem(recs, stok, size):
    df, families = array('I', [0]) * size, 0
    for _, group in groupby(recs, key=lambda r: r.family):
        seen = set()
        for r in group:
            seen.update(stok[r.start:r.start + r.n])
        for s in seen:
            df[s] += 1
        families += 1
    return df, families


def content_flags(stems, df, families, ceiling):
    limit = ceiling * families
    return bytearray(1 if len(s) >= 3 and s.isalpha() and df[i] <= limit else 0
                     for i, s in enumerate(stems))


# ----------------------------------------------------------------- finding seams

def keys_of(t, base, size):
    """One integer for every run of `size` consecutive words."""
    out = list(t[:max(0, len(t) - size + 1)])
    for j in range(1, size):
        out = [k * base + x for k, x in zip(out, t[j:])]
    return out


def regions(t, base):
    """Phrases built on a run of four words that occurs exactly twice in the record."""
    first, second, many = {}, {}, set()
    for p, k in enumerate(keys_of(t, base, RUN)):
        if k not in first:
            first[k] = p
        elif k not in second:
            second[k] = p
        else:
            many.add(k)
    far = GAP_MAX + 2 * PHRASE_MAX
    pairs = sorted((first[k], j) for k, j in second.items()
                   if k not in many and RUN <= j - first[k] <= far)
    n, found, covered = len(t), [], {}
    for i, j in pairs:
        if covered.get(j - i, -1) >= i + RUN:
            continue
        s1, e1, s2, e2 = i, i + RUN, j, j + RUN
        while s1 > 0 and s2 > e1 and t[s1 - 1] == t[s2 - 1]:
            s1, s2 = s1 - 1, s2 - 1
        while e2 < n and e1 < s2 and t[e1] == t[e2]:
            e1, e2 = e1 + 1, e2 + 1
        covered[j - i] = e1
        found.append((s1, e1, s2, e2))
    found.sort()
    merged = []
    for r in found:
        if merged:
            m = merged[-1]
            if 0 <= r[0] - m[1] <= MERGE and 0 <= r[2] - m[3] <= MERGE:
                merged[-1] = (m[0], r[1], m[2], r[3])
                continue
        merged.append(r)
    least = min(LENGTHS)
    return [(s1, e1, s2, e2) for s1, e1, s2, e2 in merged
            if e1 - s1 <= PHRASE_MAX and e2 - s2 <= PHRASE_MAX
            and 2 * least <= s2 - e1 <= GAP_MAX and s1 >= least and e2 + least <= n]


def find_seams(recs, toks, base):
    seams = []
    for r in recs:
        if r.n < 4 * min(LENGTHS) + 2 * RUN:
            continue
        t = list(toks[r.start:r.start + r.n])
        for s1, e1, s2, e2 in regions(t, base):
            m = Seam()
            m.rec, m.s1, m.e1, m.s2, m.e2 = r, s1, e1, s2, e2
            m.keys = tuple(set(keys_of(t[s1:e1], base, RUN))
                           & set(keys_of(t[s2:e2], base, RUN)))
            seams.append(m)
    return seams


def classify(seams, recs, toks, base):
    """Kind depends only on how many families contain the phrase's rarest four words."""
    seen, last = {k: 0 for m in seams for k in m.keys}, {}
    for r in recs:
        for k in keys_of(toks[r.start:r.start + r.n], base, RUN):
            if k in seen and last.get(k) != r.family:
                last[k] = r.family
                seen[k] += 1
    for m in seams:
        m.families = min(seen[k] for k in m.keys)
        m.kind = ('distinctive' if m.families <= DISTINCTIVE
                  else 'stock' if m.families >= STOCK else 'middle')
        m.keys = None


def drop_copies(seams, toks):
    """Keep the first of any seams whose outer edge is the same seven words.

    Catalogue order, with the two main authors ahead of later quotations.
    """
    used, kept = set(), []
    for m in sorted(seams, key=lambda m: m.rec.panel not in FOCUS):
        o = m.rec.start
        left = ('left',) + tuple(toks[o + m.s1 - 3:o + m.s1 + RUN])
        right = ('right',) + tuple(toks[o + m.e2 - RUN:o + m.e2 + 3])
        if left not in used and right not in used:
            kept.append(m)
        used.add(left)
        used.add(right)
    return kept


# ------------------------------------------------------------------- comparisons

def eligible(m, length):
    return (m.s1 >= length and m.e2 + length <= m.rec.n
            and m.s2 - m.e1 >= 2 * length)


def real_place(m, length):
    """Starts of A, D1, D2 and B, then the first copy of the phrase."""
    o = m.rec.start
    return (o + m.s1 - length, o + m.e1, o + m.s2 - length, o + m.e2,
            o + m.s1, o + m.e1)


def shifted(place, delta):
    return tuple(x + delta for x in place)


def flanks(stok, flag, place, length):
    phrase = set(stok[place[4]:place[5]])
    return [{s for s in stok[x:x + length] if flag[s]} - phrase for x in place[:4]]


def shared(stok, flag, place, length):
    """Different content words common to A-B, A-D2 and D1-B."""
    a, d1, d2, b = flanks(stok, flag, place, length)
    return len(a & b), len(a & d2), len(d1 & b)


def turn(c):
    """Positive when A goes with B better than either goes with the interruption."""
    return c[0] - (c[1] + c[2]) / 2


def shares_run(x, y):
    runs = {tuple(x[i:i + RUN]) for i in range(len(x) - RUN + 1)}
    return any(tuple(y[i:i + RUN]) in runs for i in range(len(y) - RUN + 1))


def dummy_shifts(m, length, toks):
    """Same record and distances, away from the phrase, with no repeated run."""
    wide = max(m.e1 - m.s1, m.e2 - m.s2)
    left = max(0, m.s1 - wide - 2 * length + 1)
    first = m.s1 + wide + length
    right = max(0, m.rec.n - (m.e2 - m.s1) - length - first + 1)
    if left + right < DUMMIES:
        return None
    rng = random.Random('dummy:%s:%d:%d' % (m.rec.pin, m.s1, length))
    out, o = [], m.rec.start
    for x in rng.sample(range(left + right), min(left + right, 3 * DUMMIES)):
        delta = (length + x if x < left else first + x - left) - m.s1
        if not shares_run(toks[o + m.s1 + delta:o + m.e1 + delta],
                          toks[o + m.s2 + delta:o + m.e2 + delta]):
            out.append(delta)
        if len(out) == DUMMIES:
            return out
    return None


def plant(m, length):
    """Continuous prose A-phrase-B, with another stretch of the record as interruption."""
    n, wide, gap = m.rec.n, m.e1 - m.s1, m.s2 - m.e1
    low, high = length, n - wide - length
    if high < low:
        return None
    rng = random.Random('plant:%s:%d:%d' % (m.rec.pin, m.s1, length))
    for _ in range(30):
        p = rng.randint(low, high)
        left = max(0, p - length - gap + 1)
        right = max(0, n - gap - (p + wide + length) + 1)
        if left + right:
            x = rng.randrange(left + right)
            q = x if x < left else p + wide + length + x - left
            o = m.rec.start
            return (o + p - length, o + q, o + q + gap - length, o + p + wide,
                    o + p, o + p + wide)
    return None


def measure(seams, toks, stok, flag, length, planted):
    rows = []
    for m in seams:
        if not eligible(m, length):
            continue
        place = real_place(m, length)
        deltas = dummy_shifts(m, length, toks)
        dummy = None if deltas is None else [
            shared(stok, flag, shifted(place, x), length) for x in deltas]
        extra = plant(m, length) if planted and m.kind == 'distinctive' else None
        rows.append(Row(m, place, shared(stok, flag, place, length), deltas, dummy, extra,
                        None if extra is None else shared(stok, flag, extra, length)))
    return rows


# --------------------------------------------------------------------- estimates

def family_means(pairs):
    total = {}
    for family, value in pairs:
        cell = total.setdefault(family, [0.0, 0])
        cell[0] += value
        cell[1] += 1
    return {f: c[0] / c[1] for f, c in total.items()}


def interval(mean, se):
    return {'mean': mean, 'low': mean - 1.96 * se, 'high': mean + 1.96 * se}


def estimate(pairs):
    """Mean over families, each counted once, with a 95% interval."""
    pairs = list(pairs)
    d = family_means(pairs)
    n = len(d)
    out = {'seams': len(pairs), 'families': n, 'mean': None, 'low': None, 'high': None}
    if n >= 2:
        mean = sum(d.values()) / n
        out.update(interval(mean, math.sqrt(
            sum((x - mean) ** 2 for x in d.values()) / (n - 1) / n)))
    return out


def contrast(p, q):
    """Difference of two family means. Families may contribute to both."""
    a, b = family_means(p), family_means(q)
    out = {'families': [len(a), len(b)], 'mean': None, 'low': None, 'high': None}
    if len(a) >= 2 and len(b) >= 2:
        ma, mb = sum(a.values()) / len(a), sum(b.values()) / len(b)
        pull = {f: (x - ma) / len(a) for f, x in a.items()}
        for f, x in b.items():
            pull[f] = pull.get(f, 0.0) - (x - mb) / len(b)
        out.update(interval(ma - mb, math.sqrt(sum(v * v for v in pull.values()))))
    return out


def above(e):
    return e['low'] is not None and e['low'] > 0


def sign_test(x, y):
    n = x + y
    if not n:
        return None
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(min(x, y) + 1)) / 2 ** n)


def pick(rows, kind, part=None, panels=FOCUS, lang=None, gaps=None):
    for r in rows:
        rec = r.m.rec
        if (r.m.kind == kind and rec.panel in panels
                and (part is None or PARTS[rec.split] == part)
                and (lang is None or rec.lang == lang)
                and (gaps is None or gaps[0] <= r.m.s2 - r.m.e1 <= gaps[1])):
            yield r


def background(r):
    return sum(turn(c) for c in r.dummy) / len(r.dummy)


def excess(rows):
    return [(r.m.rec.family, turn(r.counts) - background(r)) for r in rows if r.dummy]


def planted_excess(rows):
    return [(r.m.rec.family, turn(r.planted_counts) - background(r))
            for r in rows if r.dummy and r.planted_counts is not None]


def dummy_check(rows):
    """One dummy against the other three. Should be close to zero."""
    return [(r.m.rec.family,
             turn(r.dummy[0]) - sum(turn(c) for c in r.dummy[1:]) / (DUMMIES - 1))
            for r in rows if r.dummy]


def clean(c):
    return c[0] >= CLEAN and c[1] == 0 and c[2] == 0


def decoys(c):
    """The same rule applied to each of the two pairs that should not match."""
    return (int(c[1] >= CLEAN and c[0] == 0 and c[2] == 0)
            + int(c[2] >= CLEAN and c[0] == 0 and c[1] == 0))


def average(triples):
    triples = list(triples)
    if not triples:
        return None
    return {name: sum(c[i] for c in triples) / len(triples)
            for i, name in enumerate(('A-B', 'A-D2', 'D1-B'))}


def share(flags):
    flags = list(flags)
    return {'yes': sum(flags), 'of': len(flags)}


def listing(rows):
    rows = list(rows)
    hits = sum(clean(r.counts) for r in rows)
    false = sum(decoys(r.counts) for r in rows) / 2
    return {'seams': len(rows), 'clean_returns': hits, 'expected_by_decoy_rule': false,
            'estimated_false_share': min(1.0, false / hits) if hits else None}


# --------------------------------------------- second check: different words only

def association(rows, recs, stok, stems, df, flag):
    """Do different words in A and B usually keep company in other families?

    Company is learned from blocks of text outside the seam's own split. Words
    found on both sides, and words contained in one another, are left out.
    """
    usable = bytearray(1 if flag[i] and df[i] >= ASSOC_FAMILIES else 0
                       for i in range(len(stems)))
    jobs, needed = [], set()
    for kind in ('distinctive', 'stock'):
        pool = {}
        for r in pick(rows, kind):
            if r.dummy:
                pool.setdefault(r.m.rec.family, []).append(r)
        rng = random.Random('company:' + kind)
        names = sorted(pool)
        rng.shuffle(names)
        taken = 0
        for name in names:
            if taken >= ASSOC_SEAMS:
                break
            group = pool[name]
            if len(group) > ASSOC_PER_FAMILY:
                group = rng.sample(group, ASSOC_PER_FAMILY)
            taken += len(group)
            for r in group:
                places = [r.place, shifted(r.place, r.deltas[0]), r.planted]
                sets = [None if p is None else flanks(stok, usable, p, LENGTH)
                        for p in places]
                for four in sets:
                    if four:
                        needed.update(*four)
                jobs.append((kind, r, sets))

    post = {s: array('I') for s in needed}
    side = bytearray()
    for r in recs:
        end = r.start + r.n
        for x in range(r.start, end, BLOCK):
            for s in set(stok[x:min(x + BLOCK, end)]):
                if s in post:
                    post[s].append(len(side))
            side.append(r.split)

    values = []
    for split in range(5):
        held, total = {}, len(side) - side.count(split)

        def blocks(s):
            if s not in held:
                held[s] = {b for b in post[s] if side[b] != split}
            return held[s]

        def bond(x, y):
            both = x & y
            other = [(blocks(s), stems[s]) for s in sorted(y - both)]
            hits = pairs = 0
            for s in sorted(x - both):
                g, w = blocks(s), stems[s]
                for h, v in other:
                    if w in v or v in w:
                        continue
                    pairs += 1
                    met = len(g & h)
                    if met >= ASSOC_TOGETHER and met * total >= ASSOC_RATIO * len(g) * len(h):
                        hits += 1
            return 100 * hits / pairs if pairs else None

        for kind, r, sets in jobs:
            if r.m.rec.split != split:
                continue
            scores = []
            for four in sets:
                score = None
                if four:
                    a, d1, d2, b = four
                    three = (bond(a, b), bond(a, d2), bond(d1, b))
                    if None not in three:
                        score = turn(three)
                scores.append(score)
            values.append((kind, r, scores))

    def gather(kind, part=None, which=0):
        return [(r.m.rec.family, s[which] - s[1]) for k, r, s in values
                if k == kind and s[which] is not None and s[1] is not None
                and (part is None or PARTS[r.m.rec.split] == part)]

    return {
        'unit': 'percentage points of word pairs that keep company',
        'distinctive': estimate(gather('distinctive')),
        'distinctive_part_one': estimate(gather('distinctive', 'one')),
        'distinctive_part_two': estimate(gather('distinctive', 'two')),
        'stock': estimate(gather('stock')),
        'distinctive_minus_stock': contrast(gather('distinctive'), gather('stock')),
        'planted': estimate(gather('distinctive', which=2)),
    }


# ------------------------------------------------ third check: shorter copies

def shorter_copies(seams, recs, toks, base):
    """Look in other records for A-phrase-B with nothing between.

    'outer' joins the end of A to B. 'loop' joins the end of the interruption to
    its own beginning, with the same phrase and number of words. 'long' is either
    join as it stands in the source.
    """
    index = {}
    for i, m in enumerate(seams):
        o = m.rec.start
        w1, w2 = toks[o + m.s1:o + m.e1], toks[o + m.s2:o + m.e2]
        a, d = toks[o + m.s1 - EDGE:o + m.s1], toks[o + m.e1:o + m.e1 + EDGE]
        z, b = toks[o + m.s2 - EDGE:o + m.s2], toks[o + m.e2:o + m.e2 + EDGE]
        for name, left, middles, right in (
                ('outer', a, (w1, w2), b), ('loop', z, (w1, w2), d),
                ('long', a, (w1,), d), ('long', z, (w2,), b)):
            done = []
            for middle in middles:
                pattern = left + middle + right
                if pattern not in done:
                    done.append(pattern)
                    key = keys_of(pattern[:EDGE], base, EDGE)[0]
                    index.setdefault(key, []).append((i, name, pattern))
    hits = []
    for r in recs:
        t = toks[r.start:r.start + r.n]
        for p, k in enumerate(keys_of(t, base, EDGE)):
            if k in index:
                for i, name, pattern in index[k]:
                    if seams[i].rec is not r and t[p:p + len(pattern)] == pattern:
                        hits.append((i, name, r, p, len(pattern)))
    return hits


def copy_summary(seams, hits):
    kinds = {}
    for i, name, r, _, _ in hits:
        where = 'same_family' if r.family == seams[i].rec.family else 'other_family'
        kinds.setdefault(i, set()).add((name, where))
    out = {'seams_searched': len(seams), 'seams_with_any_second_copy': len(kinds)}
    for name in ('outer', 'loop', 'long'):
        out[name] = {where: sum((name, where) in s for s in kinds.values())
                     for where in ('same_family', 'other_family')}
    balance = {}
    for i, s in kinds.items():
        names = {x for x, _ in s}
        balance[seams[i].rec.family] = (balance.get(seams[i].rec.family, 0)
                                        + ('outer' in names) - ('loop' in names))
    plus = sum(v > 0 for v in balance.values())
    minus = sum(v < 0 for v in balance.values())
    out['families_with_more_outer'] = plus
    out['families_with_more_loop'] = minus
    out['sign_test_p'] = sign_test(plus, minus)
    return out


# ------------------------------------------------------------------------ output

class Places:
    """Paragraph numbers from forms.tsv where its paragraph lengths agree."""

    def __init__(self, path, recs):
        need = {r.pin: r for r in recs}
        rows = {pin: [] for pin in need}
        with open(path, encoding='utf-8-sig', newline='\n') as f:
            for line in f:
                pin = line.split('\t', 1)[0]
                if pin in rows:
                    cells = line.rstrip('\r\n').split('\t')
                    words = sum(1 for w in cells[2:] if w.strip())
                    if words:
                        rows[pin].append((cells[1], words))
        self.numbers = {}
        for pin, r in need.items():
            sizes = [e - s for s, e in zip([0] + r.ends, r.ends)]
            full = [i for i, x in enumerate(sizes) if x]
            if [sizes[i] for i in full] == [w for _, w in rows[pin]]:
                self.numbers[pin] = dict(zip(full, (n for n, _ in rows[pin])))

    def at(self, rec, position):
        i = bisect_right(rec.ends, position)
        number = self.numbers[rec.pin][i] if rec.pin in self.numbers else i + 1
        return 'p%sw%d' % (number, position - (rec.ends[i - 1] if i else 0) + 1)

    def source(self, rec):
        return 'forms.tsv' if rec.pin in self.numbers else 'ordinal'


def choose_packet(rows):
    rng = random.Random('packet')
    pools = {
        'distinctive': [(r, r.place) for r in pick(rows, 'distinctive', 'two')
                        if clean(r.counts)],
        'stock': [(r, r.place) for r in pick(rows, 'stock', 'two') if clean(r.counts)],
        'continuous': [(r, r.planted) for r in pick(rows, 'distinctive', 'two')
                       if r.planted_counts is not None and clean(r.planted_counts)],
    }
    for name in ('distinctive', 'stock', 'continuous'):
        rng.shuffle(pools[name])
    used, items, triple = set(), [], 0
    for r, place in pools['distinctive']:
        if triple == PACKET:
            break
        rec = r.m.rec
        if rec.family in used:
            continue
        trio, taken = [('distinctive', r, place)], {rec.family}
        for name in ('stock', 'continuous'):
            for q, other in pools[name]:
                x = q.m.rec
                if ((x.panel, x.lang) == (rec.panel, rec.lang)
                        and x.family not in used and x.family not in taken):
                    trio.append((name, q, other))
                    taken.add(x.family)
                    break
        if len(trio) == 3:
            triple += 1
            used |= taken
            items.extend((triple,) + x for x in trio)
    rng.shuffle(items)
    return items


def write_csv(path, header, rows):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(header)
        w.writerows(rows)


def tidy(x):
    if isinstance(x, float):
        return round(x, 4)
    if isinstance(x, dict):
        return {str(k): tidy(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [tidy(v) for v in x]
    return x


def decide(one, two, both, planted_one, planted_two, planted, against_stock, company):
    if min(one['families'], two['families']) < FAMILIES_MIN:
        return 'could not test', 'Too few families had a testable return.'
    if not (above(planted_one) and above(planted_two)):
        return 'inconclusive', 'The measure did not recognize planted interruptions.'
    if above(one) and above(two):
        if not above(against_stock):
            return 'repetition in general', 'Stock phrases do as well as distinctive ones.'
        if not above(company):
            return ('shared words only',
                    'The pieces share words, but their other words do not go together.')
        return 'supported', 'Both parts, the stock control and the second check agree.'
    if both['high'] < 0:
        return 'opposite', 'Repeated wording more often marks parallel phrasing.'
    if both['high'] < 0.25 * planted['mean']:
        return 'not supported', 'Any average effect is under a quarter of the planted one.'
    return 'inconclusive', 'The two parts do not both show it, and an effect remains possible.'


def self_check():
    """Small invented example with a known answer."""
    t = (list(range(100, 130)) + [1, 2, 3, 4, 5] + list(range(200, 250))
         + [1, 2, 3, 4, 5] + list(range(300, 330)))
    if regions(t, 1000) != [(30, 35, 85, 90)]:
        stop('self-check failed: repeated phrase not located')
    if regions(t + [1, 2, 3, 4, 5], 1000):
        stop('self-check failed: a phrase used three times was accepted')
    if turn((2, 1, 0)) != 1.5 or sign_test(0, 5) != 0.0625:
        stop('self-check failed: arithmetic')


def main():
    if len(sys.argv) != 3:
        stop('usage: python3 -B seam.py RAW OUT')
    raw, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    if out == raw or raw in out.parents:
        stop('OUT must lie outside RAW')
    self_check()
    out.mkdir(parents=True, exist_ok=True)

    recs, toks, notes = load_records(raw)
    if not recs:
        stop('no records with text')
    words = load_index(raw / 'forms-index.tsv')
    base = max(words) + 1
    stems, stok = stem_tokens(words, toks)
    del words
    df, families = families_per_stem(recs, stok, len(stems))
    flags = {c: content_flags(stems, df, families, c) for c in CEILINGS}

    found = find_seams(recs, toks, base)
    classify(found, recs, toks, base)
    seams = drop_copies(found, toks)
    rows = measure(seams, toks, stok, flags[CEILING], LENGTH, True)

    def ex(kind, **how):
        return excess(pick(rows, kind, **how))

    def pl(part=None):
        return estimate(planted_excess(pick(rows, 'distinctive', part)))

    one, two = estimate(ex('distinctive', part='one')), estimate(ex('distinctive', part='two'))
    both, planted = estimate(ex('distinctive')), pl()
    against_stock = contrast(ex('distinctive'), ex('stock'))
    company = association(rows, recs, stok, stems, df, flags[CEILING])
    decision, reason = decide(one, two, both, pl('one'), pl('two'), planted,
                              against_stock, company['distinctive'])

    grid = []
    chosen = [m for m in seams if m.rec.panel in FOCUS and m.kind != 'middle']
    for length in LENGTHS:
        for ceiling in CEILINGS:
            g = measure(chosen, toks, stok, flags[ceiling], length, False)
            d, s = excess(pick(g, 'distinctive')), excess(pick(g, 'stock'))
            for name, e in (
                    ('distinctive part one', estimate(excess(pick(g, 'distinctive', 'one')))),
                    ('distinctive part two', estimate(excess(pick(g, 'distinctive', 'two')))),
                    ('distinctive', estimate(d)), ('stock', estimate(s)),
                    ('distinctive minus stock', contrast(d, s))):
                fams = e['families']
                grid.append([length, ceiling, name,
                             '/'.join(map(str, fams)) if isinstance(fams, list) else fams]
                            + ['' if e[k] is None else round(e[k], 4)
                               for k in ('mean', 'low', 'high')])
    write_csv(out / 'grid.csv', ['words_each_side', 'content_ceiling', 'group', 'families',
                                 'mean', 'low', 'high'], grid)

    targets = [m for m in seams if m.kind == 'distinctive' and m.rec.panel in FOCUS
               and eligible(m, LENGTH)]
    hits = shorter_copies(targets, recs, toks, base)
    copies = {}
    for i, name, r, _, _ in hits:
        if name == 'outer':
            m = targets[i]
            copies.setdefault((m.rec.pin, m.s1), set()).add(r.pin)

    listed = [r for r in pick(rows, 'distinctive') if clean(r.counts)]
    items = choose_packet(rows)
    shown = [h for h in hits if h[1] != 'long']
    named = {r.m.rec.pin: r.m.rec for r in listed}
    named.update((x[2].m.rec.pin, x[2].m.rec) for x in items)
    for i, _, r, _, _ in shown:
        named[r.pin] = r
        named[targets[i].rec.pin] = targets[i].rec
    where = Places(raw / 'forms.tsv', list(named.values()))
    held = manuscript_counts(raw / 'catalog.csv')

    table = []
    for r in listed:
        m, rec = r.m, r.m.rec
        table.append([
            PARTS[rec.split], rec.pin, rec.family, rec.panel, rec.lang,
            held.get(rec.pin, held.get(rec.family, '')), m.families,
            m.e1 - m.s1, m.s2 - m.e1,
            where.at(rec, m.s1 - LENGTH), where.at(rec, m.s1), where.at(rec, m.e1 - 1),
            where.at(rec, m.s2), where.at(rec, m.e2 - 1), where.at(rec, m.e2 + LENGTH - 1),
            r.counts[0], len(copies.get((rec.pin, m.s1), ())), where.source(rec)])
    write_csv(out / 'returns.csv', [
        'part', 'pin', 'family', 'panel', 'language', 'catalogued_manuscripts',
        'families_with_phrase', 'phrase_words', 'interruption_words',
        'A_from', 'phrase_from', 'phrase_to', 'return_from', 'return_to', 'B_to',
        'words_shared_A_B', 'shorter_copies', 'paragraph_numbers'], table)

    table = []
    for i, name, r, p, size in shown:
        m = targets[i]
        table.append([
            name, m.rec.pin, where.at(m.rec, m.s1), where.at(m.rec, m.e2 - 1),
            m.s2 - m.e1, r.pin, where.at(r, p), where.at(r, p + size - 1),
            'same family' if r.family == m.rec.family else 'other family',
            where.source(m.rec), where.source(r)])
    table.sort()
    write_csv(out / 'witnesses.csv', [
        'join', 'pin', 'phrase_from', 'return_to', 'interruption_words', 'copy_pin',
        'copy_from', 'copy_to', 'relation', 'paragraph_numbers', 'copy_paragraph_numbers'],
        table)

    packet, key = [], []
    for number, (triple, name, r, place) in enumerate(items, 1):
        rec = r.m.rec
        o = rec.start
        packet.append([number, rec.pin, where.at(rec, place[0] - o),
                       where.at(rec, place[5] - 1 - o), where.at(rec, place[3] - o),
                       where.at(rec, place[3] + LENGTH - 1 - o), where.source(rec)])
        key.append([number, triple, name])
    write_csv(out / 'packet.csv', ['item', 'pin', 'first_from', 'first_to', 'then_from',
                                   'then_to', 'paragraph_numbers'], packet)
    write_csv(out / 'packet-key.csv', ['item', 'triple', 'kind'], key)

    main_rows = list(pick(rows, 'distinctive'))
    ratio = (both['mean'] / planted['mean']
             if both['mean'] is not None and planted['mean'] else None)
    summary = {
        'decision': decision,
        'reason': reason,
        'settings': {
            'run': RUN, 'merge': MERGE, 'phrase_max': PHRASE_MAX, 'gap_max': GAP_MAX,
            'words_each_side': LENGTH, 'content_ceiling': CEILING,
            'distinctive_families_max': DISTINCTIVE, 'stock_families_min': STOCK,
            'dummies': DUMMIES, 'clean_shared_words': CLEAN, 'block': BLOCK,
            'association_seams_max': ASSOC_SEAMS, 'edge': EDGE},
        'input': dict(notes, records=len(recs), families=families, tokens=len(toks),
                      stems=len(stems)),
        'seams': {
            'found': len(found), 'after_dropping_copies': len(seams),
            'by_panel_and_kind': {
                panel: {kind: sum(m.rec.panel == panel and m.kind == kind for m in seams)
                        for kind in ('distinctive', 'middle', 'stock')}
                for panel in ('BH', 'BB', 'AB')},
            'distinctive_at_main_setting': len(main_rows),
            'of_these_without_matched_places': sum(r.dummy is None for r in main_rows)},
        'primary_excess': {
            'part_one': one, 'part_two': two, 'both': both, 'planted': planted,
            'planted_part_one': pl('one'), 'planted_part_two': pl('two'),
            'as_share_of_planted': ratio},
        'negative_controls': {
            'stock': estimate(ex('stock')),
            'distinctive_minus_stock': against_stock,
            'dummy_against_dummies': estimate(dummy_check(main_rows))},
        'average_shared_words': {
            'distinctive': average(r.counts for r in main_rows),
            'matched_places': average(c for r in main_rows if r.dummy for c in r.dummy),
            'stock': average(r.counts for r in pick(rows, 'stock')),
            'planted': average(r.planted_counts for r in main_rows if r.planted)},
        'different_words': company,
        'shorter_copies': copy_summary(targets, hits),
        'clean_returns': {
            'both': listing(main_rows),
            'part_one': listing(pick(rows, 'distinctive', 'one')),
            'part_two': listing(pick(rows, 'distinctive', 'two')),
            'rule_met_at_stock_phrases': share(clean(r.counts) for r in pick(rows, 'stock')),
            'rule_met_at_matched_places': share(
                clean(c) for r in main_rows if r.dummy for c in r.dummy),
            'rule_met_at_planted_interruptions': share(
                clean(r.planted_counts) for r in main_rows if r.planted)},
        'descriptive_only': {
            'middle_phrases': estimate(ex('middle')),
            'BH': estimate(ex('distinctive', panels=('BH',))),
            'BB': estimate(ex('distinctive', panels=('BB',))),
            'AB': estimate(ex('distinctive', panels=('AB',))),
            'arabic': estimate(ex('distinctive', lang='ar')),
            'persian': estimate(ex('distinctive', lang='fa')),
            'interruption_40_to_150': estimate(ex('distinctive', gaps=(40, 150))),
            'interruption_151_to_600': estimate(ex('distinctive', gaps=(151, 600)))},
        'packet_triples': len(items) // 3,
        'records_with_forms_tsv_paragraph_numbers': [len(where.numbers), len(named)],
    }
    with open(out / 'summary.json', 'w', encoding='utf-8') as f:
        json.dump(tidy(summary), f, ensure_ascii=False, indent=2)
        f.write('\n')
    print('seam.py: %s. %s' % (decision, reason))


if __name__ == '__main__':
    main()
