"""Separate single long runs from two ordered echoes. Run frame.py first.
python3 -B research/formula-readings/frame_copy.py RAW OUTPUT PRIVATE
"""

import csv
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path

from frame import FOLD, alphabet, records, sign, tail, write


def read(d, n):
    with (d / f"frame-{n}.csv").open() as f:
        return list(csv.DictReader(f))


def analyse(r, d, private):
    sets = defaultdict(list)
    for q in read(d, "matches"):
        if q["sample"] == "pilot":
            continue
        sets[q["rule"], q["option"], q["side"], q["work"]].append(q)
    needed = {x[3] for x in sets}
    _, t = alphabet(r)
    t = [k.translate(FOLD) for k in t]
    texts = {p: [t[i] for i in ids] for p, f, l, stops, ids in records(r, ("BH",)) if p in needed}
    summary = defaultdict(list)
    detail = []
    dup = []
    check = []
    for sample in read(d, "hits"):
        if sample["sample"] == "pilot":
            continue
        key = sample["rule"], sample["option"], sample["side"]
        p = sample["work"]
        m = sets[*key, p]
        w = texts.get(p, [])
        assert len(m) == int(sample["hits"])
        z = []
        for q in m:
            i = int(q["left"]) - 1
            j = int(q["right"]) - 1
            assert w[i : i + 3] == w[j : j + 3]
            z.append((i, j, int(q["paragraph1"]), int(q["paragraph2"])))
        if len(z) >= 2:
            # Include the marker and locations for assessing the kind of return.
            check.append(
                [
                    *key,
                    p,
                    " | ".join(f"{i + 1}/{j + 1} " + " ".join(w[i : i + 3]) for i, j, _, _ in z),
                ]
            )
        total = 0
        mine = 0
        for i, j, *_ in z:
            if i + 3 < len(w) and j + 3 < len(w):
                total += 1
                mine += int(w[i + 3] == w[j + 3])
        signs = {k: [] for k in ("all", "no_copy", "gap10", "gap25", "paragraphs")}
        for (a, b, pa, pb), (x, y, px, py) in combinations(z, 2):
            assert x > a and y != b
            same = x - a == y - b and w[a : x + 3] == w[b : y + 3]
            s = sign(y - b)
            signs["all"].append(s)
            if same:
                dup.append([*key, p, a + 1, b + 1, x + 3, y + 3, x + 3 - a])
                continue
            signs["no_copy"].append(s)
            for limit in (10, 25):
                if min(x - a, abs(y - b)) >= limit:
                    signs[f"gap{limit}"].append(s)
            if pa != px and pb != py:
                signs["paragraphs"].append(s)
        assert sign(sum(signs["all"])) == int(sample["sign"])
        for method, which in signs.items():
            line = [
                which.count(1),
                which.count(-1),
                sign(sum(which)),
                int(not which and bool(signs["all"])),
                mine,
                total,
            ]
            summary[*key, method].append(line)
            if len(z) >= 2:
                detail.append([*key, p, method, *line])
    data = []
    for key, rows in sorted(summary.items()):
        yes = sum(t[2] > 0 for t in rows)
        no = sum(t[2] < 0 for t in rows)
        data.append(
            [
                *key,
                len(rows),
                yes,
                no,
                len(rows) - yes - no,
                sum(t[3] for t in rows),
                sum(t[4] for t in rows),
                sum(t[5] for t in rows),
                format(tail(yes, yes + no), ".12g"),
            ]
        )
    write(
        d,
        "frame-pieces",
        "rule option side method records positive negative neutral removed subsequent_same subsequent_total upper",
        data,
    )
    write(
        d,
        "frame-signs",
        "rule option side work method positive negative sign removed subsequent_same subsequent_total",
        detail,
    )
    write(d, "frame-spans", "rule option side work left right end1 end2 words", dup)
    write(private, "frame-contexts", "rule option side work triples", check)
    print("Every original sign reproduced.", len(dup), "copies.")


if __name__ == "__main__":
    analyse(*map(Path, sys.argv[1:]))
