#!/usr/bin/env python3
"""Do the same two works follow one another on different shelfmarks?

Usage: python3 -B pair.py RAW OUT

Reads RAW/catalog.csv and RAW/records.csv only. The rules are explained in
shelf.md. No work is named in this file. Python 3.9, standard library only.
"""
import csv
import hashlib
import html
import json
import math
import random
import re
import sys
import unicodedata
from collections import Counter, defaultdict, namedtuple
from itertools import accumulate
from pathlib import Path

# Fixed before any catalogue was read. Changing one makes a new study.
SEED = 601
ROUNDS = 499          # shuffles for each of the two comparisons
BLOCK = 8             # the local shuffle moves works only inside blocks this long
MAX_GAP = 3           # a step above this is not called succession
LATE_LINE = 5         # a start below this line of the next page leaves a gap
SAME_SPOTS = 2        # identical coordinates that join two shelfmarks
ALPHA = 0.01
MIN_OPENINGS = 20     # pairs of shelfmarks needed before the main test counts
BASELINE = 200
TOP = 25
DISTANCES = 6
EXPECTED = {'rows': 11907, 'Recipient': 9210, 'Manuscripts': 10318,
            'Date': 8788, 'Title': 379}          # BH rows, inventory v6.01
NEEDED = ['PIN', 'Title', 'Word count', 'First line (original)', 'Manuscripts',
          'Date', 'Recipient']
LEVELS = ['true', 'true+index', 'true+index+warned']
PAIR_COLUMNS = ['rank', 'tier', 'work_a', 'work_b', 'witnesses', 'witnesses_true',
                'copying_groups_adjoining', 'shelf_names_adjoining', 'copying_groups_apart',
                'a_before_b', 'b_before_a', 'chance_index', 'times_opportunities',
                'same_recipient', 'same_date', 'identity_warning', 'words_a', 'words_b',
                'places']

Ref = namedtuple('Ref', 'unit pin n letter line end flags address')

# ---------------------------------------------------------------- reading

BREAK = re.compile(r'<\s*(?:br|/p|/li|/div)\b[^<>]*>', re.I)
TAG = re.compile(r'<(?:[^<>"\']|"[^"]*"|\'[^\']*\')*>')
LOOSE = re.compile(r'<[^<>]*>')
DASHES = {ord(c): '-' for c in '‐‑‒–—−'}
SPLIT = re.compile(r'[,;|\n\r]+|\s+(?:and|&)\s+')
NOTE = re.compile(r'\([^()]*\)|\[[^\[\]]*\]')
TRAIL = re.compile(r'\s*(?:[?*]+|\b(?:missing|unavailable|lost|fragments?|incomplete'
                   r'|partial|extracts?|excerpts?|passim|ff)\.?)$', re.I)
PAGE = r'\d{1,4}[a-z]{0,2}'
SPOT = PAGE + r'(?:\.\d{1,2}x?)?'
ITEM = r'\d{1,5}[a-z]{0,2}'
ALONE = re.compile(r'^#?\s*' + SPOT + r'(?:\s*-\s*' + SPOT + r')?$')
NUMBERED = re.compile(r'^(.*\S)\s*#\s*(' + ITEM + r')(?:\s*-\s*(' + ITEM + r'))?$')
COLON = re.compile(r'^(.*\S)\s*:\s*(' + SPOT + r')(?:\s*-\s*(' + SPOT + r'))?$')
DOTLINE = re.compile(r'^(.*?[^\s.])\.(' + PAGE + r'\.\d{1,2})\s*-\s*(' + PAGE + r'\.\d{1,2})$')
DOT = re.compile(r'^(.*[^\s.])\.(' + PAGE + r')(?:\s*-\s*(' + PAGE + r'))?$')
POINT = re.compile(r'^(\d{1,5})([a-z]{0,2})(?:\.(\d{1,2})(x?))?$')
DOTTED = re.compile(r'\.\d+[a-z]{0,2}(?:-\d+[a-z]{0,2})?$')
FOLD = str.maketrans({'أ': 'ا', 'إ': 'ا', 'آ': 'ا',
                      'ٱ': 'ا', 'ى': 'ي', 'ی': 'ي',
                      'ک': 'ك', 'ة': 'ه', 'ـ': None})


def plain(value):
    """Remove links and entities, keep the visible text."""
    for _ in range(2):
        value = BREAK.sub(';', value)
        value = TAG.sub('', value)
        value = html.unescape(value)
    return unicodedata.normalize('NFC', LOOSE.sub('', value)).translate(DASHES)


def split_refs(field):
    parts = (' '.join(p.split()) for p in SPLIT.split(plain(field)))
    return [p for p in parts if p]


def point(text):
    """'174.06' -> ((174, '', 6), flags). x and ff warn, other letters give order."""
    n, letters, line, late = POINT.match(text).groups()
    flags = set()
    if 'x' in letters or late:
        flags.add('fragment')
    if letters == 'ff':
        flags.add('note')
        letters = ''
    letters = letters.replace('x', '')
    if len(letters) > 1:
        flags.add('note')
        letters = letters[0]
    return (int(n), letters, int(line) if line else None), flags


def before(a, b):
    """True when point a is stated to come before point b."""
    if a[0] != b[0]:
        return a[0] < b[0]
    if a[1] != b[1]:
        return bool(a[1] and b[1]) and a[1] < b[1]
    return a[2] is not None and b[2] is not None and a[2] < b[2]


def read_ref(text):
    """Return status, shelf, kind, start, end, flags, address for one reference."""
    def fail(status):
        return status, '', '', None, None, set(), ''

    flags = set()
    bare = ' '.join(NOTE.sub(' ', text).split())
    if bare != text:
        flags.add('note')
    while TRAIL.search(bare):
        bare = TRAIL.sub('', bare)
        flags.add('note')
    bare = bare.rstrip(' .')
    if not bare:
        return fail('no_address')
    if ALONE.match(bare):
        return fail('address_without_shelf')
    for pattern, kind in ((NUMBERED, 'n'), (COLON, 'p'), (DOTLINE, 'p'), (DOT, 'p')):
        match = pattern.match(bare)
        if match:
            break
    else:
        return fail('no_address')
    shelf = match.group(1).strip(' .')
    if '#' in shelf or ':' in shelf:
        return fail('mixed_address')
    if not any(c.isalpha() for c in shelf):
        return fail('address_without_shelf')
    if len(shelf) > 40 or shelf.count(' ') > 3:
        return fail('name_too_long')
    if pattern is DOT and DOTTED.search(shelf):
        flags.add('dotted')
    if kind == 'p' and not any(c.isdigit() for c in shelf):
        flags.add('series')
    start, more = point(match.group(2))
    flags |= more
    end = None
    address = match.group(2)
    if match.group(3):
        address += '-' + match.group(3)
        end, more = point(match.group(3))
        flags |= more
        if before(end, start):
            end = None
            flags.add('backward')
    return 'ok', shelf, kind, start, end, flags, address


def shape(text):
    """A pattern such as a_a9.9 for unread references, so no wording is copied."""
    out = ''.join('9' if c.isdigit() else 'a' if c.isalpha() else
                  c if c in ' .:#-_/()' else '?' for c in text)
    return re.sub(r'9+', '9', re.sub(r'a+', 'a', out))[:30]


def fold_name(shelf):
    """INBA_098, INBA98 and inba 98 become one name. Used only to join, never to order."""
    text = unicodedata.normalize('NFKD', shelf).casefold()
    text = ''.join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r'(?<=\d)[\W_]+(?=\d)', '~', text)
    text = re.sub(r'[^\w~]|_', '', text)
    return re.sub(r'(?<!\d)0+(?=\d)', '', text)


def letters_only(text):
    text = unicodedata.normalize('NFC', text).translate(FOLD)
    return ''.join(c for c in unicodedata.normalize('NFKD', text) if c.isalpha()).casefold()


# ---------------------------------------------------------------- order

def settle(refs):
    """Order references on one page. References of unstated order share a slot."""
    if len(refs) == 1:
        return [refs]
    marks = {r.letter for r in refs}
    if len(marks) > 1:
        sides = marks & {'r', 'v'}
        if '' in marks or (sides and marks - sides):
            return [refs]
        out = []
        for mark in sorted(marks):
            out.extend(settle([r for r in refs if r.letter == mark]))
        return out
    lines = [r.line for r in refs]
    if None not in lines and len(set(lines)) == len(lines):
        return [[r] for r in sorted(refs, key=lambda r: r.line)]
    return [refs]


def neighbour(kind, a, b):
    """Level 1 shown, 2 index only, 3 fragment or note, 0 not in succession."""
    why = set(a.flags | b.flags)
    step = None
    if kind == 'n':
        step = b.n - (a.end[0] if a.end else a.n)
        if step < 0 or (step == 0 and a.end):
            return 0, {'overlap'}
        if a.letter or b.letter:
            why.add('letter')
    elif a.end is None:
        why.add('no_end')
    else:
        n, letter, line = a.end
        if letter in ('r', 'v') and b.letter in ('r', 'v'):
            step = 2 * (b.n - n) + (b.letter == 'v') - (letter == 'v')
        else:
            step = b.n - n
            if letter or b.letter:
                why.add('letter')
            if step == 0 and letter and b.letter and b.letter < letter:
                return 0, {'overlap'}
        if step < 0:
            return 0, {'overlap'}
        if step == 0 and line is not None and b.line is not None and b.line < line:
            return 0, {'overlap'}
        if step == 1 and b.line is not None and b.line > LATE_LINE:
            why.add('gap')
    if step is not None and step > MAX_GAP:
        return 0, {'far'}
    if step is not None and step > 1:
        why.add('gap')
    if why & {'fragment', 'note'}:
        return 3, why
    return (2 if why else 1), why


class Sequence:
    """One shelfmark read in the order of its item numbers or of its pages."""

    def __init__(self, shelf, kind, refs):
        self.shelf, self.kind = shelf, kind
        kept = {}
        for r in sorted(refs, key=lambda r: (r.pin, r.address)):
            key = (r.unit, r.n, r.letter, r.line)
            old = kept.get(key)
            kept[key] = r if old is None else old._replace(
                end=old.end or r.end, flags=old.flags | r.flags)
        pages = defaultdict(list)
        for r in kept.values():
            pages[r.n].append(r)
        self.slots = []
        for n in sorted(pages):
            self.slots.extend(settle(pages[n]))
        times = Counter(u for slot in self.slots for u in {r.unit for r in slot})
        self.repeated = sum(1 for c in times.values() if c > 1)
        self.tied = sum(1 for slot in self.slots if len(slot) > 1)
        self.row, self.fixed = [], {}
        for i, slot in enumerate(self.slots):
            if len(slot) == 1 and times[slot[0].unit] == 1:
                self.row.append(slot[0].unit)
            else:                       # keeps its place but is never a neighbour
                self.row.append(-1)
                self.fixed[i] = frozenset(r.unit for r in slot)
        self.free = [i for i, u in enumerate(self.row) if u >= 0]
        self.edges, self.reasons, self.skipped = [], Counter(), Counter()
        for i in range(len(self.slots) - 1):
            if self.row[i] < 0 or self.row[i + 1] < 0:
                self.skipped['blocked'] += 1
                continue
            level, why = neighbour(kind, self.slots[i][0], self.slots[i + 1][0])
            if level:
                self.edges.append((i, level))
                self.reasons.update(why)
            else:
                self.skipped.update(why)
        self.level = dict(self.edges)
        # Chance that two given works are neighbours when works are dealt to the
        # free places at random: neighbouring places / all pairs of free places.
        pairs = len(self.free) * (len(self.free) - 1) // 2
        self.q = [0.0] + [sum(1 for _, v in self.edges if v <= depth) / pairs
                          if pairs else 0.0 for depth in (1, 2, 3)]


def outside(seq, row, i):
    """Works just before and just after the pair in places i and i + 1."""
    out = set()
    for j in (i - 1, i + 2):
        if 0 <= j < len(row):
            if row[j] >= 0:
                out.add(row[j])
            else:
                out |= seq.fixed[j]
    return out


def components(count, links):
    parent = list(range(count))

    def root(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b in links:
        a, b = root(a), root(b)
        if a != b:
            parent[max(a, b)] = min(a, b)
    return [root(i) for i in range(count)]


# ---------------------------------------------------------------- counting

def collect(seqs, place, width):
    """Neighbouring pair -> every (sequence, place, level) where it occurs."""
    found = {}
    for s, seq in enumerate(seqs):
        row = place[s]
        for i, level in seq.edges:
            a, b = row[i], row[i + 1]
            key = a * width + b if a < b else b * width + a
            if key in found:
                found[key].append((s, i, level))
            else:
                found[key] = [(s, i, level)]
    return found


def score(found, seqs, place, width, settings, murky, primary):
    """Count each work pair once for each pair of groups in which it recurs."""
    totals = [[0, 0, 0] for _ in settings]
    share = Counter()
    for key, hits in found.items():
        if len(hits) < 2:
            continue
        a, b = divmod(key, width)
        clear = a not in murky and b not in murky
        best = [{} for _ in settings]
        for x in range(1, len(hits)):
            sx, ix, lx = hits[x]
            for y in range(x):
                sy, iy, ly = hits[y]
                level, apart = max(lx, ly), None
                for c, (_, groups, context, only_clear) in enumerate(settings):
                    gx, gy = groups[sx], groups[sy]
                    if gx == gy or (only_clear and not clear):
                        continue
                    if context:
                        if apart is None:
                            apart = outside(seqs[sx], place[sx], ix).isdisjoint(
                                outside(seqs[sy], place[sy], iy))
                        if not apart:
                            continue
                    link = (gx, gy) if gx < gy else (gy, gx)
                    if level < best[c].get(link, 4):
                        best[c][link] = level
        for c, links in enumerate(best):
            for link, level in links.items():
                for depth in range(level - 1, 3):
                    totals[c][depth] += 1
                if c == primary and level == 1:
                    share[link[0]] += 1
                    share[link[1]] += 1
    return totals, share


def shuffled(seqs, rng, local):
    """Deal works to the free places, over the whole codex or inside short blocks."""
    place = []
    for seq in seqs:
        row = seq.row[:]
        works = [row[i] for i in seq.free]
        if local:
            cuts = [0] + list(range(rng.randrange(BLOCK), len(works), BLOCK)) + [len(works)]
            for low, high in zip(cuts, cuts[1:]):
                part = works[low:high]
                rng.shuffle(part)
                works[low:high] = part
        else:
            rng.shuffle(works)
        for i, work in zip(seq.free, works):
            row[i] = work
        place.append(row)
    return place


def upper_tail(chances, k):
    """P(at least k successes) for independent trials with these chances."""
    dist = [1.0]
    for p in chances:
        longer = [0.0] * (len(dist) + 1)
        for i, value in enumerate(dist):
            longer[i] += value * (1.0 - p)
            longer[i + 1] += value * p
        dist = longer
    return min(1.0, math.fsum(dist[k:]))


def distance_profile(seqs, where, group):
    """Of works d places apart on one shelfmark, how many adjoin on another?"""
    rows = []
    for d in range(1, DISTANCES + 1):
        trials = hits = 0
        for s, seq in enumerate(seqs):
            for i in range(len(seq.row) - d):
                a, b = seq.row[i], seq.row[i + d]
                if a < 0 or b < 0 or (d == 1 and seq.level.get(i, 3) > 2):
                    continue
                small, large = sorted((where[a], where[b]), key=len)
                for t, j in small.items():
                    if t not in large or group[t] == group[s]:
                        continue
                    trials += 1
                    k = large[t]
                    if abs(j - k) == 1 and seqs[t].level.get(min(j, k), 3) <= 2:
                        hits += 1
        rows.append({'places_apart': d, 'comparisons': trials, 'adjoin_elsewhere': hits,
                     'share': round(hits / trials, 5) if trials else None})
    return rows


# ---------------------------------------------------------------- self-check

def need(condition, message):
    if not condition:
        raise SystemExit('self-check failed: ' + message)


def invented(unit, text):
    status, _, _, start, end, flags, address = read_ref(text)
    need(status == 'ok', text)
    return Ref(unit, 'T%d' % unit, start[0], start[1], start[2], end,
               frozenset(flags), address)


def check():
    """Four supplied address formats and a few invented shelves."""
    cases = [
        ('BLIB_Or11097#065', 'BLIB_Or11097', 'n', (65, '', None), None, set()),
        ('INBA98:174.06-176.13', 'INBA98', 'p', (174, '', 6), (176, '', 13), set()),
        ('Berlin3655.116r-117v', 'Berlin3655', 'p', (116, 'r', None), (117, 'v', None), set()),
        ('NLAI_BH1.171x', 'NLAI_BH1', 'p', (171, '', None), None, {'fragment'}),
    ]
    for text, shelf, kind, start, end, flags in cases:
        need(read_ref(text)[:6] == ('ok', shelf, kind, start, end, flags), text)
    need(split_refs('<a href="u,1">S1:001-002</a>, and S2#003') == ['S1:001-002', 'S2#003'],
         'links and list')
    need(read_ref('174.06-176.13')[0] == 'address_without_shelf', 'address alone')
    need(fold_name('INBA_098') == fold_name('inba 98'), 'folded names')
    seq = Sequence('S1', 'n', [invented(u, 'S1#00%d' % u) for u in (1, 2, 3, 4)])
    need([v for _, v in seq.edges] == [1, 1, 1] and seq.q[1] == 0.5, 'numbered shelf')
    seq = Sequence('S1', 'p', [invented(1, 'S1:001.01-002.05'),
                               invented(2, 'S1:002.06-003.01'), invented(3, 'S1:003')])
    need([v for _, v in seq.edges] == [1, 1], 'paged shelf')
    seq = Sequence('S1', 'p', [invented(1, 'S1:007'), invented(2, 'S1:007')])
    need(seq.tied == 1 and not seq.edges, 'two works on one page stay unordered')
    seq = Sequence('S1', 'n', [invented(1, 'S1#001'), invented(2, 'S1#009')])
    need(not seq.edges and seq.skipped['far'] == 1, 'distant numbers')
    need(upper_tail([0.5, 0.5], 2) == 0.25, 'tail')


# ---------------------------------------------------------------- files

def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as handle:
        for block in iter(lambda: handle.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def read_table(path, needed):
    with path.open(encoding='utf-8-sig', newline='') as handle:
        reader = csv.DictReader(handle)
        absent = [c for c in needed if c not in (reader.fieldnames or [])]
        if absent:
            raise SystemExit('%s lacks columns: %s' % (path.name, ', '.join(absent)))
        return [{c: row.get(c) or '' for c in needed} for row in reader]


def write_table(path, rows, columns):
    with path.open('w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, columns, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def main(argv):
    if len(argv) != 3:
        raise SystemExit('usage: python3 -B pair.py RAW OUT')
    check()
    csv.field_size_limit(2 ** 31 - 1)
    raw, out = Path(argv[1]).resolve(), Path(argv[2]).resolve()
    if out == raw or raw in out.parents:
        raise SystemExit('OUT must be outside RAW')
    catalog, records = raw / 'catalog.csv', raw / 'records.csv'
    rows = read_table(catalog, NEEDED)
    family = {r['pin'].strip(): r['family'].strip()
              for r in read_table(records, ['pin', 'family']) if r['family'].strip()}

    # Works. Records of one family count as one work.
    for row in rows:
        row['PIN'] = plain(row['PIN']).strip()
    rows = [row for row in rows if row['PIN']]
    names = sorted({family.get(row['PIN'], row['PIN']) for row in rows})
    number = {name: i for i, name in enumerate(names)}
    width = len(names) + 1
    facts, first_lines, titles = {}, defaultdict(set), defaultdict(set)
    for row in sorted(rows, key=lambda r: r['PIN']):
        name = family.get(row['PIN'], row['PIN'])
        unit = number[name]
        if unit not in facts or row['PIN'] == name:
            facts[unit] = {
                'recipient': letters_only(plain(row['Recipient'])),
                'date': ' '.join(plain(row['Date']).casefold().split()),
                'words': re.sub(r'\D', '', plain(row['Word count']))}
        line = letters_only(plain(row['First line (original)']))
        if len(line) >= 12:
            first_lines[line].add(unit)
        title = letters_only(plain(row['Title']))
        if title:
            titles[title].add(unit)
    murky = set()
    for table in (first_lines, titles):
        for units in table.values():
            if len(units) > 1:
                murky |= units

    bh = [row for row in rows if row['PIN'].startswith('BH')]
    counted = {'rows': len(bh)}
    for column in ('Recipient', 'Manuscripts', 'Date', 'Title'):
        counted[column] = sum(1 for row in bh if row[column].strip())

    # References and shelves.
    forms, shapes, gathered = Counter(), Counter(), defaultdict(list)
    for row in rows:
        unit = number[family.get(row['PIN'], row['PIN'])]
        for text in split_refs(row['Manuscripts']):
            status, shelf, kind, start, end, flags, address = read_ref(text)
            if status != 'ok':
                forms[status] += 1
                shapes[shape(text)] += 1
                continue
            forms['numbered' if kind == 'n' else 'page_range' if end else 'page_start_only'] += 1
            gathered[(shelf, kind)].append(Ref(unit, row['PIN'], start[0], start[1], start[2],
                                               end, frozenset(flags), address))
    if not gathered:
        raise SystemExit('no numbered or page-addressed reference was read')
    seqs = [Sequence(shelf, kind, gathered[(shelf, kind)]) for shelf, kind in sorted(gathered)]
    where = defaultdict(dict)
    for s, seq in enumerate(seqs):
        for i in seq.free:
            where[seq.row[i]][s] = i

    # Joining shelfmarks that may not be independent.
    actual = [seq.row for seq in seqs]
    found = collect(seqs, actual, width)
    by_name = defaultdict(list)
    for s, seq in enumerate(seqs):
        by_name[fold_name(seq.shelf)].append(s)
    links = [(m[0], other) for m in by_name.values() for other in m[1:]]
    spots, same_spot = defaultdict(list), Counter()
    for s, seq in enumerate(seqs):
        for slot in seq.slots:
            for r in slot:
                spots[(r.unit, seq.kind, r.n, r.letter, r.line)].append(s)
    for members in spots.values():
        for x in range(1, len(members)):
            for y in range(x):
                same_spot[(members[y], members[x])] += 1
    links += [pair for pair, c in same_spot.items() if c >= SAME_SPOTS and pair[0] != pair[1]]
    in_common = Counter()
    for hits in found.values():
        members = [s for s, _, level in hits if level <= 2]
        for x in range(1, len(members)):
            for y in range(x):
                in_common[(members[y], members[x])] += 1
    base = components(len(seqs), links)
    copy4 = components(len(seqs), links + [p for p, c in in_common.items() if c >= 4])
    copy2 = components(len(seqs), links + [p for p, c in in_common.items() if c >= 2])
    settings = [('names', base, False, False), ('copy4', copy4, False, False),
                ('copy2', copy2, False, False), ('copy4_context', copy4, True, False),
                ('copy4_context_clear', copy4, True, True)]
    primary = 3

    # Shared works give the expected count under a uniform deal.
    shared = Counter()
    for unit in sorted(where):
        members = sorted(where[unit])
        for x in range(1, len(members)):
            for y in range(x):
                shared[(members[y], members[x])] += 1
    ceilings = []
    for _, groups, _, _ in settings:
        ceilings.append([math.fsum(c * (c - 1) / 2 * seqs[s].q[d] * seqs[t].q[d]
                                   for (s, t), c in shared.items() if groups[s] != groups[t])
                         for d in (1, 2, 3)])
    across = [(pair, c * (c - 1) // 2) for pair, c in sorted(shared.items())
              if c >= 2 and copy4[pair[0]] != copy4[pair[1]]]
    chances_to_match = sum(c for _, c in across)
    openings = sum(1 for (s, t), _ in across if seqs[s].q[1] > 0 and seqs[t].q[1] > 0)

    # Observed count and the two shuffles.
    observed, own_share = score(found, seqs, actual, width, settings, murky, primary)
    tests, main_result, local_share = [], None, Counter()
    for null, local in (('uniform', False), ('local', True)):
        rng = random.Random(SEED + int(local))
        total = [[0] * 3 for _ in settings]
        largest = [[0] * 3 for _ in settings]
        reached = [[0] * 3 for _ in settings]
        for _ in range(ROUNDS):
            place = shuffled(seqs, rng, local)
            values, share = score(collect(seqs, place, width), seqs, place, width,
                                  settings, murky, primary)
            if local:
                local_share.update(share)
            for c in range(len(settings)):
                for d in range(3):
                    total[c][d] += values[c][d]
                    largest[c][d] = max(largest[c][d], values[c][d])
                    reached[c][d] += values[c][d] >= observed[c][d]
        for c, setting in enumerate(settings):
            for d in range(3):
                result = {'grouping': setting[0], 'neighbours': LEVELS[d], 'comparison': null,
                          'observed': observed[c][d], 'shuffled_mean': total[c][d] / ROUNDS,
                          'shuffled_max': largest[c][d],
                          'uniform_ceiling': '' if local else round(ceilings[c][d], 4),
                          'p_one_sided': (1 + reached[c][d]) / (ROUNDS + 1),
                          'primary': 'yes' if local and c == primary and d == 0 else ''}
                if result['primary']:
                    main_result = result
                tests.append(result)

    # Remove each copying group in turn from the primary count and its comparison.
    excess = main_result['observed'] - main_result['shuffled_mean']
    weakest = {'group': None, 'excess_without_it': excess}
    for g in sorted(set(own_share) | set(local_share)):
        left = excess - (own_share[g] - local_share[g] / ROUNDS)
        if left < weakest['excess_without_it']:
            weakest = {'group': seqs[g].shelf, 'excess_without_it': left}
    if openings < MIN_OPENINGS:
        verdict = 'could not test'
    elif main_result['p_one_sided'] <= ALPHA and weakest['excess_without_it'] > 0:
        verdict = 'more repeated neighbours than the local shuffle'
    else:
        verdict = 'no reliable excess'

    # One description, used for ranked and unselected pairs alike.
    def compare(a, b, field):
        x, y = facts[a][field], facts[b][field]
        return 'unknown' if not x or not y else 'yes' if x == y else 'no'

    def describe(a, b):
        together = defaultdict(list)
        for s in sorted(where[a].keys() & where[b].keys()):
            together[copy4[s]].append(s)
        witnesses, adjoining = [], set()
        for g, members in sorted(together.items()):
            hits = []
            for s in members:
                i, j = sorted((where[a][s], where[b][s]))
                level = seqs[s].level.get(i, 3) if j == i + 1 else 3
                if level <= 2:
                    hits.append((level, -len(seqs[s].free), s, i, g))
                    adjoining.add(base[s])
            if hits:
                witnesses.append(min(hits))
        witnesses.sort()
        kept, used = [], []
        for witness in witnesses:
            around = outside(seqs[witness[2]], seqs[witness[2]].row, witness[3])
            if all(around.isdisjoint(other) for other in used):
                kept.append(witness)
                used.append(around)
        near = {w[4] for w in witnesses}
        apart = [g for g in sorted(together) if g not in near]
        odds = [min(1.0, sum(seqs[s].q[2] for s in together[g]))
                for g in sorted(w[4] for w in kept) + apart]
        tail = upper_tail(odds, len(kept))
        shown = sum(1 for w in kept if w[0] == 1)
        warned = a in murky or b in murky
        if len(kept) >= 2:
            tier = 'A' if shown >= 2 and not warned else 'B'
        elif len(witnesses) >= 2:
            tier = 'C'
        elif len(adjoining) >= 2:
            tier = 'D'
        else:
            tier = '-'
        forward = sum(1 for w in kept if where[a][w[2]] < where[b][w[2]])
        places = []
        for level, _, s, _, _ in kept:
            left = seqs[s].slots[where[a][s]][0].address
            right = seqs[s].slots[where[b][s]][0].address
            places.append('%s %s | %s (%s)' % (seqs[s].shelf, left, right,
                                               'true' if level == 1 else 'index'))
        return {'rank': '', 'tier': tier, 'work_a': names[a], 'work_b': names[b],
                'witnesses': len(kept), 'witnesses_true': shown,
                'copying_groups_adjoining': len(witnesses),
                'shelf_names_adjoining': len(adjoining),
                'copying_groups_apart': len(apart), 'a_before_b': forward,
                'b_before_a': len(kept) - forward, 'chance_index': '%.3g' % tail,
                'times_opportunities': '%.3g' % min(1.0, tail * chances_to_match),
                'same_recipient': compare(a, b, 'recipient'), 'same_date': compare(a, b, 'date'),
                'identity_warning': 'yes' if warned else 'no',
                'words_a': facts[a]['words'], 'words_b': facts[b]['words'],
                'places': '; '.join(places), '_tail': tail}

    ranked = []
    for key, hits in found.items():
        if len({base[s] for s, _, level in hits if level <= 2}) >= 2:
            ranked.append(describe(*divmod(key, width)))
    ranked.sort(key=lambda r: (r['tier'], r['_tail'], -r['shelf_names_adjoining'],
                               r['work_a'], r['work_b']))
    for position, row in enumerate((r for r in ranked if r['tier'] in 'AB'), 1):
        row['rank'] = position
    tiers = Counter(r['tier'] for r in ranked)

    # Unselected pairs: works that share two groups, drawn without looking at adjacency.
    rng, drawn, tries = random.Random(SEED + 2), {}, 0
    population = [pair for pair, _ in across]
    running = list(accumulate(c for _, c in across))
    while across and len(drawn) < BASELINE and tries < BASELINE * 20:
        tries += 1
        s, t = rng.choices(population, cum_weights=running)[0]
        common = sorted(set(seqs[s].row[i] for i in seqs[s].free) &
                        set(seqs[t].row[i] for i in seqs[t].free))
        a, b = sorted(rng.sample(common, 2))
        drawn.setdefault((a, b), None)
    baseline = [describe(a, b) for a, b in drawn]
    base_tiers = Counter(r['tier'] for r in baseline)
    profile = distance_profile(seqs, where, copy4)

    # Outputs.
    out.mkdir(parents=True, exist_ok=True)
    for row in ranked + baseline:
        del row['_tail']
    write_table(out / 'pairs.csv', ranked, PAIR_COLUMNS)
    write_table(out / 'baseline.csv', baseline, PAIR_COLUMNS)
    for row in tests:
        row['shuffled_mean'] = round(row['shuffled_mean'], 4)
    write_table(out / 'tests.csv', tests, list(tests[0]))
    census = []
    for s, seq in enumerate(seqs):
        by_level = Counter(level for _, level in seq.edges)
        line = {'shelfmark': seq.shelf, 'order': 'number' if seq.kind == 'n' else 'page',
                'copying_group': seqs[copy4[s]].shelf, 'slots': len(seq.slots),
                'single_works': len(seq.free), 'unordered_slots': seq.tied,
                'repeated_works': seq.repeated, 'true': by_level[1], 'index_only': by_level[2],
                'warned': by_level[3]}
        for why in ('far', 'overlap', 'blocked'):
            line['not_scored_' + why] = seq.skipped[why]
        for why in ('gap', 'no_end', 'letter', 'dotted', 'series', 'backward', 'fragment', 'note'):
            line['reason_' + why] = seq.reasons[why]
        census.append(line)
    write_table(out / 'census.csv', census, list(census[0]))
    totals = {c: sum(row[c] for row in census) for c in census[0]
              if c not in ('shelfmark', 'order', 'copying_group')}
    sizes = Counter(copy4)
    summary = {
        'inputs_sha256': {p.name: digest(p) for p in (catalog, records)},
        'settings': {'seed': SEED, 'shuffles': ROUNDS, 'block': BLOCK, 'max_gap': MAX_GAP,
                     'late_line': LATE_LINE, 'same_spots': SAME_SPOTS, 'alpha': ALPHA,
                     'min_openings': MIN_OPENINGS},
        'bh_catalogue': {'found': counted, 'expected_v6.01': EXPECTED,
                         'agrees': counted == EXPECTED},
        'rows_by_prefix': dict(sorted(Counter(r['PIN'][:2] for r in rows).items())),
        'repeated_pins': len(rows) - len({r['PIN'] for r in rows}),
        'pins_without_family_record': sum(1 for r in rows if r['PIN'] not in family),
        'references': dict(sorted(forms.items())),
        'unread_shapes': dict(shapes.most_common(40)),
        'shelves': len(seqs), 'census_totals': totals,
        'names_with_variants': sorted(sorted({seqs[s].shelf for s in m})
                                      for m in by_name.values()
                                      if len({seqs[s].shelf for s in m}) > 1),
        'groups': {'names': len(set(base)), 'copy4': len(set(copy4)), 'copy2': len(set(copy2)),
                   'largest_copy4': max(sizes.values())},
        'works_with_identity_warning': len(murky),
        'opportunities': chances_to_match, 'openings_for_primary': openings,
        'primary': main_result, 'weakest_after_removing_one_group': weakest,
        'verdict': verdict, 'pair_tiers': dict(sorted(tiers.items())),
        'baseline_tiers': dict(sorted(base_tiers.items())), 'distance_profile': profile}
    with (out / 'summary.json').open('w', encoding='utf-8') as handle:
        json.dump(summary, handle, ensure_ascii=False, indent=2)
        handle.write('\n')

    text = ['# Neighbouring works on different shelfmarks', '',
            'Rules and limits are in shelf.md. This page was written by pair.py.', '',
            '**Primary result: %s.** Observed %d, local shuffle mean %.2f, p = %.3f, %d openings.'
            % (verdict, main_result['observed'], main_result['shuffled_mean'],
               main_result['p_one_sided'], openings),
            'Smallest excess after removing one copying group: %.2f%s.'
            % (weakest['excess_without_it'],
               ' (group of %s)' % weakest['group'] if weakest['group'] else ''),
            '', 'BH catalogue counts agree with v6.01: %s.' % ('yes' if counted == EXPECTED else
                                                             'no, see summary.json'),
            '', '## Census', '', '| Consecutive entries | Count |', '|---|---:|']
    for label, column in (('True neighbours', 'true'), ('Index only', 'index_only'),
                          ('Fragment or note warning', 'warned'),
                          ('Too far apart', 'not_scored_far'), ('Overlapping', 'not_scored_overlap'),
                          ('Beside an unordered or repeated entry', 'not_scored_blocked')):
        text.append('| %s | %d |' % (label, totals[column]))
    text += ['', '%d shelf sequences, %d copying groups, largest group %d.'
             % (len(seqs), len(sizes), max(sizes.values())), '', '## Tests', '',
             '| Grouping | Neighbours | Comparison | Observed | Shuffled mean | p |',
             '|---|---|---|---:|---:|---:|']
    for row in tests:
        if row['neighbours'] != LEVELS[2]:
            text.append('| %s%s | %s | %s | %d | %.2f | %.3f |' % (
                row['grouping'], ' (primary)' if row['primary'] else '', row['neighbours'],
                row['comparison'], row['observed'], row['shuffled_mean'], row['p_one_sided']))
    text += ['', '## Distance baseline', '',
             '| Places apart on one shelfmark | Comparisons | Adjoin on another | Share |',
             '|---:|---:|---:|---:|']
    for row in profile:
        text.append('| %d | %d | %d | %s |' % (
            row['places_apart'], row['comparisons'], row['adjoin_elsewhere'],
            '' if row['share'] is None else '%.4f' % row['share']))
    text += ['', '## Highest-ranked pairs', '',
             'The chance index orders the list. It is not the probability that a pairing is accidental.',
             '', '| Rank | Tier | Works | Witnesses (true) | Groups apart | Chance index | '
             'Same recipient | Places |', '|---:|---|---|---:|---:|---:|---|---|']
    for row in [r for r in ranked if r['rank']][:TOP]:
        text.append('| %d | %s | %s, %s | %d (%d) | %d | %s | %s | %s |' % (
            row['rank'], row['tier'], row['work_a'], row['work_b'], row['witnesses'],
            row['witnesses_true'], row['copying_groups_apart'], row['chance_index'],
            row['same_recipient'], '; '.join(row['places'].split('; ')[:3]).replace('|', '/')))
    text += ['', 'Tiers in pairs.csv: %s.' % (', '.join('%s %d' % x for x in sorted(tiers.items()))
                                              or 'none'),
             'Tiers among %d unselected pairs: %s.' % (
                 len(baseline), ', '.join('%s %d' % x for x in sorted(base_tiers.items())) or 'none'),
             '']
    (out / 'report.md').write_text('\n'.join(text), encoding='utf-8')
    print(verdict)


if __name__ == '__main__':
    main(sys.argv)
