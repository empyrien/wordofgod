"""Verify original paragraph and written forms for the addresses discussed in the report."""

from pathlib import Path
import sys
import json
from collections import defaultdict
from traverse import records, write, load, rawwords, catalogue, val
from stage import records as raw_records, normalize
from bridge_audit import tagged


def main(original, collection, out):
    t = records(original)
    runs, _ = catalogue(t)
    ext = json.loads((out / "traverse-extension.json").read_text())["labels"]
    rr = load(out / "traverse-scored.json.gz")
    points = defaultdict(set)
    targets = defaultdict(list)
    found = defaultdict(list)
    for uid, c in ext.items():
        if c["role"] != "linked" or c["n"] not in (5, 8, 9, 10):
            continue
        r = rr[c["rule"]][c["index"]]
        k, i, j = runs[r["h"]]
        m, x, y = runs[r["g"]]
        points[k].update(range(i, j + len(r["offsets"])))
        points[m].update(range(x, y))
        points[m].update(p - 1 for p in c["loc"][1])
        w = rawwords(t, c["loc"])
        for a, b in {
            5: [(5, 8)],
            8: [(4, 9), (4, 6), (11, 12)],
            9: [(4, 8)],
            10: [(1, 9), (1, 5)],
        }[c["n"]]:
            key = f"{c['n']}/{a}-{b}"
            targets[w[a - 1]].append((w[a - 1 : b], key))
            found[key] = []
    for k, w in t.items():
        for i, v in enumerate(w):
            if v in targets:
                for seq, key in targets[v]:
                    if w[i : i + len(seq)] == seq:
                        found[key].append([k, i + 1])
    points["BH00125"].update(range(2724, 2729))
    data = {}
    for k, _, raw in raw_records(Path(collection), "BH"):
        if k not in points:
            continue
        words = list(tagged(raw))
        assert tuple(normalize(v) for n, v in words) == t[k]
        data[k] = [[i + 1, *words[i], val(t[k][i])] for i in sorted(points[k])]
    assert data.keys() == points.keys()
    print({k: len(v) for k, v in found.items()})
    write(dict(witnesses=data, other_occurrences=found), out / "traverse-witness.json")


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]))
