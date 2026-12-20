"""How many other four-letter rows even have endpoints and outputs in these books?"""

import csv
import gzip
import sys
from pathlib import Path
from collections import Counter, defaultdict
from itertools import groupby
from names import HERE, write, dump
from command import A, B, ALT, ROUTES, V, value
from sources import works


def main(path):
    bare = defaultdict(Counter)
    wide = defaultdict(Counter)
    by = defaultdict(Counter)
    order = Counter()
    exact = []
    for x in works(Path(path)):
        p = x.key[:2]
        counts = Counter(x.w)
        for key, n in counts.items():
            for idx, mapping in (("in", A), ("out", B)):
                for term in mapping.get(key, []):
                    bare[(idx, p)][term] += int(key == term) * n
                    wide[(idx, p)][term] += n
        for num, g in groupby(range(len(x.w)), key=lambda t: x.at[t][0]):
            which = set()
            for i in g:
                which.update(("in", t) for t in A.get(x.w[i], []))
                which.update(("out", t) for t in B.get(x.w[i], []))
            for group, t in which:
                by[(group, p)][t] += 1
    for r in csv.DictReader(gzip.open(HERE / "command-direct.csv.gz", "rt")):
        if (
            r["panel"] in ("BB", "BH")
            and r["kind"] == "word"
            and int(r["same_p"])
            and abs(int(r["delta"])) <= 40
        ):
            order[(r["panel"], r["target"])] += 1
            if r["target"] == "ملك" and (r["following"] == "1" or "ك" in r["letters12"]):
                exact.append(
                    tuple(
                        r[x]
                        for x in (
                            "panel",
                            "work",
                            "start",
                            "end",
                            "token",
                            "word",
                            "delta",
                            "letters12",
                            "cues12",
                            "nums12",
                            "following",
                        )
                    )
                )
    rows = []
    for p in ("BB", "BH"):
        for width, sign, source, rule, target in ROUTES:
            if width != 3 or sign != 1 or rule != "return":
                continue
            rows.append(
                (
                    p,
                    source,
                    target,
                    bare["in", p][source],
                    bare["out", p][target],
                    wide["in", p][source],
                    wide["out", p][target],
                    by["in", p][source],
                    by["out", p][target],
                    int(value(source) == value(target) - V[source[0]]),
                )
            )
    write(
        "command-opportunities.csv",
        "panel input output input_bare output_bare input_wide output_wide input_paragraphs output_paragraphs equal_sums",
        rows,
    )
    write(
        "command-six.csv",
        "panel target bare broad paragraphs pairs",
        [
            (p, t, bare["out", p][t], wide["out", p][t], by["out", p][t], order[p, t])
            for t in ALT
            for p in ("BB", "BH")
        ],
    )
    write(
        "command-close.csv",
        "panel work start end input output delta letters markers numbers form",
        exact,
    )
    options = []
    for old, delta in [("نار", 5), ("نور", -5), ("رحيم", -5)]:
        for i, g in enumerate(old):
            for c in V:
                if V[c] == V[g] + delta:
                    options.append((old, delta, i + 1, g, c, old[:i] + c + old[i + 1 :]))
    write("fire-substitutions.csv", "word change position old new result", options)
    assert ("نار", 5, 2, "ا", "و", "نور") in options and ("نور", -5, 2, "و", "ا", "نار") in options
    dump(
        "command-coverage.json",
        {
            p: dict(
                inputs=[s for a, s, t, x, y, m, n, u, v, w in rows if a == p and m],
                both=[s for a, s, t, x, y, m, n, u, v, w in rows if a == p and m and n],
                bare_both=[s for a, s, t, x, y, m, n, u, v, w in rows if a == p and x and y],
                equal=sum(w for a, s, t, x, y, m, n, u, v, w in rows if a == p),
            )
            for p in ("BB", "BH")
        },
    )


if __name__ == "__main__":
    main(*sys.argv[1:])
