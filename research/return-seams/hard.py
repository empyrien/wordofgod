#!/usr/bin/env python3
"""Is the text really broken at a repeated phrase, or would any splice read as well?

Usage: python3 -B hard.py RAW OUT [open-holdout]

A separate check on the idea behind seam.py. See review.md. Shape in reading order:

    A | phrase | D1 ... D2 | phrase | B

Both splices below are the author's own words on either side of the same phrase:

    return   A  phrase B     the proposed reading
    loop     D2 phrase D1    cannot be a resumption, because it runs backwards

Two things are measured. Does A go with B more than D1 goes with D2? And is the
join between each copy and the words that really follow it weaker than usual?

Reads records.csv, records.tsv, forms-index.tsv and forms.tsv in RAW. Writes
summary.json, cases.csv, packet.csv and packet-key.csv in OUT, which must be new or
empty. No source wording is written. Only splits 0-2 are scored unless the third
argument is given, in which case only splits 3-4 are scored. Offline, Python 3.9,
standard library only. Settings were fixed before any data or result was seen.
"""

import csv
import json
import math
import random
import sys
import unicodedata
from array import array
from bisect import bisect_left, bisect_right
from collections import namedtuple
from itertools import groupby
from pathlib import Path

RUN = 4             # consecutive words that must recur, exactly twice in the record
MERGE = 3           # changed words tolerated inside a repeated phrase
PHRASE_MAX = 20     # longest phrase, in words
LENGTH = 20         # words read on each side
GAP_MIN = 60        # shortest interruption, so that D1 and D2 never adjoin
GAP_MAX = 600       # longest interruption
CEILING = 0.10      # a content word is in at most this share of families
DISTINCTIVE = 5     # the phrase's rarest four words are in at most this many families
READABLE = 3        # content words needed in each of the four pieces
PLACES = 4          # ordinary places compared with each seam
TRIES = 24
CASE = 2            # shared words needed for a listed case
PACKET = 20         # reader items of each kind
FAMILIES_MIN = 100
FOCUS = ('BB', 'BH')
FIRST_PART = (0, 1, 2)

Rec = namedtuple('Rec', 'pin family panel lang split start n ends')
Seam = namedtuple('Seam', 'rec s1 e1 s2 e2 spread')
Row = namedtuple('Row', 'm four places known')


def stop(message):
    raise SystemExit('hard.py: ' + message)


# ---------------------------------------------------------------- reading files

def load(raw):
    with open(raw / 'records.csv', encoding='utf-8-sig', newline='') as f:
        panels = {row['pin']: row['panel'] for row in csv.DictReader(f)}
    recs, toks = [], array('I')
    with open(raw / 'records.tsv', encoding='utf-8-sig', newline='\n') as f:
        for line in f:
            c = line.split()
            if not c:
                continue
            n = int(c[4])
            ends, total, ids = [int(x) for x in c[5:5 + n]], int(c[5 + n]), c[6 + n:]
            if len(ids) != total or (ends[-1] if ends else 0) != total:
                stop('token counts disagree in records.tsv for ' + c[0])
            if total:
                recs.append(Rec(c[0], c[1], panels.get(c[0], c[0][:2]), c[2], int(c[3]),
                                len(toks), total, ends))
                toks.extend(map(int, ids))
    recs.sort(key=lambda r: (r.family, r.pin))
    return recs, toks


LETTERS = str.maketrans({'ى': 'ي', 'ی': 'ي', 'ک': 'ك', 'ة': 'ه', 'ە': 'ه', 'ہ': 'ه',
                         'ٱ': 'ا', 'ء': None, 'ـ': None})
PREFIXES = ('وال', 'بال', 'كال', 'فال', 'لل', 'ال', 'و')
SUFFIXES = ('ها', 'هم', 'كم', 'نا', 'ان', 'ات', 'ون', 'ين', 'يه', 'ه', 'ي', 'ك')


def base_form(word):
    """Remove marks, one common prefix and one common ending, keeping 3 letters."""
    w = ''.join(ch for ch in unicodedata.normalize('NFKD', word)
                if unicodedata.category(ch) not in ('Mn', 'Cf')).translate(LETTERS)
    for p in PREFIXES:
        if w.startswith(p) and len(w) - len(p) >= 3:
            w = w[len(p):]
            break
    for s in SUFFIXES:
        if w.endswith(s) and len(w) - len(s) >= 3:
            return w[:-len(s)]
    return w


def content_words(path, recs, toks):
    """Base form of every token, and a flag for forms rare enough to be informative."""
    number, table = {}, {}
    with open(path, encoding='utf-8-sig', newline='\n') as f:
        for line in f:
            cells = line.rstrip('\r\n').split('\t')
            if len(cells) >= 3:
                table[int(cells[0])] = number.setdefault(base_form(cells[2]), len(number))
    try:
        stok = array('I', map(table.__getitem__, toks))
    except KeyError as e:
        stop('identifier %s is absent from forms-index.tsv' % e)
    df, families = [0] * len(number), 0
    for _, group in groupby(recs, key=lambda r: r.family):
        seen = set()
        for r in group:
            seen.update(stok[r.start:r.start + r.n])
        for s in seen:
            df[s] += 1
        families += 1
    flag = bytearray(1 if len(w) >= 3 and w.isalpha() and df[i] <= CEILING * families else 0
                     for i, w in enumerate(number))
    return stok, flag, families


# ----------------------------------------------------------------- finding seams

def runs(t):
    return zip(t, t[1:], t[2:], t[3:])


def repeats(t):
    """Phrases built on four words that occur exactly twice, with room on every side."""
    where = {}
    for p, k in enumerate(runs(t)):
        where.setdefault(k, []).append(p)
    spans, reach = [], {}
    for i, j in sorted(v for v in where.values() if len(v) == 2):
        d = j - i
        if (not RUN + GAP_MIN <= d <= PHRASE_MAX + GAP_MAX
                or reach.get(d, 0) >= i + RUN):
            continue
        a, b = i, i + RUN
        while a > 0 and b - a < d and t[a - 1] == t[a - 1 + d]:
            a -= 1
        while b + d < len(t) and b - a < d and t[b] == t[b + d]:
            b += 1
        reach[d] = b
        spans.append((a, b, a + d, b + d))
    merged = []
    for s in sorted(spans):
        m = merged[-1] if merged else None
        if m and 0 <= s[0] - m[1] <= MERGE and 0 <= s[2] - m[3] <= MERGE:
            merged[-1] = (m[0], s[1], m[2], s[3])
        else:
            merged.append(s)
    return [(s1, e1, s2, e2) for s1, e1, s2, e2 in merged
            if max(e1 - s1, e2 - s2) <= PHRASE_MAX and GAP_MIN <= s2 - e1 <= GAP_MAX
            and s1 >= LENGTH and e2 + LENGTH <= len(t)]


def find_seams(recs, toks):
    """Distinctive seams. Each rare phrase is used once, wherever it was copied."""
    found = []
    for r in recs:
        if r.panel in FOCUS:
            t = toks[r.start:r.start + r.n]
            for s1, e1, s2, e2 in repeats(t):
                found.append((r, s1, e1, s2, e2, set(runs(t[s1:e1])) & set(runs(t[s2:e2]))))
    spread = dict.fromkeys((k for m in found for k in m[5]), 0)
    for _, group in groupby(recs, key=lambda r: r.family):
        seen = set()
        for r in group:
            seen.update(k for k in runs(toks[r.start:r.start + r.n]) if k in spread)
        for k in seen:
            spread[k] += 1
    kept, used = [], set()
    for r, s1, e1, s2, e2, keys in found:
        rare = {k for k in keys if spread[k] <= DISTINCTIVE}
        if rare and not rare & used:
            used |= rare
            kept.append(Seam(r, s1, e1, s2, e2, min(spread[k] for k in rare)))
    return kept


# ------------------------------------------------------------------ the four pieces

def pieces(stok, flag, starts, skip):
    return [{s for s in stok[x:x + LENGTH] if flag[s]} - skip for x in starts]


def readable(four):
    return min(map(len, four)) >= READABLE


def at_seam(m, stok, flag, shift=0):
    """A, D1, D2 and B without the words of the phrase, or the same shape elsewhere."""
    o = m.rec.start + shift
    skip = set(stok[o + m.s1:o + m.e1]) | set(stok[o + m.s2:o + m.e2])
    return pieces(stok, flag, (o + m.s1 - LENGTH, o + m.e1, o + m.s2 - LENGTH, o + m.e2),
                  skip)


def ordinary_places(m, toks, stok, flag):
    """Same record and same distances, clear of the phrase, with nothing repeated."""
    clear = max(m.e1 - m.s1, m.e2 - m.s2) + LENGTH
    low = range(LENGTH - m.s1, 1 - clear)
    high = range(clear, m.rec.n - LENGTH - m.e2 + 1)
    total = len(low) + len(high)
    rng = random.Random('places:%s:%d' % (m.rec.pin, m.s1))
    out = []
    for x in rng.sample(range(total), min(total, TRIES)):
        shift = low[x] if x < len(low) else high[x - len(low)]
        o = m.rec.start + shift
        if set(runs(toks[o + m.s1:o + m.e1])) & set(runs(toks[o + m.s2:o + m.e2])):
            continue
        four = at_seam(m, stok, flag, shift)
        if readable(four):
            out.append(four)
            if len(out) == PLACES:
                return out
    return None


def known_return(m, stok, flag):
    """Continuous prose from the same record, cut open by the passage next to it.

    The neighbouring passage is the hardest interruption to notice, because it is
    usually about the same thing.
    """
    o, wide, gap = m.rec.start, m.e1 - m.s1, m.s2 - m.e1
    phrase = set(stok[o + m.s1:o + m.e1]) | set(stok[o + m.s2:o + m.e2])
    rng = random.Random('known:%s:%d' % (m.rec.pin, m.s1))
    for _ in range(TRIES):
        after = rng.random() < 0.5
        p = rng.randint(LENGTH + (0 if after else gap),
                        m.rec.n - wide - LENGTH - (gap if after else 0))
        d = p + wide + LENGTH if after else p - LENGTH - gap
        four = pieces(stok, flag,
                      (o + p - LENGTH, o + d, o + d + gap - LENGTH, o + p + wide),
                      phrase | set(stok[o + p:o + p + wide]))
        if readable(four):
            return four
    return None


# ------------------------------------------------------------------------ measures

def overlap(x, y):
    """Shared content words, 0 for none and 100 for identical sets."""
    return 100 * len(x & y) / math.sqrt(len(x) * len(y))


def going_back(four):
    """Positive when A goes with B better than D1 goes with D2."""
    a, d1, d2, b = four
    return overlap(a, b) - overlap(d1, d2)


def going_on(four):
    """How well each copy's left side fits the words that really come next."""
    a, d1, d2, b = four
    return (overlap(a, d1) + overlap(d2, b)) / 2


def case(four, least=CASE):
    """A listed case has shared words in one splice and in none of the other pairs."""
    a, d1, d2, b = four
    if a & d1 or d2 & b or a & d2 or d1 & b:
        return None
    outer, inner = len(a & b), len(d1 & d2)
    if outer >= least and not inner:
        return 'return'
    if inner >= least and not outer:
        return 'loop'
    return None


def excess(rows, key, which):
    """The measure less its average at ordinary places in the same record."""
    out = []
    for r in rows:
        usual = [key(p) for p in r.places]
        if which == 'ordinary':
            value, usual = usual[0], usual[1:]
        else:
            value = key(r.four if which == 'seams' else r.known)
        out.append((r.m.rec.family, value - sum(usual) / len(usual)))
    return out


def by_family(pairs):
    cells = {}
    for family, value in pairs:
        cells.setdefault(family, []).append(value)
    return {f: sum(v) / len(v) for f, v in cells.items()}


def limits(mean, se):
    return {'mean': mean, 'low': mean - 1.96 * se, 'high': mean + 1.96 * se}


def estimate(pairs):
    """Mean over families, each counted once, with a 95% interval."""
    d = by_family(pairs)
    n = len(d)
    out = {'families': n, 'mean': None, 'low': None, 'high': None}
    if n >= 2:
        mean = sum(d.values()) / n
        out.update(limits(mean, math.sqrt(
            sum((v - mean) ** 2 for v in d.values()) / (n - 1) / n)))
    return out


def portion(rows):
    """Effect at seams as a share of the effect where the return is known."""
    x = by_family(excess(rows, going_back, 'seams'))
    y = by_family(excess(rows, going_back, 'known'))
    n = len(x)
    if n < 2 or sum(y.values()) <= 0:
        return None
    unit = sum(y.values()) / n
    ratio = sum(x.values()) / n / unit
    spare = sum((x[f] - ratio * y[f]) ** 2 for f in x)
    return limits(ratio, math.sqrt(spare / (n - 1) / n) / unit)


def sign_test(x, y):
    n = x + y
    if not n:
        return None
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(min(x, y) + 1)) / 2 ** n)


def tally(pairs, least=CASE):
    """Returns against loops. Every accident is as free to be a loop as a return."""
    count, net, looked = {'return': 0, 'loop': 0}, {}, 0
    for family, four in pairs:
        looked += 1
        kind = case(four, least)
        if kind:
            count[kind] += 1
            net[family] = net.get(family, 0) + (1 if kind == 'return' else -1)
    more, fewer = sum(v > 0 for v in net.values()), sum(v < 0 for v in net.values())
    return {'looked_at': looked, 'returns': count['return'], 'loops': count['loop'],
            'families_with_more_returns': more, 'families_with_more_loops': fewer,
            'sign_test_p': sign_test(more, fewer),
            'estimated_accidental_share': (min(1.0, (count['loop'] + 1) / count['return'])
                                           if count['return'] else None)}


def decide(back, on, known_back, known_on):
    if back['families'] < FAMILIES_MIN:
        return 'could not test', 'Too few families had a measurable seam.'
    if not (known_back['low'] > 0 and known_on['high'] < 0):
        return 'too weak', 'Known returns were not recognized, so a miss means nothing.'
    returns, weak_join = back['low'] > 0, on['high'] < 0
    if returns and weak_join:
        return ('return across a weak join',
                'A goes with B beyond the loop, and the real next words fit less than usual.')
    if returns:
        return ('return without a break',
                'A goes with B beyond the loop, but the text also runs on normally.')
    if weak_join:
        return ('boundary only',
                'The phrase tends to stand where the subject changes. No return was seen.')
    return 'no habit detected', 'See the upper limit of share_like_known_returns.'


# -------------------------------------------------------------------------- output

def paragraph_end_at_phrase(m):
    """An editor's paragraph ends in or after copy one, or before or in copy two."""
    e = m.rec.ends
    return (bisect_right(e, m.e1) > bisect_right(e, m.s1)
            or bisect_left(e, m.e2) > bisect_left(e, m.s2))


def paragraph_numbers(path, recs):
    """Numbers from forms.tsv where its paragraph lengths agree with records.tsv."""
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
    out = {}
    for pin, r in need.items():
        sizes = [b - a for a, b in zip([0] + r.ends, r.ends)]
        full = [i for i, x in enumerate(sizes) if x]
        if [sizes[i] for i in full] == [w for _, w in rows[pin]]:
            out[pin] = dict(zip(full, (number for number, _ in rows[pin])))
    return out


def at(rec, position, numbers):
    i = bisect_right(rec.ends, position)
    label = numbers[rec.pin][i] if rec.pin in numbers else i + 1
    return 'p%sw%d' % (label, position - (rec.ends[i - 1] if i else 0) + 1)


def choose_packet(rows, rng):
    pools = {'return': [], 'loop': [], 'plain': []}
    for r in rows:
        pools[case(r.four) or 'plain'].append(r.m)
    for kind in pools:
        rng.shuffle(pools[kind])
    used, items = set(), []
    for _ in range(PACKET):
        for kind in pools:
            while pools[kind]:
                m = pools[kind].pop()
                if m.rec.family not in used:
                    used.add(m.rec.family)
                    items.append((kind, m))
                    break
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
    return x


def self_check():
    """Invented sequences with known answers."""
    phrase, a, b = [1, 2, 3, 4], list(range(100, 120)), list(range(300, 320))
    d = list(range(200, 280))
    for middle, last, answer in ((d, b[:18] + a[:2], 'return'),
                                 (d[:78] + d[:2], b, 'loop'),
                                 (a[:2] + d[2:], b, None),
                                 (d, b, None)):
        t = array('I', a + phrase + middle + phrase + last)
        if repeats(t) != [(20, 24, 104, 108)]:
            stop('self-check failed: repeated phrase not located')
        rec = Rec('x', 'x', 'BB', '-', 0, 0, len(t), [len(t)])
        four = at_seam(Seam(rec, 20, 24, 104, 108, 1), t, bytearray([1]) * 400)
        if case(four) != answer:
            stop('self-check failed: expected %s' % answer)
        if (going_back(four) > 0) != (answer == 'return'):
            stop('self-check failed: measure')
    if repeats(t + array('I', phrase)):
        stop('self-check failed: a phrase used three times was accepted')


def main():
    if len(sys.argv) not in (3, 4) or sys.argv[3:] not in ([], ['open-holdout']):
        stop('usage: python3 -B hard.py RAW OUT [open-holdout]')
    raw, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    if out == raw or raw in out.parents:
        stop('OUT must lie outside RAW')
    if out.exists() and any(out.iterdir()):
        stop('OUT must be new or empty')
    opened = len(sys.argv) == 4
    self_check()

    recs, toks = load(raw)
    stok, flag, families = content_words(raw / 'forms-index.tsv', recs, toks)
    seams = find_seams(recs, toks)
    chosen = [m for m in seams if (m.rec.split in FIRST_PART) != opened]
    rows = []
    for m in chosen:
        four = at_seam(m, stok, flag)
        if readable(four):
            rows.append(Row(m, four, ordinary_places(m, toks, stok, flag),
                            known_return(m, stok, flag)))
    full = [r for r in rows if r.places and r.known]

    def both(which, some=None):
        some = full if some is None else some
        return {'going_back': estimate(excess(some, going_back, which)),
                'going_on': estimate(excess(some, going_on, which))}

    at_seams, known = both('seams'), both('known')
    verdict, reason = decide(at_seams['going_back'], at_seams['going_on'],
                             known['going_back'], known['going_on'])

    listed = [(case(r.four), r) for r in rows if case(r.four)]
    rng = random.Random('packet')
    items = choose_packet(rows, rng)
    named = {r.m.rec.pin: r.m.rec for _, r in listed}
    named.update((m.rec.pin, m.rec) for _, m in items)
    numbers = paragraph_numbers(raw / 'forms.tsv', list(named.values()))

    def source(rec):
        return 'forms.tsv' if rec.pin in numbers else 'ordinal'

    out.mkdir(parents=True, exist_ok=True)
    table = []
    for kind, r in listed:
        m, (a, d1, d2, b) = r.m, r.four
        table.append([kind, m.rec.pin, m.rec.family, m.rec.panel, m.rec.lang, m.spread,
                      m.e1 - m.s1, m.s2 - m.e1,
                      'yes' if paragraph_end_at_phrase(m) else 'no']
                     + [at(m.rec, x, numbers) for x in (
                         m.s1 - LENGTH, m.s1, m.e1 - 1, m.s2, m.e2 - 1, m.e2 + LENGTH - 1)]
                     + [len(a & b) if kind == 'return' else len(d1 & d2), source(m.rec)])
    write_csv(out / 'cases.csv', [
        'kind', 'pin', 'family', 'panel', 'language', 'families_with_phrase',
        'phrase_words', 'interruption_words', 'paragraph_end_at_phrase', 'A_from',
        'phrase_from', 'phrase_to', 'second_from', 'second_to', 'B_to', 'shared_words',
        'paragraph_numbers'], table)

    packet, key = [], []
    for number, (kind, m) in enumerate(items, 1):
        begin, end, rival = ((m.s2, m.e2, m.e1) if kind == 'loop' else (m.s1, m.e1, m.e2))
        options = [('next', end), ('rival', rival)]
        rng.shuffle(options)
        spots = [begin - LENGTH, end - 1]
        for _, x in options:
            spots += [x, x + LENGTH - 1]
        packet.append([number, m.rec.pin] + [at(m.rec, x, numbers) for x in spots]
                      + [source(m.rec)])
        key.append([number, kind, options[0][0], options[1][0], m.rec.panel, m.rec.lang])
    write_csv(out / 'packet.csv', ['item', 'pin', 'opening_from', 'opening_to', 'X_from',
                                   'X_to', 'Y_from', 'Y_to', 'paragraph_numbers'], packet)
    write_csv(out / 'packet-key.csv', ['item', 'kind', 'X_is', 'Y_is', 'panel', 'language'],
              key)

    groups = {
        'BB': lambda m: m.rec.panel == 'BB',
        'BH': lambda m: m.rec.panel == 'BH',
        'arabic': lambda m: m.rec.lang == 'ar',
        'persian': lambda m: m.rec.lang == 'fa',
        'phrase_in_this_family_only': lambda m: m.spread == 1,
        'phrase_in_2_to_5_families': lambda m: m.spread > 1,
        'paragraph_end_at_phrase': paragraph_end_at_phrase,
        'inside_paragraphs': lambda m: not paragraph_end_at_phrase(m)}
    here = [(r.m.rec.family, r.four) for r in rows]
    summary = {
        'verdict': verdict,
        'reason': reason,
        'scored': 'splits 3-4 (holdout)' if opened else 'splits 0-2; holdout not scored',
        'settings': {
            'run': RUN, 'merge': MERGE, 'phrase_max': PHRASE_MAX, 'words_each_side': LENGTH,
            'gap_min': GAP_MIN, 'gap_max': GAP_MAX, 'content_ceiling': CEILING,
            'distinctive_families_max': DISTINCTIVE, 'readable_content_words': READABLE,
            'ordinary_places': PLACES, 'case_shared_words': CASE},
        'input': {'records': len(recs), 'tokens': len(toks), 'families': families},
        'seams': {'in_this_part': len(chosen), 'readable': len(rows), 'measured': len(full),
                  'in_the_other_part_not_scored': len(seams) - len(chosen)},
        'at_seams': at_seams,
        'known_returns': known,
        'ordinary_against_ordinary': both('ordinary'),
        'share_like_known_returns': portion(full),
        'cases': {
            'at_seams': tally(here),
            'known_returns': tally((r.m.rec.family, r.known) for r in rows if r.known),
            'ordinary_places': tally(
                (r.m.rec.family, p) for r in rows if r.places for p in r.places),
            'at_seams_one_shared_word': tally(here, 1),
            'at_seams_three_shared_words': tally(here, 3)},
        'descriptive_only': {
            name: both('seams', [r for r in full if test(r.m)])
            for name, test in groups.items()},
        'packet_items': {k: sum(x == k for x, _ in items)
                         for k in ('return', 'loop', 'plain')},
    }
    with open(out / 'summary.json', 'w', encoding='utf-8') as f:
        json.dump(tidy(summary), f, ensure_ascii=False, indent=2)
        f.write('\n')
    print('hard.py: %s. %s' % (verdict, reason))


if __name__ == '__main__':
    main()
