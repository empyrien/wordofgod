#!/usr/bin/env python3
"""Lay out the 23 passages that the locked 24-passage draw did find.

    python3 -B unbalanced.py RAW OUT

amend.md explains the design. Nothing is redrawn and no setting is changed.
Every setting and every selection step comes from method.py, which must sit
beside this file. The steps are:

    1. Run method.py as it stands. Its own report goes to OUT/locked-24/.
    2. Stop unless eleven cells hold two passages and one cell holds one.
    3. Repeat the selection and compare all twelve rows of counts.
    4. Recount every matching condition on the 23 pairs of cards.
    5. Write the cards, keeping the slot numbers 1 to 24 of the locked plan.

If step 2, 3 or 4 fails, no cards are written and audit.json gives the reason.

Files written to OUT:
    locked-24/report.json                         the unfinished trial
    audit.json                                    custodian only
    KEY.tsv                                       custodian only
    reader-N-openings.txt, reader-N-endings.txt   for readers 1 to 4
"""
import json
import math
import os
import sys
from collections import Counter, defaultdict

import method as M

PLANNED = 24
FOUND = 23
# test.md: passages that differ -> how many must favor the written card
LOCKED_LINES = dict(zip(range(6, 25), [6, 7, 8, 8, 9, 10, 10, 11, 12, 12,
                                       13, 13, 14, 15, 15, 16, 17, 17, 18]))


# Arithmetic of the design

def needed(m):
    """Fewest of m that reach a two-sided 5% sign test, or None."""
    for w in range(m // 2 + 1, m + 1):
        tail = sum(math.comb(m, k) for k in range(w, m + 1))
        if 40 * tail <= 2 ** m:         # 2 * tail / 2**m <= 1/20
            return w
    return None


def home(slot):
    """Panel that reads the written card of a slot, as in the locked plan."""
    return 1 + (slot - 1) % M.PER_GROUP


def panel_alone(m):
    """Chance of reaching the line when only a lenient panel 1 is at work.

    Endings are taken to make no difference, and the m passages that panel 1
    alone accepts are a random m of the 23. Twelve have their written card
    in panel 1 and eleven have it in panel 2.
    """
    hits = sum(math.comb(12, k) * math.comb(11, m - k)
               for k in range(LOCKED_LINES[m], min(12, m) + 1))
    return hits / math.comb(FOUND, m)


def lines():
    rows = []
    for m in range(6, FOUND + 1):
        after = LOCKED_LINES[m + 1]     # a 24th passage favoring the placebo
        rows.append({'passages_that_differ': m,
                     'must_favor_written': LOCKED_LINES[m],
                     'stands_if_a_24th_went_the_other_way':
                         after if after <= m else None,
                     'chance_from_a_lenient_panel_alone':
                         round(panel_alone(m), 4)})
    return rows


def wrong_shape(used):
    """Why this design does not apply to the twelve counts, or ''."""
    if used == [M.PER_GROUP] * 12:
        return ('all 24 passages were found, so the locked trial is complete '
                'and this amendment does not apply')
    if sorted(used) != [1] + [2] * 11:
        return ('the design needs eleven cells of two and one cell of one, '
                'but the cells hold ' + ' '.join(str(n) for n in used))
    return ''


def self_check():
    """Checks that need no data."""
    assert needed(5) is None
    assert {m: needed(m) for m in LOCKED_LINES} == LOCKED_LINES
    assert wrong_shape([2] * 12) and wrong_shape([2] * 10 + [1, 1])
    assert wrong_shape([2] * 11 + [0]) and not wrong_shape([1] + [2] * 11)
    for short in range(12):             # whichever cell is short
        filled = [s for s in range(1, 25) if s != 2 * short + 2]
        assert Counter(home(s) for s in filled) == {1: 12, 2: 11}
    assert max(panel_alone(m) for m in range(6, FOUND + 1)) < 0.01


# The locked trial and its selection

def run_locked(raw, out):
    """Run method.py unaltered and return the report it writes."""
    folder = os.path.join(out, 'locked-24')
    before = sys.argv
    sys.argv = ['method.py', raw, folder]
    try:
        M.main()
    finally:
        sys.argv = before
    with open(os.path.join(folder, 'report.json'), encoding='utf-8') as f:
        return json.load(f)


def select(raw):
    """The selection in method.main(), step for step, keeping the passages."""
    words, unk, records, _ = M.load(raw)
    base = unk + 1
    aligned = M.aligned_records(raw, records)
    families = defaultdict(list)
    for rec in records.values():
        families[rec['family']].append(rec)

    used_by = Counter()
    for recs in families.values():
        used_by.update(set().union(*(set(r['ids']) for r in recs)))
    weight = {i: math.log2(n) for i, n in used_by.items()}

    pool, _ = M.draw(families, aligned, unk, weight)
    tiered = [c for c in pool if c['tier']]
    fresh = M.unrepeated(tiered, families, base)
    groups = [(cell, tier, split) for cell in M.CELLS for tier in M.TIERS
              for split in M.SPLITS]

    def members(passages, group):
        cell, tier, split = group
        return [c for c in passages if M.cell_of(c['rec']) == cell
                and c['tier'] == tier and c['rec']['split'] == split]

    shortlist = []
    for group in groups:
        mine = members(fresh, group)
        mine.sort(key=lambda c: M.pick('passage', c['rec']['pin'],
                                       c['start']))
        shortlist += mine[:M.SHORTLIST]
    for c in shortlist:
        M.propose(c, words, weight, unk)
    M.match(shortlist, families, base)

    slots, used, table, short = [], set(), [], []
    for g, group in enumerate(groups):
        mine = members(shortlist, group)
        matched = [c for c in mine if c['placebo']]
        possible = {c['rec']['family'] for c in matched}
        earlier = len(possible & used)
        taken = []
        for c in matched:
            if len(taken) < M.PER_GROUP and c['rec']['family'] not in used:
                used.add(c['rec']['family'])
                taken.append(c)
        slots += [(g * M.PER_GROUP + n, c) for n, c in enumerate(taken, 1)]
        (author, lang), tier, split = group
        table.append({'author': author, 'lang': lang, 'tier': tier,
                      'split': split, 'starts': len(members(tiered, group)),
                      'wording_at_one_place': len(members(fresh, group)),
                      'shortlisted': len(mine),
                      'with_placebo': len(matched), 'used': len(taken)})
        if len(taken) < M.PER_GROUP:
            short.append({'author': author, 'lang': lang, 'tier': tier,
                          'split': split, 'empty_slot': (g + 1) * M.PER_GROUP,
                          'passages_with_placebo': len(matched),
                          'families_with_placebo': len(possible),
                          'of_these_already_used_by_the_rare_cell': earlier})
    return {'slots': slots, 'table': table, 'short': short, 'words': words,
            'weight': weight, 'families': families, 'base': base}


def recount(s):
    """The conditions of method.verify() for 23 pairs. Returns the failures."""
    families, base = s['families'], s['base']
    chosen = [c for _, c in s['slots']]
    written = [c['w'] for c in chosen]
    placebo = [M.placebo_words(c, *c['placebo']) for c in chosen]
    both = written + placebo
    keep = {c['rec']['family'] for c in chosen}
    fours = range(M.WORDS - 3)

    at4 = M.scan(families, {M.key(w[i:i + 4], base) for w in written
                            for i in fours}, 4, base)[0]
    at3 = M.scan(families, {M.key(z[i:i + 3], base) for z in both
                            for i in M.TRIPLES}, 3, base)[0]
    _, spread, found = M.scan(families, {M.key(z[i:i + 2], base) for z in both
                                         for i in M.PAIRS}, 2, base, keep)
    band = M.band_maker(spread, found, base)

    failed = Counter()
    if len(chosen) != FOUND or len(keep) != FOUND:
        failed['23 passages from 23 families'] += 1
    for c, w, z in zip(chosen, written, placebo):
        fam, start, (a, b) = c['rec']['family'], c['start'], c['placebo']
        end = start + M.WORDS - 1
        checks = {
            'same opening, no shared ending word':
                w[:M.OPEN] == z[:M.OPEN]
                and not set(w[M.OPEN:]) & set(z[M.OPEN:]),
            'written four-word runs occur once':
                all(at4[M.key(w[i:i + 4], base)] == 1 for i in fours),
            'written runs across the joins occur once':
                all(at3[M.key(w[i:i + 3], base)] == 1 for i in M.TRIPLES),
            'placebo runs across the joins never occur':
                all(at3[M.key(z[i:i + 3], base)] == 0 for i in M.TRIPLES),
            'pairs fall in the same bands':
                [band(w[i:i + 2], fam) for i in M.PAIRS]
                == [band(z[i:i + 2], fam) for i in M.PAIRS],
            'units alike in waw, echoes and familiarity':
                all(M.similar(z[i:i + 2], w[i:i + 2], w[:M.OPEN], s['words'],
                              s['weight']) for i in (8, 10)),
            'placebo units keep their distance':
                all(j + 1 < start - M.GAP or j > end + M.GAP for j in (a, b))
                and abs(a - b) >= M.GAP}
        failed.update(name for name, ok in checks.items() if not ok)
    return failed


# The cards

def make_cards(slots, raw):
    """Cards from method.py, with panel and order set by the locked slot.

    method.make_cards() numbers the passages it is given 1, 2, 3 and so on.
    With a gap, every passage after it would change panel. Using the slot
    number leaves each card in the panel the locked plan gives it.
    """
    cards = M.make_cards([c for _, c in slots], raw)
    for d in cards:
        slot = slots[d['passage'] - 1][0]
        d['passage'] = slot
        d['panel'] = home(slot) if d['arm'] == 'written' else 3 - home(slot)
    for panel in (1, 2):
        mine = [d for d in cards if d['panel'] == panel]
        mine.sort(key=lambda d: M.pick('card', panel, d['passage']))
        for n, d in enumerate(mine, 1):
            d['card'] = panel * 100 + n
    return sorted(cards, key=lambda d: d['card'])


def margins(cards):
    """Written and placebo cards counted along each side of the design."""
    sides = [
        ('panel', lambda d: 'panel %d' % d['panel']),
        ('tier', lambda d: d['c']['tier']),
        ('author and language', lambda d: '-'.join(M.cell_of(d['c']['rec']))),
        ('split', lambda d: 'split %d' % d['c']['rec']['split']),
        ('panel and tier',
         lambda d: 'panel %d %s' % (d['panel'], d['c']['tier']))]
    rows = []
    for name, side in sides:
        count = Counter((side(d), d['arm']) for d in cards)
        for value in sorted({v for v, _ in count}):
            rows.append({'by': name, 'value': value,
                         'written': count[value, 'written'],
                         'placebo': count[value, 'placebo']})
    return rows


def main():
    if len(sys.argv) != 3:
        raise SystemExit('usage: python3 -B unbalanced.py RAW OUT')
    raw, out = sys.argv[1:]
    self_check()
    os.makedirs(out, exist_ok=True)

    here = os.path.dirname(os.path.abspath(__file__))
    digests = {}
    for name in ('test.md', 'method.py', 'amend.md', 'unbalanced.py'):
        path = os.path.join(here, name)
        digests[name] = (M.file_digest(path) if os.path.exists(path)
                         else 'not found beside this script')

    locked = run_locked(raw, out)
    used = [row['used'] for row in locked['groups']]
    audit = {'status': '', 'sha256': digests,
             'locked_trial': {'planned': PLANNED, 'found': sum(used),
                              'complete': locked['complete'],
                              'report': 'locked-24/report.json'}}

    problem = wrong_shape(used)
    if not problem:
        s = select(raw)
        audit['short_cell'] = s['short']
        if s['table'] != locked['groups']:
            problem = 'the repeated selection gives different cell counts'
        else:
            failed = recount(s)
            if failed:
                problem = 'the recount failed for ' + '; '.join(
                    '%s (%d)' % item for item in sorted(failed.items()))
    if problem:
        audit['status'] = 'cannot be analyzed: ' + problem
    else:
        cards = make_cards(s['slots'], raw)
        M.write_packets(cards, out)
        M.write_key(cards, out)
        audit['status'] = 'ready to read: 23 passages, exploratory'
        audit['card_counts'] = margins(cards)
        audit['balance_of_ending_words'] = M.balance(cards, s['weight'])
        audit['lines'] = lines()

    with open(os.path.join(out, 'audit.json'), 'w', encoding='utf-8') as f:
        json.dump(audit, f, ensure_ascii=False, indent=1)
        f.write('\n')

    print()
    print('Locked 24-passage trial: %d found, %s.' % (
        sum(used), 'complete' if locked['complete'] else 'not completed'))
    print('This design: ' + audit['status'] + '.')
    if not problem:
        print('46 cards written. Keep KEY.tsv, audit.json, locked-24 and '
              'amend.md from readers.')


if __name__ == '__main__':
    main()
