"""Test 1: is the Wáw of the six a key of both authors? Usage: python3 score.py"""
import csv, json
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
places = {r["id"]: r for r in csv.DictReader(open(HERE / "places.csv", encoding="utf-8"))}


def codes(tag):
    out = {}
    for s in "12":
        for line in open(HERE / f"codes-{s}{tag}.csv", encoding="utf-8"):
            if line.strip():
                i, c, w = (line.rstrip("\n").split(",", 2) + ["", ""])[:3]
                out[i.strip()] = (c.strip().upper(), w.strip())
    return out


def kappa(x, y):
    n, po = len(x), sum(a == b for a, b in zip(x, y)) / len(x)
    pe = sum(x.count(v) * y.count(v) for v in set(x) | set(y)) / n ** 2
    return round((po - pe) / (1 - pe), 2) if pe < 1 else None


def fisher(a, b, c, d):
    """One-sided p that the share a of a+b is above the share c of c+d."""
    n, k, m = a + b + c + d, a + c, a + b
    return sum(comb(k, i) * comb(n - k, m - i) for i in range(a, min(k, m) + 1)) / comb(n, m)


A, B = codes("a"), codes("b")
assert set(A) == set(B) == set(places), (set(places) - set(A), set(places) - set(B))
means = lambda c: bool(set(c) & set("SGO"))
res = {"agreement": {}}
for name, f in {"any meaning": means, "six": lambda c: "S" in c, "guardianship": lambda c: "G" in c}.items():
    x, y = [f(A[i][0]) for i in places], [f(B[i][0]) for i in places]
    res["agreement"][name] = {"same": round(sum(p == q for p, q in zip(x, y)) / len(x), 3), "kappa": kappa(x, y)}
table = {}
for au in ("BH", "BB"):
    mine = [i for i in places if places[i]["author"] == au]
    t = lambda f, how=all: sorted({places[i]["text"] for i in mine if how(f(r[i][0]) for r in (A, B))})
    both, six, guard, alif = t(means), t(lambda c: "S" in c), t(lambda c: "G" in c), t(lambda c: "A" in c)
    table[au] = {"places": len(mine), "texts": len({places[i]["text"] for i in mine}), "texts_with_a_meaning": both,
                 "six": six, "guardianship": guard, "alif_between": alif,
                 "six_by_either_reader": t(lambda c: "S" in c, any), "meaning_by_either_reader": len(t(means, any))}
res["authors"] = table
h, b = table["BH"], table["BB"]
a, n, c, m = len(h["six"]), len(h["texts_with_a_meaning"]), len(b["six"]), len(b["texts_with_a_meaning"])
res["prediction_A"] = {"six": a, "of": n, "holds": a > n / 2}
res["prediction_B"] = {"six": c, "needed": 3, "holds": c >= 3}
p1, p2 = fisher(a, n - a, c, m - c), json.load(open(HERE / "parable.json", encoding="utf-8"))["p"]
lo, hi = sorted((p1, p2))
res["comparison"] = {"p": p1, "parable_p": p2, "adjusted": {"smaller": min(1, 2 * lo), "larger": min(1, max(2 * lo, hi))}}
(HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1))
