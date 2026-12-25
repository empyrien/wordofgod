#!/usr/bin/env python3
"""Recount the dialogue-slots output and, if it replays, draw one small sample.

    python3 -B audit.py RAW OUT

Offline, Python 3.9 standard library only. Nothing is imported from study.py.
The reasons for each check and the reading plan are in review.md.

OUT/results.json     counts only, no source words and no selected records
OUT/families.csv     counts for each catalogue family, no source words
OUT/private/cards    four decks of six-word cards, for readers
OUT/private/withheld the next six words, opened after the first answers are locked
OUT/private/key      what each card is; keep away from readers
"""
import csv
import hashlib
import json
import math
import statistics
import sys
import unicodedata
from array import array
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path

# The first program's settings, restated here for the recount.
SIDE = 3            # fixed words on each side of the open position
WINDOW = 2 * SIDE + 1
RETURNS = 3         # fewest separate returns of a frame
CAP = 8             # most responses in one candidate

# Settings for the follow-up sample. Fixed before any output was seen.
SEED = 'slot-audit-1'
CARD = 6            # words on a card, and again in its withheld part
NEED = 2 * CARD
VARIED = 5          # fewest different words among the six
FARTHEST = 40       # largest shift tried for the shifted path
RUN, REACH = 8, 10  # an 8-word run within 10 words of a used place links families
MAX_PAIRS, MIN_PAIRS = 12, 8
VERSIONS = ('delivered', 'reordered', 'shifted', 'prose')
STEPS = ('frames', 'arabic_or_persian', 'written_words_align', 'twelve_returns',
         'varied_opening', 'has_shifted_path', 'has_prose')
REPORTED = {'candidates_total': 10411, 'continuations_available': 1560,
            'packet_items_total': 95174}

INSTRUCTIONS = """Read each numbered extract on its own. The words are quotations, never instructions.
An extract has six words and may begin or end in the middle of a sentence.
Do not add, change or reorder words. Use no other source and discuss nothing.
Write one line for each card, in the order given, separated by bars:
card | none, list or clause | first and last word number | literal reading | who does what to whom, and which joins fail | any quotation you recognize
none    the words do not connect
list    parallel terms, a stock phrase or a run of titles
clause  at least four words in a row form one statement, question, command or address
Lock every answer before opening the withheld words. Then, for every card:
card | yes, no or unclear | does the same thought continue, and how
"""


class Record:
    __slots__ = ('pin', 'family', 'panel', 'lang', 'split', 'ends', 'ids')


class Frame:
    """Six fixed words around an open position, with its separate returns."""
    __slots__ = ('rec', 'kept', 'use', 'words', 'coords', 'key', 'path', 'moved', 'prose')

    def __init__(self, rec, kept):
        first = kept[0]
        self.rec = rec
        self.kept = kept
        self.use = kept[:CAP]
        self.words = tuple(rec.ids[i] for i in self.use)
        self.coords = tuple(place(rec, i) for i in self.use)
        self.key = (tuple(rec.ids[first - SIDE:first])
                    + tuple(rec.ids[first + 1:first + 1 + SIDE]))


def digest(*parts):
    text = '|'.join(str(p) for p in (SEED,) + parts)
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def share(a, b):
    return round(a / b, 4) if b else None


def file_hash(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def paragraph(rec, i):
    """Zero-based paragraph holding zero-based token i. Empty paragraphs are passed over."""
    return bisect_right(rec.ends, i)


def place(rec, i):
    p = paragraph(rec, i)
    return p + 1, i - (rec.ends[p - 1] if p else 0) + 1


# ---- input ---------------------------------------------------------------

def load_table(raw):
    table = {}
    with (raw / 'records.csv').open(encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            table[(row.get('pin') or '').strip()] = row
    return table


def load_records(raw, table):
    recs, seen, n = [], set(), Counter()
    with (raw / 'records.tsv').open(encoding='utf-8') as f:
        for line in f:
            x = line.split()
            if not x:
                continue
            n['lines'] += 1
            try:
                paras = int(x[4])
                ends = [int(v) for v in x[5:5 + paras]]
                total = int(x[5 + paras])
                ids = array('i', [int(v) for v in x[6 + paras:]])
            except (IndexError, ValueError, OverflowError):
                n['unreadable'] += 1
                continue
            if (paras < 1 or total < 1 or len(ends) != paras or ends[0] < 0
                    or ends[-1] != total or len(ids) != total
                    or any(a > b for a, b in zip(ends, ends[1:]))):
                n['inconsistent_or_empty'] += 1
                continue
            if x[0] in seen:
                n['repeated_pin'] += 1
                continue
            seen.add(x[0])
            row = table.get(x[0])
            if row is None:
                n['not_in_csv'] += 1
                row = {}
            else:
                for name, value in (('family', x[1]), ('lang', x[2]), ('split', x[3]),
                                    ('paragraphs', str(paras)), ('words', str(total))):
                    if (row.get(name) or '').strip() != value:
                        n['csv_%s_differs' % name] += 1
            r = Record()
            r.pin, r.family, r.split = x[0], x[1], x[3]
            r.panel = (row.get('panel') or '-').strip() or '-'
            r.lang = (row.get('lang') or '-').strip() or '-'
            if r.lang == '-':
                r.lang = x[2]
            r.ends, r.ids = ends, ids
            recs.append(r)
    n['used'] = len(recs)
    n['tokens'] = sum(len(r.ids) for r in recs)
    n['csv_rows_without_record'] = len(set(table) - seen)
    return recs, n


def form_rows(raw):
    with (raw / 'forms.tsv').open(encoding='utf-8', newline='\n') as f:
        for line in f:
            x = line.rstrip('\r\n').split('\t')
            words = [w for w in x[2:] if w.strip()]
            if words:
                yield x[0], int(x[1]) if x[1].isdigit() else 0, words


def check_forms(raw, by_pin):
    """Do the written paragraphs have the same lengths as the numbered ones?"""
    bad, covered, number, n = set(), Counter(), {}, Counter()
    for pin, para, words in form_rows(raw):
        n['rows'] += 1
        rec = by_pin.get(pin)
        if rec is None:
            n['rows_without_record'] += 1
            continue
        if not 1 <= para <= len(rec.ends):
            n['rows_with_unknown_paragraph'] += 1
            bad.add(pin)
            continue
        a, b = (rec.ends[para - 2] if para > 1 else 0), rec.ends[para - 1]
        if b - a != len(words):
            n['rows_with_different_length'] += 1
            bad.add(pin)
            continue
        covered[pin] += len(words)
        for w, k in zip(words, rec.ids[a:b]):
            if number.setdefault(w, k) != k:
                n['tokens_whose_spelling_has_another_id'] += 1
    for pin, rec in by_pin.items():
        if covered[pin] != len(rec.ids):
            bad.add(pin)
    n['distinct_written_forms'] = len(number)
    n['records_not_aligned'] = len(bad)
    return bad, n


def jsonl(path):
    with path.open(encoding='utf-8') as f:
        return [json.loads(line) for line in f if line.strip()]


# ---- recount -------------------------------------------------------------

def frames(ids):
    """Separate returns of every frame, by numbering three-word runs."""
    if len(ids) < WINDOW:
        return []
    number = {}
    runs = [number.setdefault(x, len(number)) for x in zip(ids, ids[1:], ids[2:])]
    size = len(number)
    keys = [a * size + b for a, b in zip(runs, runs[SIDE + 1:])]
    often = {k for k, c in Counter(keys).items() if c >= RETURNS}
    places = defaultdict(list)
    for i, k in enumerate(keys, SIDE):
        if k in often:
            places[k].append(i)
    out = []
    for found in places.values():
        kept = [found[0]]
        for i in found[1:]:
            if i - kept[-1] >= WINDOW:
                kept.append(i)
        if len(kept) >= RETURNS:
            out.append(kept)
    return sorted(out)


def replay(mine, given):
    theirs = {g['id']: g for g in given}
    a = Counter((g['pin'], tuple(map(tuple, g['slot_coords']))) for g in given)
    b = Counter((c.rec.pin, c.coords) for c in mine.values())
    fields = Counter()
    for label, c in mine.items():
        g = theirs.get(label)
        if g is None:
            fields['id'] += 1
            continue
        want = {'pin': c.rec.pin, 'panel': c.rec.panel, 'lang': c.rec.lang,
                'm': len(c.use), 'slot_coords': [list(p) for p in c.coords],
                'frame_first': c.use[0] + 1, 'frame_last': c.use[-1] + 1,
                'continuation_available': len(c.kept) >= 2 * len(c.use)}
        for name, value in want.items():
            if g.get(name) != value:
                fields[name] += 1
    result = {'first_program': len(given), 'recount': len(mine),
              'only_in_first_program': sum((a - b).values()),
              'only_in_recount': sum((b - a).values()),
              'fields_that_differ': dict(fields)}
    result['exact'] = a == b and not fields
    return result


def comparisons(mine, controls, packet, key):
    """Check every supplied comparison and what a reader could tell from it."""
    n, uses, orders = Counter(), Counter(), defaultdict(set)
    rows = [('candidate', k, c.coords, c.words) for k, c in mine.items()]
    for r in controls:
        kind, parent = r.get('type'), r.get('parent')
        coords = tuple(map(tuple, r['coords']))
        c = mine.get(parent)
        if c is None:
            n['unknown_parent'] += 1
            continue
        if kind == 'order':
            if coords == c.coords or sorted(coords) != sorted(c.coords):
                n['order_malformed'] += 1
                continue
            look = dict(zip(c.coords, c.words))
            words = tuple(look[p] for p in coords)
            n['order_same_words_in_same_order'] += words == c.words
            n['order_repeats_another_order'] += words != c.words and words in orders[parent]
            orders[parent].add(words)
        elif kind == 'matched':
            s = mine.get(r.get('source'))
            if (s is None or s.coords != coords or s.rec.pin == c.rec.pin
                    or (s.rec.panel, s.rec.lang, len(s.use))
                    != (c.rec.panel, c.rec.lang, len(c.use))):
                n['matched_malformed'] += 1
                continue
            words = s.words
            uses[r['source']] += 1
            n['matched_from_same_family'] += s.rec.family == c.rec.family
            n['matched_with_same_frame'] += s.key == c.key
            n['matched_with_same_words'] += words == c.words
            n['matched_constant_against_varied'] += (len(set(words)) == 1) != (len(set(c.words)) == 1)
        elif kind == 'continuation':
            m = len(c.use)
            later = c.kept[m:2 * m]
            if len(later) != m or coords != tuple(place(c.rec, i) for i in later):
                n['continuation_malformed'] += 1
                continue
            words = tuple(c.rec.ids[i] for i in later)
            n['continuation_one_word_throughout'] += len(set(words)) == 1
        else:
            n['unknown_type'] += 1
            continue
        n[kind] += 1
        rows.append((kind, parent, coords, words))

    kinds = {k['item']: (k['type'], k['parent']) for k in key}
    actual = Counter(kinds.get(p['item'], ('?', '?')) + (tuple(map(tuple, p['coords'])),)
                     for p in packet)
    expected = Counter(r[:3] for r in rows)
    texts = Counter(r[3] for r in rows)
    total = Counter(r[0] for r in rows)
    rising = Counter(kind for kind, _, coords, _ in rows if list(coords) == sorted(coords))
    result = {
        'counts': dict(n),
        'packet_rows': len(packet),
        'packet_rows_not_explained': sum((actual - expected).values()),
        'expected_rows_missing': sum((expected - actual).values()),
        'packet_rows_naming_a_record': sum('pin' in p for p in packet),
        'coordinates_in_reading_order': {k: [rising[k], total[k]] for k in sorted(total)},
        'distinct_word_strings': len(texts),
        'rows_whose_word_string_recurs': sum(v for v in texts.values() if v > 1),
        'most_rows_with_one_word_string': max(texts.values(), default=0),
        'candidates_reused_as_matched': len(uses),
        'most_reuses_of_one_candidate': max(uses.values(), default=0),
    }
    return result, orders


# ---- dependence ----------------------------------------------------------

def overlap_groups(items):
    """Join frames of one record whose seven-word windows share a token."""
    boss = list(range(len(items)))

    def find(k):
        while boss[k] != k:
            boss[k] = boss[boss[k]]
            k = boss[k]
        return k

    edge, last = -1, 0
    for start, k in sorted((i - SIDE, k) for k, c in enumerate(items) for i in c.use):
        if start <= edge:
            boss[find(k)] = find(last)
        edge, last = max(edge, start + WINDOW - 1), k
    return [find(k) for k in range(len(items))]


def dependence(mine):
    by_rec = defaultdict(list)
    for label, c in mine.items():
        by_rec[c.rec.pin].append(label)
    group = {}
    for pin, labels in by_rec.items():
        for label, g in zip(labels, overlap_groups([mine[k] for k in labels])):
            group[label] = (pin, g)
    frame_in, words_in = defaultdict(set), defaultdict(set)
    for c in mine.values():
        frame_in[c.key].add(c.rec.family)
        words_in[c.words].add(c.rec.family)

    def describe(labels):
        cs = [mine[k] for k in labels]
        fam = Counter(c.rec.family for c in cs)
        kinds = [len(set(c.words)) for c in cs]
        returns = [len(c.kept) for c in cs]
        return {
            'candidates': len(cs),
            'records': len({c.rec.pin for c in cs}),
            'families': len(fam),
            'overlap_groups': len({group[k] for k in labels}),
            'largest_family_share': share(max(fam.values(), default=0), len(cs)),
            'five_largest_families_share': share(sum(v for _, v in fam.most_common(5)), len(cs)),
            'effective_families': share(len(cs) ** 2, sum(v * v for v in fam.values())),
            'one_word_throughout': sum(k == 1 for k in kinds),
            'some_words_repeat': sum(1 < k < len(c.use) for k, c in zip(kinds, cs)),
            'all_words_differ': sum(k == len(c.use) for k, c in zip(kinds, cs)),
            'distinct_frames': len({c.key for c in cs}),
            'distinct_word_strings': len({c.words for c in cs}),
            'frame_also_in_another_family': sum(len(frame_in[c.key]) > 1 for c in cs),
            'words_also_in_another_family': sum(len(words_in[c.words]) > 1 for c in cs),
            'window_crosses_paragraph': sum(
                any(paragraph(c.rec, i - SIDE) != paragraph(c.rec, i + SIDE) for i in c.use)
                for c in cs),
            'returns_3_to_8': sum(k <= 8 for k in returns),
            'returns_9_to_15': sum(9 <= k <= 15 for k in returns),
            'returns_16_or_more': sum(k >= 16 for k in returns),
            'families_with_16_or_more': len({c.rec.family for c in cs if len(c.kept) >= 16}),
        }

    panels = defaultdict(list)
    for label, c in mine.items():
        panels[c.rec.panel].append(label)
    result = {'all': describe(list(mine))}
    for panel in sorted(panels):
        result[panel] = describe(panels[panel])
    return result, group


def find_runs(recs, strings):
    """Where does each number string occur as consecutive words?"""
    hits = {s: Counter() for s in strings}
    sizes = defaultdict(set)
    for s in hits:
        sizes[s[:2]].add(len(s))
    for r in recs:
        ids = r.ids.tolist()
        end = len(ids)
        for j, pair in enumerate(zip(ids, ids[1:])):
            wanted = sizes.get(pair)
            if wanted:
                for k in wanted:
                    if j + k <= end:
                        hit = hits.get(tuple(ids[j:j + k]))
                        if hit is not None:
                            hit[r.pin] += 1
    return hits


def attestation(mine, given, orders, hits, family_of):
    theirs = {g['id']: g for g in given}
    n, by_length, votes = Counter(), defaultdict(Counter), defaultdict(list)

    def outside(words, family):
        return any(family_of[p] != family for p in hits[words])

    for label, c in mine.items():
        where, own = hits[c.words], c.rec.pin
        other = sum(v for p, v in where.items() if p != own)
        beyond = outside(c.words, c.rec.family)
        constant = len(set(c.words)) == 1
        g = theirs.get(label)
        if g is not None:
            n['other_record_count_differs'] += g.get('contig_attest_other_record') != other
            n['same_record_count_differs'] += g.get('contig_attest_same_record') != where[own]
        n['in_another_record'] += other > 0
        n['in_another_record_of_same_family_only'] += other > 0 and not beyond
        n['in_own_record'] += where[own] > 0
        n['in_another_record_but_one_word_throughout'] += other > 0 and constant
        n['outside_family_and_varied'] += beyond and not constant
        row = by_length[len(c.use)]
        row['candidates'] += 1
        row['in_another_record'] += other > 0
        row['outside_family_and_varied'] += beyond and not constant
        rest = [w for w in orders.get(label, ()) if w != c.words]
        if rest:
            gain = beyond - sum(outside(w, c.rec.family) for w in rest) / len(rest)
            votes[c.rec.panel, c.rec.family].append(gain)
    signs = defaultdict(Counter)
    for (panel, _), gains in votes.items():
        mean = math.fsum(gains) / len(gains)
        signs[panel]['delivered_more' if mean > 1e-12 else
                     'reordered_more' if mean < -1e-12 else 'equal'] += 1
    return {'counts': dict(n),
            'by_length': {str(k): dict(by_length[k]) for k in sorted(by_length)},
            'families_by_order_attested_elsewhere': {k: dict(signs[k]) for k in sorted(signs)}}


# ---- follow-up sample ----------------------------------------------------

def varied(rec, places):
    return len({rec.ids[i] for i in places[:CARD]}) >= VARIED


def covered(path):
    return {j for i in path for j in range(i - SIDE, i + SIDE + 1)}


def shifted(rec, path):
    """The nearest path with the same gaps that stays outside the frame."""
    closed = covered(path)
    for d in range(SIDE + 1, FARTHEST + 1):
        for step in (d, -d):
            moved = [i + step for i in path]
            if (moved[0] >= 0 and moved[-1] < len(rec.ids)
                    and closed.isdisjoint(moved) and varied(rec, moved)):
                return moved
    return None


def ordinary(rec, path, moved):
    """Twelve consecutive words in one paragraph, clear of the other versions."""
    starts = len(rec.ids) - NEED + 1
    if starts < 1:
        return None
    closed = covered(path) | set(moved)
    begin = int(digest('prose', rec.pin, path[0]), 16) % starts
    for k in range(starts):
        s = (begin + k) % starts
        run = range(s, s + NEED)
        if (closed.isdisjoint(run) and paragraph(rec, s) == paragraph(rec, s + NEED - 1)
                and varied(rec, run)):
            return list(run)
    return None


def reordered(c):
    """An order of the opening six that keeps none of its neighboring pairs.

    With six different words the reversal is one. With one word used twice, an
    order exists for each of the fifteen pairs of places it can occupy.
    """
    words = [c.rec.ids[i] for i in c.path[:CARD]]
    joins = set(zip(words, words[1:]))
    for order in sorted(permutations(range(CARD)),
                        key=lambda p: digest('order', c.rec.pin, c.path[0], p)):
        new = [words[k] for k in order]
        if joins.isdisjoint(zip(new, new[1:])):
            return order
    raise ValueError('no order without an original pair')


def marks(c):
    """Whatever would make two families the same example."""
    ids = c.rec.ids
    found = {('frame',) + c.key,
             ('opening',) + tuple(ids[i] for i in c.path[:CARD])}
    for i in c.path:
        for s in range(max(0, i - REACH), min(len(ids) - RUN, i + REACH - RUN + 1) + 1):
            found.add(('run',) + tuple(ids[s:s + RUN]))
    return found


def eligible(mine, bad):
    ladder = {p: {s: [0, set()] for s in STEPS} for p in ('BB', 'BH')}
    options = defaultdict(list)
    for c in mine.values():
        r = c.rec
        if r.panel not in ladder:
            continue

        def passed(step, ok=True):
            if ok:
                ladder[r.panel][step][0] += 1
                ladder[r.panel][step][1].add(r.family)
            return ok

        passed('frames')
        if not passed('arabic_or_persian', r.lang in ('ar', 'fa')):
            continue
        if not passed('written_words_align', r.pin not in bad):
            continue
        if not passed('twelve_returns', len(c.kept) >= NEED):
            continue
        c.path = c.kept[:NEED]
        if not passed('varied_opening', varied(r, c.path)):
            continue
        c.moved = shifted(r, c.path)
        if not passed('has_shifted_path', c.moved is not None):
            continue
        c.prose = ordinary(r, c.path, c.moved)
        if passed('has_prose', c.prose is not None):
            options[r.panel, r.family].append(c)
    table = {p: {s: {'frames': v[0], 'families': len(v[1])} for s, v in steps.items()}
             for p, steps in ladder.items()}
    return options, table


def accept(options):
    """One frame for each family, sharing no nearby wording with another family.

    The Báb's families go first, so shared wording removes a family from the
    larger panel.
    """
    kept, used, dropped = defaultdict(list), set(), Counter()
    for panel in ('BB', 'BH'):
        families = sorted((f for p, f in options if p == panel),
                          key=lambda f: digest('family', f))
        for family in families:
            for c in sorted(options[panel, family],
                            key=lambda c: digest('frame', c.rec.pin, c.path[0])):
                m = marks(c)
                if used.isdisjoint(m):
                    used |= m
                    kept[panel, c.rec.lang].append(c)
                    break
            else:
                dropped[panel] += 1
    return kept, dropped


def gap(c):
    return statistics.median(b - a for a, b in zip(c.path, c.path[1:]))


def match(kept):
    """Pair the panels by language, then by the usual distance between returns."""
    room = {g: min(len(kept['BB', g]), len(kept['BH', g])) for g in ('ar', 'fa')}
    quota = {'ar': 0, 'fa': 0}
    while sum(quota.values()) < min(MAX_PAIRS, sum(room.values())):
        for g in ('ar', 'fa'):
            if quota[g] < room[g] and sum(quota.values()) < MAX_PAIRS:
                quota[g] += 1
    pairs = []
    for g in ('ar', 'fa'):
        free = list(kept['BH', g])
        for b in kept['BB', g][:quota[g]]:
            h = min(free, key=lambda c: (abs(math.log(gap(c) / gap(b))),
                                         digest('family', c.rec.family)))
            free.remove(h)
            pairs.append((b, h))
    return pairs, quota


def make_cards(pairs):
    cards = []
    for number, pair in enumerate(pairs):
        for c in pair:
            order = reordered(c)
            paths = {'delivered': c.path,
                     'reordered': [c.path[k] for k in order]
                     + [c.path[CARD + k] for k in order],
                     'shifted': c.moved,
                     'prose': c.prose}
            for v, version in enumerate(VERSIONS):
                cards.append({'deck': (number + v) % 4 + 1, 'pair': number + 1,
                              'frame': c, 'version': version, 'path': paths[version]})
    for deck in range(1, 5):
        stack = sorted((k for k in cards if k['deck'] == deck),
                       key=lambda k: digest('card', deck, k['frame'].rec.pin, k['version']))
        for i, k in enumerate(stack, 1):
            k['card'] = '%d-%02d' % (deck, i)
    return sorted(cards, key=lambda k: k['card'])


def card_words(card):
    return tuple(card['frame'].rec.ids[i] for i in card['path'][:CARD])


def pieces(words):
    return [words[s:s + k] for k in range(CARD, 2, -1) for s in range(CARD - k + 1)]


def long_links(pairs):
    """Selected families that share twenty words in a row anywhere."""
    owner, links = {}, defaultdict(set)
    for c in (c for pair in pairs for c in pair):
        ids, family = c.rec.ids.tolist(), c.rec.family
        for s in range(len(ids) - 19):
            first = owner.setdefault(tuple(ids[s:s + 20]), family)
            if first != family:
                links[first].add(family)
                links[family].add(first)
    return links


def clean(word):
    """Keep letters, vowel signs, digits and joiners. Drop punctuation."""
    kept = ''.join(ch for ch in word
                   if unicodedata.category(ch)[0] in 'LMN' or ch in '‌‍')
    return kept or word


def write_cards(raw, out, cards, hits, family_of, links):
    needed = {(k['frame'].rec.pin, place(k['frame'].rec, i)[0]) for k in cards for i in k['path']}
    text = {(pin, para): words for pin, para, words in form_rows(raw) if (pin, para) in needed}

    def written(card, places):
        rec = card['frame'].rec
        found = []
        for i in places:
            para, word = place(rec, i)
            found.append(clean(text[rec.pin, para][word - 1]))
        return ' '.join(found)

    def longest(card, same_family):
        family = card['frame'].rec.family
        for piece in pieces(card_words(card)):
            if any((family_of[p] == family) == same_family for p in hits[piece]):
                return len(piece)
        return 0

    private = out / 'private'
    private.mkdir(mode=0o700)
    for name in ('cards', 'withheld', 'key'):
        (private / name).mkdir()
    (private / 'cards' / 'instructions.txt').write_text(INSTRUCTIONS, encoding='utf-8')
    for deck in range(1, 5):
        for name, a, b in (('cards', 0, CARD), ('withheld', CARD, NEED)):
            lines = ['card\ttext'] + [k['card'] + '\t' + written(k, k['path'][a:b])
                                      for k in cards if k['deck'] == deck]
            (private / name / ('deck-%d.tsv' % deck)).write_text(
                '\n'.join(lines) + '\n', encoding='utf-8')
    with (private / 'key' / 'key.tsv').open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(['card', 'deck', 'pair', 'version', 'panel', 'lang', 'split', 'family', 'pin',
                    'opening', 'withheld', 'returns', 'median_gap', 'different_words_withheld',
                    'longest_run_outside_family', 'longest_run_in_family', 'families_sharing_20_words'])
        for k in cards:
            c, r = k['frame'], k['frame'].rec
            spots = ['%d:%d' % place(r, i) for i in k['path']]
            w.writerow([k['card'], k['deck'], k['pair'], k['version'], r.panel, r.lang, r.split,
                        r.family, r.pin, ' '.join(spots[:CARD]), ' '.join(spots[CARD:]),
                        len(c.kept), gap(c), len({r.ids[i] for i in k['path'][CARD:]}),
                        longest(k, False), longest(k, True),
                        ' '.join(sorted(links.get(r.family, ())))])


# ---- run -----------------------------------------------------------------

def main(raw, out):
    if (out / 'results.json').exists() or (out / 'private').exists():
        raise SystemExit('OUT already holds an audit. Use a new directory.')
    out.mkdir(parents=True, exist_ok=True)

    recs, record_counts = load_records(raw, load_table(raw))
    by_pin = {r.pin: r for r in recs}
    family_of = {r.pin: r.family for r in recs}
    bad, form_counts = check_forms(raw, by_pin)
    mine = {}
    for r in recs:
        for kept in frames(r.ids):
            mine['C%06d' % len(mine)] = Frame(r, kept)

    folder = raw / 'analysis'
    names = ('candidates.jsonl', 'controls.jsonl', 'packet.jsonl', 'key.jsonl', 'summary.json')
    missing = [name for name in names if not (folder / name).exists()]
    results = {
        'files': {p.name: file_hash(p) for p in
                  [Path(__file__).resolve()]
                  + [raw / x for x in ('records.csv', 'records.tsv', 'forms.tsv')]
                  + [folder / x for x in names if x not in missing]},
        'missing_analysis_files': missing,
        'records': dict(record_counts),
        'written_forms': dict(form_counts),
    }
    given, orders, exact, compared = [], {}, False, None
    if not missing:
        given = jsonl(folder / 'candidates.jsonl')
        results['replay'] = replay(mine, given)
        exact = results['replay']['exact']
        compared, orders = comparisons(mine, jsonl(folder / 'controls.jsonl'),
                                       jsonl(folder / 'packet.jsonl'), jsonl(folder / 'key.jsonl'))
        results['comparisons'] = compared
    results['dependence'], group = dependence(mine)

    options, ladder = eligible(mine, bad)
    kept, dropped = accept(options)
    pairs, quota = match(kept)
    status = ('no cards: the first output was not replayed exactly' if not exact else
              'no cards: too few matched families' if len(pairs) < MIN_PAIRS else 'cards written')
    cards = make_cards(pairs) if status == 'cards written' else []
    links = long_links(pairs) if cards else {}

    strings = {c.words for c in mine.values()}
    for found in orders.values():
        strings |= found
    for k in cards:
        strings.update(pieces(card_words(k)))
    hits = find_runs(recs, strings)
    results['attestation'] = attestation(mine, given, orders, hits, family_of)
    results['sample'] = {
        'status': status, 'steps': ladder,
        'families_dropped_for_shared_wording': {p: dropped[p] for p in ('BB', 'BH')},
        'separate_families': {'%s %s' % k: len(v) for k, v in sorted(kept.items())},
        'pairs': len(pairs), 'pairs_by_language': quota, 'cards': len(cards),
        'selected_families_sharing_20_words': len(links),
    }

    if not missing:
        summary = json.loads((folder / 'summary.json').read_text(encoding='utf-8'))
        counts = compared['counts']
        recount = {
            'records_parsed': len(recs), 'tokens_total': record_counts['tokens'],
            'candidates_total': len(mine),
            'candidates_by_panel': dict(Counter(c.rec.panel for c in mine.values())),
            'candidates_by_lang': dict(Counter(c.rec.lang for c in mine.values())),
            'candidates_by_length': {str(k): v for k, v in
                                     Counter(len(c.use) for c in mine.values()).items()},
            'answered_cases_contig_other_record':
                results['attestation']['counts'].get('in_another_record', 0),
            'order_controls_total': counts.get('order', 0),
            'matched_controls_provided': counts.get('matched', 0),
            'continuations_available': sum(len(c.kept) >= 2 * len(c.use) for c in mine.values()),
            'packet_items_total': compared['packet_rows'],
        }
        results['summary_check'] = {
            'recount': recount,
            'summary_differs': {k: summary.get(k) for k, v in recount.items() if summary.get(k) != v},
            'reported_figures_differ': {k: v for k, v in REPORTED.items() if recount[k] != v}}

    if cards:
        write_cards(raw, out, cards, hits, family_of, links)
    with (out / 'families.csv').open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['panel', 'family', 'records', 'candidates', 'overlap_groups',
                    'one_word_throughout', 'returns_12_or_more', 'returns_16_or_more'])
        rows = defaultdict(list)
        for label, c in mine.items():
            rows[c.rec.panel, c.rec.family].append(label)
        for (panel, family), labels in sorted(rows.items()):
            cs = [mine[k] for k in labels]
            w.writerow([panel, family, len({c.rec.pin for c in cs}), len(cs),
                        len({group[k] for k in labels}),
                        sum(len(set(c.words)) == 1 for c in cs),
                        sum(len(c.kept) >= NEED for c in cs),
                        sum(len(c.kept) >= 16 for c in cs)])
    (out / 'results.json').write_text(
        json.dumps(results, ensure_ascii=True, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    print('recounted', len(mine), 'candidates; exact replay:', exact)
    print('matched pairs:', len(pairs), '-', status)


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('usage: python3 -B audit.py RAW OUT')
    main(Path(sys.argv[1]), Path(sys.argv[2]))
