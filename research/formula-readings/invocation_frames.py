"""Seal the wider frames. Collect verb clusters separately from the forecast test.
python3 -B invocation_frames.py RAW OUT PRIVATE
"""

import csv
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path

from invocations import AUTHORS, alphabet, records, runs, tag, write

KNOWN = set("الباقي الكافي المغني الدائم الحكيم الرحيم القادر العليم الغالب".split())


def xshape(v):
    return v.startswith("است") and v.endswith("ت") and len(v) >= 6


def main(raw, out, priv):
    out.mkdir(exist_ok=True, parents=True)
    priv.mkdir(exist_ok=True, parents=True)
    stats = defaultdict(Counter)
    _, t = alphabet(raw)
    anchors = []
    hidden = []
    first = {}
    clusters = []
    read = []
    members = Counter()
    for p, f, l, b, x in records(raw, AUTHORS):
        w = [t[i] for i in x]

        def ref(i):
            return bisect_right(b, i) + 1

        s = stats[p[:2]]
        s["works"] += 1
        frame = [
            i
            for i in range(len(w) - 3)
            if w[i + 1] == "الذي" and w[i + 2] == "به" and len(w[i]) >= 5 and w[i].startswith("ال")
        ]
        s["all"] += len(frame)
        for k, g in enumerate(runs(frame), 1):
            labels = {w[i] for i in g}
            if len(g) < 4 or len(labels) < 3:
                continue
            first[p[:2], f] = min(p, first.get((p[:2], f), p))
            s["runs"] += 1
            s["eligible"] += len(g)
            shared = len(labels & KNOWN)
            for h, i in enumerate(g, 1):
                anchors.append(
                    [p, f, ref(i), k, len(g), h, i + 1, w[i], shared, tag(" ".join(w[i : i + 5]))]
                )
                hidden.append([p, i + 1, w[i], w[i + 3], w[i + 4] if i + 4 < len(w) else ""])
        starts = [i for i, v in enumerate(w) if xshape(v)]
        for k, g in enumerate(runs(starts), 1):
            if len(set(w[i] for i in g)) < 3:
                continue
            s["clusters"] += 1
            for h, i in enumerate(g, 1):
                clusters.append([p, f, ref(i), k, h, len(g), i + 1, tag(w[i])])
                read.append([p, k, i + 1, w[i], " ".join(w[max(0, i - 8) : i + 5])])
    index = []
    for row in sorted(anchors):
        p, f = row[:2]
        use = first[p[:2], f] == p
        index.append([*row, int(use)])
        if use:
            members[row[7]] += 1
    known = {
        a["name"]
        for a in csv.DictReader((Path(__file__).parent / "data" / "invocation-bank.csv").open())
    }
    mix = sorted(set(members) - known, key=lambda y: tag("invocations27w " + y))
    write(
        out,
        "invocation-wide",
        "work family paragraph run length rank at name shared sha256 retained",
        index,
    )
    write(out, "invocation-mix", "token name", [["W%03d" % j, n] for j, n in enumerate(mix, 1)])
    write(
        out,
        "invocation-clusters",
        "work family paragraph group rank length at sha256",
        sorted(clusters),
    )
    fields = "works all runs eligible clusters".split()
    write(
        out,
        "invocation-totals",
        "author " + " ".join(fields),
        [[k, *(stats[k][s] for s in fields)] for k in AUTHORS],
    )
    write(priv, "wider-verbs", "work at name verb next", hidden)
    write(priv, "cluster-words", "work group at verb words", read)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
