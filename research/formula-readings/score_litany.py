"""Score the registered verbs, with Fast kept apart, and check cluster order.
python3 -B score_litany.py OUT PRIVATE
Requires invocations.py and invocation_frames.py outputs at those paths.
"""

import csv
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from itertools import groupby, permutations
from math import factorial
from pathlib import Path

from invocation_frames import xshape
from invocations import FAST, write


def rows(root, b):
    with (root / (b + ".csv")).open() as f:
        return list(csv.DictReader(f))


def lis(nums):
    tails = []
    for i in nums:
        j = bisect_left(tails, i)
        if j == len(tails):
            tails.append(i)
        else:
            tails[j] = i
    return len(tails)


def bestscore(allruns, ordr):
    place = {v: i for i, v in enumerate(ordr)}
    return max([0] + [lis([place[v] for v in run]) for run in allruns if len(run) >= 3])


def longest(booleans):
    return max((len(list(g)) for k, g in groupby(booleans) if k), default=0)


def main(out, private):
    data = Path(__file__).parent / "data"
    a = rows(out, "invocation-slots")
    verbs = rows(private, "invocation-covers")
    pred = rows(data, "invocation-predicted")
    assert all(r["first"] == r["second"] for r in pred)
    forecast = {r["token"]: r["first"] for r in pred}
    x = {(r["work"], r["at"]): r["verb"] for r in verbs}
    s = defaultdict(Counter)
    panel = []
    opening = []
    series = defaultdict(list)
    for r in a:
        p = r["work"]
        j = r["at"]
        v = x[p, j]
        y = forecast[r["token"]]
        pop = "observed" if p == FAST else "nonseries" if int(r["length"]) < 3 else "other"
        s[pop]["frames"] += 1
        s[pop]["shape"] += xshape(v)
        s[pop]["exact"] += y == v
        panel.append([p, r["paragraph"], j, r["token"], pop, int(xshape(v)), int(v == y)])
        series[p].append((y, v))
        if pop == "observed":
            opening.append((r["name"], v, y))
    memo = []
    for group in sorted(s):
        works = {r[0] for r in panel if r[4] == group}
        maxcov = max(len(series[p]) for p in works)
        maxexc = max(sum(not xshape(v) for y, v in series[p]) for p in works)
        memo.append(
            [
                group,
                len(works),
                s[group]["frames"],
                s[group]["shape"],
                s[group]["exact"],
                maxcov,
                maxexc,
            ]
        )
    write(out, "litany-read", "work paragraph at token origin shape exact", panel)
    write(out, "litany-groups", "panel works frames shape exact longest exceptions_max", memo)
    assert len(opening) == 9 and len({r[0] for r in opening}) == 9
    y, v = zip(*series[FAST])
    n = sum(i == j for i, j in zip(y, v))
    count = sum(sum(i == j for i, j in zip(order, v)) >= n for order in permutations(y))
    write(
        out,
        "litany-prediction",
        "source recovered as_high denominator",
        [[FAST, n, count, factorial(len(y))]],
    )
    controls = rows(out, "invocation-wide")
    assert {r["work"] for r in controls} == {FAST} and len(controls) == 9
    assert not rows(out, "invocation-mix")
    clusters = rows(private, "cluster-words")
    ids = {(r["work"], r["at"]): r for r in rows(out, "invocation-clusters")}
    results = []
    tests = []
    for variant in ("seen", "filled"):
        seq = {u: i for i, (name, v, u) in enumerate(opening, 1) if variant == "filled" or u == v}
        ref = list(seq.values())
        eligible = []
        for (p, k), g in groupby(clusters, lambda r: (r["work"], r["group"])):
            g = list(g)
            par = ids[p, g[0]["at"]]["paragraph"]
            exact = [seq.get(r["verb"], 0) for r in g]
            ranked = list(dict.fromkeys(i for i in exact if i))
            if p.startswith("BB") and len(ranked) >= 3:
                eligible.append(ranked)
            preceding = 0
            for r, i in zip(g, exact):
                if not i:
                    continue
                words = r["words"].split()
                at = min(8, int(r["at"]) - 1)
                assert words[at] == r["verb"]
                name = opening[i - 1][0]
                preceding += any(u in (name, "و" + name) for u in words[max(0, at - 3) : at])
            chances = correct = 0
            for r0, r1, r2 in zip(exact, exact[1:], exact[2:]):
                if r0 not in ref[:-2]:
                    continue
                i = ref.index(r0)
                if ref[i + 1] == r1:
                    chances += 1
                    correct += r2 == ref[i + 2]
            results.append(
                [
                    variant,
                    p,
                    par,
                    k,
                    len(g),
                    sum(i > 0 for i in exact),
                    len(ranked),
                    " ".join(map(str, ranked)),
                    lis(ranked) if len(ranked) >= 3 else 0,
                    chances,
                    correct,
                    preceding,
                    longest([x > 0 for x in exact]),
                ]
            )
        cutoff = bestscore(eligible, ref)
        denom = factorial(len(ref))
        high = (
            denom
            if not eligible
            else sum(bestscore(eligible, order) >= cutoff for order in permutations(ref))
        )
        tests.append([variant, len(eligible), cutoff, high, denom])
    write(
        out,
        "litany-clusters",
        "variant work paragraph group length hits distinct ranks longest_order chances next_correct names consecutive",
        sorted(results),
    )
    write(out, "litany-orders", "variant bb_eligible best as_high denominator", tests)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
