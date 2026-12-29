"""Written after the results: what the plain reading scores, what the lenient count gives, and how large an effect is excluded. Usage: python3 extra.py"""
import csv, json, random
from math import comb
from pathlib import Path
HERE = Path(__file__).resolve().parent


def fisher(a, n, b, m):
    k = a + b
    return sum(comb(n, i) * comb(m, k - i) for i in range(a, min(n, k) + 1)) / comb(n + m, k)


def upper(a, n):
    """Upper end of the one-sided 95% interval for a share of a in n."""
    lo, hi = a / n, 1.0
    for _ in range(60):
        p = (lo + hi) / 2
        lo, hi = (p, hi) if sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(a + 1)) > .05 else (lo, p)
    return round(hi, 3)


def rows(name):
    with (HERE / name).open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def power(n, m, base, share, rng=random.Random(58)):
    """How often the Fisher test reaches .025 if the rule is right in `share` of n and the outside rate is `base` in m."""
    return sum(fisher(sum(rng.random() < share for _ in range(n)), n, sum(rng.random() < base for _ in range(m)), m) <= .025 for _ in range(2000)) / 2000


main = rows("tested.csv")
half = lambda r, want: ((r["reader 1"] in want) + (r["reader 2"] in want)) / 2
terms = {r["id"]: r["code"] for f in ("terms-1.csv", "terms-more-1.csv") for r in rows(f)}
terms2 = {r["id"]: r["code"] for f in ("terms-2.csv", "terms-more-2.csv") for r in rows(f)}
m1, m2 = ({r["id"]: r["code"] for r in rows(f"meanings-{k}.csv")} for k in (1, 2))
G, X = ([i for i in terms if terms[i] == terms2[i] == c] for c in "GX")
ma = lambda s: sum(m1[i] == m2[i] and m1[i] in "MA" for i in s)
out = {"main sample": {
           "right by the rule": sum(half(r, {r["rule predicts"]}) for r in main), "right by the plain reading": sum(half(r, {r["plain reading predicts"]}) for r in main),
           "right by the rule, G and D only": sum(half(r, {r["rule predicts"]}) for r in main if r["term code"] in "GD"),
           "right by the plain reading, G and D only": sum(half(r, {r["plain reading predicts"]}) for r in main if r["term code"] in "GD"),
           "G explained as M, upper bound": upper(3, len(G)), "G explained as M or A": f"{ma(G)} of {len(G)}", "X explained as M or A": f"{ma(X)} of {len(X)}",
           "Fisher p for M or A": round(fisher(ma(G), len(G), ma(X), len(X)), 4)},
       "verses": {"G explained as M, upper bound": upper(3, 17)},
       "power of the Fisher test": {f"rule right in {s:.0%}": {"main sample": power(41, 271, 16 / 271, s), "verses": power(17, 38, 7 / 38, s)} for s in (.3, .5, .7)}}
(HERE / "extra.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(json.dumps(out, indent=1))
