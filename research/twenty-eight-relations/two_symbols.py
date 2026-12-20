"""Retrieve definite pairs and triples of the three word forms. Coordinates, not interpretations."""

from collections import defaultdict, Counter
from itertools import combinations
import sys

from names import inputs, panel, write, dump
from lines import forms, screen
from words import pi_parts
from sources import Work

TERMS = dict(zip("MZN", "الامرين الرمزين الاسمين".split()))
LEX = {t: k for k, v in TERMS.items() for t, d in forms(v[2:]) if d}


def parts(x):
    if x.key != "BB00002":
        yield x
    for key, a, b in pi_parts(x):
        yield Work(key, x.w[a:b], x.at[a:b])


def study(it):
    symbols, pairs, triples = [], [], []
    count = defaultdict(Counter)
    for whole in it:
        for x in parts(whole):
            d = count[panel(x)]
            d["works"] += 1
            keep = [(i, LEX[t]) for i, t in enumerate(x.w) if t in LEX]
            d.update(z for _, z in keep)
            for h, (i, z) in enumerate(keep):
                if z == "Z":
                    first = i + 1 - x.at[i][1]
                    symbols.append(
                        (
                            panel(x),
                            x.key,
                            x.loc(i),
                            " ".join(x.w[max(first, i - 3) : i]),
                            x.w[i],
                            screen(i, x.w),
                        )
                    )
                for j, t in keep[h + 1 :]:
                    if j - i > 40 or x.at[i][0] != x.at[j][0]:
                        break
                    if z == t:
                        continue
                    d[z + t] += 1
                    pairs.append((panel(x), x.key, x.refs((i, j)), z + t, j - i, x.w[i], x.w[j]))
            for a, (i, z) in enumerate(keep):
                candidates = [
                    (j, t) for j, t in keep[a + 1 :] if j - i <= 40 and x.at[i][0] == x.at[j][0]
                ]
                for (j, t), (k, u) in combinations(candidates, 2):
                    if len({z, t, u}) != 3:
                        continue
                    d[z + t + u] += 1
                    triples.append(
                        (
                            panel(x),
                            x.key,
                            x.refs((i, j, k)),
                            z + t + u,
                            k - i,
                            " ".join(x.w[q] for q in (i, j, k)),
                            " ".join(x.loc(q) for q, _ in keep if i <= q <= k),
                        )
                    )
    write("two-symbols.csv", "panel id at before token cues150", symbols)
    write("symbol-pairs.csv", "panel id at order span a b", pairs)
    write("symbol-triples.csv", "panel id at order span tokens all_positions", triples)
    dump("symbols.json", count)


if __name__ == "__main__":
    study(inputs(sys.argv[1:]))
