"""Independent offline check of the two reading phases.

Run in this folder:  python3 -B check.py

Reads only the CSV files in counts/ and second-scores/ beside this script and
writes nothing. It (1) recomputes the summaries from the row-level files and
(2) prints the paired tests, control rates and conditional limits discussed in
audit.md. It never sees the quotations, positions, families or continuations,
because those are not in this folder. Exit status 1 means a summary disagreed.
"""
import csv
import sys
from collections import Counter, defaultdict
from math import comb, exp, floor, lgamma, log, log1p, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
PATHS = ('order', 'rival')
problems = []


def load(name):
    with open(HERE / name, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def title(text):
    print('\n== ' + text)


def same(label, got, want):
    if got == want:
        print('ok    ' + label)
    else:
        problems.append(label)
        print('DIFF  %s: recomputed %s, file %s' % (label, str(got)[:300], str(want)[:300]))


# ---------------------------------------------------------------- statistics

def pmf(k, n, p):
    if p <= 0.0:
        return 1.0 if k == 0 else 0.0
    if p >= 1.0:
        return 1.0 if k == n else 0.0
    return exp(lgamma(n + 1) - lgamma(k + 1) - lgamma(n - k + 1)
               + k * log(p) + (n - k) * log1p(-p))


def at_most(k, n, p):
    return min(1.0, sum(pmf(j, n, p) for j in range(k + 1)))


def solve(function, target):
    """Root of a function that decreases on [0, 1]."""
    low, high = 0.0, 1.0
    for _ in range(80):
        middle = (low + high) / 2
        if function(middle) > target:
            low = middle
        else:
            high = middle
    return (low + high) / 2


def interval(k, n, alpha=0.05):
    """Exact (Clopper-Pearson) two-sided interval."""
    low = 0.0 if k == 0 else solve(lambda p: at_most(k - 1, n, p), 1 - alpha / 2)
    high = 1.0 if k == n else solve(lambda p: at_most(k, n, p), alpha / 2)
    return low, high


def upper(k, n, alpha=0.05):
    """Exact one-sided upper limit."""
    return 1.0 if k == n else solve(lambda p: at_most(k, n, p), alpha)


def sign_test(a, b):
    n = a + b
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(comb(n, j) for j in range(min(a, b) + 1)) / 2 ** n)


def fisher(a, b, c, d):
    """Two-sided exact test for the table [[a, b], [c, d]]."""
    m, n, k = a + b, c + d, a + c
    ways = {x: comb(m, x) * comb(n, k - x) for x in range(max(0, k - n), min(m, k) + 1)}
    return sum(w for w in ways.values() if w <= ways[a]) / comb(m + n, k)


def rate(label, k, n):
    if n == 0:
        print('  %-46s no rows' % label)
        return
    low, high = interval(k, n)
    print('  %-46s %5d/%-5d %6.2f%%  (95%% %.2f-%.2f%%)'
          % (label, k, n, 100 * k / n, 100 * low, 100 * high))


def paired(label, table):
    """table is a list of (order hit, rival hit) booleans."""
    count = Counter(table)
    a, b = count[True, False], count[False, True]
    print('  %-34s order only %3d, rival only %3d, both %3d, neither %5d; sign p=%.3f'
          % (label, a, b, count[True, True], count[False, False], sign_test(a, b)))
    return a, b


# ---------------------------------------------------------------- first phase

votes = load('counts/votes.csv')
packets = load('counts/packets.csv')
reader_of = {r['packet']: r['reader'] for r in packets}

title('First phase: coverage and format')
cards, conflicts, bad = {}, 0, 0
routes = defaultdict(dict)
roles_of = defaultdict(list)
for v in votes:
    row = (v['packet'], v['vote'], v['begin'], v['end'])
    conflicts += cards.setdefault(v['card'], row) != row
    begin, end, mark = int(v['begin']), int(v['end']), v['vote']
    if mark == 'N':
        good = begin == end == 0
    elif mark in ('Y', 'U'):
        good = 1 <= begin <= 5 and end == 12
    else:
        good = mark == 'E' and begin >= 1 and end < 12 and end - begin >= 7
    bad += not good
    bad += v['arm'] in routes[v['route']]
    routes[v['route']][v['arm']] = v
    roles_of[v['card']].append((v['route'], v['arm']))
same('one vote and packet per card', conflicts, 0)
same('valid marks, spans and unique roles', bad, 0)
same('packets present', len(packets), 128)
by_packet = defaultdict(Counter)
for packet, mark, _, _ in cards.values():
    by_packet[packet][mark] += 1
same('packets.csv sizes and marks',
     {p: (sum(c.values()), c['Y'], c['U'], c['E'], c['N']) for p, c in by_packet.items()},
     {r['packet']: tuple(int(r[k]) for k in ('n', 'Y', 'U', 'E', 'N')) for r in packets})
both_arms = [r for r in routes if all(a in routes[r] for a in PATHS)]
same('every route has both arms', len(both_arms), len(routes))
print('  routes %d, roles %d, distinct cards %d, readers by packet %s'
      % (len(routes), len(votes), len(cards), dict(Counter(reader_of.values()))))

title('First phase: summaries recomputed')
names = ('n', 'Y', 'U', 'E', 'N', 'fullY', 'reaches')
panel = defaultdict(Counter)
for v in votes:
    for p in ('all', 'reader ' + reader_of[v['packet']]):
        c = panel[p, v['arm']]
        c['n'] += 1
        c[v['vote']] += 1
        c['fullY'] += v['vote'] == 'Y' and v['begin'] == '1'
        c['reaches'] += v['vote'] in ('Y', 'U')
roles = {(r['panel'], r['arm']): tuple(int(r[k]) for k in names)
         for r in load('counts/roles.csv')}
same('roles.csv, all and reader panels',
     {k: tuple(c[n] for n in names) for k, c in panel.items()},
     {k: t for k, t in roles.items() if k[0] == 'all' or k[0].startswith('reader ')})
for kind in ('language ', 'source ', 'reader '):
    total = {}
    for (p, arm), t in roles.items():
        if p.startswith(kind):
            total[arm] = tuple(x + y for x, y in zip(total.get(arm, (0,) * len(names)), t))
    same('roles.csv, ' + kind + 'panels add to all', total,
         {arm: t for (p, arm), t in roles.items() if p == 'all'})
mark = {r: tuple(routes[r][a]['vote'] for a in PATHS) for r in both_arms}
same('pairs.csv', dict(Counter(mark.values())),
     {(r['order'], r['rival']): int(r['n']) for r in load('counts/pairs.csv')})
selected = {r for r, m in mark.items() if set(m) & {'Y', 'U'}}
same('possible.csv', {(r,) + mark[r] for r in selected},
     {(r['route'], r['order'], r['rival']) for r in load('counts/possible.csv')})

title('Duplicated cards')
shared = {c: r for c, r in roles_of.items() if len(r) > 1}
print('  cards in several roles %d, extra roles %d'
      % (len(shared), sum(len(r) - 1 for r in shared.values())))
print('  role combinations %s'
      % dict(Counter(' + '.join(sorted(a for _, a in r)) for r in shared.values())))
print('  routes whose two arms are the same card %d'
      % sum(routes[r]['order']['card'] == routes[r]['rival']['card'] for r in both_arms))
flag_rows = [v for v in votes if v['arm'] in PATHS and v['vote'] in ('Y', 'U')]
print('  flagged path roles %d on %d cards, of which shared %d'
      % (len(flag_rows), len({v['card'] for v in flag_rows}),
         len({v['card'] for v in flag_rows} & set(shared))))

# ---------------------------------------------------------------- second phase

judged = load('second-scores/judgments.csv')
title('Second phase: summaries recomputed')
stats = defaultdict(Counter)
second = defaultdict(dict)
panel_of = {}
for r in judged:
    a, b = r['vote1'], r['vote2']
    c = stats[r['panel'], r['arm']]
    c['n'] += 1
    c['both_y'] += a == b == 'Y'
    c['both_positive'] += 'N' not in (a, b)
    c['any_y'] += 'Y' in (a, b)
    c['any_positive'] += (a, b) != ('N', 'N')
    second[r['route']][r['arm']] = a + b
    panel_of[r['route']] = r['panel']
keys = ('n', 'both_y', 'both_positive', 'any_y', 'any_positive')
same('tally.csv', {k: tuple(c[n] for n in keys) for k, c in stats.items()},
     {(r['panel'], r['arm']): tuple(int(r[n]) for n in keys)
      for r in load('second-scores/tally.csv')})
same('clear column equals Y from both', sum(int(r['clear']) for r in judged),
     sum(r['vote1'] == r['vote2'] == 'Y' for r in judged))
rebuilt = {}
for route, m in second.items():
    if panel_of[route] == 'calibration':
        continue
    why = set()
    for arm in PATHS:
        if m[arm] == 'YY':
            why.add('clear')
        if 'N' not in m[arm]:
            why.add('both_at_least_U')
        if 'Y' in m[arm]:
            why.add('any_Y')
    if 'Y' in mark[route]:
        why.add('initial_Y')
    rebuilt[route] = (m['order'], m['rival'], ' '.join(sorted(why)))
same('pairs.csv (second phase)', rebuilt,
     {r['route']: (r['order'], r['rival'], r['basis']) for r in load('second-scores/pairs.csv')})
screen = {r for r, p in panel_of.items() if p == 'screen'}
neither = {r for r, p in panel_of.items() if p == 'neither'}
same('every selected pair was reread', screen, selected)
same('unselected sample had no first-phase flag', neither & selected, set())
calibration = {r for r, p in panel_of.items() if p == 'calibration'}
same('calibration avoids earlier control sites',
     sum('prose' in routes.get(r, {}) for r in calibration), 0)
print('  pairs sent on by any rule %d' % sum(bool(t[2]) for t in rebuilt.values()))

# ---------------------------------------------------------------- comparisons

title('Paired comparisons (site as unit; families are NOT available here)')


def reach(route):
    return tuple(m in ('Y', 'U') for m in mark[route])


a, b = paired('first phase, Y or U', [reach(r) for r in both_arms])
paired('  same reader label on both arms',
       [reach(r) for r in both_arms
        if len({reader_of[routes[r][x]['packet']] for x in PATHS}) == 1])
rules = (('second phase, Y and Y', lambda m: m == 'YY'),
         ('second phase, both at least U', lambda m: 'N' not in m),
         ('second phase, any Y', lambda m: 'Y' in m),
         ('second phase, any Y or U', lambda m: m != 'NN'))
for label, rule in rules:
    paired(label, [tuple(rule(second[r][x]) for x in PATHS) for r in sorted(screen)])
print('  These rows are nested views of the same readings, not separate confirmations.')
total = len(both_arms)
spread = sqrt(a + b - (a - b) ** 2 / total)
print('  Net first-phase flags, order minus rival, %+d of %d. Approximate 95%% range if'
      % (a - b, total))
print('  clustering inflates the variance by an ASSUMED factor:')
for inflation in (1, 2, 5, 10):
    half = 1.96 * spread * sqrt(inflation)
    print('    factor %2d: %+.1f to %+.1f' % (inflation, a - b - half, a - b + half))

title('Concentration of flags in reading sessions (post hoc)')
where = Counter(v['packet'] for v in flag_rows)
busy = [p for p, _ in where.most_common(3)]
print('  most flagged packets %s' % where.most_common(6))
print('  packets with no flagged path %d of %d' % (len(packets) - len(where), len(packets)))
for label, inside in (('three packets', True), ('the others', False)):
    rows = [v for v in flag_rows if (v['packet'] in busy) == inside]
    rate('reread both at least U, ' + label,
         sum('N' not in second[v['route']][v['arm']] for v in rows), len(rows))
paired('  pairs not touching those three',
       [reach(r) for r in both_arms
        if not {routes[r][x]['packet'] for x in PATHS} & set(busy)])

# ---------------------------------------------------------------- controls

title('Controls and reader labels')
for arm in ('prose', 'tail', 'mixed') + PATHS:
    for p in ('all', 'reader claude', 'reader sol'):
        t = roles[p, arm]
        rate('first phase, %s, %s, Y or U' % (arm, p), t[6], t[0])
c, s = roles['reader claude', 'tail'], roles['reader sol', 'tail']
print('  intact ending, claude against sol, Fisher p=%.2g'
      % fisher(c[6], c[0] - c[6], s[6], s[0] - s[6]))
starts = Counter(int(v['begin']) for v in votes if v['arm'] == 'tail' and v['vote'] in ('Y', 'U'))
print('  accepted intact endings by claimed first word %s (words 1-4 are from the mixed text)'
      % dict(sorted(starts.items())))
for arm in ('prose', 'tail', 'mixed'):
    t = stats['calibration', arm]
    rate('second phase, %s, Y and Y' % arm, t['both_y'], t['n'])
    rate('second phase, %s, both at least U' % arm, t['both_positive'], t['n'])
slot = defaultdict(Counter)
for r in judged:
    kind = r['arm'] if r['panel'] in ('calibration', 'screen') else r['panel']
    slot[kind, r['reader1']][r['vote1']] += 1
    slot[kind, r['reader2']][r['vote2']] += 1
for key, c in sorted(slot.items()):
    print('  %-14s %-10s Y %2d U %2d N %2d' % (key + (c['Y'], c['U'], c['N'])))
agree = Counter((r['vote1'] != 'N', r['vote2'] != 'N')
                for r in judged if r['panel'] == 'screen' and r['arm'] in PATHS)
n = sum(agree.values())
one = (agree[True, True] + agree[True, False]) / n
two = (agree[True, True] + agree[False, True]) / n
chance = one * two + (1 - one) * (1 - two)
print('  selected paths: both positive %d, first only %d, sol only %d, neither %d, kappa %.2f'
      % (agree[True, True], agree[True, False], agree[False, True], agree[False, False],
         ((agree[True, True] + agree[False, False]) / n - chance) / (1 - chance)))

# ---------------------------------------------------------------- limits

title('Rereading of paths the first phase did not flag')
for label, group in (('random unselected sites', neither),
                     ('all unflagged arms that were reread',
                      {r for r in second if panel_of[r] != 'calibration'})):
    for arm in PATHS:
        rows = [second[r][arm] for r in group if routes[r][arm]['vote'] not in ('Y', 'U')]
        yes = sum('N' not in m for m in rows)
        clear = sum(m == 'YY' for m in rows)
        print('  %s, %s: n=%d, both at least U %d (one-sided 95%% limit %.1f%%), YY %d (%.1f%%)'
              % (label, arm, len(rows), yes, 100 * upper(yes, len(rows)),
                 clear, 100 * upper(clear, len(rows))))
print('  Only the first group was drawn without regard to a flag on the partner.')

title('What zero clear originals can limit')
zero = sum(second[r]['order'] == 'YY' for r in screen)
same('clear originals', zero, 0)
print('  readable share x mean pipeline sensitivity <= %.4f%% (one-sided 95%%, independent sites)'
      % (100 * upper(0, total)))


def most_missed(sensitivity):
    """Largest number of readable openings with at least 5% chance of no detection."""
    if sensitivity <= 0:
        return total
    if sensitivity >= 1:
        return 0
    return min(total, floor(log(0.05) / log1p(-sensitivity)))


one_k, one_n = roles['all', 'tail'][6], roles['all', 'tail'][0]
two_k, two_n = stats['calibration', 'tail']['both_y'], stats['calibration', 'tail']['n']
p, q = one_k / one_n, two_k / two_n
worst = max(0.0, interval(one_k, one_n)[0] + interval(two_k, two_n)[0] - 1)
print('  Intact ordinary endings: phase rates %.3f and %.3f; joint rate between %.3f and %.3f;'
      % (p, q, max(0.0, p + q - 1), min(p, q)))
print('  lower interval ends with least favourable overlap %.3f' % worst)
print('  Conditional table. Sensitivity s is ASSUMED, not estimated for unfamiliar language:')
for label, value in (('ordinary, central', p * q), ('ordinary, pessimistic', worst),
                     ('', 0.25), ('', 0.10), ('', 0.05), ('', 0.01), ('', 0.001), ('', 0.0003)):
    print('    s=%.4f  up to %4d of %d readable originals compatible with none found  %s'
          % (value, most_missed(value), total, label))

print()
if problems:
    print('%d disagreement(s): %s' % (len(problems), '; '.join(problems)))
    sys.exit(1)
print('All recomputed summaries agree with the files.')
