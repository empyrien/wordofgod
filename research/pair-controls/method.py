#!/usr/bin/env python3
"""Draw 24 written cards and 24 placebo cards made of six two-word units.

    python3 -B method.py RAW OUT

A card is 12 words: an opening (words 1-8) and an ending (words 9-10, 11-12).
The written card is one unbroken passage. Its placebo keeps the opening and
takes two other two-word units from distant places in the same record.
test.md explains the design. Every draw is fixed by SHA-256, so a second run
gives the same cards.

Files written to OUT:
    reader-N-openings.txt, reader-N-endings.txt   for readers 1 to 4
    KEY.tsv                                       never shown to readers
    report.json                                   settings, counts, balance
"""
import csv
import hashlib
import json
import math
import os
import sys
import unicodedata
from array import array
from bisect import bisect_right
from collections import Counter, defaultdict

SALT = 'two-word-units/2026/'
WORDS = 12                      # six units of two words
OPEN = 8                        # four units in the opening
CELLS = [('BH', 'ar'), ('BB', 'ar'), ('BH', 'fa')]
SPLITS = [1, 3]
TIERS = ['rare', 'familiar']
PER_GROUP = 2                   # 3 cells x 2 splits x 2 tiers x 2 = 24
MIN_WORDS = 500                 # shortest record used
STARTS = 40                     # places tried in each family
SHORTLIST = 100                 # passages per group sent to matching
DONORS = 600                    # places tried for placebo units, per passage
KEEP = 15                       # units kept for each half of a placebo ending
GAP = 50                        # least distance in words between sources
CALIPER = 1.0                   # 1.0 = a factor of two in families per word
PAIRS = [7, 8, 9, 10]           # word 8|9, unit 5, word 10|11, unit 6
TRIPLES = [6, 7, 8, 9]          # three-word runs that cross 8|9 or 10|11
WAW = 'و'

OPENINGS_TEXT = """\
READER {reader}: OPENINGS

Each card shows eight words of Arabic or Persian prose. They were cut by
counting words, so a card may begin or end in the middle of a sentence.
Later you will see four more words for each card. Some of those endings come
from another place, so please do not quote any card as scripture.

Work alone and in the order given. Do not search for the text. On each card:

  Reading     A literal translation of the eight words. Leave gaps where you
              are unsure.
  Connected   C  the words hold together
              U  I cannot decide
              N  they do not hold together
              Do not mark N only because an edge is cut off.
  Recognized  "no", or the source you think it comes from.

Finish and hand in all the cards before you ask for the endings.
"""

ENDINGS_TEXT = """\
READER {reader}: ENDINGS

The cards return in the same order with words 9 to 12 added. Some endings
are the original ones and some are not. Judge every card, whatever you
answered before. Do not change your earlier answers.

  Reading     A literal translation of all twelve words.
  Verdict     C  one connected statement, request or address runs through
                 to word 12
              B  the parts read well, but a new sentence starts at word 9 or
                 11 and nothing ties it to the words before
              N  the words do not fit together
              U  I cannot decide
              Do not mark N only because the last phrase is cut off.
  9-10 to     The number of the word among 1-8 that words 9-10 complete,
              describe, depend on or are joined to by "and". Enter 0 if none.
  11-12 to    The same for words 11-12, choosing among words 1-10.
  Breaks at   For N, the first word that does not fit.
  Recognized  "no", or the source you think it comes from.
"""


def pick(*parts):
    """A large whole number fixed by the salt and the parts."""
    text = SALT + '/'.join(str(p) for p in parts)
    return int(hashlib.sha256(text.encode('utf-8')).hexdigest(), 16)


def key(ids, base):
    """One number for a run of word IDs."""
    k = 0
    for i in ids:
        k = k * base + i
    return k


def runs(ids, size, base):
    """The key of every run of `size` neighbouring words, in order."""
    out = list(ids)
    for step in range(1, size):
        out = [k * base + x for k, x in zip(out, ids[step:])]
    return out


def para(rec, pos):
    """Paragraph index, from 0, of a word position counted from 0."""
    return bisect_right(rec['ends'], pos)


def place(rec, pos):
    """paragraph:word, both counted from 1, as in forms.tsv."""
    p = para(rec, pos)
    first = rec['ends'][p - 1] if p else 0
    return '%d:%d' % (p + 1, pos - first + 1)


def cell_of(rec):
    return rec['panel'], rec['lang']


def self_check():
    """Hand-worked examples, run before any file is opened."""
    assert key((3, 1, 2), 10) == 312
    assert runs([3, 1, 2], 2, 10) == [31, 12]
    assert runs([3, 1, 2], 3, 10) == [312]
    assert runs([3], 2, 10) == []
    toy = {'ends': [5, 5, 9]}
    assert [para(toy, p) for p in (0, 4, 5, 8)] == [0, 0, 2, 2]
    assert place(toy, 4) == '1:5' and place(toy, 5) == '3:1'
    assert len(CELLS) * len(SPLITS) * len(TIERS) * PER_GROUP == 24


# Reading the files

def file_digest(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def load(raw):
    words = {}
    with open(os.path.join(raw, 'forms-index.tsv'), encoding='utf-8') as f:
        for line in f:
            p = line.rstrip('\r\n').split('\t')
            if len(p) >= 3:
                words[int(p[0])] = p[2]
    unk = max(words) + 1        # stands for any ID missing from the index

    listed = {}
    with open(os.path.join(raw, 'records.csv'), encoding='utf-8-sig',
              newline='') as f:
        for row in csv.DictReader(f):
            listed[row['pin']] = row

    records = {}
    differ = 0
    with open(os.path.join(raw, 'records.tsv'), encoding='utf-8') as f:
        for line in f:
            p = line.split()
            if not p:
                continue
            pin, family, lang, split, n = p[0], p[1], p[2], p[3], int(p[4])
            ends = [int(x) for x in p[5:5 + n]]
            total = int(p[5 + n])
            ids = [int(x) for x in p[6 + n:]]
            if (len(ids) != total or ends != sorted(ends)
                    or (ends and ends[-1] != total) or pin in records):
                raise SystemExit('records.tsv: cannot read record ' + pin)
            row = listed.get(pin)
            if row is None or (row['family'], row['lang'],
                               row['split']) != (family, lang, split):
                differ += 1
            records[pin] = {
                'pin': pin, 'family': family, 'lang': lang,
                'split': int(split), 'ends': ends,
                'panel': row['panel'] if row else '',
                'ids': array('i', [i if i in words else unk for i in ids])}
    return words, unk, records, differ


def form_rows(raw):
    """(pin, paragraph number, written words) for each row with words."""
    with open(os.path.join(raw, 'forms.tsv'), encoding='utf-8') as f:
        for line in f:
            p = line.rstrip('\r\n').split('\t')
            tokens = [t for t in p[2:] if t.strip()]
            if tokens:
                yield p[0], int(p[1]), tokens


def bounds(rec, number):
    ends = rec['ends']
    if not 1 <= number <= len(ends):
        return 0, 0
    return (ends[number - 2] if number > 1 else 0), ends[number - 1]


def aligned_records(raw, records):
    """Records whose written words match the IDs, paragraph by paragraph."""
    matched, bad = Counter(), set()
    for pin, number, tokens in form_rows(raw):
        if pin in records:
            lo, hi = bounds(records[pin], number)
            if hi - lo == len(tokens):
                matched[pin] += len(tokens)
            else:
                bad.add(pin)
    return {pin for pin, rec in records.items()
            if pin not in bad and matched[pin] == len(rec['ids'])}


# Counting runs of words in the whole collection

def scan(families, want, size, base, keep=()):
    """Count the wanted runs.

    places: how many times each occurs. spread: in how many families.
    found: for each family in `keep`, the wanted runs it contains.
    Paragraph breaks are ignored, which can only exclude more passages.
    """
    places, spread, found = Counter(), Counter(), {}
    for family, recs in families.items():
        here = set()
        for rec in recs:
            hits = [k for k in runs(rec['ids'], size, base) if k in want]
            places.update(hits)
            here.update(hits)
        spread.update(here)
        if family in keep:
            found[family] = here
    return places, spread, found


def band_maker(spread, found, base):
    """0, 1 or 2: a pair is in no other family, in 1-4, or in 5 or more."""
    def band(pair, family):
        k = key(pair, base)
        others = spread[k] - (1 if k in found[family] else 0)
        return 0 if others == 0 else 1 if others < 5 else 2
    return band


# Drawing the written passages

def draw(families, aligned, unk, weight):
    """Try STARTS places in one record of each family, then set the tiers."""
    pool = []
    for recs in families.values():
        usable = [r for r in recs if cell_of(r) in CELLS
                  and r['split'] in SPLITS and r['pin'] in aligned
                  and len(r['ids']) >= MIN_WORDS]
        if not usable:
            continue
        rec = min(usable, key=lambda r: pick('record', r['pin']))
        ids = rec['ids']
        room = len(ids) - WORDS + 1
        starts = {pick('start', rec['pin'], n) % room for n in range(STARTS)}
        for s in sorted(starts):
            w = tuple(ids[s:s + WORDS])
            if unk in w or para(rec, s) != para(rec, s + WORDS - 1):
                continue
            rarer = sorted(weight[i] for i in w)[:WORDS // 2]
            pool.append({'rec': rec, 'start': s, 'w': w, 'tier': None,
                         'value': sum(rarer) / len(rarer)})
    cuts = {}
    for cell in CELLS:
        mine = [c for c in pool if cell_of(c['rec']) == cell]
        if not mine:
            continue
        values = sorted(c['value'] for c in mine)
        low = values[len(values) // 4]
        high = values[3 * len(values) // 4]
        cuts['-'.join(cell)] = {'starts': len(mine),
                                'rare_at_most': round(low, 3),
                                'familiar_at_least': round(high, 3)}
        for c in mine:
            if c['value'] <= low:
                c['tier'] = 'rare'
            elif c['value'] >= high:
                c['tier'] = 'familiar'
    return pool, cuts


def unrepeated(passages, families, base):
    """Keep passages whose wording is found at one place only."""
    fours = {key(c['w'][i:i + 4], base)
             for c in passages for i in range(WORDS - 3)}
    threes = {key(c['w'][i:i + 3], base) for c in passages for i in TRIPLES}
    at4 = scan(families, fours, 4, base)[0]
    at3 = scan(families, threes, 3, base)[0]
    return [c for c in passages
            if all(at4[key(c['w'][i:i + 4], base)] == 1
                   for i in range(WORDS - 3))
            and all(at3[key(c['w'][i:i + 3], base)] == 1 for i in TRIPLES)]


# Building the placebo endings

def shape(unit, opening, words):
    """Does the unit begin with waw? How many words repeat the opening?"""
    return (words[unit[0]].startswith(WAW),
            sum(1 for i in unit if i in opening))


def level(unit, weight):
    return sum(weight[i] for i in unit) / len(unit)


def similar(unit, target, opening, words, weight):
    return (shape(unit, opening, words) == shape(target, opening, words)
            and abs(level(unit, weight) - level(target, weight)) <= CALIPER)


def propose(c, words, weight, unk):
    """List units from the same record that resemble unit 5 or unit 6."""
    rec, w, s = c['rec'], c['w'], c['start']
    ids, opening = rec['ids'], w[:OPEN]
    c['options'] = ([], [])
    tried = set()
    for n in range(DONORS):
        j = pick('unit', rec['pin'], s, n) % (len(ids) - 1)
        if j in tried:
            continue
        tried.add(j)
        unit = tuple(ids[j:j + 2])
        near = j + 1 >= s - GAP and j <= s + WORDS - 1 + GAP
        if (near or unk in unit or para(rec, j) != para(rec, j + 1)
                or set(unit) & set(w[OPEN:])):
            continue
        for slot, target in enumerate((w[8:10], w[10:12])):
            if similar(unit, target, opening, words, weight):
                c['options'][slot].append(j)


def placebo_words(c, a, b):
    ids = c['rec']['ids']
    return c['w'][:OPEN] + tuple(ids[a:a + 2]) + tuple(ids[b:b + 2])


def match(shortlist, families, base):
    """Give each passage the first pair of units that meets every condition."""
    keep = {c['rec']['family'] for c in shortlist}

    want = set()
    for c in shortlist:
        w, ids = c['w'], c['rec']['ids']
        want.update(key(w[i:i + 2], base) for i in PAIRS)
        for slot in (0, 1):
            want.update(key(ids[j:j + 2], base) for j in c['options'][slot])
        want.update(key((w[7], ids[j]), base) for j in c['options'][0])
    _, spread, found = scan(families, want, 2, base, keep)
    band = band_maker(spread, found, base)

    want2, want3 = set(), set()
    for c in shortlist:
        w, ids, fam = c['w'], c['rec']['ids'], c['rec']['family']
        c['bands'] = [band(w[i:i + 2], fam) for i in PAIRS]
        first = [j for j in c['options'][0]
                 if band((w[7], ids[j]), fam) == c['bands'][0]
                 and band(ids[j:j + 2], fam) == c['bands'][1]][:KEEP]
        second = [j for j in c['options'][1]
                  if band(ids[j:j + 2], fam) == c['bands'][3]][:KEEP]
        c['combos'] = [(a, b) for a in first for b in second
                       if abs(a - b) >= GAP
                       and not set(ids[a:a + 2]) & set(ids[b:b + 2])]
        for a, b in c['combos']:
            z = placebo_words(c, a, b)
            want2.add(key(z[9:11], base))
            want3.update(key(z[i:i + 3], base) for i in TRIPLES)
    _, spread, found = scan(families, want2, 2, base, keep)
    at3 = scan(families, want3, 3, base)[0]
    band = band_maker(spread, found, base)

    for c in shortlist:
        c['placebo'] = None
        for a, b in c['combos']:
            z = placebo_words(c, a, b)
            if (band(z[9:11], c['rec']['family']) == c['bands'][2]
                    and all(at3[key(z[i:i + 3], base)] == 0
                            for i in TRIPLES)):
                c['placebo'] = (a, b)
                break


def verify(chosen, families, words, weight, base):
    """Recount every condition from the final 48 cards alone."""
    assert len(chosen) == 24
    assert len({c['rec']['family'] for c in chosen}) == 24
    written = [c['w'] for c in chosen]
    placebo = [placebo_words(c, *c['placebo']) for c in chosen]
    both = written + placebo
    keep = {c['rec']['family'] for c in chosen}
    at4 = scan(families, {key(z[i:i + 4], base) for z in written
                          for i in range(WORDS - 3)}, 4, base)[0]
    at3 = scan(families, {key(z[i:i + 3], base) for z in both
                          for i in TRIPLES}, 3, base)[0]
    _, spread, found = scan(families, {key(z[i:i + 2], base) for z in both
                                       for i in PAIRS}, 2, base, keep)
    band = band_maker(spread, found, base)
    for c, w, z in zip(chosen, written, placebo):
        fam = c['rec']['family']
        assert w[:OPEN] == z[:OPEN] and not set(w[OPEN:]) & set(z[OPEN:])
        assert all(at4[key(w[i:i + 4], base)] == 1 for i in range(WORDS - 3))
        assert all(at3[key(w[i:i + 3], base)] == 1 for i in TRIPLES)
        assert all(at3[key(z[i:i + 3], base)] == 0 for i in TRIPLES)
        assert ([band(w[i:i + 2], fam) for i in PAIRS]
                == [band(z[i:i + 2], fam) for i in PAIRS])
        for i in (8, 10):
            assert similar(z[i:i + 2], w[i:i + 2], w[:OPEN], words, weight)


# Writing the cards

def shown(token):
    """The written form without punctuation. Letters and marks are kept."""
    kept = ''.join(ch for ch in token
                   if not unicodedata.category(ch).startswith('P'))
    return kept or token


def make_cards(chosen, raw):
    text = {c['rec']['pin']: [''] * len(c['rec']['ids']) for c in chosen}
    recs = {c['rec']['pin']: c['rec'] for c in chosen}
    for pin, number, tokens in form_rows(raw):
        if pin in text:
            lo, hi = bounds(recs[pin], number)
            text[pin][lo:hi] = tokens
    cards = []
    for number, c in enumerate(chosen, 1):
        s, (a, b) = c['start'], c['placebo']
        opening = list(range(s, s + OPEN))
        endings = {'written': list(range(s + OPEN, s + WORDS)),
                   'placebo': [a, a + 1, b, b + 1]}
        # Within each group the first passage is written for panel 1 and the
        # second for panel 2. The placebo goes to the other panel.
        home = 1 + (number - 1) % PER_GROUP
        for arm, ending in endings.items():
            source = [text[c['rec']['pin']][p] for p in opening + ending]
            cards.append({'passage': number, 'arm': arm, 'c': c,
                          'panel': home if arm == 'written' else 3 - home,
                          'ending': ending, 'source': source,
                          'shown': [shown(t) for t in source]})
    for panel in (1, 2):
        mine = [d for d in cards if d['panel'] == panel]
        mine.sort(key=lambda d: pick('card', panel, d['passage']))
        for n, d in enumerate(mine, 1):
            d['card'] = panel * 100 + n
    return sorted(cards, key=lambda d: d['card'])


def write_packets(cards, out):
    for reader in (1, 2, 3, 4):
        panel = 1 if reader < 3 else 2
        mine = [d for d in cards if d['panel'] == panel]
        if reader in (2, 4):    # the second reader takes the reverse order
            mine.reverse()
        first = [OPENINGS_TEXT.format(reader=reader)]
        second = [ENDINGS_TEXT.format(reader=reader)]
        for d in mine:
            head = '-' * 60 + '\nCARD %d\n' % d['card']
            first.append('\n'.join([
                head, ' '.join(d['shown'][:OPEN]), '',
                'Reading:', '', 'Connected (C U N):', 'Recognized:', '']))
            numbered = ['%2d  %s' % (n, t)
                        for n, t in enumerate(d['shown'], 1)]
            second.append('\n'.join(
                [head, ' '.join(d['shown']), ''] + numbered
                + ['', 'Reading:', '', 'Verdict (C B N U):', '9-10 to:',
                   '11-12 to:', 'Breaks at:', 'Recognized:', '']))
        for name, parts in (('openings', first), ('endings', second)):
            path = os.path.join(out, 'reader-%d-%s.txt' % (reader, name))
            with open(path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(parts))


def write_key(cards, out):
    with open(os.path.join(out, 'KEY.tsv'), 'w', encoding='utf-8',
              newline='') as f:
        t = csv.writer(f, delimiter='\t', lineterminator='\n')
        t.writerow(['card', 'panel', 'passage', 'arm', 'tier', 'author',
                    'lang', 'split', 'pin', 'family', 'opening_at',
                    'words_9_10_at', 'words_11_12_at',
                    'bands_8|9_unit5_10|11_unit6'])
        for d in cards:
            rec = d['c']['rec']
            t.writerow([d['card'], d['panel'], d['passage'], d['arm'],
                        d['c']['tier'], rec['panel'], rec['lang'],
                        rec['split'], rec['pin'], rec['family'],
                        place(rec, d['c']['start']),
                        place(rec, d['ending'][0]),
                        place(rec, d['ending'][2]),
                        ' '.join(str(b) for b in d['c']['bands'])])


def balance(cards, weight):
    """Averages over the four ending words, by tier and arm."""
    table = []
    for tier in TIERS:
        for arm in ('written', 'placebo'):
            mine = [d for d in cards
                    if d['c']['tier'] == tier and d['arm'] == arm]
            ids = [d['c']['rec']['ids'][p] for d in mine for p in d['ending']]
            ends = [t for d in mine for t in d['shown'][OPEN:]]
            marks = sum(unicodedata.category(ch) == 'Mn'
                        for t in ends for ch in t)
            table.append({
                'tier': tier, 'arm': arm, 'cards': len(mine),
                'families_per_word_geometric_mean':
                    round(2 ** (sum(weight[i] for i in ids) / len(ids)), 1),
                'letters_per_word': round(
                    sum(ch.isalpha() for t in ends for ch in t)
                    / len(ends), 2),
                'marks_per_word': round(marks / len(ends), 2),
                'words_with_punctuation_removed': sum(
                    d['shown'][i] != d['source'][i]
                    for d in mine for i in range(OPEN, WORDS))})
    return table


def main():
    if len(sys.argv) != 3:
        raise SystemExit('usage: python3 -B method.py RAW OUT')
    raw, out = sys.argv[1:]
    self_check()
    os.makedirs(out, exist_ok=True)

    words, unk, records, differ = load(raw)
    base = unk + 1
    aligned = aligned_records(raw, records)
    families = defaultdict(list)
    for rec in records.values():
        families[rec['family']].append(rec)

    # Familiarity of a word: log2 of the number of families that use it.
    used_by = Counter()
    for recs in families.values():
        used_by.update(set().union(*(set(r['ids']) for r in recs)))
    weight = {i: math.log2(n) for i, n in used_by.items()}

    pool, cuts = draw(families, aligned, unk, weight)
    tiered = [c for c in pool if c['tier']]
    fresh = unrepeated(tiered, families, base)

    groups = [(cell, tier, split) for cell in CELLS for tier in TIERS
              for split in SPLITS]

    def members(passages, group):
        cell, tier, split = group
        return [c for c in passages if cell_of(c['rec']) == cell
                and c['tier'] == tier and c['rec']['split'] == split]

    shortlist = []
    for group in groups:
        mine = members(fresh, group)
        mine.sort(key=lambda c: pick('passage', c['rec']['pin'], c['start']))
        shortlist += mine[:SHORTLIST]
    for c in shortlist:
        propose(c, words, weight, unk)
    match(shortlist, families, base)

    chosen, used, table = [], set(), []
    for group in groups:
        mine = members(shortlist, group)
        matched = [c for c in mine if c['placebo']]
        taken = []
        for c in matched:
            if len(taken) < PER_GROUP and c['rec']['family'] not in used:
                used.add(c['rec']['family'])
                taken.append(c)
        chosen += taken
        (author, lang), tier, split = group
        table.append({'author': author, 'lang': lang, 'tier': tier,
                      'split': split, 'starts': len(members(tiered, group)),
                      'wording_at_one_place': len(members(fresh, group)),
                      'shortlisted': len(mine),
                      'with_placebo': len(matched), 'used': len(taken)})

    report = {
        'settings': {
            'salt': SALT, 'splits': SPLITS, 'min_words': MIN_WORDS,
            'starts': STARTS, 'shortlist': SHORTLIST, 'donors': DONORS,
            'keep': KEEP, 'gap': GAP, 'caliper': CALIPER},
        'inputs': {name: file_digest(os.path.join(raw, name)) for name in
                   ('records.csv', 'records.tsv', 'forms-index.tsv',
                    'forms.tsv')},
        'records': len(records), 'families': len(families),
        'words': sum(len(r['ids']) for r in records.values()),
        'words_not_in_index': sum(r['ids'].count(unk)
                                  for r in records.values()),
        'records_csv_missing_or_different': differ,
        'records_with_matching_written_words': len(aligned),
        'tier_cuts_log2_families': cuts, 'groups': table,
        'complete': len(chosen) == 24}

    if report['complete']:
        verify(chosen, families, words, weight, base)
        cards = make_cards(chosen, raw)
        write_packets(cards, out)
        write_key(cards, out)
        report['balance_of_ending_words'] = balance(cards, weight)
    with open(os.path.join(out, 'report.json'), 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
        f.write('\n')

    for row in table:
        print(' '.join('%s=%s' % item for item in row.items()))
    if report['complete']:
        print('48 cards written. Keep KEY.tsv and report.json from readers.')
    else:
        print('Only %d of 24 passages found. No cards written.' % len(chosen))


if __name__ == '__main__':
    main()
