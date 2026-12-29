"""Closing figures: the comparison in Arabic only, without the speeches, and the places that speak of letters or numbers.

Usage: python3 summary.py
Written after the result was known. Writes summary.json.
"""
import csv
import json
from collections import Counter
from math import comb
from pathlib import Path

H = Path(__file__).resolve().parent


def rows(name):
    return list(csv.DictReader(open(H / name, encoding="utf-8")))


def fisher(a, b, c, d):
    """One-sided: a of a+b against c of c+d, chance of a or more."""
    n, k = a + b + c + d, a + c
    return sum(comb(a + b, i) * comb(c + d, k - i) for i in range(a, min(a + b, k) + 1)) / comb(n, k)


after = rows("after.csv")
kinds = [{r["id"]: r["code"] for r in rows(f"kind-{i}.csv")} for i in (1, 2)]
speech = {i for i in kinds[0] if kinds[0][i] == kinds[1][i] == "S"}
table = {}
for name, keep in (("as drawn", lambda r: True), ("without speeches", lambda r: r["id"] not in speech),
                   ("Arabic, without speeches", lambda r: r["id"] not in speech and r["language"] == "Arabic"),
                   ("Persian, without speeches", lambda r: r["id"] not in speech and r["language"] == "Persian")):
    c = {k: Counter(r["verdict"] for r in after if r["drawn"] == "yes" and r["kind"] == k and keep(r)) for k in ("bab", "quran")}
    t = {k: sum(v.values()) for k, v in c.items()}
    a, b = c["bab"]["not found"], c["quran"]["not found"]
    table[name] = dict(bab=dict(c["bab"]), quran=dict(c["quran"]), p=round(fisher(a, t["bab"] - a, b, t["quran"] - b), 5) if t["quran"] else None)
read = [(r["id"], r) for n in ("reader-A.csv", "reader-C.csv") for r in rows(n)]
other = {r["id"]: r for n in ("reader-B.csv", "reader-D.csv") for r in rows(n)}
where = {r["id"]: r for n in ("places.csv", "places-rest.csv") for r in rows(n) if r["id"]}
letters = [dict(id=i, pin=where[i]["pin"], paragraph=where[i]["paragraph"], kind=r["kind"], first=r["first"], last=r["last"])
           for i, r in read if r["source"] == other[i]["source"] == "B" and r["letters"] == other[i]["letters"] == "y"]
places = [r for r in rows("places.csv") if r["kind"] == "bab"]
out = dict(comparison=table, speeches=len(speech), places=len(places), found_in_first_step=sum(r["first_step"] == "found" for r in places),
           quoted_stretches=sum(r["kind"] == "bab" for r in after), letters_or_numbers=letters)
(H / "summary.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
print(json.dumps(out, indent=1, ensure_ascii=False))
