"""Every positive third target that was missed at position 26. Exploratory only."""

import sys
from pathlib import Path

from blind import nums
from sample_texts import source_map, table, vocab, write


def nearest(values, target):
    """Rank all 45 possible inner intervals by distance. Retain ties in the count."""
    if len(values) != 19 or min(values) <= 0 or target <= 0:
        raise ValueError("Expected a positive target and nineteen measured words")
    pairs = []
    for start in range(5, 14):
        for end in range(start + 1, 15):
            total = sum(values[start:end])
            pairs.append((abs(total - target), start + 1, end, total))
    assert len(pairs) == 45
    return sorted(pairs)


def run(raw, out):
    misses = [
        r for r in table(out, "anchor-marks") if r["group"] != "seed" and r["status"] == "no-third"
    ]
    src = source_map(raw, {r["pin"] for r in misses})
    _, abjad = vocab(raw)
    rows = []
    for r in misses:
        a, b, c, d, e, f = nums(r["cuts"])
        target = 19 * int(r["unit"]) - c - f
        i = int(r["first"]) - 1
        v = [abjad[t] for t in src[r["pin"]][1][i + 38 : i + 57]]
        order = nearest(v, target)
        delta, j, k, total = order[0]
        tied = sum(p[0] == delta for p in order)
        second, j2, k2, total2 = order[1]
        rows.append(
            [
                r["pin"],
                r["paragraph"],
                i + 1,
                c,
                f,
                target,
                j,
                k,
                total,
                total - target,
                tied,
                j2,
                k2,
                total2,
                total2 - target,
            ]
        )
    write(
        out,
        "anchor-near",
        "pin paragraph first left middle target start end sum difference tied start2 end2 sum2 difference2",
        rows,
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
