"""The formula that encloses a selected 222 pair changes its value."""

from collections import Counter, defaultdict
from itertools import chain
from bisect import bisect_left, bisect_right
from sources import save, works, table
from forecast import brl
from nine import author
from phrases import small
import sys

T = {"لهو العليم": "A", "هو السميع": "B", "هو العليم": "C", "لهو السميع": "D"}
INTRO = {"انه", "ان", "ربك", "وانه", "وان", "فانه", "فان"}
PIVOTS = {"ان", "انه", "وانه", "وان", "فان", "فانه"}
R = ("ربك", "كبر")


def test(x, stats, rows):
    w = x.w
    k = author(x)
    ss = stats[k]
    roles = [i for i, t in enumerate(w) if t in R]
    for i, t in enumerate(w):
        if t not in ("هو", "لهو", "ربك", "كبر"):
            continue

        def same(j):
            return 0 <= j < len(w) and x.at[i][0] == x.at[j][0]

        if t == "كبر" and same(i + 1):
            ss["k_to_" + w[i + 1]] += 1
            ss["k"] += 1
            if w[i + 1 : i + 3] == ["من", "قبلي"]:
                ss["k_from"] += 1
        if t == "ربك" and same(i + 2):
            if w[i + 1] in ("هو", "لهو"):
                ss["R_" + w[i + 1]] += 1
                ss["R_" + w[i + 1] + "_" + w[i + 2]] += 1
        if t not in ("لهو", "هو") or not same(i + 1):
            continue
        text = t + " " + w[i + 1]
        if text not in T:
            continue
        lab = T[text]
        pre = w[i - 1] if same(i - 1) else "#"
        post = w[i + 2] if same(i + 2) else "#"
        base = w[i - 2] if same(i - 2) else "#"
        ss["pair_" + lab] += 1
        ss["pair_" + lab + "_pre_" + pre] += 1
        ss["pair_" + lab + "_post_" + post] += 1
        if pre == "ربك" and base in PIVOTS:
            ss[lab + "_R_" + base] += 1
        a = roles[bisect_left(roles, i - 250) : bisect_left(roles, i)]
        b = roles[bisect_right(roles, i + 1) : bisect_right(roles, i + 251)]
        # Use a genuine straddling pair, not a title at either endpoint.
        pair = "".join(
            sorted(
                {
                    "".join("R" if w[q] == R[0] else "K" for q in (z, h))
                    for z in a
                    for h in b
                    if w[z] != w[h] and h - z <= 250
                }
            )
        )
        if pair:
            ss[lab + "_framed"] += 1
        if k == "BH" or pair or pre in INTRO:
            rows.append(
                [
                    x.key,
                    x.loc(i),
                    base,
                    pre,
                    lab,
                    text,
                    post,
                    small(t) + small(w[i + 1]),
                    small(t) + small(w[i + 1]) + small(post) if small(post) else "",
                    pair,
                ]
            )


def main(path, volumes):
    stats = defaultdict(Counter)
    rows = []
    for x in chain(works(path), brl(volumes)):
        test(x, stats, rows)
    table("phrasing.csv", "source at left before label phrase after sum extended anchors", rows)
    save("phrasing.json", stats)


if __name__ == "__main__":
    main(*sys.argv[1:])
