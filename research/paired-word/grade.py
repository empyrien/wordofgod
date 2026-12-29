#!/usr/bin/env python3
"""Score archived pilot judgments only, using Python 3.9's standard library.

Run python3 -B grade.py to print JSON. Existing input files are never modified.
"""
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARMS = ('forward', 'reverse', 'ordinary', 'intact')
ROLES = ('pred', 'subj', 'obj')
SLOTS = ('force', 'neg', 'voice') + ROLES
FIELDS = ('id', 'verdict', 'span') + SLOTS + ('tie', 'gloss', 'known')


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def csv_rows(filename):
    with (HERE / filename).open(encoding='utf8') as f:
        return list(csv.DictReader(f))


def psv_rows(filename, width):
    result = []
    for i, line in enumerate((HERE / filename).read_text(encoding='utf8').splitlines(), 1):
        fields = [x.strip() for x in line.split('|')]
        assert len(fields) == width and fields[0] == str(i), (filename, i)
        result.append(fields)
    return result


def pos(value):
    return int(value) if re.fullmatch(r'0|[1-9][0-9]*', value) else None


def span(row):
    match = re.fullmatch(r'([1-9][0-9]*)-([1-9][0-9]*)', row['span'])
    return tuple(map(int, match.groups())) if match else (0, 0)


def bridge(row):
    match = re.fullmatch(r'([1-9][0-9]*)>([1-9][0-9]*)', row['tie'])
    return tuple(map(int, match.groups())) if match else (0, 0)


def link(row):
    match = re.fullmatch(r'(fill|add|tell|why):([1-9][0-9]*)>([1-9][0-9]*)', row['tie'])
    return (match[1], int(match[2]), int(match[3])) if match else ('', 0, 0)


def role_positions(row):
    return {pos(row[field]) for field in ROLES} - {None}


def named_opening(row):
    return role_positions(row) | set(bridge(row))


def row_faults(row, stage):
    """Check the C rows that could receive credit. No repairs or inferred numbers."""
    faults = []
    if row['verdict'] not in ('C', 'U', 'N', 'M'):
        return ['verdict']
    if row['verdict'] != 'C':
        return []
    low, high = span(row)
    if not 1 <= low <= high <= stage:
        faults.append('span')
    if row['force'] not in ('assert', 'ask', 'bid', 'wish', 'call'):
        faults.append('force')
    if row['neg'] not in ('y', 'n'):
        faults.append('neg')
    voice = pos(row['voice'])
    if voice is None or not 0 <= voice <= stage:
        faults.append('voice')
    for field in ROLES:
        value = row[field]
        place = pos(value)
        if not ((place is not None and low <= place <= high) or
                (field != 'pred' and value in ('S', 'A', 'x'))):
            faults.append(field)
    if not row['gloss'] or row['gloss'] == '-':
        faults.append('gloss')
    if stage == 16:
        left, right = bridge(row)
        if not low <= left < 9 < right <= high:
            faults.append('bridge')
    elif row['tie'] not in ('new', 'revise'):
        kind, old, new = link(row)
        if not kind or not 1 <= old <= 16 < new <= 24:
            faults.append('link')
        elif not low <= new <= high:
            faults.append('new link outside span')
    return faults


def grade_stage(a, b, votes, stage, openings=None, exact_bridge=True):
    reasons = []
    verdicts = {a['verdict'], b['verdict']}
    if 'M' in verdicts:
        return ['missing']
    if verdicts == {'N'}:
        return ['none']
    if 'N' in verdicts:
        return ['one']
    if verdicts != {'C'}:
        reasons.append('open_verdict')
    if row_faults(a, stage) or row_faults(b, stage):
        reasons.append('invalid_row')
    for field in SLOTS:
        if a[field] != b[field] or '?' in (a[field], b[field]):
            reasons.append('different_or_unsettled_' + field)
    if len(role_positions(a)) < 2 or len(role_positions(b)) < 2:
        reasons.append('fewer_than_two_roles')
    al, ah = span(a)
    bl, bh = span(b)
    if 4 * max(0, min(ah, bh) - max(al, bl) + 1) < 3 * (max(ah, bh) - min(al, bl) + 1):
        reasons.append('span_overlap')
    if votes != ('Y', 'Y'):
        reasons.append('sense_unconfirmed')
    if stage == 16:
        if exact_bridge and bridge(a) != bridge(b):
            reasons.append('different_bridge')
    else:
        if a['tie'] != b['tie'] or not link(a)[0] or not link(b)[0]:
            reasons.append('unlinked_or_different_link')
        else:
            _, old, new = link(a)
            if any(old not in named_opening(row) for row in openings):
                reasons.append('old_link_not_named_by_both_at_opening')
            if not 1 <= old <= 16 < new <= 24:
                reasons.append('link_not_to_new_word')
    return reasons


def sign_test(wins, losses):
    n = wins + losses
    return min(1, 2 * sum(comb(n, i) for i in range(min(wins, losses)+1)) / 2**n)


def check_rules():
    """Artificial numbered cases only, with no corpus content."""
    a = dict(zip(FIELDS, '1 C 1-16 assert n 0 8 11 x 8>11 text -'.split()))
    assert grade_stage(a, a, ('Y', 'Y'), 16) == []
    assert 'sense_unconfirmed' in grade_stage(a, a, ('Y', 'U'), 16)
    altered = dict(a, tie='7>11')
    assert 'different_bridge' in grade_stage(a, altered, ('Y', 'Y'), 16)
    assert grade_stage(a, altered, ('Y', 'Y'), 16, exact_bridge=False) == []
    later = dict(a, span='1-24', pred='19', tie='add:8>19')
    assert grade_stage(later, later, ('Y', 'Y'), 24, (a,a)) == []
    wrong = dict(later, tie='add:6>19')
    assert 'old_link_not_named_by_both_at_opening' in grade_stage(wrong, wrong, ('Y','Y'), 24, (a,a))
    wrong = dict(later, tie='add:8>16')
    assert row_faults(wrong, 24) == ['link']
    assert sign_test(0,0) == 1 and sign_test(6,0) == 0.03125


def main():
    check_rules()
    key = {r['card']: r for r in csv_rows('key.csv')}
    assert len(key) == 96
    items = defaultdict(dict)
    for card, r in key.items():
        assert r['arm'] not in items[r['item']]
        items[r['item']][r['arm']] = card
    assert len(items) == 24 and all(set(d) == set(ARMS) for d in items.values())
    assert all(len({key[c]['deck'] for c in d.values()}) == 4 for d in items.values())
    source_items = {r['item']: r for r in csv_rows('items.csv')}
    assert all(source_items[i]['ordinary_bb_position'] and source_items[i]['ordinary_bh_position'] for i in items)
    assert len({source_items[i]['bb_pin'] for i in items}) == len({source_items[i]['bh_pin'] for i in items}) == 24
    assert all(r['lang'] == 'ar' for r in key.values())
    for item, arms in items.items():
        row = source_items[item]
        bb = (row['bb_pin'], row['bb_position'])
        bh = (row['bh_pin'], row['bh_position'])
        ordinary = ((bb[0], row['ordinary_bb_position']), (bh[0], row['ordinary_bh_position']))
        coordinates = {
            arm: ((key[c]['left_pin'], key[c]['left_position']),
                  (key[c]['right_pin'], key[c]['right_position']))
            for arm, c in arms.items()
        }
        assert coordinates['forward'] == (bb, bh)
        assert coordinates['reverse'] == (bh, bb)
        assert coordinates['ordinary'] == ordinary
        assert coordinates['intact'] in ((bb, bb), (bh, bh))

    readings, senses, faults = {}, {}, []
    for stage, limit, label in [('open', 16, '1'), ('later', 24, '2')]:
        readers = {f'd{d}{s}': psv_rows(stage+f'/d{d}{s}.psv', 12) for d in range(1,5) for s in 'ab'}
        assert all(len(rows) == 24 for rows in readers.values())
        by_card = defaultdict(dict)
        manifest = csv_rows(stage+'/ids.csv')
        assert len(manifest) == 192
        for deck, rows in readers.items():
            chosen = [r for r in manifest if r['deck'] == deck]
            expected = sorted((c for c, v in key.items() if v['deck'] == deck[1]), key=lambda c: digest('parts/'+label+'/'+deck+'/'+c))
            assert [r['card'] for r in chosen] == expected
            assert [r['id'] for r in chosen] == list(map(str, range(1,25)))
            for r, fields in zip(chosen, rows):
                card, side = r['card'], deck[-1]
                assert side not in by_card[card] and re.fullmatch(r'[0-9a-f]{64}', r['sha256'])
                row = dict(zip(FIELDS, fields))
                assert row['id'] == r['id']
                by_card[card][side] = (row, r['sha256'])
                problems = row_faults(row, limit)
                if problems:
                    faults.append({'stage': stage, 'card': card, 'reader': deck, 'faults': problems})
        assert set(by_card) == set(key)
        assert all(set(d) == {'a','b'} and d['a'][1] == d['b'][1] for d in by_card.values())
        readings[stage] = {c: (d['a'][0], d['b'][0]) for c, d in by_card.items()}

        sorter = defaultdict(list)
        for side in ('one', 'two'):
            name = stage+side
            votes = psv_rows('sense/'+name+'.psv', 3)
            mapping = csv_rows('sense/'+name+'.csv')
            assert len(votes) == len(mapping) == 96
            assert [r['card'] for r in mapping] == sorted(key, key=lambda c: digest(name+'/'+c))
            for r, vote in zip(mapping, votes):
                assert r['id'] == vote[0]
                assert r['sequence'] == ('ab' if digest('coin/'+name+'/'+r['card'])[0] < '8' else 'ba')
                assert vote[1] in ('Y','N','U') and vote[2]
                sorter[r['card']].append(vote[1])
        senses[stage] = {c: tuple(v) for c,v in sorter.items()}

    cards = {}
    for card, r in key.items():
        opening = readings['open'][card]
        first = grade_stage(*opening, senses['open'][card], 16)
        second = grade_stage(*readings['later'][card], senses['later'][card], 24, opening)
        relaxed_first = grade_stage(*opening, senses['open'][card], 16, exact_bridge=False)
        cards[card] = {
            'deck': r['deck'], 'arm': r['arm'], 'item': r['item'],
            'opening_failures': first, 'continuation_failures': second,
            'opening_pass': not first, 'opening_if_bridges_differ': not relaxed_first,
            'continuation_pass': not second,
            'opening_C_pair': all(row['verdict'] == 'C' for row in opening),
            'continuation_C_pair': all(row['verdict'] == 'C' for row in readings['later'][card]),
            'opening_sense_pair': senses['open'][card] == ('Y', 'Y'),
            'continuation_sense_pair': senses['later'][card] == ('Y', 'Y'),
            'both': not first and not second,
            'both_if_bridges_differ': not relaxed_first and not second,
            'recognition_reported': any(row['known'] != '-' for stage in readings.values() for row in stage[card])
        }

    def summary(subset):
        fields = ('opening_C_pair', 'continuation_C_pair', 'opening_sense_pair',
                  'continuation_sense_pair', 'opening_pass', 'opening_if_bridges_differ',
                  'continuation_pass', 'both', 'both_if_bridges_differ', 'recognition_reported')
        return dict({field: sum(r[field] for r in subset) for field in fields}, n=len(subset))

    by_arm = {arm: summary([r for r in cards.values() if r['arm'] == arm]) for arm in ARMS}
    by_deck = {
        deck: {arm: summary([r for r in cards.values() if r['deck'] == deck and r['arm'] == arm])
               for arm in ARMS}
        for deck in ('1', '2', '3', '4')
    }
    comparisons = {}
    for alternative in ('reverse','ordinary'):
        paired = Counter((cards[d['forward']]['both'], cards[d[alternative]]['both']) for d in items.values())
        wins, losses = paired[True, False], paired[False,True]
        comparisons[alternative] = dict(wins=wins, losses=losses, both=paired[True,True],
                                        neither=paired[False,False], p=sign_test(wins,losses))
    source = json.loads((HERE/'result.json').read_text())
    adequate = by_arm['intact']['both'] >= source['reading']['intact_passes_needed']
    beats = all(r['wins'] > r['losses'] and r['p'] <= .05 for r in comparisons.values())
    outcome = 'cannot tell' if not adequate else 'open reserve' if beats else 'retire'
    out = dict(by_arm=by_arm, by_deck=by_deck, comparisons=comparisons,
        input_checks={'cards': len(key), 'matched_items': len(items), 'reading_rows': 384,
                      'sorter_rows': 384, 'pilot_only': True,
                      'deck_and_sort_order': 'reproduced', 'reader_manifest_hashes': 'pairwise agreement only'}, intact_required=source['reading']['intact_passes_needed'],
        decision=outcome, reserve_opened=False,
        sorter_votes={stage: dict(Counter('/'.join(v) for v in results.values())) for stage,results in senses.items()},
        readers_verdicts={stage: dict(Counter(row['verdict'] for pair in data.values() for row in pair)) for stage,data in readings.items()},
        row_faults=faults, cards=cards)
    inputs = [HERE / name for name in ('items.csv', 'key.csv', 'result.json', 'ideas.md',
                                       'stage1.txt', 'stage2.txt', 'sort.txt', 'sort.py', 'prepare_cards.py')]
    inputs += [HERE.parent / 'reading-calibration' / 'judgment.md']
    inputs += [p for stage in ('open', 'later', 'sense') for p in (HERE / stage).iterdir()
               if p.suffix in ('.csv', '.psv')]
    out['input_sha256'] = {str(p.relative_to(HERE.parent)): hashlib.sha256(p.read_bytes()).hexdigest()
                           for p in inputs}
    print(json.dumps(out, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
