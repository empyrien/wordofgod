"""Withhold a whole figure or a set of names. Test alternative endpoint choices."""

from itertools import combinations
from pathlib import Path
import sys
import json
from scope import HERE
from stock_links import equations, fit, winners, expand, change
from stock_read import STEPS, dump
from between import FIG, LINE, keys_at, lookup, sources


def counts(d, drop):
    return [len(lookup(d, {d[r, c] for c in LINE if c not in drop})) for r in FIG]


def check(d, original):
    hits = [r for r, g in enumerate(counts(d, (1, 11)), 1) if g == 19]
    return (
        tuple(d[5, c] for c in range(11, 4, -1)) == STEPS,
        lookup(d, keys_at(d)) == original,
        hits == [5],
    )


def grid(m, t):
    return {p: x + change(t, p) for p, x in m.items()}


def withhold(w, m, specimen):
    omitted = {str(i): {p for p in w if p[0] == i} for i in FIG}
    omitted["cells"] = set(specimen)
    labels = {w[p] for p in specimen if p in w}
    omitted["labels"] = {p for p in w if w[p] in labels}
    out = {}
    for k, skip in omitted.items():
        keep = {p: v for p, v in w.items() if p not in skip}
        pairs = equations(keep, m)
        score, n, models = winners(fit(pairs))
        lines = [[t, *check(grid(m, t), specimen)] for _, t in expand(models)]
        out[k] = dict(
            fitted_cells=len(keep), score=score, pairs=len(pairs), options=lines
        )
    return out


def omitted_pairs(d):
    return [
        [a, b, [r for r, g in enumerate(counts(d, (a, b)), 1) if g == 19]]
        for a, b in combinations(LINE, 2)
    ]


def differences(d, n):
    expected = set(lookup(d, keys_at(d, 9)))
    found = set(lookup(n, keys_at(n, 9)))
    return dict(
        printed_only=[[p, n[p], d[p]] for p in sorted(found - expected)],
        reconstructed_only=[[p, n[p], d[p]] for p in sorted(expected - found)],
        printed=sorted(keys_at(n, 9)),
        reconstructed=sorted(keys_at(d, 9)),
    )


def run(html, out):
    _, w, n, literal, m, p, q = sources(html)
    d = json.loads((HERE / "stock-recheck.json").read_text())
    specimen = lookup(n, keys_at(n))
    result = {}
    for k, words in [("ocean", w), ("pi", p)]:
        run = withhold(words, m, specimen)
        result[k] = run
        for label, r in run.items():
            vals = r["options"]
            sig = {tuple((e[0], e[2]) for e in t) for t, *_ in vals}
            if k == "ocean" or label in ("cells", "labels", "5"):
                print(
                    label,
                    len(vals),
                    sum(s for t, s, i, j in vals),
                    sum(s and i for t, s, i, j in vals),
                    sum(s and i and j for t, s, i, j in vals),
                    sig,
                )
    sets = [("recorded", n)] + [
        (str(z["model"][0][1]), grid(m, z["model"]))
        for z in d["grids"]["ocean"]["models"]
        if z["shares"]
    ]
    result["alternatives"] = {k: omitted_pairs(a) for k, a in sets}
    result["ninth"] = {k: differences(a, n) for k, a in sets[1:]}
    # Exploratory one- and two-cell sensitivity examples only. Do not edit n.
    assert w[9, 6] == w[6, 8] == w[4, 11] and q[9, 6] == literal[9, 6] == 432
    result["ninth_variants"] = [
        counts(u, (1, 11))
        for u in [
            n,
            {**n, (9, 6): q[9, 6]},
            {**n, (9, 6): q[9, 6], (6, 8): literal[6, 8]},
        ]
    ]
    for key, r in result["alternatives"].items():
        print(
            key,
            sum(len(x) == 1 for a, b, x in r),
            [(a, b) for a, b, x in r if x == [5]],
        )
    for k in ("6", "9"):
        print(k, result["ninth"][k])
    r = d["princeton"]
    result["readers"] = {
        k: sum(x[j] == str(x[3]) for x in r) for j, k in [(6, "first"), (7, "second")]
    }
    result["readers"]["both"] = sum(x[6] == x[7] == str(x[3]) for x in r)
    print(result["readers"])
    dump(out / "stock-hold.json", result)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
