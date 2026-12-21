"""Can the fifteen Glad-Tidings recover shared passages, and in which order?"""

import sys
from collections import Counter
from itertools import permutations, combinations, groupby
import numpy as np
from sequence_sections import texts, normalize, parse, LABELS, ORDERS, titlepos
from materials import save, cache, split_tokens, val

PIN = "BH00568"


def targets(src, brl, pi):
    if pi:
        paras = {p: (p, split_tokens(s)) for k, p, s in cache(src) if k == PIN}
        edges = [5, 6, 8, 9, 11, 15, 16, 18, 20, 27, 29, 31, 34, 38, 40, 45]
    else:
        paras = {
            i: (
                next((x.get("id") for x in p.iter() if x.get("id")), None),
                split_tokens(normalize("".join(p.itertext()))),
            )
            for i, p in enumerate(parse(brl).iter())
            if p.tag.endswith("}p") and 161 <= i <= 215
        }
        edges = [
            161,
            163,
            165,
            167,
            169,
            175,
            177,
            179,
            181,
            193,
            195,
            197,
            201,
            207,
            209,
            216,
        ]
    out = []
    for a, b in zip(edges, edges[1:]):
        w = [
            [PIN, q, j, left, right, t]
            for k, (q, row) in paras.items()
            if a <= k < b
            for j, (t, left, right) in enumerate(row, 1)
        ]
        assert w[0][-1] == "بشارت"
        out.append(w[2:])
    return out


def runs(a, b):
    # Start only at a left-maximal match. No searching across a paragraph.
    def begin(row, i):
        return i == 0 or row[i - 1][1] != row[i][1]

    def context(row, i, n):
        return dict(
            start=row[i][:-1],
            end=row[i + n - 1][:-1],
            before=None if begin(row, i) else row[i - 1][-1],
            after=None if i + n == len(row) or begin(row, i + n) else row[i + n][-1],
        )

    nmax = 0
    kept = []
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            if x[-1] != y[-1] or not (
                begin(a, i) or begin(b, j) or a[i - 1][-1] != b[j - 1][-1]
            ):
                continue
            n = 1
            while (
                i + n < len(a)
                and j + n < len(b)
                and not begin(a, i + n)
                and not begin(b, j + n)
                and a[i + n][-1] == b[j + n][-1]
            ):
                n += 1
            nmax = max(n, nmax)
            if n >= 4:
                kept.append(
                    dict(
                        n=n,
                        source=context(a, i, n),
                        target=context(b, j, n),
                        anchor=[x[-1], a[i + n - 1][-1]],
                    )
                )
    return nmax, kept


def rank(winners, simulate=False):
    z = list(winners.values())
    stat = {}
    for name, order in ORDERS.items():
        diff = [
            (1 if order.index(i) < order.index(j) else -1, LABELS[i][0] != LABELS[j][0])
            for i, j in combinations(z, 2)
            if i != j
        ]
        stat[name] = dict(
            score=sum(x for x, q in diff),
            compared=len(diff),
            cross=sum(x for x, q in diff if q),
            cross_count=sum(q for x, q in diff),
        )
    out = dict(winners={k: LABELS[i] for k, i in winners.items()}, scores=stat)
    if simulate and len(set(z)) >= 4 and len({LABELS[i][0] for i in z}) == 3:
        p = (
            np.array(list(permutations(z)))
            if len(z) <= 8
            else np.random.default_rng(150964).permuted(np.tile(z, (100000, 1)), axis=1)
        )
        if len(z) > 8:
            p[0, :] = z
        i, j = np.triu_indices(len(z), k=1)
        best = np.max(
            [
                np.sign((r := np.argsort(order)[p])[:, j] - r[:, i]).sum(1)
                for order in ORDERS.values()
            ],
            axis=0,
        )
        assert best[0] == max(a["score"] for a in stat.values())
        out["test"] = dict(n=len(p), p=float(np.mean(best >= best[0])))
    return out


def compare(body, target):
    sources = [titlepos([x[-1] for x in row]) for row in body]
    grid = {}
    for n, b in enumerate(target, 1):
        v = titlepos([x[-1] for x in b])
        cases = {}
        for lab, a, u in zip(LABELS, body, sources):
            longest, matches = runs(a, b)
            eq = Counter(map(val, u)) & Counter(map(val, v))
            size = max(1, len(u) + len(v))
            cases[lab] = dict(
                phrase=longest,
                runs=matches,
                spelling=2 * len(u.keys() & v.keys()) / size,
                numerical=2 * sum(eq.values()) / size,
            )
        grid[n] = cases
    results = {}
    for field in ("phrase", "spelling", "numerical"):
        winners = {}
        for n, c in grid.items():
            best = max(x[field] for x in c.values())
            ix = [i for i, label in enumerate(LABELS) if c[label][field] == best]
            if len(ix) == 1 and (best >= 6 if field == "phrase" else best > 0):
                winners[n] = ix[0]
        results[field] = rank(winners, field == "phrase")
        if field == "phrase":
            literal = winners
        else:
            results[field]["agreed"] = [
                n for n, i in winners.items() if literal.get(n) == i
            ]
    totals = {}
    for d in [4, 6, 8]:
        m = [
            (k, unit, r)
            for k, c in grid.items()
            for unit, t in c.items()
            for r in t["runs"]
            if r["n"] >= d
        ]
        totals[d] = dict(
            matches=len(m),
            pairs=len(set((k, unit) for k, unit, r in m)),
            targets=sorted({k for k, unit, r in m}),
        )
        if d == 6:
            for role in ("source", "target"):
                for side in ("before", "after"):
                    ok = {k for k, unit, r in m if r[role][side]}
                    totals[d][role + "_" + side] = max(
                        [
                            len(list(gr))
                            for flag, gr in groupby(range(1, 16), key=ok.__contains__)
                            if flag
                        ]
                        + [0]
                    )
    return dict(coverage=totals, ordering=results, grid=grid)


if __name__ == "__main__":
    src, brl = sys.argv[1:]
    output = {}
    for label, body, paras in texts(src, brl):
        z = compare(body, targets(src, brl, label.startswith("PI")))
        output[label] = z
        print(
            label, z["coverage"][6], {k: v["winners"] for k, v in z["ordering"].items()}
        )
    save("sequence-reuse.json.gz", output)
