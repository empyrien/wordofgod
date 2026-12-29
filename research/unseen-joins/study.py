#!/usr/bin/env python3
"""Can language be recognized when none of its joins has been met before?

Run as:  python3 -B study.py RAW OUT      (Python 3.9, standard library, offline)

The design and its limits are in protocol.md. In short:

* A written passage is a run of 12 (or 10, or 8) words in one paragraph of a
  test work. No pair of neighboring words in it occurs in any other work.
* Each of its words also occurs, in the same written form, in a different
  reference work. The passage could therefore be assembled from single words
  taken from that many separate places. Nothing new is composed.
* Its comparisons are other orders of the same words with the same first and
  last word, no original join, and no join attested in any work.

Splits 0, 2 and 4 are the reference. Splits 1 and 3 are two separate tests.
No score takes part in choosing a passage. OUT receives census.csv and
results.json (no original script), and, if enough passages exist, sheets/ for
readers and private/key.json for the person holding the key.
"""
import csv
import hashlib
import json
import math
import random
import sys
import unicodedata
from array import array
from collections import Counter, defaultdict
from pathlib import Path

# Fixed before any count was seen.
REFERENCE = (0, 2, 4)
TEST = (1, 3)
AUTHORS = ('BH', 'BB')
LANGUAGES = ('ar', 'fa')
LENGTHS = (12, 10, 8)        # longest first
MIN_WORKS_PER_WORD = 3       # reference works containing each word
TRIES = 3                    # passages kept per work, by digest
TRY_WORKS = 300              # works examined per length and split, by digest
AUTO_MAX = 200               # works scored per length and split
AUTO_MIN = 20                # works needed in each test split for scoring
SHEET_MAX = 10               # passages per split on the reading sheets
SHEET_MIN = 6
DRAWS = 5000                 # orders drawn per passage
KEEP = 100                   # comparable orders kept
MIN_ORDERS = 20              # comparable orders needed
RESAMPLES = 2000
SCORES = ('adjacent', 'distant', 'documented')
STAGES = ('windows', 'no_join_elsewhere', 'words_in_three_reference_works',
          'no_repeated_word')


def require(ok, message):
    if not ok:
        raise SystemExit('stopped: ' + message)


def digest(*parts):
    text = 'unseen-joins-v1/' + '/'.join(map(str, parts))
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


# ---------------------------------------------------------------- reading RAW
def load(raw):
    with open(raw / 'records.csv', encoding='utf-8', newline='') as f:
        meta = {r['pin']: r for r in csv.DictReader(f)}
    words = {}
    with open(raw / 'forms-index.tsv', encoding='utf-8') as f:
        for line in f:
            part = line.rstrip('\r\n').split('\t')
            if len(part) >= 3 and part[2]:
                words[int(part[0])] = part[2]
    require(meta and words and min(words) >= 0, 'empty or unusable index')
    unknown = max(words) + 1       # one code for every word outside the index
    books, home, number = {}, {}, {}
    notes = Counter()
    with open(raw / 'records.tsv', encoding='utf-8') as f:
        for line in f:
            t = line.split()
            if not t:
                continue
            pin, fam, lang, split, n = t[0], t[1], t[2], int(t[3]), int(t[4])
            ends = [int(x) for x in t[5:5 + n]]
            total = int(t[5 + n])
            ids = array('i', (x if x in words else unknown
                              for x in map(int, t[6 + n:])))
            require(len(ids) == total and (ends[-1] if ends else 0) == total,
                    'word count disagrees in ' + pin)
            require(all(a <= b for a, b in zip(ends, ends[1:])),
                    'paragraph ends out of order in ' + pin)
            row = meta.get(pin)
            if row is None:
                notes['records_without_catalogue_row'] += 1
            else:
                require(int(row['split']) == split and row['family'] == fam,
                        'the two record files disagree on ' + pin)
            require(home.setdefault(fam, split) == split,
                    'a family falls in two splits: ' + fam)
            books[pin] = {'pin': pin, 'fam': fam, 'lang': lang, 'split': split,
                          'panel': row['panel'] if row else '',
                          'f': number.setdefault(fam, len(number) + 1),
                          'ends': ends, 'ids': ids}
            notes['records'] += 1
            notes['tokens'] += total
            notes['tokens_outside_index'] += ids.count(unknown)
    notes['families'] = len(home)
    return books, words, unknown, notes


def rows(raw, books, bad):
    """Written paragraphs whose length agrees with the numbered words."""
    with open(raw / 'forms.tsv', encoding='utf-8') as f:
        for line in f:
            part = line.rstrip('\r\n').split('\t')
            if len(part) < 3 or not any(part[2:]):
                continue
            b, par, row = books.get(part[0]), int(part[1]), part[2:]
            if b is None:
                continue
            ends = b['ends']
            if not 1 <= par <= len(ends):
                bad.add(b['pin'])
                continue
            start = ends[par - 2] if par > 1 else 0
            if len(row) != ends[par - 1] - start or not all(row):
                bad.add(b['pin'])
                continue
            yield b, par, start, row


def clean(token):
    """Letters and marks only, so punctuation cannot reveal the written order."""
    joiners = (0x200C, 0x200D)         # zero-width, used in Persian spelling
    return all(unicodedata.category(c)[0] in 'LM' or ord(c) in joiners
               for c in token)


def light(word):
    """Remove an initial waw or fa, then the article. A rough spelling rule."""
    if len(word) >= 4 and word[0] in 'وف':
        word = word[1:]
    if len(word) >= 4 and word.startswith('ال'):
        word = word[2:]
    return word


# ------------------------------------------------------------ attested joins
def pairs(ids, base):
    return (a * base + b for a, b in zip(ids, ids[1:]))


def attest(books, table, code, base):
    """Fill table: 0 = join never met, f = only in family f, -1 = in several.

    Every record of every author, language and split is used. Joins across a
    paragraph boundary count as met, which only makes the rule stricter.
    """
    for b in books.values():
        f = b['f']
        ids = b['ids'] if code is None else [code[x] for x in b['ids']]
        for k in pairs(ids, base):
            old = table.get(k)
            if old is not None and old != f and old != -1:
                table[k] = f if old == 0 else -1


def reach(books, unknown):
    """Number of reference families containing each word."""
    groups = defaultdict(list)
    for b in books.values():
        if b['split'] in REFERENCE:
            groups[b['fam']].append(b['ids'])
    count = [0] * (unknown + 1)
    for parts in groups.values():
        for x in set().union(*parts):
            count[x] += 1
    return count


def tested(b):
    return (b['split'] in TEST and b['panel'] in AUTHORS
            and b['lang'] in LANGUAGES)


# ------------------------------------------------------- census and passages
def survey(under, usable, seen, base):
    census, joins = {}, defaultdict(lambda: [0, 0])
    pool = {n: defaultdict(list) for n in LENGTHS}

    def tally(n, b, stage, count=1):
        key = (n, b['split'], b['panel'], b['lang'])
        if key not in census:
            census[key] = {s: [0, set()] for s in STAGES}
        census[key][stage][0] += count
        census[key][stage][1].add(b['fam'])

    for b in under:
        ids, start = b['ids'], 0
        total = joins[b['split'], b['panel'], b['lang']]
        for par, end in enumerate(b['ends'], 1):
            for n in LENGTHS:
                if end - start >= n:
                    tally(n, b, 'windows', end - start - n + 1)
            fresh = good = 0
            for i in range(start, end):
                x = ids[i]
                good = good + 1 if usable[x] else 0
                if i > start:
                    own = seen[ids[i - 1] * base + x] == b['f']
                    fresh = fresh + 1 if own else 0
                    total[0] += 1
                    total[1] += own
                for n in LENGTHS:
                    if fresh < n - 1:
                        continue
                    tally(n, b, 'no_join_elsewhere')
                    if good < n:
                        continue
                    tally(n, b, 'words_in_three_reference_works')
                    s = i - n + 1
                    if len(set(ids[s:i + 1])) < n:
                        continue
                    tally(n, b, 'no_repeated_word')
                    off = s - start + 1
                    best = pool[n][b['fam']]
                    best.append((digest('passage', n, b['pin'], par, off),
                                 b['pin'], par, off, s))
                    best.sort()
                    del best[TRIES:]
            start = end
    return census, joins, pool


def cut(b, n, par, off, s):
    return {'n': n, 'pin': b['pin'], 'fam': b['fam'], 'f': b['f'],
            'split': b['split'], 'panel': b['panel'], 'lang': b['lang'],
            'par': par, 'off': off, 's': s, 'ids': tuple(b['ids'][s:s + n])}


def familiar(group, w, usable, depth, seen, base):
    """From the same work, the passage nearest in word frequency that has at
    least three quarters of its joins attested in other works."""
    n = w['n']
    least = math.ceil(.75 * (n - 1))
    goal = sum(depth[x] for x in w['ids'])
    best = None
    for b in group:
        start = 0
        for par, end in enumerate(b['ends'], 1):
            part = b['ids'][start:end]
            weight, poor, known = [0.0], [0], [0]
            for i, x in enumerate(part):
                weight.append(weight[-1] + depth[x])
                poor.append(poor[-1] + (not usable[x]))
                if i:
                    known.append(known[-1]
                                 + (seen[part[i - 1] * base + x] == -1))
            for k in range(len(part) - n + 1):
                if poor[k + n] != poor[k] or known[k + n - 1] - known[k] < least:
                    continue
                if b['pin'] == w['pin'] and abs(start + k - w['s']) < n:
                    continue
                key = (abs(weight[k + n] - weight[k] - goal), b['pin'], start + k)
                if best is not None and key >= best[0]:
                    continue
                if len(set(part[k:k + n])) == n:
                    best = (key, b, par, k + 1, start + k)
            start = end
    return cut(best[1], n, *best[2:]) if best else None


# ------------------------------------------------------- orders and donors
def draw(w, exact, base, near, code, wide, match):
    """Other orders of the same words. Both ends stay; every join is new."""
    ids, n, f = w['ids'], w['n'], w['f']
    span = range(n)
    new = [[i != j and exact[ids[i] * base + ids[j]] == 0 for j in span]
           for i in span]
    kin = [[i != j and near[code[ids[i]] * wide + code[ids[j]]] not in (0, f)
            for j in span] for i in span]
    goal = w['near_joins'] = sum(kin[i][i + 1] for i in range(n - 1))
    rng = random.Random(digest('orders', n, w['pin'], w['par'], w['off']))
    middle, known, found = list(range(1, n - 1)), set(), []
    for _ in range(DRAWS):
        rng.shuffle(middle)
        o = (0,) + tuple(middle) + (n - 1,)
        steps = list(zip(o, o[1:]))
        if o in known or any(abs(a - b) == 1 or not new[a][b] for a, b in steps):
            continue
        if match and sum(kin[a][b] for a, b in steps) != goal:
            continue
        known.add(o)
        found.append(o)
        if len(found) == KEEP:
            break
    w['orders'], w['swapped'] = found, []
    # Close alternatives: one inner pair exchanged, and the inner run reversed.
    for k in range(1, n - 2):
        o = list(span)
        o[k], o[k + 1] = o[k + 1], o[k]
        if all(b == a + 1 or new[a][b] for a, b in zip(o, o[1:])):
            w['swapped'].append(tuple(o))
    back = (0,) + tuple(range(n - 2, 0, -1)) + (n - 1,)
    w['reversed'] = ([back] if all(new[a][b] for a, b in zip(back, back[1:]))
                     else [])


def assign(options):
    """Give every word a different donor work, or return None."""
    owner = {}

    def place(i, tried):
        for fam in options[i]:
            if fam in tried:
                continue
            tried.add(fam)
            if fam not in owner or place(owner[fam], tried):
                owner[fam] = i
                return True
        return False

    for i in sorted(range(len(options)), key=lambda i: len(options[i])):
        if not place(i, set()):
            return None
    return {i: fam for fam, i in owner.items()}


def settle(queue, bad, donors, exact, base, near, code, wide):
    final = {n: {s: [] for s in TEST} for n in LENGTHS}
    lost = {n: Counter() for n in LENGTHS}

    def problem(w):
        if w['pin'] in bad or 'forms' not in w:
            return 'written and numbered words disagree'
        if not all(map(clean, w['forms'])):
            return 'punctuation or digits attached'
        options = [donors.get(k, {}) for k in zip(w['ids'], w['forms'])]
        chosen = assign(options)
        if chosen is None:
            return 'no separate donor work for every word'
        w['donors'] = [options[i][chosen[i]] for i in range(w['n'])]
        draw(w, exact, base, near, code, wide, True)
        if len(w['orders']) < MIN_ORDERS:
            return 'too few comparable orders'
        return None

    for n in LENGTHS:
        for split in TEST:
            for passages in queue[n][split]:
                if len(final[n][split]) == AUTO_MAX:
                    break
                for w in passages:
                    why = problem(w)
                    if why:
                        lost[n][why] += 1
                        continue
                    other = w['familiar']
                    if other:
                        draw(other, exact, base, near, code, wide, False)
                        if len(other['orders']) < MIN_ORDERS:
                            w['familiar'] = None
                    final[n][split].append(w)
                    break
    return final, lost


def recheck(books, chosen):
    """A second pass over the plain word stream, without the lookup tables."""
    allowed = {}
    for w in chosen:
        ids = w['ids']
        for o in ([tuple(range(w['n']))] + w['orders'] + w['swapped']
                  + w['reversed']):
            for i, j in zip(o, o[1:]):
                mine = {w['fam']} if j == i + 1 else set()
                pair = (ids[i], ids[j])
                allowed[pair] = allowed.get(pair, mine) & mine
    for b in books.values():
        ids = b['ids']
        for pair in zip(ids, ids[1:]):
            if pair in allowed:
                require(b['fam'] in allowed[pair], 'an attested join was missed')
    return len(allowed)


# ------------------------------------- the documented measure, retrained here
def learn(books, windows, words, unknown):
    """Counts of ../study.py: three views, three distance bands, blocks of 12
    and the exact expectation for a random order of each block. The reference
    is splits 0, 2 and 4 of all panels. Only the entries needed are counted.
    Words outside the index receive no association."""
    codes = {'': 0}
    head, tail = [0] * (unknown + 1), [0] * (unknown + 1)
    for x, w in words.items():
        head[x] = codes.setdefault(w[:2], len(codes))
        tail[x] = codes.setdefault(w[-2:], len(codes))
    base = len(codes) + 1
    step = max(unknown + 1, base) * base

    def keys(a, b):
        h = head[b]
        return (tail[a] * base + h, step + head[a] * base + h,
                2 * step + a * base + h)

    slot = {}
    for w in windows:
        for a in w['ids']:
            for b in w['ids']:
                if a != b:
                    for k in keys(a, b):
                        slot.setdefault(k, len(slot))
    pool = [0] * len(slot)
    met = [[0] * len(slot) for _ in range(3)]
    band = [None, 0, 1, 1] + [2] * 8
    get, blocks = slot.get, 0
    for b in books.values():
        if b['split'] not in REFERENCE:
            continue
        ids = b['ids']
        for s in range(0, len(ids) - 11, 12):
            blocks += 1
            part = ids[s:s + 12]
            h = [head[x] for x in part]
            for p, x in enumerate(part):
                lefts = (tail[x] * base, step + h[p] * base,
                         2 * step + x * base)
                for q in range(12):
                    if q == p:
                        continue
                    for left in lefts:
                        k = get(left + h[q])
                        if k is not None:
                            pool[k] += 1
                            if q > p:
                                met[band[q - p]][k] += 1
    require(all(met[0][k] + met[1][k] + met[2][k] <= pool[k]
                for k in range(len(pool))), 'inconsistent association counts')

    def worth(k, d):
        seen = met[d][k]
        if seen < 3:
            return 0
        mean = pool[k] * (11, 19, 36)[d] / 132
        z = int(round(100 * math.log((seen + .5) / (mean + .5))))
        return max(-300, min(300, z))

    def grid(w):
        ids = w['ids']
        return [[[0 if a == b else
                  sum(m * worth(slot[k], d)
                      for m, k in zip((2, 1, 2), keys(a, b)))
                  for b in ids] for a in ids] for d in range(3)]

    return grid, {'blocks': blocks, 'entries_counted': len(slot)}


def strength(values):
    top = sorted(values, reverse=True)
    return top[0] + (top[1] // 2 if len(top) > 1 else 0)


def score(grid, order):
    """(sum over neighbors, sum over longer distances, documented combination)"""
    n = len(order)
    a = [[0] * n for _ in range(n)]
    near = far = 0
    for p in range(n):
        for q in range(p + 1, n):
            d = 0 if q - p == 1 else 1 if q - p < 4 else 2
            v = grid[d][order[p]][order[q]]
            a[p][q] = v
            if d:
                far += v
            else:
                near += v
    held = []
    for i in range(n):
        sides = []
        if i < n - 1:
            sides.append(strength(a[i][i + 1:]))
        if i:
            sides.append(strength([a[p][i] for p in range(i)]))
        held.append(min(sides))
    whole = (sum(sorted(held)[:-2])
             + min(sum(held[k:k + 3]) for k in range(n - 2)))
    return near, far, whole


def beat(own, others):
    """Paired win fraction, a tie counting one half."""
    return sum((own > o) + .5 * (own == o) for o in others) / len(others)


def evaluate(w, grid):
    table = grid(w)
    own = score(table, tuple(range(w['n'])))
    others = [score(table, o) for o in w['orders']]
    w['win'] = {name: beat(own[k], [o[k] for o in others])
                for k, name in enumerate(SCORES)}
    for kind in ('swapped', 'reversed'):
        w[kind + '_win'] = (beat(own[2], [score(table, o)[2] for o in w[kind]])
                            if w[kind] else None)
    # The order nearest to the written one in the adjacent score. Only the
    # distant score may be tested on it.
    k = min(range(len(others)), key=lambda k: (abs(others[k][0] - own[0]), k))
    w['matched'] = k
    w['gap'] = own[0] - others[k][0]
    w['far'] = own[1] - others[k][1]


# ---------------------------------------------------------------- summaries
def average(label, values):
    n = len(values)
    if not n:
        return {'works': 0}
    rng = random.Random(digest('resample', label))
    means = sorted(sum(rng.choices(values, k=n)) / n for _ in range(RESAMPLES))
    return {'works': n, 'mean': round(sum(values) / n, 4),
            'low': round(means[int(.025 * RESAMPLES)], 4),
            'high': round(means[int(.975 * RESAMPLES)], 4)}


def upper(k, n, p):
    """Binomial chance of k or more."""
    return sum(math.exp(math.lgamma(n + 1) - math.lgamma(i + 1)
                        - math.lgamma(n - i + 1) + i * math.log(p)
                        + (n - i) * math.log(1 - p)) for i in range(k, n + 1))


def exact_interval(k, n):
    def solve(test):
        lo, hi = 0.0, 1.0
        for _ in range(50):
            mid = (lo + hi) / 2
            if test(mid):
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2
    low = 0.0 if k == 0 else solve(lambda p: upper(k, n, p) < .025)
    high = 1.0 if k == n else solve(lambda p: 1 - upper(k + 1, n, p) > .025)
    return low, high


def median(values):
    v = sorted(values)
    m = len(v) // 2
    return v[m] if len(v) % 2 else (v[m - 1] + v[m]) / 2


def summarize(n, sets, depth):
    report = {}
    for split in TEST:
        here = sets[split]
        both = [w for w in here if w['familiar']]
        label = '%d/%d/' % (n, split)

        def frequency(ws):
            return (round(median([sum(depth[x] for x in w['ids']) / n
                                  for w in ws]), 3) if ws else None)

        wins = sum(w['far'] > 0 for w in here)
        ties = sum(w['far'] == 0 for w in here)
        clear = len(here) - ties
        row = {
            'works': len(here),
            'authors_and_languages': dict(sorted(Counter(
                w['panel'] + ' ' + w['lang'] for w in here).items())),
            'written_against_reordered': {
                s: average(label + s, [w['win'][s] for w in here])
                for s in SCORES},
            'share_ahead_of_95_percent_of_orders': round(sum(
                w['win']['documented'] >= .95 for w in here) / len(here), 4),
            'familiar_passages_same_works': {
                s: average(label + 'familiar/' + s,
                           [w['familiar']['win'][s] for w in both])
                for s in SCORES},
            'familiar_minus_unfamiliar': {
                s: average(label + 'difference/' + s,
                           [w['familiar']['win'][s] - w['win'][s] for w in both])
                for s in SCORES},
            'mean_log2_reference_works_per_word': {
                'unfamiliar': frequency(both),
                'familiar': frequency([w['familiar'] for w in both])},
            'close_orders_documented_score': {
                kind: average(label + kind, [w[kind + '_win'] for w in here
                                             if w[kind + '_win'] is not None])
                for kind in ('swapped', 'reversed')},
            'distant_score_at_nearest_adjacent_score': {
                'written_higher': wins, 'equal': ties,
                'reordered_higher': clear - wins,
                'interval_without_ties': ([round(x, 4) for x in
                                           exact_interval(wins, clear)]
                                          if clear else None),
                'median_adjacent_gap': median([w['gap'] for w in here]),
                'largest_adjacent_gap': max(abs(w['gap']) for w in here)},
            'joins_attested_after_light_spelling_rule': {
                str(k): v for k, v in sorted(Counter(
                    w['near_joins'] for w in here).items())},
        }
        report['split_%d' % split] = row
    report['documented_score_above_half_in_both_splits'] = all(
        report['split_%d' % s]['written_against_reordered']['documented']['low']
        > .5 for s in TEST)
    return report


# ----------------------------------------------------------- reading sheets
INSTRUCTIONS = """Each numbered line is a run of {n} words in Arabic or Persian.

Some lines are passages as published. Others are controls: a machine has put
published words in a different order. A control is not a text by any author.
Please do not quote or share a line as if it were.

A passage may begin or end in the middle of a sentence. Work alone, use no
search, and keep the words in the order given. For each line record:

1. One description: no connected reading / list or familiar expression /
   connected fragment / coherent passage.
2. A literal reading. Say who or what does, receives or is described as what.
3. For each word, which other word it depends on or governs. Mark every word
   you cannot place.
4. Whether you recognize the passage, and from where.

Finish and hand in all lines before discussing any of them.
"""


def make_sheets(out, n, sets):
    m = min([SHEET_MAX] + [len(sets[s]) for s in TEST])
    chosen = [w for s in TEST for w in sets[s][:m]]
    cards = []
    for i, w in enumerate(chosen):
        for arm in ('written', 'reordered'):
            order = (tuple(range(n)) if arm == 'written'
                     else w['orders'][w['matched']])
            deck = 'ab'[(i + (arm == 'reordered')) % 2]
            cards.append((digest('card', arm, w['pin'], w['par'], w['off']),
                          deck, arm, i + 1, w, order))
    cards.sort(key=lambda c: c[0])
    text, key = defaultdict(list), []
    for number, (_, deck, arm, group, w, order) in enumerate(cards, 1):
        line = ' '.join(w['forms'][j] for j in order)
        text[deck].append('%d\n%s\n' % (number, line))
        key.append({'number': number, 'deck': deck, 'arm': arm, 'set': group,
                    'split': w['split'], 'pin': w['pin'], 'family': w['fam'],
                    'paragraph': w['par'], 'first_word': w['off'],
                    'order': [j + 1 for j in order],
                    'donors_pin_paragraph_word': w['donors']})
    require(len(text['a']) == len(text['b']) == 2 * m, 'uneven decks')
    (out / 'sheets').mkdir()
    (out / 'private').mkdir()
    for deck, items in text.items():
        (out / 'sheets' / ('deck-%s.txt' % deck)).write_text(
            '\n'.join(items), encoding='utf-8')
    (out / 'sheets' / 'read.txt').write_text(INSTRUCTIONS.format(n=n),
                                             encoding='utf-8')
    (out / 'private' / 'key.json').write_text(json.dumps(key, indent=1),
                                              encoding='utf-8')
    size = len(chosen)
    return {
        'length': n, 'sets': size, 'cards': len(cards),
        'authors_and_languages': dict(sorted(Counter(
            w['panel'] + ' ' + w['lang'] for w in chosen).items())),
        'median_adjacent_gap': median([w['gap'] for w in chosen]),
        'largest_adjacent_gap': max(abs(w['gap']) for w in chosen),
        'passes_and_95_percent_interval': [
            [k] + [round(x, 3) for x in exact_interval(k, size)]
            for k in range(size + 1)],
        'differing_pairs_and_wins_needed': [
            [d, min(k for k in range(d + 1) if 2 * upper(k, d, .5) < .05)]
            for d in range(6, size + 1)]}


# --------------------------------------------------------------------- main
def main(raw, out):
    low, high = exact_interval(1, 32)      # figures quoted in ../language.md
    require(round(low, 4) == .0008 and round(high, 3) == .162, 'interval check')
    require(not (out / 'results.json').exists()
            and not (out / 'sheets').exists()
            and not (out / 'private').exists(), 'OUT already holds a run')
    out.mkdir(parents=True, exist_ok=True)

    books, words, unknown, notes = load(raw)
    base = unknown + 1
    count = reach(books, unknown)
    usable = [False] * (unknown + 1)
    for x, w in words.items():         # one-letter words: only the conjunction
        usable[x] = (count[x] >= MIN_WORKS_PER_WORD
                     and (len(w) > 1 or w == 'و'))
    depth = [math.log2(c) if c else 0.0 for c in count]
    under = [b for b in books.values() if tested(b)]
    print('loaded', notes['records'], 'records;', len(under), 'under test',
          flush=True)

    seen = {}
    for b in under:
        for k in pairs(b['ids'], base):
            seen[k] = 0
    attest(books, seen, None, base)
    census, joins, pool = survey(under, usable, seen, base)
    print('census done', flush=True)

    group = defaultdict(list)
    for b in under:
        group[b['fam']].append(b)
    queue = {n: {s: [] for s in TEST} for n in LENGTHS}
    for n in LENGTHS:
        for fam in sorted(pool[n], key=lambda fam: digest('work', n, fam)):
            line = queue[n][group[fam][0]['split']]
            if len(line) < TRY_WORKS:
                line.append([cut(books[pin], n, par, off, s)
                             for _, pin, par, off, s in pool[n][fam]])
    windows = [w for n in LENGTHS for s in TEST
               for passages in queue[n][s] for w in passages]
    for w in windows:
        w['familiar'] = familiar(group[w['fam']], w, usable, depth, seen, base)
    del seen

    # Attestation of every ordered pair within the passages, as spelled and
    # after the light rule.
    stems = {}
    code = [0] * (unknown + 1)
    for x, w in words.items():
        code[x] = stems.setdefault(light(w), len(stems) + 1)
    wide = len(stems) + 1
    exact, near = {}, {}
    for w in windows:
        for v in (w, w['familiar']):
            for a in v['ids'] if v else ():
                for b in v['ids']:
                    if a != b:
                        exact[a * base + b] = 0
                        near[code[a] * wide + code[b]] = 0
    attest(books, exact, None, base)
    attest(books, near, code, wide)

    # Written forms: first the passages, then a donor place for every word.
    bad, where = set(), defaultdict(list)
    for w in windows:
        where[w['pin'], w['par']].append(w)
    for b, par, start, row in rows(raw, books, bad):
        for w in where.get((b['pin'], par), ()):
            w['forms'] = row[w['off'] - 1:w['off'] - 1 + w['n']]
    wanted = {k for w in windows if 'forms' in w and w['pin'] not in bad
              for k in zip(w['ids'], w['forms'])}
    numbers = {x for x, _ in wanted}
    donors = {}
    if wanted:
        for b, par, start, row in rows(raw, books, set()):
            if b['split'] not in REFERENCE or b['pin'] in bad:
                continue
            for k, x in enumerate(b['ids'][start:start + len(row)]):
                if x in numbers and (x, row[k]) in wanted:
                    place = donors.setdefault((x, row[k]), {})
                    if len(place) < max(LENGTHS):
                        place.setdefault(b['fam'], (b['pin'], par, k + 1))
    notes['records_with_mismatched_written_rows'] = len(bad)

    final, lost = settle(queue, bad, donors, exact, base, near, code, wide)
    sizes = {n: [len(final[n][s]) for s in TEST] for n in LENGTHS}
    scored = [n for n in LENGTHS if min(sizes[n]) >= AUTO_MIN]
    carded = [n for n in LENGTHS if min(sizes[n]) >= SHEET_MIN]
    active = [w for n in LENGTHS if n in scored or n in carded
              for s in TEST for w in final[n][s]]
    print('usable works by length and split', sizes, flush=True)

    results = {
        'version': 'unseen-joins-v1',
        'settings': {
            'reference_splits': REFERENCE, 'test_splits': TEST,
            'lengths': LENGTHS, 'reference_works_per_word': MIN_WORKS_PER_WORD,
            'works_examined': TRY_WORKS, 'works_scored_at_most': AUTO_MAX,
            'works_needed_for_scoring': AUTO_MIN,
            'works_needed_for_sheets': SHEET_MIN,
            'orders_drawn': DRAWS, 'orders_kept': KEEP,
            'orders_needed': MIN_ORDERS},
        'corpus': dict(sorted(notes.items())),
        'neighboring_pairs_under_test': [
            {'split': s, 'author': a, 'language': l, 'pairs': v[0],
             'not_in_any_other_work': v[1]}
            for (s, a, l), v in sorted(joins.items())],
        'feasibility': {str(n): {
            'works_examined': [len(queue[n][s]) for s in TEST],
            'usable_works': sizes[n],
            'passages_set_aside': dict(sorted(lost[n].items())),
            'scoring': n in scored, 'enough_for_sheets': n in carded}
            for n in LENGTHS},
        'primary_length': scored[0] if scored else None,
        'scoring': None, 'sheets': None}

    if active:
        results['joins_rechecked'] = recheck(books, active)
        everything = active + [w['familiar'] for w in active if w['familiar']]
        grid, results['measure'] = learn(books, everything, words, unknown)
        for w in everything:
            evaluate(w, grid)
        if scored:
            results['scoring'] = {str(n): summarize(n, final[n], depth)
                                  for n in scored}
        if carded:
            results['sheets'] = make_sheets(out, carded[0], final[carded[0]])
    if not scored:
        results['scoring_note'] = 'Too few usable works. No score is reported.'
    if not carded:
        results['sheets_note'] = 'Too few usable works. No sheet was written.'

    with open(out / 'census.csv', 'w', encoding='utf-8', newline='') as f:
        table = csv.writer(f, lineterminator='\n')
        table.writerow(['length', 'split', 'author', 'language']
                       + [s + u for s in STAGES for u in ('', '_works')])
        for key, cell in sorted(census.items()):
            table.writerow(list(key) + [v for s in STAGES
                                        for v in (cell[s][0], len(cell[s][1]))])
    text = json.dumps(results, ensure_ascii=False, indent=1)
    require(text.isascii(), 'original script reached the text-free results')
    (out / 'results.json').write_text(text + '\n', encoding='utf-8')
    print('done; scoring', bool(scored), 'sheets', bool(carded), flush=True)


if __name__ == '__main__':
    require(len(sys.argv) == 3, 'usage: python3 -B study.py RAW OUT')
    main(Path(sys.argv[1]), Path(sys.argv[2]))
