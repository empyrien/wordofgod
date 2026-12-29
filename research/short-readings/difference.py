"""Order diagnostic for 8 pieces. Works with exactly the trail universe and seeds."""

import sys
from collections import Counter, defaultdict
from math import factorial
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "two-openings"))

from across import records, tag, write
from exchange import read
from packets import prepare
from trails import ORDERS, REPS, flows, grade, reference

SLOTS = list(range(8))
SETS = [[j for j in SLOTS if s & (1 << j)] for s in range(256)]
# Coefficients of degree 0 through 21 count successes for each total seam score.
# At most 8! paths in a state, so base 65536 has no carry between counts.
BASE = 1 << 16
POWERS = [BASE**s for s in range(22)]


def profile(m):
    if not any(m[i][j] for i in SLOTS for j in SLOTS if i != j):
        return [40320] + [0] * 21
    states = [[0] * 8 for i in range(256)]
    for j in SLOTS:
        states[1 << j][j] = 1
    for mask in range(1, 255):
        src = states[mask]
        for j in SETS[255 - mask]:
            total = 0
            for i in SETS[mask]:
                total += src[i] * POWERS[m[i][j]]
            states[mask | (1 << j)][j] = total
    poly = sum(states[-1])
    counts = [(poly // p) % BASE for p in POWERS]
    assert sum(counts) == factorial(8)
    return counts


def quantities(m):
    q = grade(m)
    e = sum(m[i][j] for i in SLOTS for j in SLOTS if i != j)
    counts = profile(m)
    assert 8 * sum(i * d for i, d in enumerate(counts)) == 40320 * e
    return q, e, 8 * q - e, sum(counts[q:])


def run(raw, out, private):
    examples = read(out, "trail-blocks")
    used = {r["work"] for r in examples}
    sources = {p: w for p, f, l, b, w in records(raw, ("BB", "BH")) if p in used}
    ref = reference(raw)
    peak = [[-999, -999] for _ in range(REPS)]
    rawmax = [[-1, -1] for _ in range(REPS)]
    stats = defaultdict(list)
    rows = []
    lead = {}
    for r in examples:
        code = r["id"]
        ends = list(map(int, r["end_positions"].split()))
        seq = sources[r["work"]]
        matrices = [flows([seq[e + h : e + h + 3] for e in ends[:8]], ref) for h in (0, 1)]
        expected = []
        for h, m in enumerate(matrices):
            q, e, d, n = quantities(m)
            assert q == int(r[("main", "late")[h]])
            expected.append(e)
            rows.append([code, h, q, e / 8, d / 8, n, 40320])
            mark = r["mark"]
            stats[(mark, r["language"], h)].append(d)
            key = mark, h
            rank = (-d, tag(code))
            if key not in lead or rank < lead[key][0]:
                lead[key] = (rank, r)
        a, b = matrices
        rng = Random(int(tag(code), 16))
        for pk, check in zip(peak, rawmax):
            i, j, k, l, u, v, w, z = ORDERS[rng.randrange(len(ORDERS))]
            x = a[i][j] + a[j][k] + a[k][l] + a[l][u] + a[u][v] + a[v][w] + a[w][z]
            y = b[i][j] + b[j][k] + b[k][l] + b[l][u] + b[u][v] + b[v][w] + b[w][z]
            if x > check[0]:
                check[0] = x
            if y > check[1]:
                check[1] = y
            pk[0] = max(pk[0], 8 * x - expected[0])
            pk[1] = max(pk[1], 8 * y - expected[1])
    assert Counter(map(tuple, rawmax)) == {
        (int(t["main"]), int(t["late"])): int(t["frequency"]) for t in read(out, "trail-hist")
    }
    write(out, "difference-blocks", "id shift score mean gain at_least orders", rows)
    write(
        out,
        "difference-means",
        "mark language shift n positive tied negative average",
        [
            [
                *key,
                len(ls),
                sum(x > 0 for x in ls),
                ls.count(0),
                sum(x < 0 for x in ls),
                sum(ls) / (8 * len(ls)),
            ]
            for key, ls in sorted(stats.items())
        ],
    )
    write(
        out,
        "difference-hist",
        "main late frequency",
        [[a / 8, b / 8, n] for (a, b), n in sorted(Counter(map(tuple, peak)).items())],
    )
    tests = []
    for h, name in enumerate(["main", "late", "both"]):
        cut = max(-rank[0] for (mark, k), (rank, r) in lead.items() if h in (k, 2))
        scores = [max(pair) if h == 2 else pair[h] for pair in peak]
        a, b = sum(x > cut for x in scores), scores.count(cut)
        tests.append([name, cut / 8, a, b, REPS, (1 + a + b) / (REPS + 1)])
    write(out, "difference-maxima", "arm gain above equal reps plus_one", tests)
    panel = defaultdict(dict)
    report = []
    for (mark, k), ((delta, sig), r) in sorted(lead.items()):
        ends = list(map(int, r["end_positions"].split()))
        p = r["work"]
        g = f"gain-{mark}"
        idx = [i for e in ends for i in range(e + 1 + k, e + 4 + k)]
        panel[g]["main" if k == 0 else "late"] = (p, idx, 24)
        if k == 0:
            order = sorted(range(12), key=lambda i: (i >= 8, tag(f"mix/{g}/{i}")))
            assert order[:8] != list(range(8)) and order[8:] != list(range(8, 12))
            panel[g]["random"] = (p, [j for i in order for j in idx[3 * i : 3 * i + 3]], 24)
        report.append([mark, k, r["language"], r["id"], -delta / 8])
    write(out, "difference-winners", "mark shift language id gain", report)
    print("Change from exact mean", tests)
    prepare(raw, panel, out, private, "gain")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
