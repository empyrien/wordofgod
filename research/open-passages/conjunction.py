"""Retrospective question about BH02252. How often do all four jumps use 'and'?
python3 -B conjunction.py RAW DATA
"""

import csv
import sys
from collections import Counter
from pathlib import Path

from repeated import points, switches
from strips import records, write


def examine(raw, data):
    with (raw / "forms-index.tsv").open() as f:
        (conjunction,) = [int(i) for i, _, v in map(str.split, f) if v == "و"]
    counts = Counter()
    example = []
    for pin, family, lang, breaks, w in records(raw, ("BB", "BH")):
        for d in (18, 19, 20):
            accepted = points(w, d)
            for i in sorted(accepted):
                if i < 4:
                    continue
                path = switches(i, accepted, d)
                if len(path) < 4 or path[-1] + d + 8 >= len(w):
                    continue
                n = sum(w[j] == conjunction for j in path)
                counts[d, pin[:2], lang, n] += 1
                if pin == "BH02252" and d == 19 and i == 5:
                    assert n == 4
                    example.extend([(j + 1, j + d + 1, j + d + 2) for j in path])
    assert len(example) == 4
    rows = []
    with (data / "repeat-counts.csv").open() as f:
        for r in csv.DictReader(f):
            d, a, l = int(r["distance"]), r["author"], r["language"]
            v = [counts[d, a, l, k] for k in range(5)]
            assert sum(v) == int(r["complete"])
            rows.append([d, a, l, *v])
    write(data, "and-counts", "distance author language zero one two three four", rows)
    write(data, "and-places", "first repeat resume", example)


if __name__ == "__main__":
    examine(*map(Path, sys.argv[1:]))
