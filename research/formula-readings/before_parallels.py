"""Match the words after the second opening against the other prepared BB entries.
python3 -B before_parallels.py RAW OUT
"""

import csv
import sys
import unicodedata
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

from numeral_advice import write


def norm(s):
    s = unicodedata.normalize("NFKD", s).translate(str.maketrans("كیىۀةؤئ", "كييههوي"))
    return "".join(
        c for c in s if "ARABIC LETTER" in unicodedata.name(c, "") or c.isspace()
    ).split()


def gram(t, n):
    return {tuple(t[j : j + n]) for j in range(len(t) - n + 1)}


def run(raw, o):
    o.mkdir(exist_ok=True, parents=True)
    rows = []
    for r in csv.reader((raw / "forms.tsv").open(), delimiter="\t"):
        if r and r[0].startswith("BB"):
            rows.append((r[0], int(r[1]), norm(" ".join(r[2:]))))
    origin = "BB00183"
    ref = {p: t for id, p, t in rows if id == origin and p >= 8}
    # Index just the target 4-grams. Compare without crossing paragraph boundaries.
    prefixes = defaultdict(list)
    for p, t in ref.items():
        for j in range(len(t) - 3):
            prefixes[tuple(t[j : j + 4])].append((p, j))
    maximum = Counter()
    best = defaultdict(set)
    for a, b, t in rows:
        if a == origin:
            continue
        for i in range(len(t) - 3):
            for p, j in prefixes.get(tuple(t[i : i + 4]), ()):
                n = 4
                while i + n < len(t) and j + n < len(ref[p]) and t[i + n] == ref[p][j + n]:
                    n += 1
                if n > maximum[p]:
                    maximum[p] = n
                    best[p].clear()
                if n == maximum[p]:
                    best[p].add(
                        (a, b, j + 1, i + 1, sha256(" ".join(t[i : i + n]).encode()).hexdigest())
                    )
    results = []
    for p in ref:
        if not best[p]:
            results.append([p, 0, 0, "-", 0, 0, 0, "-"])
        for v in sorted(best[p])[:12]:
            results.append([p, maximum[p], len(best[p]), *v])
    write(
        o,
        "before-parallels",
        "paragraph longest_min4 ties other paragraph2 from1 from2 sha256",
        results,
    )
    start = gram(ref[9][:42], 3)
    inc = []
    for c in csv.reader((raw / "catalog.csv").open()):
        if not c or not c[0].startswith("BB") or c[0] == origin:
            continue
        k = len(start & gram(norm(c[4]), 3))
        if k:
            inc.append([k, c[0]])
    write(o, "before-openings", "common_trigrams work", sorted(inc, reverse=True))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
