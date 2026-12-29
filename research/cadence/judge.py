"""Evaluate complete paired reader files. First make masked gloss pairs, then unmask."""
from collections import Counter, defaultdict
from pathlib import Path
from hashlib import sha256
import csv
import sys
import json
import math

ROOT = Path(__file__).resolve().parent / 'evidence'


def rows(p, sep='|'):
    with p.open(encoding='utf8') as f:
        return list(csv.reader(f, delimiter=sep, quoting=csv.QUOTE_NONE))


def digest(x):
    return sha256(x.encode('utf8')).hexdigest()


def collect():
    votes = defaultdict(list)
    idx = {}
    for name, n, k, d in rows(ROOT / 'manifest.csv', ',')[1:]:
        assert (name, int(n)) not in idx
        idx[name, int(n)] = k
    for group in 'abcd':
        for side in 'xy':
            name = group + side
            for n, v in enumerate(rows(ROOT / (name + '.psv')), 1):
                assert len(v) == 7 and int(v[0]) == n, (name, n, v)
                _, q, a, b, role, gloss, prior = v
                assert q in {'C','N','U'} and set([a,b]) <= set('0123456'), (name,n,v)
                assert role in set('SOACX') and prior in set('YN') and gloss.strip(), (name,n,v)
                votes[idx.pop((name, n))].append((q, a, b, role, gloss, prior))
    assert not idx and len(votes) == 314 and all(len(x)==2 for x in votes.values())
    return votes


def steps(v):
    x, y = v
    both = x[0] == y[0] == 'C'
    linked = (both and x[1:4] == y[1:4] and x[3] != 'X' and
              '0' not in x[1:3] and x[1] != x[2])
    return both, linked


def order(votes):
    return sorted((k for k in votes if steps(votes[k])[1]), key=lambda k:digest('gloss '+k))


def make(votes, out):
    out.mkdir()
    for j in range(2):
        keys = order(votes)[::1-2*j]
        with (out / ('jury%d.tsv'%j)).open('w', encoding='utf8') as f:
            for n, k in enumerate(keys,1):
                first = j ^ (int(digest('flip '+k)[0],16)%2)
                x,y = votes[k][::1-2*first]
                print(n, x[4], y[4], file=f, sep='\t')
    print(len(keys), 'paired glosses')


def assess(votes):
    ratings = defaultdict(list)
    for j in range(2):
        keys = order(votes)[::1-2*j]
        v = rows(ROOT / ('jury%d.psv'%j))
        assert len(keys) == len(v)
        for n, (k, (num, yn)) in enumerate(zip(keys,v),1):
            assert int(num) == n and yn in set('YNU')
            ratings[k].append(yn)
    return {k: r == ['Y','Y'] for k,r in ratings.items()}


def binom(w, l):
    return sum(math.comb(w+l, k) for k in range(w,w+l+1)) / (2**(w+l))


def score(votes):
    passed = assess(votes)
    totals = defaultdict(Counter)
    groups = defaultdict(dict)
    which = defaultdict(list)
    for k, arm, pair, stage, pin, family, detail in rows(ROOT / 'KEY.tsv','\t')[1:]:
        pool = ('benchmark' if pair.startswith('INTACT|') else
                'focal' if 'focal1' in detail else 'others')
        label = 'shuffled' if 'PERM' in arm else 'straight'
        both, linked = steps(votes[k])
        final = passed.get(k,False)
        c = totals[pool+' '+label]
        c['n'] += 1
        c['both_connected'] += both
        c['either_connected'] += any(v[0]=='C' for v in votes[k])
        c['recognized'] += any(v[-1]=='Y' for v in votes[k])
        c['same_roles'] += linked
        c['final'] += final
        if final:
            which[pool+' '+label].append(k)
        groups[pool,pair][label] = final
    signs = defaultdict(Counter)
    for (pool, pair), arms in groups.items():
        a, b = arms['straight'], arms['shuffled']
        signs[pool][('straight' if a else 'shuffled') if a!=b else 'both' if a else 'neither'] += 1
    assert len(groups) == 157
    gate = signs['benchmark']['straight'] >= 9
    return dict(arms=totals, passed=which, contrasts=signs, gate=gate,
                descriptive_sign_tail={k: binom(v['straight'], v['shuffled'])
                    for k,v in signs.items() if k != 'benchmark'} if gate else None)


if __name__ == '__main__':
    votes = collect()
    if len(sys.argv) == 2:
        make(votes, Path(sys.argv[1]))
    else:
        print(json.dumps(score(votes), indent=2, sort_keys=True))
