"""Continuation on every eligible opening. The eighth piece stays fixed."""

import sys
from collections import Counter, defaultdict
from itertools import pairwise, permutations
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "two-openings"))

from across import records, write
from exchange import read
from strips import reference
from trails import NAMES, score


def outcomes(v, ref):
    assert len(v) == 5
    m = [[score(left, right, ref) for right in v] for left in v]
    counts = []
    for tail in permutations(range(1, 5)):
        counts.append(sum(m[i][j] for i, j in pairwise((0,) + tail)))
    first = counts[0]
    return (
        first,
        mean(counts),
        first - mean(counts),
        sum(i >= first for i in counts),
        int(len({q[0] for q in v[1:]}) == 1),
    )


def sign(a):
    return (a > 1e-9) - (a < -1e-9)


def run(raw, out):
    items = read(out, "trail-blocks")
    needed = {row["work"] for row in items}
    sources = {p: w for p, _, _, _, w in records(raw, ("BB", "BH")) if p in needed}
    compare = reference(raw)
    cases = defaultdict(list)
    details = []
    key = {}
    for r in items:
        p = r["work"]
        m = r["mark"]
        ends = list(map(int, r["end_positions"].split()))[7:]
        w = sources[p]
        parts = [[w[e + h : e + h + 3] for e in ends] for h in (0, 1)]
        a, b = (outcomes(f, compare) for f in parts)
        same = int(len({w[e - 1] for e in ends[1:]}) == 1)
        row = [r["id"], m, p, same, *a, *b]
        details.append(row)
        cases[m, p].append([a[0] - b[0], a[2] - b[2], a[2], b[2], a[4], b[4], same])
        key[r["id"]] = [a, b]

    def cols(keys):
        return " ".join(f"{h}_{x}" for h in ("main", "late") for x in keys.split())

    write(
        out,
        "last-blocks",
        "id mark work same_word " + cols("score mean gain at_least same_start"),
        details,
    )
    perwork = []
    report = []
    for m in NAMES:
        works = []
        for (typ, p), units in sorted(cases.items()):
            if typ != m:
                continue
            vals = list(map(mean, zip(*units)))
            perwork.append([m, p, len(units), *vals])
            works.append(vals)
        for metric, ls in zip(
            (
                "raw_difference",
                "gain_difference",
                "main_gain",
                "late_gain",
                "same_main_start",
                "same_late_start",
                "same_mark",
            ),
            zip(*works),
        ):
            counts = Counter(map(sign, ls))
            report.append([m, metric, len(works), counts[1], counts[0], counts[-1], mean(ls)])
    write(
        out,
        "last-works",
        "mark work blocks raw_difference gain_difference main_gain late_gain same_main_start same_late_start same_mark",
        perwork,
    )
    write(out, "last-summary", "mark metric works positive tied negative average", report)
    top = []
    for kind in ("trail", "difference"):
        for r in read(out, kind + "-winners"):
            a = key[r["id"]][int(r["shift"])]
            top.append([kind, r["id"], r["mark"], r["language"], r["shift"], *a])
    write(
        out, "last-winners", "kind id mark language shift score mean gain at_least same_start", top
    )
    print("Continuation rows", len(details), len(perwork), len(top))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
