"""The comparison of addendum 2 and a table of every place. Usage: python3 after.py"""
import csv, json, sys
from collections import Counter
from math import comb
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
from score import RULE, PLAIN


def read(*names):
    out = {}
    for n in names:
        with (HERE / n).open(encoding="utf-8", newline="") as fh:
            out.update({r["id"]: r for r in csv.DictReader(fh)})
    return out


def fisher(a, n, b, m):
    """Chance of at least a of n when a + b of n + m are drawn."""
    k = a + b
    return sum(comb(n, i) * comb(m, k - i) for i in range(a, min(n, k) + 1)) / comb(n + m, k)


place, split = read("places.csv", "places-more.csv"), read("split.csv", "split-more.csv")
t1, t2 = read("terms-1.csv", "terms-more-1.csv"), read("terms-2.csv", "terms-more-2.csv")
e1, e2 = read("meanings-1.csv"), read("meanings-2.csv")
ids = sorted(t1)
term = {i: t1[i]["code"] for i in ids if t1[i]["code"] == t2[i]["code"]}
both = {i: e1[i]["code"] if e1[i]["code"] == e2[i]["code"] else "" for i in ids}
res = {}
for label, sel in (("both samples", ids), ("first sample", [i for i in ids if i[0] == "E"]), ("second sample", [i for i in ids if i[0] == "F"])):
    g, x = [i for i in sel if term.get(i) == "G"], [i for i in sel if term.get(i) == "X"]
    a, b = sum(both[i] == "M" for i in g), sum(both[i] == "M" for i in x)
    res[label] = {"terms about God": len(g), "explained as the Manifestation": a, "terms outside the rule": len(x), "explained as the Manifestation ": b,
                  "Fisher p": round(fisher(a, len(g), b, len(x)), 5)}
res["meanings by term code, both readers agreed"] = {c: dict(Counter(both[i] or "readers differ" for i in ids if term.get(i) == c)) for c in "GDWPBUX"}
(HERE / "after.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
with (HERE / "tested.csv").open("w", encoding="utf-8", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["id", "text", "paragraph", "term", "explanation", "term code", "rule predicts", "plain reading predicts", "reader 1", "reader 2", "link"])
    for i in ids:
        c = term.get(i, "X")
        if c != "X":
            w.writerow([i, place[i]["text"], place[i]["paragraph"], split[i]["term"], split[i]["explanation"], c, RULE[c], PLAIN[c], e1[i]["code"], e2[i]["code"], place[i]["link"]])
print(json.dumps(res, ensure_ascii=False, indent=1))
