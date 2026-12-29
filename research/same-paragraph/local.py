"""Do separated pieces of one paragraph read as connected prose? See local.md.

python3 -B local.py RAW OUT
"""
import csv, hashlib, json, math, sys, unicodedata
from array import array
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
SALT = 'local/2026/'
STRATA = [('BH', 'ar'), ('BB', 'ar'), ('BH', 'fa'), ('BB', 'fa')]
OPEN_SPLITS = {'0', '2', '4'}       # every rated item in table.csv is in split 1 or 3
NAMED = {'BH08342', 'BH00603', 'BB00675', 'BH00843', 'BH04088', 'BH03676',
         'BB00029'}                 # named in map.md
PIECE, SKIP, PIECES = 4, 8, 6       # take four words, skip eight, six times
STEP = PIECE + SKIP
SPAN = STEP * (PIECES - 1) + PIECE  # 64 words from first to last
LENGTH = PIECE * PIECES             # 24 words shown
SHORTEST = SPAN + SKIP + LENGTH     # 96 words, room for the map and the control
FORWARD = '123456'
SCRAMBLES = ['241365', '314265']
ARMS = ['forward', 'scrambled', 'intact']
COMMON = 150                        # most widespread words of each language
CONTENT = 10                        # different words outside those 150
NEAR = 2                            # allowed difference in that count
TRIPLES, FEWEST = 24, 20
FAMILIES, PARAGRAPHS, STARTS = 48, 4, 30    # search limits, in SHA-256 order

RULES = """
Some cards are continuous prose and some are not. The proportion is not stated.
A card may begin or end in the middle of a sentence. That is not a fault.
Keep the words in the order given. Do not replace, move or skip any.
Work alone and do not look anything up.

The first line of a card is the text. The second is the same text with bars.

For each card, in this order:
reading  A literal English rendering that follows the order of the words.
unused   Any words your reading leaves out. Write 0 if there are none.
whole    Y  One connected reading uses every word as it stands. Add only what the
            language ordinarily leaves unsaid. A new sentence may begin at a bar
            if it continues the same matter.
         N  There is no such reading.
         U  You cannot decide.
bars     One mark for each bar, from the beginning of the text.
         L  A word before the bar and a word after it are grammatically linked.
         S  One sentence can end here and another begin.
         X  The two sides do not fit.
         U  You cannot decide.
links    For each L, the two words and their relation, such as verb and object.
known    The source, if you recognize the wording. Otherwise 0.

Answer with one tab-separated line per card:
card  reading  unused  whole  bars  links  known
"""
NOTES = {
    'opening': 'Each card has sixteen words of Arabic or Persian and three bars.\n' + RULES,
    'ending': 'Each card has twenty-four words of Arabic or Persian and five bars.\n' + RULES,
}


def digest(text):
    return hashlib.sha256((SALT + text).encode('utf-8')).hexdigest()


def places(start, order=None):
    """Word positions in the order shown. No order means continuous text."""
    if order is None:
        return list(range(start, start + LENGTH))
    return [start + STEP * (int(piece) - 1) + i for piece in order for i in range(PIECE)]


def keys(ids, base):
    """One number for each neighboring pair and each run of four words."""
    pairs = [a * base + b for a, b in zip(ids, ids[1:])]
    runs = [a * base * base + b for a, b in zip(pairs, pairs[2:])]
    return pairs, runs


def sweep(records, seen, base):
    """Mark wanted keys: 0 not found, n only in family n, -1 in several families."""
    for r in records:
        start = 0
        for end in r['ends']:
            pairs, runs = keys(r['ids'][start:end], base)
            for found, table in ((pairs, seen['pairs']), (runs, seen['runs'])):
                for k in found:
                    if k in table:
                        old = table[k]
                        if old != r['n']:
                            table[k] = -1 if old else r['n']
            start = end


def interval(k, n):
    """Exact 95% (Clopper-Pearson) interval for k of n."""
    def solve(most, target):
        low, high = 0.0, 1.0
        for _ in range(60):
            p = (low + high) / 2
            total = sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(most + 1))
            if total > target:
                low = p
            else:
                high = p
        return (low + high) / 2
    return (0.0 if k == 0 else solve(k - 1, 0.975), 1.0 if k == n else solve(k, 0.025))


def check():
    """Examples worked by hand, run before any data is read."""
    assert places(0, FORWARD)[::PIECE] == [0, 12, 24, 36, 48, 60]
    assert places(0, FORWARD)[-1] == SPAN - 1 == 63
    for order in SCRAMBLES:
        assert sorted(order[:4]) == list('1234') and sorted(order[4:]) == list('56')
        assert all(int(b) != int(a) + 1 for a, b in zip(order, order[1:]))
    assert keys([1, 2, 3, 4, 5], 10) == ([12, 23, 34, 45], [1234, 2345])
    seen = {'pairs': {12: 0, 23: 0, 99: 0}, 'runs': {1234: 0}}
    sweep([{'n': 1, 'ends': [5], 'ids': [1, 2, 3, 4, 5]},
           {'n': 2, 'ends': [2, 4], 'ids': [1, 2, 3, 4]}], seen, 10)
    assert seen == {'pairs': {12: -1, 23: 1, 99: 0}, 'runs': {1234: 1}}
    assert abs(interval(0, 24)[1] - (1 - 0.025 ** (1 / 24))) < 1e-9


def load(raw):
    with (raw / 'records.csv').open(encoding='utf-8-sig', newline='') as f:
        listed = {r['pin']: r for r in csv.DictReader(f)}
    known = set()
    with (raw / 'forms-index.tsv').open(encoding='utf-8') as f:
        for line in f:
            row = line.rstrip('\r\n').split('\t')
            if len(row) == 3 and row[2].strip():
                known.add(int(row[0]))
    records, numbers = [], {}
    with (raw / 'records.tsv').open(encoding='utf-8') as f:
        for line in f:
            row = line.split()
            if not row:
                continue
            pin, family, lang, split = row[:4]
            n = int(row[4])
            ends = [int(x) for x in row[5:5 + n]]
            ids = array('i', map(int, row[6 + n:]))
            assert len(ids) == int(row[5 + n]) == (ends[-1] if ends else 0), pin
            assert ends == sorted(ends) and (not ids or min(ids) >= 0), pin
            other = listed.get(pin)
            agrees = other is not None and (
                (other['family'], other['lang'], other['split']) == (family, lang, split))
            records.append({'pin': pin, 'family': family, 'lang': lang, 'split': split,
                            'panel': other['panel'] if other else '', 'agrees': agrees,
                            'ends': ends, 'ids': ids,
                            'n': numbers.setdefault(family, len(numbers) + 1)})
    base = 1 + max(max(r['ids']) for r in records if r['ids'])
    return records, known, base


def rated_pins():
    """Coordinates of the earlier sets, if that file is beside this script."""
    path = HERE / 'sets.tsv'
    if not path.exists():
        return None
    with path.open(encoding='utf-8', newline='') as f:
        return {value.split('.')[0] for r in csv.DictReader(f, delimiter='\t')
                for name, value in r.items() if name and name.startswith('piece') and value}


def widespread(records):
    texts = defaultdict(list)
    for r in records:
        if r['lang'] in ('ar', 'fa'):
            texts[r['lang'], r['family']].append(r['ids'])
    spread = {'ar': Counter(), 'fa': Counter()}
    for (lang, _), parts in texts.items():
        spread[lang].update(set().union(*parts))
    return {lang: set(sorted(c, key=lambda w: (-c[w], w))[:COMMON])
            for lang, c in spread.items()}


def make_pool(records, closed, tally):
    """Up to 48 families in each group and four long paragraphs in each family."""
    found = {key: defaultdict(list) for key in STRATA}
    for r in records:
        key = (r['panel'], r['lang'])
        if key not in found or r['family'] in closed:
            continue
        start = row = 0
        for end in r['ends']:
            if end > start:
                row += 1            # counts paragraphs that have words
                if end - start >= SHORTEST:
                    found[key][r['family']].append(
                        {'record': r, 'start': start, 'size': end - start, 'row': row,
                         'name': '%s/%d' % (r['pin'], row), 'words': None})
            start = end
    pool = {}
    for key in STRATA:
        tally[key]['families with a long enough paragraph'] = len(found[key])
        families = sorted(found[key], key=lambda x: digest('family/' + x))[:FAMILIES]
        pool[key] = [(x, sorted(found[key][x], key=lambda p: digest('paragraph/' + p['name']))
                      [:PARAGRAPHS]) for x in families]
        tally[key]['families in pool'] = len(families)
    return pool


def clean(word):
    """Drop punctuation and symbols. Letters, vowel signs and hamzas stay."""
    return ''.join(c for c in word if unicodedata.category(c)[0] not in 'PS')


def attach_forms(raw, pool):
    """Add written words. Drop a record if its paragraph lengths disagree."""
    wanted = defaultdict(dict)
    for entries in pool.values():
        for _, paragraphs in entries:
            for p in paragraphs:
                wanted[p['record']['pin']][p['row']] = p
    sizes = defaultdict(list)
    with (raw / 'forms.tsv').open(encoding='utf-8') as f:
        for line in f:
            pin = line.split('\t', 1)[0]
            if pin not in wanted:
                continue
            row = line.rstrip('\t\r\n').split('\t')
            if not any(row[2:]):
                continue
            sizes[pin].append(len(row) - 2)
            p = wanted[pin].get(len(sizes[pin]))
            if p:
                p['number'] = row[1]
                p['words'] = [clean(w) for w in row[2:]]
                p['ids'] = p['record']['ids'][p['start']:p['start'] + p['size']]
    dropped = []
    for pin, paragraphs in wanted.items():
        ends = next(iter(paragraphs.values()))['record']['ends']
        if sizes[pin] != [b - a for a, b in zip([0] + ends, ends) if b > a]:
            dropped.append(pin)
            for p in paragraphs.values():
                p['words'] = None
    return sorted(dropped)


def content(p, spots, common):
    return {p['ids'][i] for i in spots} - common


def usable(p, spots, common, known):
    return (all(p['ids'][i] in known and any(c.isalpha() for c in p['words'][i]) for i in spots)
            and all(content(p, spots[k:k + PIECE], common) for k in range(0, LENGTH, PIECE))
            and len(content(p, spots, common)) >= CONTENT)


def shortlist(p, kind, common, known, tally):
    """The first 30 starting words, in hash order, that pass the word rules."""
    width, order = (SPAN, FORWARD) if kind == 'map' else (LENGTH, None)
    kept = []
    for s in sorted(range(p['size'] - width + 1),
                    key=lambda s: digest('%s/%s/%d' % (kind, p['name'], s))):
        tally[kind + ' starts checked'] += 1
        if usable(p, places(s, order), common, known):
            kept.append(s)
            if len(kept) == STARTS:
                break
    tally[kind + ' starts passing word rules'] += len(kept)
    return kept


def familiar(p, spots, rearranged, seen, base):
    """Familiar joins in (opening, ending), or None if wording is shared."""
    own = p['record']['n']
    pairs, runs = keys([p['ids'][i] for i in spots], base)
    for i, k in enumerate(runs):
        family = seen['runs'][k]
        # Runs 0, 4, 8 ... lie inside a piece. The others cross a join.
        if family not in (0, own) or (rearranged and i % PIECE and family):
            return None
    hits = [seen['pairs'][k] not in (0, own) for k in pairs[PIECE - 1::PIECE]]
    return sum(hits[:3]), sum(hits[3:])


def find(paragraphs, order, common, seen, base, tally):
    """The first map, in hash order, that has a matching scramble and control."""
    for p in paragraphs:
        if not p['words']:
            continue
        whole = [(t, familiar(p, places(t), False, seen, base)) for t in p['intact']]
        for s in p['map']:
            tally['maps tried'] += 1
            forward = places(s, FORWARD)
            shape = familiar(p, forward, True, seen, base)
            if shape is None:
                tally['maps with shared wording'] += 1
                continue
            if familiar(p, places(s, order), True, seen, base) != shape:
                tally['maps without a matching scramble'] += 1
                continue
            size = len(content(p, forward, common))
            for t, other in whole:
                apart = t + LENGTH + SKIP <= s or t >= s + SPAN + SKIP
                if (apart and other == shape
                        and abs(len(content(p, places(t), common)) - size) <= NEAR):
                    return {'paragraph': p, 'familiar': shape, 'orders': {
                        'forward': FORWARD, 'scrambled': order, 'intact': 'continuous'},
                        'spots': {'forward': forward, 'scrambled': places(s, order),
                                  'intact': places(t)}}
            tally['maps without a matching control'] += 1
    return None


def select(pool, common, seen, base, tally):
    """Take one family from each group in turn until there are 24 triples."""
    waiting = {key: iter(entries) for key, entries in pool.items()}
    triples, used, rank = [], set(), Counter()
    while waiting and len(triples) < TRIPLES:
        for place, key in enumerate(STRATA):
            if key not in waiting or len(triples) == TRIPLES:
                continue
            order = SCRAMBLES[(rank[key] + place) % 2]
            for family, paragraphs in waiting[key]:
                if family in used:
                    continue
                tally[key]['families tried'] += 1
                triple = find(paragraphs, order, common[key[1]], seen, base, tally[key])
                if triple:
                    triple.update(group='-'.join(key), family=family,
                                  rank=rank[key], turn=rank[key] + place)
                    triples.append(triple)
                    used.add(family)
                    rank[key] += 1
                    tally[key]['triples'] += 1
                    break
            else:
                del waiting[key]
    return triples


def make_items(triples, common):
    items = []
    for number, t in enumerate(triples, 1):
        p = t['paragraph']
        for c in range(3):
            arm = ARMS[(t['turn'] + c) % 3]
            spots = t['spots'][arm]
            items.append({
                'triple': number, 'group': t['group'], 'arm': arm, 'order': t['orders'][arm],
                'family': t['family'], 'pin': p['record']['pin'], 'paragraph': p['number'],
                'first_words': ' '.join(str(i + 1) for i in spots[::PIECE]),
                'familiar_opening': t['familiar'][0], 'familiar_ending': t['familiar'][1],
                'content_words': len(content(p, spots, common[p['record']['lang']])),
                'deck': 'd%d' % (t['rank'] // 3 % 2 * 3 + c + 1),
                'text': [p['words'][i] for i in spots]})
    by_arm = {(i['triple'], i['arm']): i['text'] for i in items}
    for n in range(1, len(triples) + 1):
        a, b = by_arm[n, 'forward'], by_arm[n, 'scrambled']
        assert sorted(a[:16]) == sorted(b[:16]) and sorted(a[16:]) == sorted(b[16:]) and a != b
    assert len({(i['deck'], i['triple']) for i in items}) == len(items) == 3 * len(triples)
    return items


def write_packet(out, items):
    for stage, count in (('opening', 16), ('ending', 24)):
        for deck in sorted({i['deck'] for i in items}):
            for reader in 'ab':
                cards = sorted((i for i in items if i['deck'] == deck), key=lambda i: digest(
                    '/'.join([stage, deck, reader, str(i['triple'])])))
                lines = []
                for n, item in enumerate(cards, 1):
                    item[stage + '_' + reader] = n
                    words = item['text'][:count]
                    pieces = [' '.join(words[k:k + PIECE]) for k in range(0, count, PIECE)]
                    lines += ['card %d' % n, ' '.join(words), ' | '.join(pieces), '']
                folder = out / stage / (deck + reader)
                folder.mkdir(parents=True)
                (folder / 'read.txt').write_text(NOTES[stage], encoding='utf-8')
                (folder / 'cards.txt').write_text('\n'.join(lines), encoding='utf-8')
    columns = [c for c in items[0] if c != 'text']
    with (out / 'key.csv').open('x', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, columns, extrasaction='ignore', lineterminator='\n')
        w.writeheader()
        w.writerows(items)


def main(raw, out):
    check()
    out.mkdir(parents=True, exist_ok=True)
    assert not any(out.iterdir()), 'OUT must be empty'
    records, known, base = load(raw)
    rated = rated_pins()
    skip = NAMED | (rated or set())
    closed = {r['family'] for r in records if r['split'] not in OPEN_SPLITS
              or not r['agrees'] or r['pin'] in skip or r['family'] in skip}
    common = widespread(records)
    tally = {key: Counter() for key in STRATA}
    pool = make_pool(records, closed, tally)
    dropped = attach_forms(raw, pool)

    seen = {'pairs': {}, 'runs': {}}
    for key, entries in pool.items():
        for _, paragraphs in entries:
            for p in paragraphs:
                if not p['words']:
                    continue
                for kind in ('map', 'intact'):
                    p[kind] = shortlist(p, kind, common[key[1]], known, tally[key])
                wanted = [places(s, o) for s in p['map'] for o in [FORWARD] + SCRAMBLES]
                wanted += [places(t) for t in p['intact']]
                for spots in wanted:
                    pairs, runs = keys([p['ids'][i] for i in spots], base)
                    seen['pairs'].update((k, 0) for k in pairs[PIECE - 1::PIECE])
                    seen['runs'].update((k, 0) for k in runs)
    sweep(records, seen, base)
    triples = select(pool, common, seen, base, tally)

    enough = len(triples) >= FEWEST
    if enough:
        write_packet(out, make_items(triples, common))
    report = {
        'triples': len(triples),
        'packet': 'written' if enough else 'not written, fewer than %d triples' % FEWEST,
        'groups': {'-'.join(key): dict(tally[key]) for key in STRATA},
        'familiar_joins_opening_ending': dict(Counter(
            '%d+%d' % t['familiar'] for t in triples)),
        'scrambles': dict(Counter(t['orders']['scrambled'] for t in triples)),
        'exclusions': {
            'families': len({r['family'] for r in records}), 'families_excluded': len(closed),
            'sets_file': 'not present' if rated is None else '%d records' % len(rated),
            'records_with_conflicting_entries': sum(not r['agrees'] for r in records),
            'records_dropped_for_paragraph_lengths': dropped},
        'settings': {
            'salt': SALT, 'piece': PIECE, 'skip': SKIP, 'scrambles': SCRAMBLES,
            'splits': sorted(OPEN_SPLITS), 'named_exclusions': sorted(NAMED),
            'widespread_words': COMMON, 'content_words': CONTENT, 'content_difference': NEAR,
            'families': FAMILIES, 'paragraphs': PARAGRAPHS, 'starts': STARTS},
        'interval_95': {str(k): [round(x, 4) for x in interval(k, len(triples))]
                        for k in range(len(triples) + 1)} if enough else {},
        'sha256': {path.relative_to(out).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
                   for path in sorted(out.rglob('*')) if path.is_file()},
    }
    (out / 'local.json').write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(report['triples'], 'triples. Packet', report['packet'])
    for name, counts in report['groups'].items():
        print(name, counts)


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('usage: python3 -B local.py RAW OUT')
    main(Path(sys.argv[1]), Path(sys.argv[2]))
