"""Compare bounded copies in INBA 84 using the tests in part-one-plan.md."""
import random
import re
import sys
from collections import defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path

from census import HERE, read, save, text84


def distance(a, b):
    """Global edit distance. The low 1 charges leading insertions."""
    if len(a) > len(b):
        a, b = b, a
    if not a:
        return len(b)
    masks = defaultdict(int)
    for i, c in enumerate(a):
        masks[c] |= 1 << i
    top = 1 << (len(a) - 1)
    inc, dec, cost = -1, 0, len(a)
    for c in b:
        use = masks[c]
        x = use | dec
        d = (((use & inc) + inc) ^ inc) | use
        plus = dec | ~(d | inc)
        minus = d & inc
        if plus & top:
            cost += 1
        if minus & top:
            cost -= 1
        plus = (plus << 1) | 1
        minus <<= 1
        inc = minus | ~(x | plus)
        dec = plus & x
    return cost


def verify():
    rng = random.Random(618)
    for _ in range(120):
        a, b = [''.join(rng.choices('abce', k=rng.randrange(130))) for i in range(2)]
        row = list(range(len(b) + 1))
        for i, c in enumerate(a, 1):
            prev, row = row, [i]
            for j, d in enumerate(b, 1):
                row.append(min(row[-1]+1, prev[j]+1, prev[j-1]+(c != d)))
        assert row[-1] == distance(a, b)
    assert distance('abc', 'xxabcxx') == 4


def body(r, words):
    a, b = int(r['start']), int(r['end'])
    extra = r.get('embedded_ancillary_range')
    if extra:
        i, j = map(int, re.findall(r'\d+', extra))
        assert a <= i < j <= b
        return ''.join(words[a:i] + words[j:b])
    return ''.join(words[a:b])


def compare(left, right, texts):
    # A score below .80 can never defeat a lead of .05 at a score >= .85.
    # The length ratio bounds the similarity from above, even for insertions.
    ranks = defaultdict(list)
    for u in left:
        for v in right:
            a, b = texts[u], texts[v]
            m, n = sorted((len(a), len(b)))
            if m < 80 or 5*m < 4*n:
                continue
            s = Fraction(n-distance(a, b), n)
            if 5*s >= 4:
                ranks[u].append((s, v))
                ranks[v].append((s, u))
    best = {}
    for u, options in ranks.items():
        options.sort(reverse=True)
        s, v = options[0]
        if 20*s >= 17 and (len(options) == 1 or 20*(s-options[1][0]) >= 1):
            best[u] = v
    return {u: best[u] for u in left if u in best and best.get(best[u]) == u}, ranks


def measures(pair, mapping, pos, selection):
    rows = sorted((pos[u], pos[v]) for u, v in mapping.items())
    order = {x:i for i,x in enumerate(sorted(y for _,y in rows))}
    pairs = list(zip(rows, rows[1:]))
    return dict(pair=pair, selection=selection, bodies=len(rows),
                inversions=sum(y > z for (_,y),(_,z) in combinations(rows, 2)),
                shared_joins=sum(order[z] == order[y]+1 for (_,y),(_,z) in pairs),
                adjacent_left=sum(j == i+1 for (i,_),(j,_) in pairs),
                adjacent_right=sum(b == a+1 for a,b in zip(sorted(order),sorted(order)[1:])),
                adjacent_both=sum(j == i+1 and z == y+1 for (i,y),(j,z) in pairs))


def main(prep, out):
    verify()
    words, _ = text84(prep)
    early = read(out/'part-one-boundaries.csv')
    groups = {k: [r for r in early if r['copy_group'] == k] for k in '12'}
    groups['3'] = read(HERE/'boundaries.csv')
    info = {r['unit']:r for group in groups.values() for r in group}
    pos = {r['unit']:i for group in groups.values() for i,r in enumerate(group)}
    assert len(info) == len(pos) == 294
    texts = {u:body(r, words) for u,r in info.items()}

    def secure(u):
        r = info[u]
        return ('copy_group' not in r or (r['unit_kind'] == 'tablet_candidate'
                and r['boundary_confidence'] == r['end_boundary_confidence'] == 'A'))

    links, audit, numbers = {}, [], []
    for g,h in combinations(groups, 2):
        left, right = [[r['unit'] for r in groups[k]] for k in (g,h)]
        matches, ranks = compare(left, right, texts)
        links[g+h] = matches
        both = {**matches, **{v:u for u,v in matches.items()}}
        for u in left+right:
            r = info[u]
            v = both.get(u, '')
            row = dict(pair=g+h, unit=u, page=r['page'], letters=len(texts[u]),
                       secure=int(secure(u)), match=v, candidates80=len(ranks[u]))
            for i in (1,2):
                s,t = ranks[u][i-1] if len(ranks[u]) >= i else (None,'')
                row['candidate'+str(i)] = t
                row['score'+str(i)] = round(float(s),6) if t else ''
            audit.append(row)
            if h != '3' or u not in left:
                continue
            for field in ('marginal_number', 'header_number'):
                label = r[field]
                if not label:
                    continue
                target = info[v]['manuscript_index'] if v else ''
                status = ('uncertain' if '?' in label else 'untested' if not target else
                          'agree' if label == target else 'differ')
                numbers.append(dict(unit=u, page=r['page'], field=field, label=label,
                                    match=v, later_page=info[v]['page'] if v else '',
                                    later_number=target, result=status))
    summary = []
    triads = [(u,v,links['13'][u]) for u,v in links['12'].items()
              if u in links['13'] and links['13'][u] == links['23'].get(v)]
    for pair, mapping in links.items():
        i,j = [int(c)-1 for c in pair]
        for name, subset in [
                ('all', mapping),
                ('secure',{u:v for u,v in mapping.items() if secure(u) and secure(v)}),
                ('triangle',{t[i]:t[j] for t in triads}),
                ('secure_triangle',{t[i]:t[j] for t in triads if all(map(secure,t))})]:
            summary.append(measures(pair, subset, pos, name))
    triples = []
    previous = None
    for t in triads:
        jumps = [pos[u]-pos[v] for u,v in zip(t,previous)] if previous else ['']*3
        triples.append(dict(first=t[0], second=t[1], later=t[2], secure=int(all(map(secure,t))),
                            step1=jumps[0], step2=jumps[1], step3=jumps[2]))
        previous = t
    save(out/'part-one-triples.csv', triples)

    # Follow-up diagnostics only. Never pass the alternate cuts to compare().
    r = info['I2-086']
    a, b = int(r['start']), int(r['end'])
    assert a < 20728 < b and info['I2-087']['embedded_ancillary_range'] == '[20833,20854)'
    moved = ''.join(words[a:20728]+words[20833:20854]+words[20728:b])
    joined = texts['I2-074']+texts['I2-075']
    diagnostics = []
    for u,v,alt in [('I2-074','685',joined), ('I2-086','696',moved)]:
        for change,t in [('recorded',texts[u]), ('alternative',alt)]:
            n = max(len(t),len(texts[v]))
            cost = distance(t,texts[v])
            diagnostics.append(dict(unit=u, target=v, cut=change, letters=len(t),
                                    target_letters=len(texts[v]), distance=cost,
                                    score=round(1-cost/n,6)))
    save(out/'part-one-cuts.csv', diagnostics)
    save(out/'part-one-links.csv', audit)
    save(out/'part-one-numbers.csv', numbers)
    save(out/'part-one-order.csv', summary)


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
