"""Null comparisons for the verbal and half-difference filters, including competing verbal rules."""

from collections import Counter, defaultdict
from itertools import permutations, product, combinations
from pathlib import Path
import sys, json
import numpy as np
from balance_no_input import extract
from circle_text import joined, quran
from paired import C1, C2
from positions import val
from next_prayers import ref
from number_lookup import write
from measure_random import vector, TRIALS, SEED, fixed_sources
from balance_random import draw, split
from partners import alpha

FOCAL = (C1, C2)
TYPES = ["simple", "simple_flex", "uthmani", "uthmani_flex"]


def primary(x, y):
    return x != y and len(x) == len(y) == 4 and x[2] == y[2]


def endings(q):
    bank = extract(q)
    for cut in (False, True):
        for n, pool in bank.items():
            d = defaultdict(dict)
            for t, rr in pool.items():
                w = t.split()
                if len(w) != 4:
                    continue
                places = [p for p in rr if (cut or not p[3]) and p[2] == len(q[p[0]])]
                if places:
                    d[w[2]][t] = places[0]
            yield (
                cut,
                n,
                {(s, t): (g[s], g[t]) for g in d.values() for s, t in permutations(g, 2)},
            )


def alternate(sources):
    out = {}
    for n, sets in sorted(sources.items()):
        hits = defaultdict(lambda: defaultdict(list))
        for label in TYPES:
            for (s, t), pos in sets[label].items():
                gap = val(joined(t)) - val(joined(s))
                w = s.split()
                for j in (1, 2, 3):
                    p = val("".join(w[:j]))
                    if gap != 0 and gap % p == 0 and abs(gap // p) <= 3:
                        hits[(j, gap // p)][label].append((s, t))
        a = []
        for j, m in product([1, 2, 3], [-3, -2, -1, 1, 2, 3]):
            rows = [hits[j, m][k] for k in TYPES]
            stable = len(rows[0]) == 1 and all(r == rows[0] for r in rows)
            unique = rows[0][0] if len(rows[0]) == 1 else None
            a.append(
                dict(
                    cut=j,
                    multiplier=m,
                    sizes=list(map(len, rows)),
                    across_all=stable,
                    simple_unique=sets[TYPES[0]][unique] if unique else None,
                    original=unique == FOCAL,
                )
            )
        out[n] = a
    return out


def competition(s, t):
    x, y = s.split(), t.split()
    z = {}
    for i, (u, v) in enumerate(zip(x, y), 1):
        z[str(i) + "_length"] = len(u) == len(v)
        z[str(i) + "_first"] = u[0] == v[0]
        z[str(i) + "_last"] = u[-1] == v[-1]
        z[str(i) + "_word"] = u == v
    a, b = sum(map(len, x[:2])), sum(map(len, y[:2]))
    z["same_width"] = a == b
    z["center"] = a == b == 9
    z["waw"] = x[2][0] == "و"
    z["article"] = x[3].startswith("ال") and y[3].startswith("ال")
    z["third_reappears"] = x[2].startswith("و") and x[2][1:] == y[0]
    z["third_precedes"] = x[2].startswith("و") and x[2][1:] == x[0]
    return z


def verbal(group):
    tests = [k for k, b in competition(*FOCAL).items() if b and not k.startswith("3_")]
    answers = {k: set() for k in tests}
    for key in group:
        f = competition(*key)
        for k in tests:
            if f[k]:
                answers[k].add(key)
    sizes = {k: len(g) for k, g in answers.items()}
    out = {}
    for lab, focal in (("ordered", FOCAL), ("unordered", FOCAL)):
        for length in range(1, len(tests) + 1):
            winning = []
            for subset in combinations(tests, length):
                good = set.intersection(*(answers[k] for k in subset))
                if lab == "unordered":
                    good.discard(focal[::-1])
                if good == {focal}:
                    winning.append(subset)
            if winning:
                out[lab] = winning
                break
        out.setdefault(lab, [])
    return dict(tests=sizes, shortest=out)


def simulate(sets):
    names = sorted(set().union(*[set(g) for g in sets.values()]))
    idx = {k: i for i, k in enumerate(names)}
    use = np.zeros((len(names), 4), np.int8)
    for j, label in enumerate(TYPES):
        use[[idx[p] for p in sets[label]], j] = 1
    keep = [np.nonzero(a)[0] for a in use.T]
    intersection = np.flatnonzero(use.min(axis=1))
    v = np.array(
        [
            vector(joined(b)) - vector(joined(a)) - 2 * vector("".join(a.split()[:2]))
            for a, b in names
        ],
        dtype=np.int32,
    ).T.copy()
    first = idx[FOCAL]
    weight = np.array([val(x) for x in alpha], dtype=np.int32)
    assert np.max(np.sum(np.abs(v), axis=0)) * 1000 < 2**24
    assert ((weight @ v) == 0).nonzero()[0].tolist() == [first]
    # Exact integer values under 2^24, with every possible intermediate sum below the same bound.
    fast = v.astype(np.float32)
    result = {}
    for policy in ["all", "within_magnitude", "common_held"]:
        w = draw(policy)
        key = {}
        dist = Counter()
        joint = Counter()
        for j in range(0, len(w), 256):
            r = w[j : j + 256]
            hit = (r.astype(np.float32) @ fast) == 0
            if j == 0:
                assert np.array_equal(hit[:9], r[:9] @ v == 0)
            counts = hit[:, keep[0]].sum(axis=1)
            dist.update(map(int, counts))
            one = counts == 1
            joint["focal_meets"] += int(hit[:, first].sum())
            joint["sole_focal"] += int((one & hit[:, first]).sum())
            # Same unique answer across all four iff the union contains
            # a single hit and that hit is in the intersection.
            union_one = hit.sum(axis=1) == 1
            joint["same_unique_all"] += int((union_one & hit[:, intersection].any(axis=1)).sum())
            joint["same_unique_focal"] += int((union_one & hit[:, first]).sum())
        key.update(dict(sorted(dist.items())))
        assert sum(key.values()) == TRIALS
        result[policy] = dict(n_answers=key, events=joint)
    return dict(
        union=len(names),
        intersection=len(intersection),
        sizes=[len(v) for v in keep],
        null=result,
    )


def eligible(paths, bank, report):
    seen, *_ = fixed_sources(*paths)
    possible = set()
    for cls, items in seen.items():
        for t, refs in items.items():
            for k, i, j, n, m in refs:
                a, b = split(t, n)
                possible.add((tuple(a), tuple(b)))

    def tabulate(rows):
        return dict(
            n=len(rows),
            verbal=sum(primary(a, b) for a, b in rows),
            verbal19=sum(
                primary(a, b) and len("".join(a)) == len("".join(b)) == 19 for a, b in rows
            ),
        )

    out = {"previous": tabulate(possible)}
    index = {}
    for r, w in bank.items():
        for j in range(len(w)):
            if len("".join(w[j:])) == 19:
                index[ref([(r, j + 1, len(w), 0)])] = tuple(w[j:])
    assert len(set(index.values())) == 1144
    for a, data in json.loads(Path(report).read_bytes())["contacts"].items():
        rows = [
            (index[x], index[y]) for e in data["with_breaks"]["details"] for x, y in [e["refs"]]
        ]
        out[a] = tabulate(rows)
    return out


def run(paths, uth, report):
    sources = defaultdict(dict)
    simple = quran(paths[2], "simple")
    for label, q in (("simple", simple), ("uthmani", quran(uth, "uthmani"))):
        for cut, n, d in endings(q):
            sources[n][label + ("_flex" if cut else "")] = d
    sets = sources[19]
    sim = simulate(sets)
    return dict(
        capacity=sim,
        random_seed=SEED,
        n=TRIALS,
        labels=TYPES,
        alternatives=alternate(sources),
        ordinary={k: verbal(g) for k, g in sets.items()},
        opportunities=eligible(paths, simple, report),
    )


if __name__ == "__main__":
    write(run(sys.argv[1:5], sys.argv[5], sys.argv[6]), sys.argv[7])
