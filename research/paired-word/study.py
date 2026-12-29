#!/usr/bin/env python3
"""Join two works at a word that each author uses in that work alone.

    python3 -B study.py RAW OUT

The rule, comparisons and decisions are in ideas.md. Nothing here ranks or keeps a join
because it reads well. RAW is only read. OUT must be new or empty.
"""
import csv
import hashlib
import json
import math
import random
import sys
from array import array
from bisect import bisect_right
from collections import Counter, defaultdict, deque
from functools import lru_cache
from pathlib import Path

SALT = 'shared-word-1'
ROLE = 'pilot'                              # 'reserve' only after the readers' result
SPLITS = {'pilot': {0, 1, 2}, 'reserve': {3, 4}}
EXCLUDED = {'BH00001'}                      # the Aqdas, already studied heavily
ZONES = {'near': (1, 8), 'next': (9, 16)}   # distance from the shared word, on each side
GAPS = 15                                   # distances 2-16 (near) and 18-32 (next)
REACH = 16                                  # words needed on each side, in one paragraph
APART = 2 * REACH
PLACES = 8                                  # other places in the same work
MAX_ITEMS = 1000
READ = 24                                   # shared words sent to readers
LEFT, OPENING, CARD = 8, 16, 24             # word 9 of every card is the shared word
MIN_FAMILIES = 12
COMMON = 100                                # most widespread words, left out of the score
MIN_TRAINING = 5                            # 'Abdu'l-Baha families a scored word must occur in
FLIPS = 1999
ALPHA = 0.025                               # one-sided, forward direction fixed in advance
FILES = ('records.csv', 'records.tsv', 'forms.tsv', 'forms-index.tsv')


class Record:
    __slots__ = ('pin', 'family', 'panel', 'lang', 'split', 'ids', 'ends')

    def __init__(self, pin, family, panel, lang, split, ids, ends):
        self.pin, self.family, self.panel, self.lang = pin, family, panel, lang
        self.split, self.ids, self.ends = split, ids, ends


def digest(*parts):
    return hashlib.sha256('|'.join([SALT, *map(str, parts)]).encode('utf-8')).hexdigest()


def number(*parts):
    return int(digest(*parts)[:15], 16)


def mean(values):
    return sum(values) / len(values)


# Input

def load_index(path):
    words = {}
    with open(path, encoding='utf-8-sig') as f:
        for line in f:
            cells = line.rstrip('\r\n').split('\t')
            if len(cells) >= 3 and cells[0].strip().isdigit():
                words[int(cells[0])] = cells[2].strip()
    return words


def parse(cells, info):
    """A Record, or the reason this line cannot be used."""
    if len(cells) < 5:
        return 'malformed line'
    pin, family, lang, split = cells[:4]
    row = info.get(pin)
    if row is None:
        return 'not in records.csv'
    if tuple(row[k].strip() for k in ('family', 'lang', 'split')) != (family, lang, split):
        return 'records.csv and records.tsv disagree'
    try:
        n = int(cells[4])
        ends = [int(x) for x in cells[5:5 + n]]
        ids = array('i', map(int, cells[5 + n:]))
        split = int(split)
    except (ValueError, OverflowError):
        return 'malformed line'
    total = ends[-1] if ends else 0
    if len(ids) == total + 1 and ids[0] == total:
        ids = ids[1:]                       # the separate total before the word IDs
    if len(ends) != n or len(ids) != total or any(b < a for a, b in zip(ends, ends[1:])):
        return 'malformed line'
    return Record(pin, family, row['panel'].strip(), lang, split, ids, ends)


def load_records(raw, drops):
    with open(raw / 'records.csv', encoding='utf-8-sig', newline='') as f:
        info = {row['pin'].strip(): row for row in csv.DictReader(f)}
    records = {}
    with open(raw / 'records.tsv', encoding='utf-8-sig') as f:
        for line in f:
            cells = line.split()
            if not cells:
                continue
            record = parse(cells, info)
            if isinstance(record, str):
                drops[record] += 1
            else:
                records[record.pin] = record
    return records


def form_rows(path):
    with open(path, encoding='utf-8-sig') as f:
        for line in f:
            cells = line.rstrip('\r\n').split('\t')
            written = [w for w in cells[2:] if w.strip()]
            if written:
                yield cells[0].strip(), written


def written_match(records, path, drops):
    """Main BB and BH records whose written words fall at the same positions as the IDs."""
    mains = {r.pin for r in records.values() if r.pin == r.family and r.panel in ('BB', 'BH')}
    lengths = defaultdict(list)
    for pin, written in form_rows(path):
        if pin in mains:
            lengths[pin].append(len(written))
    usable = set()
    for pin in mains:
        ends = records[pin].ends
        if lengths[pin] == [b - a for a, b in zip([0] + ends, ends) if b > a]:
            usable.add(pin)
        else:
            drops['written forms at different positions'] += 1
    return usable


# Selection

def usage(records):
    """How many families of each author use a word, and one family that does. All copies count."""
    groups = defaultdict(list)
    for r in records.values():
        if r.panel in ('BB', 'BH'):
            groups[r.panel, r.family].append(r)
    families, owner = {'BB': Counter(), 'BH': Counter()}, {'BB': {}, 'BH': {}}
    for (panel, family), group in groups.items():
        used = set().union(*(r.ids for r in group))
        families[panel].update(used)
        for w in used:
            owner[panel][w] = family
    return families, owner


def plain(word):
    return len(word) >= 3 and all('ء' <= c <= 'ۿ' and c.isalpha() for c in word)


def room(record, i, words):
    """REACH known words on both sides of position i, inside its paragraph."""
    k = bisect_right(record.ends, i)
    start = record.ends[k - 1] if k else 0
    return (i - REACH >= start and i + REACH < record.ends[k]
            and all(w in words for w in record.ids[i - REACH:i + REACH + 1]))


def trigrams(ids):
    return set(zip(ids, ids[1:], ids[2:]))


def separate(a, p, b, q):
    """No sign that the two passages quote one another or a common source."""
    x, y = a.ids[p - REACH:p + REACH + 1], b.ids[q - REACH:q + REACH + 1]
    return (x[REACH - 1] != y[REACH - 1] and x[REACH + 1] != y[REACH + 1]
            and not trigrams(x) & trigrams(y))


def joins(a, p, b, q):
    w = a.ids[p]
    return (a.ids[p - 1], w, b.ids[q + 1]), (b.ids[q - 1], w, a.ids[p + 1])


def attested(records, wanted):
    """Which of these three-word joins already occur anywhere, in any panel or copy."""
    middles, found = {w for _, w, _ in wanted}, set()
    for r in records.values():
        ids = r.ids
        for i in range(1, len(ids) - 1):
            if ids[i] in middles:
                three = (ids[i - 1], ids[i], ids[i + 1])
                if three in wanted:
                    found.add(three)
    return found


def shared_words(records, usable, words, families, owner, counts):
    pairs, wanted = [], defaultdict(set)
    for w, family in owner['BB'].items():
        if families['BB'][w] != 1 or families['BH'][w] != 1 or not plain(words.get(w, '')):
            continue
        counts['1 words used by one family of each author'] += 1
        other = owner['BH'][w]
        if family not in usable or other not in usable or {family, other} & EXCLUDED:
            continue
        a, b = records[family], records[other]
        if a.lang == b.lang and a.lang in ('ar', 'fa'):
            counts['2 both main records usable, same language'] += 1
            pairs.append((w, a, b))
            wanted[a.pin].add(w)
            wanted[b.pin].add(w)
    where = {}
    for pin, some in wanted.items():
        for i, w in enumerate(records[pin].ids):
            if w in some:
                where[pin, w] = None if (pin, w) in where else i
    found = []
    for w, a, b in pairs:
        p, q = where.get((a.pin, w)), where.get((b.pin, w))
        if p is None or q is None or not room(a, p, words) or not room(b, q, words):
            continue
        counts['3 once in each, with room on both sides'] += 1
        if not separate(a, p, b, q):
            continue
        counts['4 no shared wording around it'] += 1
        role = next((k for k, s in SPLITS.items() if a.split in s and b.split in s), 'mixed')
        counts['5 ' + role] += 1
        if role == ROLE:
            found.append((a, p, b, q))
    return found


def in_order(found):
    """Digest order, but every family of the Bab gets one turn before any gets a second."""
    groups = defaultdict(list)
    for a, p, b, q in found:
        groups[a.family].append((digest('item', a.ids[p], a.pin, b.pin), a, p, b, q))
    ranked = []
    for group in groups.values():
        group.sort(key=lambda x: x[0])
        ranked += [(turn, *x) for turn, x in enumerate(group)]
    ranked.sort(key=lambda x: x[:2])
    return [x[2:] for x in ranked]


@lru_cache(maxsize=512)
def once(record):
    totals = Counter(record.ids)
    return {w: i for i, w in enumerate(record.ids) if totals[w] == 1}


def ordinary(a, p, b, q, families, words):
    """The rarest other word used once in each of these works, but in further works too."""
    left, right = once(a), once(b)
    best = None
    for w in min((left, right), key=len):
        if w not in left or w not in right:
            continue
        i, j, spread = left[w], right[w], families['BB'][w] + families['BH'][w]
        if spread < 3 or (best and spread > best[0][0]):
            continue
        if abs(i - p) <= APART or abs(j - q) <= APART or not plain(words.get(w, '')):
            continue
        if room(a, i, words) and room(b, j, words) and separate(a, i, b, j):
            key = (spread, digest('ordinary', w, a.pin, b.pin))
            if best is None or key < best[0]:
                best = (key, i, j)
    return (best[1], best[2], best[0][0]) if best else None


def places(record, avoid, words):
    chosen = []
    for t in range(40 * PLACES):
        i = number('place', record.pin, *avoid, t) % len(record.ids)
        if i not in chosen and all(abs(i - x) > APART for x in avoid) and room(record, i, words):
            chosen.append(i)
            if len(chosen) == PLACES:
                return chosen
    return None


def build(found, records, families, words, counts):
    seen = attested(records, {t for x in found for t in joins(*x)})
    items = []
    for a, p, b, q in in_order(found):
        if len(items) == MAX_ITEMS:
            break
        if seen & set(joins(a, p, b, q)):
            counts['6 dropped, join already attested'] += 1
            continue
        twin = ordinary(a, p, b, q, families, words)
        others_a = places(a, [p] + ([twin[0]] if twin else []), words)
        others_b = places(b, [q] + ([twin[1]] if twin else []), words)
        if others_a is None or others_b is None:
            counts['6 dropped, too few other places in a work'] += 1
            continue
        items.append({'item': len(items) + 1, 'a': a, 'p': p, 'b': b, 'q': q, 'twin': twin,
                      'others_a': others_a, 'others_b': others_b})
    twins = {x['item']: joins(x['a'], x['twin'][0], x['b'], x['twin'][1])
             for x in items if x['twin']}
    seen = attested(records, {t for pair in twins.values() for t in pair})
    for x in items:
        if x['twin'] and seen & set(twins[x['item']]):
            x['twin'] = None
    counts['7 scored'] = len(items)
    counts['8 scored, with an ordinary shared word'] = sum(bool(x['twin']) for x in items)
    return items


# Word association, learned from 'Abdu'l-Baha only

def train(records, words):
    texts, kept, totals = {}, {}, {}
    for lang in ('ar', 'fa'):
        texts[lang] = [r for r in records.values()
                       if r.panel == 'AB' and r.pin == r.family and r.lang == lang]
        spread, tokens = Counter(), Counter()
        for r in texts[lang]:
            spread.update(set(r.ids))
            tokens.update(r.ids)
        common = set(sorted(spread, key=lambda w: (-spread[w], w))[:COMMON])
        kept[lang] = {w: tokens[w] for w, n in spread.items()
                      if n >= MIN_TRAINING and w not in common and w in words}
        totals[lang] = sum(tokens.values())
    return texts, kept, totals


def half(record, i, side, zone, kept):
    near, far = ZONES[zone]
    ids = record.ids[i - far:i - near + 1] if side < 0 else record.ids[i + near:i + far + 1]
    return [w for w in ids if w in kept]


def cross(left, right, zone, kept):
    after = half(*right, 1, zone, kept)
    return [(u, v) for u in half(*left, -1, zone, kept) for v in after if u != v]


def comparisons(x):
    """Words before one place, words after another, and the alternatives for the second."""
    a, b = (x['a'], x['p']), (x['b'], x['q'])
    others_a = [(x['a'], i) for i in x['others_a']]
    others_b = [(x['b'], i) for i in x['others_b']]
    out = {'forward': (a, b, others_b), 'reverse': (b, a, others_a),
           'own_bb': (a, a, others_a), 'own_bh': (b, b, others_b)}
    if x['twin']:
        out['ordinary'] = ((x['a'], x['twin'][0]), (x['b'], x['twin'][1]), others_b)
    return out


def count_pairs(texts, kept, near, later, base):
    """Fill the requested pair counts, earlier word first, inside paragraphs."""
    for r in texts:
        start = 0
        for end in r.ends:
            recent = deque()
            for i in range(start, end):
                v = r.ids[i]
                if v not in kept:
                    continue
                while recent and i - recent[0][0] > 32:
                    recent.popleft()
                for j, u in recent:
                    gap = i - j
                    if gap in (1, 17):
                        continue
                    table = near if gap <= 16 else later
                    key = u * base + v
                    if key in table:
                        table[key] += 1
                recent.append((i, v))
            start = end


def strength(pairs, table, kept, total, base):
    if not pairs:
        return 0.0
    return mean([math.log((table[u * base + v] + 0.5)
                          / (GAPS * kept[u] * kept[v] / total + 0.5)) for u, v in pairs])


def measure(items, texts, kept, totals, base):
    tables = {(lang, zone): {} for lang in kept for zone in ZONES}
    for x in items:
        lang = x['a'].lang
        for left, own, others in comparisons(x).values():
            for zone in ZONES:
                for right in (own, *others):
                    for u, v in cross(left, right, zone, kept[lang]):
                        tables[lang, zone][u * base + v] = 0
    for lang in kept:
        count_pairs(texts[lang], kept[lang], tables[lang, 'near'], tables[lang, 'next'], base)
    for x in items:
        lang, x['gain'] = x['a'].lang, {}
        for zone in ZONES:
            for arm, (left, own, others) in comparisons(x).items():
                values = [strength(cross(left, right, zone, kept[lang]), tables[lang, zone],
                                   kept[lang], totals[lang], base) for right in (own, *others)]
                x['gain'][zone, arm] = values[0] - mean(values[1:])


# Tests

def flip_test(values, name):
    rng, observed, hits = random.Random(number('flip', name)), sum(values), 0
    for _ in range(FLIPS):
        bits, total = rng.getrandbits(len(values)), 0.0
        for x in values:
            total += x if bits & 1 else -x
            bits >>= 1
        hits += total >= observed - 1e-12
    return (1 + hits) / (1 + FLIPS)


def test(items, value, name):
    """Each family counts once. The larger p of the two groupings is the result."""
    out = {'joins': len(items)}
    for side in ('a', 'b'):
        groups = defaultdict(list)
        for x in items:
            groups[x[side].family].append(value(x))
        means = [mean(groups[k]) for k in sorted(groups)]
        out['by_bb' if side == 'a' else 'by_bh'] = {
            'families': len(means), 'mean': round(mean(means), 5) if means else None,
            'p': flip_test(means, name + side) if means else 1.0}
    out['families'] = min(out['by_bb']['families'], out['by_bh']['families'])
    out['p'] = max(out['by_bb']['p'], out['by_bh']['p'])
    out['passes'] = out['families'] >= MIN_FAMILIES and out['p'] <= ALPHA
    return out


def assess(items, zone):
    def gain(x, arm):
        return x['gain'][zone, arm]

    def own(x):
        return (gain(x, 'own_bb') + gain(x, 'own_bh')) / 2

    def compare(forward, name):
        return {'direction': test(items, lambda x: forward(x) - gain(x, 'reverse'),
                                  f'{zone}-{name}-direction'),
                'address': test(paired, lambda x: forward(x) - gain(x, 'ordinary'),
                                f'{zone}-{name}-address')}

    def planted(share):
        return lambda x: (own(x) if number('plant', x['a'].family) % 100 < share
                          else gain(x, 'forward'))

    paired = [x for x in items if x['twin']]
    out = {'real_prose': test(items, own, f'{zone}-own'),
           'observed': compare(lambda x: gain(x, 'forward'), 'observed'),
           'planted_percent': {s: compare(planted(s), f'planted{s}') for s in (25, 50, 100)}}
    full = out['planted_percent'][100]
    if not (out['real_prose']['passes'] and all(t['passes'] for t in full.values())):
        out['result'] = 'cannot tell'
    elif all(t['passes'] for t in out['observed'].values()):
        out['result'] = 'supported'
    else:
        out['result'] = 'not supported'
    return out


def need(n):
    """Fewest passes among n genuine passages that put the exact 95% lower limit above 1/2."""
    return next((k for k in range(n + 1)
                 if sum(math.comb(n, x) for x in range(k, n + 1)) / 2 ** n < ALPHA), None)


# Reading cards

def choose(items):
    used, chosen = set(), []
    for x in items:
        pair = {x['a'].family, x['b'].family}
        if x['twin'] and not pair & used and len(chosen) < READ:
            used |= pair
            chosen.append(x)
    return chosen if len(chosen) >= MIN_FAMILIES else []


def splice(left, i, right, j):
    return list(left[i - LEFT:i + 1]) + list(right[j + 1:j + CARD - LEFT])


def make_cards(chosen, path):
    pins = {x[side].pin for x in chosen for side in ('a', 'b')}
    text = defaultdict(list)
    for pin, written in form_rows(path):
        if pin in pins:
            text[pin] += written
    cards = []
    for n, x in enumerate(chosen):
        a, b, (i, j, _) = (x['a'], x['p']), (x['b'], x['q']), x['twin']
        own = b if n // 4 % 2 else a        # both authors' prose in every deck
        arms = {'forward': (a, b), 'reverse': (b, a),
                'ordinary': ((x['a'], i), (x['b'], j)), 'intact': (own, own)}
        for k, (arm, (left, right)) in enumerate(arms.items()):
            words = splice(text[left[0].pin], left[1], text[right[0].pin], right[1])
            assert len(words) == CARD
            cards.append({'deck': (n + k) % 4 + 1, 'item': x['item'], 'arm': arm,
                          'lang': x['a'].lang, 'words': words,
                          'left_pin': left[0].pin, 'left_position': left[1] + 1,
                          'right_pin': right[0].pin, 'right_position': right[1] + 1})
    cards.sort(key=lambda c: digest('card', c['item'], c['arm']))
    for n, c in enumerate(cards, 1):
        c['card'] = n
    return cards


# Output

def write_table(path, header, rows, sep=','):
    with open(path, 'x', encoding='utf-8', newline='\n') as f:
        for row in [header, *rows]:
            f.write(sep.join(str(x) for x in row) + '\n')


def write_all(out, result, items, cards):
    (out / 'private').mkdir(parents=True, exist_ok=True)
    arms = ('forward', 'reverse', 'ordinary', 'own_bb', 'own_bh')
    write_table(out / 'items.csv',
                ['item', 'lang', 'word_id', 'bb_pin', 'bb_position', 'bh_pin', 'bh_position',
                 'ordinary_bb_position', 'ordinary_bh_position', 'ordinary_families',
                 *(f'{zone}_{arm}' for zone in ZONES for arm in arms)],
                [[x['item'], x['a'].lang, x['a'].ids[x['p']], x['a'].pin, x['p'] + 1,
                  x['b'].pin, x['q'] + 1,
                  *((x['twin'][0] + 1, x['twin'][1] + 1, x['twin'][2]) if x['twin']
                    else ('', '', '')),
                  *(round(x['gain'][zone, arm], 5) if (zone, arm) in x['gain'] else ''
                    for zone in ZONES for arm in arms)] for x in items])
    keys = ['card', 'deck', 'item', 'arm', 'lang', 'left_pin', 'left_position', 'right_pin',
            'right_position']
    write_table(out / 'key.csv', keys, [[c[k] for k in keys] for c in cards])
    write_table(out / 'private' / 'cards.tsv',
                ['deck', 'card', 'lang', *(f'w{n}' for n in range(1, OPENING + 1))],
                [[c['deck'], c['card'], c['lang'], *c['words'][:OPENING]]
                 for c in sorted(cards, key=lambda c: (c['deck'], c['card']))], '\t')
    write_table(out / 'private' / 'endings.tsv',
                ['deck', 'card', *(f'w{n}' for n in range(OPENING + 1, CARD + 1))],
                [[c['deck'], c['card'], *c['words'][OPENING:]]
                 for c in sorted(cards, key=lambda c: (c['deck'], c['card']))], '\t')
    with open(out / 'result.json', 'x', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
        f.write('\n')


def file_digest(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def check():
    """Artificial cases, run every time. They say nothing about the writings."""
    a = Record('a', 'a', 'BB', 'ar', 0, array('i', range(60)), [60])
    b = Record('b', 'b', 'BH', 'ar', 0, array('i', range(100, 160)), [60])
    b.ids[30] = 30
    words = dict.fromkeys([*range(60), *range(100, 160)], '')
    assert room(a, 30, words) and room(a, 16, words) and not room(a, 15, words)
    assert separate(a, 30, b, 30) and not separate(a, 30, a, 30)
    assert joins(a, 30, b, 30) == ((29, 30, 131), (129, 30, 31))
    assert half(a, 30, -1, 'near', words) == list(range(22, 30))
    assert half(a, 30, 1, 'next', words) == list(range(39, 47))
    card = splice(a.ids, 30, b.ids, 30)
    assert len(card) == CARD and card[LEFT] == 30 and card[LEFT + 1] == 131
    table = {13: 0}
    count_pairs([Record('c', 'c', 'AB', 'ar', 0, array('i', [1, 2, 3]), [3])],
                {1: 1, 3: 1}, table, {}, 10)
    assert table == {13: 1}
    assert (need(12), need(20), need(24)) == (10, 15, 18)
    assert flip_test([1.0] * 12, 'check') <= ALPHA < flip_test([1.0, -1.0] * 6, 'check')


def main(raw, out):
    check()
    if out.exists() and any(out.iterdir()):
        sys.exit('OUT must be new or empty.')
    counts, drops = Counter(), Counter()
    words = load_index(raw / 'forms-index.tsv')
    records = load_records(raw, drops)
    families, owner = usage(records)
    usable = written_match(records, raw / 'forms.tsv', drops)
    found = shared_words(records, usable, words, families, owner, counts)
    items = build(found, records, families, words, counts)
    texts, kept, totals = train(records, words)
    measure(items, texts, kept, totals, max(words) + 1)
    chosen = choose(items)
    cards = make_cards(chosen, raw / 'forms.tsv') if chosen else []
    result = {
        'role': ROLE, 'salt': SALT,
        'inputs_sha256': {name: file_digest(raw / name) for name in FILES},
        'script_sha256': file_digest(Path(__file__)),
        'records_read': len(records), 'records_or_forms_dropped': dict(drops),
        'counts': {k: counts[k] for k in sorted(counts)},
        'scored_by_language': dict(Counter(x['a'].lang for x in items)),
        'largest_bb_families': Counter(x['a'].family for x in items).most_common(3),
        'largest_bh_families': Counter(x['b'].family for x in items).most_common(3),
        'training': {lang: {'records': len(texts[lang]), 'words': totals[lang],
                            'scored_vocabulary': len(kept[lang])} for lang in kept},
        'machine': {zone: assess(items, zone) for zone in ZONES},
        'reading': {'shared_words': len(chosen), 'cards': len(cards),
                    'by_language': dict(Counter(x['a'].lang for x in chosen)),
                    'intact_passes_needed': need(len(chosen)) if chosen else None,
                    'status': 'ready' if chosen else 'cannot test, too few separate families'},
    }
    write_all(out, result, items, cards)
    for zone in ZONES:
        print(zone, result['machine'][zone]['result'])
    print('reading', result['reading']['status'], len(cards), 'cards')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('Usage: python3 -B study.py RAW OUT')
    main(Path(sys.argv[1]), Path(sys.argv[2]))
