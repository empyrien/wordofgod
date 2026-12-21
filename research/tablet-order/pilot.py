"""Structural capacity, exploration partition only. No payload loaded."""

from profiles import first, groups, usage
from materials import val, save
from collections import Counter, defaultdict
from itertools import combinations
from math import gcd
import sys


def routes(D, mode):
    # Match two end slots to two beginning slots, preserving order. Require one shared spelling.
    z = defaultdict(list)
    w = {k: first(v) for k, v in D.items() if len(first(v)) >= 2}
    for k, t in w.items():
        z[tuple(map(val, t[:2]))].append(k)
    out = {}
    for k, t in w.items():
        cand = z[tuple(map(val, t[-2:]))]
        q = [
            j
            for j in cand
            if j != k and sum(a == b for a, b in zip(t[-2:], w[j][:2])) in mode
        ]
        if q:
            out[k] = q
    chains = []
    for k in out:
        t = []
        while k not in t:
            t.append(k)
            if len(out.get(k, ())) != 1:
                break
            (k,) = out[k]
        chains.append(t)
    return dict(
        links=sum(map(len, out.values())),
        origin=len(out),
        unique=sum(len(z) == 1 for z in out.values()),
        longest=max(map(len, chains), default=0),
        six=sum(len(t) >= 6 for t in chains),
    )


def frames(D, order=False, sides=(1,)):
    # Support and ambiguity, no tokens adjacent to a name run.
    frame = defaultdict(lambda: defaultdict(list))
    for k, t in D.items():
        for j, (p, a, b, q, w, n) in enumerate(t["runs"]):
            if any((a + d < 0 if d < 0 else b - 1 + d >= n) for d in sides):
                continue
            if len(w) < 2:
                continue
            for i, title in enumerate(w):
                base = (q, *w[:i], None, *w[i + 1 :])
                frame[base][val(title)].append((k, j, i))
    full = []
    unique = []
    families = []
    for f, a in frame.items():
        full.append(len(a))
        h = [x[0][0] for x in a.values() if len(x) == 1]
        uniq = [k for k in h if h.count(k) == 1]
        unique.append(len(uniq))
        if len(uniq) >= 6:
            families.append([len(f) - 1, len(uniq)])
    return dict(
        frames=len(frame),
        distinct_max=max(full, default=0),
        max_unique=max(unique, default=0),
        six=sum(n >= 6 for n in unique),
        twelve=sum(n >= 12 for n in unique),
        count=Counter(s for s, n in families),
    )


def ratios(D):
    # Equalities of ranks of two occurrences. Require increasing positions and unequal work multipliers.
    rank = defaultdict(set)
    for k, t in D.items():
        w = first(t)[:11]
        for i, j in combinations(range(len(w)), 2):
            if w[i] == w[j]:
                continue
            d = gcd(i + 1, j + 1)
            rank[(i + 1) // d, (j + 1) // d, w[i], w[j]].add((k, d))
    g = defaultdict(set)
    for key, vals in rank.items():
        if len({d for k, d in vals}) < 2:
            continue
        for (k, x), (j, y) in combinations(sorted(vals), 2):
            if k == j or x == y:
                continue
            d = gcd(x, y)
            g[k, j].add((x // d, y // d))
    links = {k: v for k, v in g.items() if len(v) == 1}
    return dict(
        matched=len(g),
        unique=len(links),
        labels=Counter(str(next(iter(v))) for v in links.values()),
        entries=len(set(k for t in links for k in t)),
    )


def main(D):
    return dict(
        usage=usage(D),
        end_links={
            "identical": routes(D, [2]),
            "one_change": routes(D, [1]),
            "either": routes(D, [1, 2]),
        },
        frames={
            str(s): frames(D, sides=s) for s in [(1,), (-1,), (-1, 1), (-2, -1, 1, 2)]
        },
        ratios=ratios(D),
    )


if __name__ == "__main__":
    inv, D = groups(sys.argv[1])
    out = main({k: v for k, v in D.items() if v["part"] == "explore"})
    print(out)
    save("pilot.json", out)
