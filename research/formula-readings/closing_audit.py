"""Inspect raw spelling and continued alignment at all 63 places originally labeled 'C'.
No semantic inference from a later match. Keep the actual text out of the repository."""

import sys
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

from closing import HERE, data, read, write


def agreement(x, y):
    for j, (s, t) in enumerate(zip(x, y)):
        if s != t:
            return j
    return min(len(x), len(y))


def run(r, o, path):
    keys = [v for v in read(HERE / "data" / "closing-key.csv") if v["role"] == "change"]
    records = {v["id"]: v for v in read(HERE / "data" / "closing-sample.csv")}
    source, _ = data(r)
    need = {records[q["sample"]]["work" + str(j)] for q in keys for j in (1, 2)}
    original = defaultdict(list)
    with (r / "forms.tsv").open() as f:
        for row in f:
            if row[:7] in need:
                p, par, *x = row.rstrip("\n").split("\t")
                original[p].extend(x)
    rows = []
    audit = []
    for q in sorted(keys, key=lambda z: z["sample"]):
        case = q["sample"]
        t = records[case]
        k = int(q["k"])
        y = []
        body = []
        meta = []
        for j in "12":
            p = t["work" + j]
            i = int(t["start" + j]) - 1
            view = source[p][-1]
            raw = original[p]
            assert len(view) == len(raw)
            d = i + 3 + k
            y.append(view[d : i + 19])
            meta.extend([p, d + 1, sha256(raw[d].encode()).hexdigest()])
            body.extend([" ".join(raw[max(0, i - 8) : d]), raw[d], " ".join(raw[d + 1 : d + 12])])
        a, b = y
        assert a[0] != b[0]
        small = []
        for u, v in [(1, 1), (2, 1), (1, 2), (0, 1), (1, 0)]:
            small.append(agreement(a[u:], b[v:]))
        rows.append([case, q["both"], k, 15 - k, *meta, *small])
        audit.append([case, *body])
    write(
        o,
        "closing-audit",
        "sample both k left work1 first1 form1 work2 first2 form2 same after21 after12 after01 after10",
        rows,
    )
    write(path, "closing-original", "sample before1 term1 after1 before2 term2 after2", audit)
    for q in ("1", "all"):
        subset = [x for x in rows if q == "all" or x[1] == q]
        print(
            q,
            len(subset),
            sum(x[10] >= 2 for x in subset),
            sum(max(x[10:]) >= 2 for x in subset),
            sum(x[3] >= 2 for x in subset),
        )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
