"""Before and after the seven names. Distinguish conjunctions in the two phrases."""

import json
import sys
from pathlib import Path
from collections import Counter
from gate_month import EXCLUDE
from materials import cache, family, load, save
from alif import quran
from cycle_four import FOLD

OUT = Path(__file__).parent / "results/hereafter.json.gz"
A = ("الاخرة", "الاولي")
B = ("الاعلي", "الابهي")


def read(w, particles=False):
    for i, s in enumerate(w[:-1]):
        a = s.removeprefix("و")
        if particles and a.startswith("لل"):
            a = "ا" + a[1:]
        if a in A:
            b = A[1 - A.index(a)]
            sep = w[i + 1 : i + 3] == ["و", b]
            if w[i + 1] == "و" + b or sep:
                yield (
                    "time",
                    i + 1,
                    i + 2 + int(sep),
                    A.index(a),
                    i > 0 and w[i - 1] in ("في", "وفي"),
                )
        if a in B:
            b = B[1 - B.index(a)]
            sep = particles and w[i + 1 : i + 3] == ["و", b]
            if w[i + 1] == b or (particles and w[i + 1] == "و" + b) or sep:
                yield ("titles", i + 1, i + 2 + int(sep), B.index(a), False)


def census(rows, particles=False):
    counts = Counter()
    sites = []
    for k, n, t in rows:
        w = t.translate(FOLD).split()
        p = list(read(w, particles))
        if not p:
            continue
        for kind, a, b, rev, fi in p:
            counts[f"{kind}{rev}"] += 1
            if fi:
                counts[f"in{rev}"] += 1
        hits = []
        for _, s, e, r, f in [j for j in p if j[0] == "time"]:
            for _, a, b, t, _ in [j for j in p if j[0] == "titles"]:
                gap = s - b - 1 if a < s else a - e - 1
                if gap <= 19:
                    counts["near"] += 1
                hits.append([r, t, f, gap, a < s])
        sites.append((k, n, p, hits))
    return dict(counts=counts, sites=sites)


def run(path, ref):
    d = {"BB": [], "BH": [], "source": []}
    for k, n, t in cache(path):
        if k in ("BB00171", "BH00033"):
            d["source"].append((k, n, t))
        if family(k) not in EXCLUDE:
            d[k[:2]].append((k, n, t))
    d["Q"] = list(quran(ref))
    results = {key: census(rows) for key, rows in d.items()}
    results["extended"] = {key: census(rows, True) for key, rows in d.items()}
    return results


if __name__ == "__main__":
    data = run(*sys.argv[1:3])
    if "--save" in sys.argv:
        save(OUT, data)
    assert json.loads(json.dumps(data)) == load(OUT)
    print("Confirmed", OUT.name)
