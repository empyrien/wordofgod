"""Dependence checks for the five-join comparison.

python3 -B audit.py RAW OUT

Reads only table.csv and result.json beside this file. RAW is accepted because
the runner supplies it, and is never opened. Writes OUT/audit.json and
OUT/texts.csv. Nothing here judges language or looks for a message.
"""
import csv
import hashlib
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARMS = ['intact', 'exchanged']
ORDERS = ['1234', '2413', '4321', '3142']
OTHER = ORDERS[1:]
SALT, DECK = 'five/2026/', 12   # copied from five.py
LEVEL = 0.05


def load():
    with (HERE / 'table.csv').open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    texts = {}
    for r in rows:
        fixed = {'pair': int(r['pair']), 'arm': r['arm'],
                 'split': r['split'], 'profile': r['profile']}
        t = texts.setdefault(r['id'], dict(fixed, id=r['id'], links={}, whole={}))
        assert all(t[k] == v for k, v in fixed.items()), r['id']
        o = r['order']
        assert o in ORDERS and o not in t['links'], (r['id'], o)
        t['links'][o], t['whole'][o] = int(r['local_yes']), int(r['whole_yes'])
        assert 0 <= t['links'][o] <= 3 and t['whole'][o] in (0, 1)
        if o == '1234':
            t.update(full=int(r['full_yes']), meaning=r['consistency'],
                     passes=int(r['passes']))
    assert len(rows) == 192 and len(texts) == 48
    for t in texts.values():
        assert set(t['links']) == set(ORDERS), t['id']
        block, kind, _ = t['id'].split('/')
        assert kind == {'intact': 'written', 'exchanged': 'exchanged'}[t['arm']]
        assert block.startswith(t['split'] + '-')
        assert bool(t['meaning']) == bool(t['whole']['1234'] and t['full'])
        assert t['passes'] == int(t['meaning'] == 'YY')
    assert len({k.split('/')[0] for k in texts}) == 48, 'a block is reused'
    return texts


def pair_up(texts):
    found = defaultdict(dict)
    for t in texts.values():
        assert t['arm'] not in found[t['pair']]
        found[t['pair']][t['arm']] = t
    assert sorted(found) == list(range(1, 25))
    for p in found.values():
        assert set(p) == set(ARMS)
        assert all(p['intact'][c] == p['exchanged'][c] for c in ('split', 'profile'))
    return [found[i] for i in sorted(found)]


def sign(w, l):
    tail = sum(math.comb(w + l, x) for x in range(min(w, l) + 1))
    return min(1.0, 2 * tail / 2 ** (w + l))


def opening(t):
    return t['whole']['1234']


def full(t):
    return t['full']


def final(t):
    return t['passes']


def compare(pairs, got):
    c = Counter((got(p['intact']), got(p['exchanged'])) for p in pairs)
    return {'intact': c[1, 0] + c[1, 1], 'exchanged': c[0, 1] + c[1, 1],
            'both': c[1, 1], 'neither': c[0, 0], 'sign_p': sign(c[1, 0], c[0, 1])}


def rebuild(texts, pairs):
    """The contents of result.json, counted again from table.csv."""
    table = defaultdict(Counter)
    for t in texts.values():
        for o in ORDERS:
            group = t['arm'] + ('/written' if o == '1234' else '/different')
            table[group]['%dlinks/%d' % (t['links'][o], t['whole'][o])] += 1
    sources = Counter(p['intact']['split'] for p in pairs)
    return {
        'five_joins': compare(pairs, final),
        'all_zero': compare([p for p in pairs if p['intact']['profile'] == '00000'], final),
        'breakdown': {s: compare([p for p in pairs if p['intact']['split'] == s], final)
                      for s in sources},
        'orders': {o: compare(pairs, lambda t, o=o: t['whole'][o]) for o in ORDERS},
        'link_table': {k: dict(v) for k, v in table.items()},
        'consistency': dict(Counter(t['meaning'] for t in texts.values() if t['meaning'])),
        'pairs_by_source': dict(sources),
        'profiles': dict(Counter(p['intact']['profile'] for p in pairs))}


# How much dependence would matter?

def shared_tilt(n, rho):
    """Chance of n-0 or 0-n when all n pairs share one symmetric Beta tilt.

    rho is the correlation between the directions of any two pairs.
    """
    if rho == 0:
        return 2.0 ** (1 - n)
    a = (1 / rho - 1) / 2
    p = 1.0
    for i in range(1, n):
        p *= (a + i) / (2 * a + i)
    return p


def worst_case(n, rho):
    """Largest chance of n-0 or 0-n for fair directions with mean correlation rho.

    From E(S^2) = n + n(n-1)rho, with S^2 at least 1 for odd n and 0 for even n.
    """
    p = (1 + n * rho) / (n + 1) if n % 2 else (1 + (n - 1) * rho) / n
    return min(1.0, p)


def tilt_needed(n, level):
    lo, hi = 0.0, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if shared_tilt(n, mid) <= level:
            lo = mid
        else:
            hi = mid
    return lo


def first(values, test):
    return next((k for k in values if test(k)), None)


def zero_upper(n):
    """One-sided 95% upper limit for a rate after 0 of n independent texts."""
    return 1 - 0.05 ** (1 / n)


def collapse(pairs, label):
    """Let every group of pairs count once, as if its members moved together."""
    net = Counter()
    for p in pairs:
        d = final(p['intact']) - final(p['exchanged'])
        if d:
            net[label(p)] += d
    up, down = sum(v > 0 for v in net.values()), sum(v < 0 for v in net.values())
    return {'groups_up': up, 'groups_down': down, 'sign_p': sign(up, down)}


# Decks, rebuilt from the sort rule in five.py

def decks(texts, kind, tag):
    def rank(k):
        return hashlib.sha256((SALT + kind + '/' + tag + '/' + k).encode()).hexdigest()
    return {k: 'd%d%s' % (i // DECK + 1, tag)
            for i, k in enumerate(sorted(texts, key=rank))}


def by_deck(texts, pairs, place, got):
    """Marks here are the joint two-reader marks. Single votes are not supplied."""
    table = defaultdict(Counter)
    for k, t in texts.items():
        table[place[k]][t['arm']] += 1
        table[place[k]][t['arm'] + '_yes'] += got(t)
    up = down = 0
    for c in table.values():
        if c['intact'] and c['exchanged']:
            gap = c['intact_yes'] * c['exchanged'] - c['exchanged_yes'] * c['intact']
            up += gap > 0
            down += gap < 0
    together = sum(place[p['intact']['id']] == place[p['exchanged']['id']] for p in pairs)
    return {'decks': {d: dict(c) for d, c in sorted(table.items())},
            'pairs_in_one_deck': together, 'decks_up': up, 'decks_down': down,
            'sign_p': sign(up, down)}


# Local links against whole passages

def spread(texts, given, shown):
    """How often `shown` holds among the orders of a text that meet `given`.

    Each text counts once. low and high contain the result for every possible
    weighting of the orders within a text.
    """
    out = Counter()
    even = 0.0
    for t in texts:
        got = [int(shown(t, o)) for o in ORDERS if given(t, o)]
        if got:
            out.update(rows=len(got), rows_shown=sum(got), texts=1,
                       texts_low=min(got), texts_high=max(got))
            even += sum(got) / len(got)
    d = {k: out[k] for k in ('rows', 'rows_shown', 'texts', 'texts_low', 'texts_high')}
    n = d['texts']
    d.update(low=d['texts_low'] / n if n else None,
             equal_weights=even / n if n else None,
             high=d['texts_high'] / n if n else None)
    return d


def local(texts, arm):
    chosen = [t for t in texts.values() if t['arm'] == arm]

    def linked(t, o):
        return t['links'][o] == 3

    def whole(t, o):
        return t['whole'][o] == 1

    return {
        'whole_given_three_links': spread(chosen, linked, whole),
        'missing_link_given_whole': spread(chosen, whole, lambda t, o: not linked(t, o)),
        'disagreement': spread(chosen, lambda t, o: True,
                               lambda t, o: linked(t, o) != whole(t, o)),
        'links_approved_1234': sum(t['links']['1234'] for t in chosen),
        'links_judged_1234': 3 * len(chosen),
        'links_approved_other': sum(t['links'][o] for t in chosen for o in OTHER),
        'links_judged_other': 9 * len(chosen),
        'fewest_links_approved_in_a_text': min(sum(t['links'].values()) for t in chosen),
        'whole_other_orders': sum(t['whole'][o] for t in chosen for o in OTHER),
        'texts_whole_in_some_other_order': sum(any(t['whole'][o] for o in OTHER) for t in chosen),
        'texts_whole_in_all_four': sum(all(t['whole'].values()) for t in chosen)}


def link_gap(p):
    return p['intact']['links']['1234'] - p['exchanged']['links']['1234']


def beyond_links(pairs, got):
    wins = [p for p in pairs if got(p['intact']) > got(p['exchanged'])]
    low = sum(link_gap(p) <= 0 for p in wins)
    return {'low': low, 'high': len(wins), 'losses': sum(
        got(p['intact']) < got(p['exchanged']) for p in pairs)}


def main(out):
    texts = load()
    pairs = pair_up(texts)
    mine = rebuild(texts, pairs)
    reported = json.loads((HERE / 'result.json').read_text(encoding='utf-8'))
    differs = [k for k in sorted(set(mine) | set(reported)) if mine.get(k) != reported.get(k)]

    end = mine['five_joins']
    w, l, ties = end['intact'], end['exchanged'], end['neither']
    assert (w, l, end['both']) == (15, 0, 0), 'these diagnostics are written for 15-0'

    place = {(kind, tag): decks(texts, kind, tag)
             for kind in ('read', 'continue', 'link') for tag in 'ab'}
    labels = {'pair': lambda p: p['intact']['pair'],
              'profile': lambda p: p['intact']['profile'],
              'source': lambda p: p['intact']['split'],
              'language': lambda p: p['intact']['split'].split('-')[1]}
    for kind, tag in place:
        if kind != 'link':
            labels['intact_deck_' + kind + '_' + tag] = (
                lambda p, d=place[kind, tag]: d[p['intact']['id']])

    gaps = Counter('more' if link_gap(p) > 0 else 'fewer' if link_gap(p) < 0 else 'same'
                   for p in pairs)
    result = {
        'result_json_differs_at': differs,
        'stages': {'opening': compare(pairs, opening), 'full': compare(pairs, full),
                   'both': compare(pairs, lambda t: opening(t) * full(t)), 'final': end},
        'meaning_check_received': dict(Counter(
            t['arm'] for t in texts.values() if t['meaning'])),
        'dependence': {
            'fewest_independent_units_for_level': first(range(1, w + 1),
                                                        lambda m: sign(m, 0) <= LEVEL),
            'shared_tilt': {str(round(r, 3)): shared_tilt(w, r)
                            for r in (0, .05, .1, .2, 1 / 3)},
            'worst_case': {str(round(r, 3)): worst_case(w, r)
                           for r in (0, .05, .1, .2, 1 / 3)},
            'shared_tilt_correlation_reaching_level': tilt_needed(w, LEVEL),
            'groups_moving_together': {k: collapse(pairs, f) for k, f in labels.items()}},
        'changed_marks': {
            'reversals_above_level': first(range(w + 1), lambda k: sign(w - k, k) > LEVEL),
            'reversals_losing_majority': first(range(w + 1), lambda k: k > w - k),
            'lost_wins_above_level': first(range(w + 1), lambda k: sign(w - k, 0) > LEVEL),
            'new_exchanged_passes_above_level': first(range(ties + 1),
                                                      lambda k: sign(w, k) > LEVEL),
            'ties_available': ties},
        'zero_passes_upper_limit': {str(n): zero_upper(n) for n in (24, 7, 4)},
        'decks': {kind + '_' + tag: by_deck(texts, pairs, place[kind, tag],
                                            opening if kind == 'read' else full)
                  for kind, tag in place if kind != 'link'},
        'local': {arm: local(texts, arm) for arm in ARMS},
        'pairs_by_link_gap': dict(gaps),
        'wins_beyond_link_count': {'opening': beyond_links(pairs, opening),
                                   'final': beyond_links(pairs, final)}}

    # Every count in referee.md was made by hand. Test each one here.
    a, b = result['local']['intact'], result['local']['exchanged']
    dep, marks = result['dependence'], result['changed_marks']

    def five(d):
        return [d[k] for k in ('rows', 'rows_shown', 'texts', 'texts_low', 'texts_high')]

    quoted = [
        ('intact passes by stage', [20, 22, 20, 15],
         [result['stages'][s]['intact'] for s in ('opening', 'full', 'both', 'final')]),
        ('exchanged passes by stage', [0, 0, 0, 0],
         [result['stages'][s]['exchanged'] for s in ('opening', 'full', 'both', 'final')]),
        ('meaning check', {'intact': 20}, result['meaning_check_received']),
        ('intact links', [59, 72, 116, 216],
         [a[k + s] for s in ('_1234', '_other') for k in ('links_approved', 'links_judged')]),
        ('exchanged links', [25, 72, 99, 216],
         [b[k + s] for s in ('_1234', '_other') for k in ('links_approved', 'links_judged')]),
        ('fewest links in an exchanged text', 2, b['fewest_links_approved_in_a_text']),
        ('pairs by link gap', {'more': 17, 'same': 6, 'fewer': 1}, dict(gaps)),
        ('wins beyond link count', [5, 20, 3, 15],
         [result['wins_beyond_link_count'][s][k]
          for s in ('opening', 'final') for k in ('low', 'high')]),
        ('whole given links, intact', [30, 22, 17, 9, 13], five(a['whole_given_three_links'])),
        ('whole given links, exchanged', [9, 0, 7, 0, 0], five(b['whole_given_three_links'])),
        ('missing link given whole', [36, 14, 20, 7, 10], five(a['missing_link_given_whole'])),
        ('other orders', [16, 9, 3],
         [a[k] for k in ('whole_other_orders', 'texts_whole_in_some_other_order',
                         'texts_whole_in_all_four')]),
        ('units needed', 6, dep['fewest_independent_units_for_level']),
        ('shared tilt', 0.22, round(dep['shared_tilt_correlation_reaching_level'], 2)),
        ('groups', [11, 4, 2], [dep['groups_moving_together'][k]['groups_up']
                                for k in ('profile', 'source', 'language')]),
        ('changed marks', [4, 8, 10, 6, 9], list(marks.values()))]
    result['hand_counts_differ_at'] = [
        {'name': n, 'quoted': q, 'computed': c} for n, q, c in quoted if q != c]

    out.mkdir(parents=True, exist_ok=True)
    with (out / 'audit.json').open('x', encoding='utf-8') as f:
        f.write(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
    with (out / 'texts.csv').open('x', encoding='utf-8', newline='') as f:
        table = csv.writer(f, lineterminator='\n')
        table.writerow(['pair', 'id', 'arm', 'split', 'profile', 'links_1234', 'links_other',
                        'whole_1234', 'whole_other', 'full', 'meaning', 'passes']
                       + [kind + '_' + tag for kind, tag in place])
        for p in pairs:
            for arm in ARMS:
                t = p[arm]
                table.writerow([t['pair'], t['id'], arm, t['split'], t['profile'],
                                t['links']['1234'], sum(t['links'][o] for o in OTHER),
                                t['whole']['1234'], sum(t['whole'][o] for o in OTHER),
                                t['full'], t['meaning'], t['passes']]
                               + [place[k][t['id']] for k in place])

    print('result.json differs at:', differs or 'nothing')
    print('hand counts differ at:', result['hand_counts_differ_at'] or 'nothing')
    for name, g in dep['groups_moving_together'].items():
        print('grouped by', name, g)
    for name, d in result['decks'].items():
        print('decks', name, d['decks_up'], 'up', d['decks_down'], 'down',
              'pairs in one deck', d['pairs_in_one_deck'])


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('usage: python3 -B audit.py RAW OUT')
    main(Path(sys.argv[2]))
