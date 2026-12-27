"""Score all orders, without dropping a repeated formula or selecting between readings."""

import csv
import sys
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import comb
from pathlib import Path
from statistics import mean

from numeral_advice import write

HOME = Path(__file__).resolve().parent / "data"


def rows(d, name):
    return list(csv.DictReader((d / ("mixed-" + name + ".csv")).open()))


def measure(a):
    n = len(a)
    inv = sum(x > y for x, y in combinations(a, 2))
    kept = sum(y == x + 1 for x, y in zip(a, a[1:]))
    return F(1) - F(2 * inv, comb(n, 2)), kept


def ties(a, docs):
    """A uniform label permutation among exactly equal pieces is a sensitivity analysis."""
    places = defaultdict(list)
    for j in a:
        places[docs[j]].append(j)
    same = [v for v in places.values() if len(v) > 1]
    z = []
    for choice in product(*(permutations(v) for v in same)):
        swap = {k: u for v, b in zip(same, choice) for k, u in zip(v, b)}
        z.append(measure([swap.get(x, x) for x in a]))
    return len(z), mean(v[0] for v in z), mean(F(v[1]) for v in z)


def test():
    assert measure([1, 2, 3]) == (1, 2)
    assert measure([3, 2, 1]) == (-1, 0)
    assert measure([1, 3, 2]) == (F(1, 3), 0)
    assert ties([2, 3, 1], {1: "a", 2: "a", 3: "a"}) == (6, 0, F(2, 3))


def run(d):
    test()
    labels = defaultdict(dict)
    originals = defaultdict(dict)
    for r in rows(d, "layout"):
        originals[r["source"]][int(r["index"])] = r["sha256"]
    for r in rows(d, "decks"):
        labels[r["packet"]][r["label"]] = int(r["index"])
    scores = []
    data = defaultdict(list)
    calls = rows(HOME, "orders")
    for r in calls:
        p = r["packet"]
        c, b, i = p.split("_")
        seq = r["order"]
        src = labels.pop(p)
        assert sorted(seq) == sorted(src)
        a = tuple(src[v] for v in seq)
        tau, k = measure(a)
        n, tm, km = ties(a, originals[c])
        v = [tau, F(k), tm, km]
        data[c, int(b), len(seq)].append(v)
        scores.append(
            [
                p,
                r["review"],
                len(a),
                r["source_recognized"],
                " ".join(map(str, a)),
                k,
                " ".join(str(x) for x, y in zip(a, a[1:]) if y == x + 1),
                float(tau),
                n,
                float(tm),
                float(km),
                int(all(originals[c][x] == originals[c][y] for x, y in zip(a, sorted(a)))),
            ]
        )
    assert not labels and len(scores) == 18
    write(
        d,
        "mixed-scores",
        "packet review size recognized recovered edges edge_from tau equivalent_orders tie_mean_tau tie_mean_edges exact_text",
        scores,
    )
    summary = []
    groups = defaultdict(list)
    for (c, b, n), items in sorted(data.items()):
        assert len(items) == 3
        stats = [mean(t) for t in zip(*items)]
        if n == 10:
            groups[c].append(stats)
        summary.append([c, b, n, *map(float, stats)])
    write(d, "mixed-blocks", "source block size tau edges tie_mean_tau tie_mean_edges", summary)
    print(summary)
    checks = []
    for c in ["d", "b"]:
        m = len(groups[c])
        z = groups[c] + groups["g"]
        for j, name in enumerate(["tau", "edges", "tie-mean-tau", "tie-mean-edges"]):

            def diff(ids):
                return mean(q[j] for i, q in enumerate(z) if i in ids) - mean(
                    q[j] for i, q in enumerate(z) if i not in ids
                )

            gap = diff(range(m))
            null = [diff(ids) for ids in combinations(range(len(z)), m)]
            inc = sum(w >= gap for w in null)
            checks.append([c, name, m, len(z) - m, float(gap), inc, len(null), inc / len(null)])
    print(checks)
    write(
        d,
        "mixed-exchanges",
        "source measure full_blocks control_blocks difference at_least ways p",
        checks,
    )
    pairs = {r["packet"]: r for r in rows(d, "pairs")}
    out = []
    for r in rows(HOME, "judgments"):
        p = r["packet"]
        k = pairs.pop(p)
        best = r["preference"]
        yes = k["true"]
        alt = "AB"[int(yes == "A")]
        assert best in ("A", "B", "tie")
        for side in ("A", "B"):
            assert r[side] in ("continuous", "linked", "fragments")
        out.append(
            [
                p,
                r["review"],
                r["recognition"],
                "tie" if best == "tie" else "source" if best == yes else "shuffled",
                r[yes],
                r[alt],
            ]
        )
    assert len(out) == 9 and not pairs
    write(d, "mixed-where", "packet review recognition preference source shuffled", out)
    print(out)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
