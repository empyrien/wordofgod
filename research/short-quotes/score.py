"""Score the two readers' codes for the short quotations, after protocol.md.

Usage: python3 score.py [stage2]
Reads places.csv, reader-1.jsonl and reader-2.jsonl here, and writes result.json and explained.csv.
With stage2 it reads and writes the same names with the prefix "stage2-".
"""
import csv
import json
from collections import Counter
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
import sys

QUOTED = {"A", "T", "U"}
PRE = "stage2-" if sys.argv[1:] == ["stage2"] else ""


def read(name):
    with open(HERE / name, encoding="utf-8") as f:
        return {r["id"]: r for r in map(json.loads, filter(str.strip, f))}


def kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / n / n
    return round((po - pe) / (1 - pe), 3) if pe < 1 else 1.0


def fisher_greater(a, b, c, d):
    """One-sided Fisher p that the first row has the larger share: [[a, b], [c, d]]."""
    r1, c1, n = a + b, a + c, a + b + c + d
    total = comb(n, r1)
    return sum(comb(c1, k) * comb(n - c1, r1 - k) for k in range(a, min(r1, c1) + 1)) / total


def main():
    with open(HERE / f"{PRE}places.csv", encoding="utf-8") as f:
        places = list(csv.DictReader(f))
    r1, r2 = read(f"{PRE}reader-1.jsonl"), read(f"{PRE}reader-2.jsonl")
    assert all(p["place_id"] in r1 and p["place_id"] in r2 for p in places), "a reader skipped a place"
    ids = [p["place_id"] for p in places]
    rows = []
    for p in places:
        a, b = r1[p["place_id"]], r2[p["place_id"]]
        both_quoted = a["quoted"] in QUOTED and b["quoted"] in QUOTED
        explained = both_quoted and a["explains"] == "Y" and b["explains"] == "Y"
        rows.append(dict(p, q1=a["quoted"], q2=b["quoted"], e1=a["explains"], e2=b["explains"], m1=a["means"], m2=b["means"],
                         about1=a["about"], about2=b["about"], note1=a.get("note", ""), note2=b.get("note", ""),
                         explained=int(explained), letter=((a["means"] == "L") + (b["means"] == "L")) / 2))
    ex = [r for r in rows if r["explained"]]
    unmarked = [r for r in ex if r["marked"] == "0"]
    marked = [r for r in ex if r["marked"] == "1"]
    t1_sum = sum(r["letter"] for r in unmarked)
    t1 = dict(unmarked_explained=len(unmarked), letter_score_sum=t1_sum, holds=t1_sum <= 1,
              places=[r["place_id"] for r in unmarked if r["letter"] > 0])
    if len(marked) >= 3:
        a = sum(r["letter"] > 0 for r in marked)
        c = sum(r["letter"] > 0 for r in unmarked)
        p = fisher_greater(a, len(marked) - a, c, len(unmarked) - c)
        t2 = dict(marked_explained=len(marked), marked_L=a, unmarked_L=c, p=round(p, 4), unadjusted=True)
    else:
        t2 = dict(marked_explained=len(marked), decided=False, reason="fewer than three marked explained quotations")
    result = dict(
        places=len(rows),
        marked=sum(r["marked"] == "1" for r in rows),
        quoted_by_reader=[dict(Counter(r["q1"] for r in rows)), dict(Counter(r["q2"] for r in rows))],
        both_A=sum(r["q1"] == "A" and r["q2"] == "A" for r in rows),
        both_W=sum(r["q1"] == "W" and r["q2"] == "W" for r in rows),
        both_quoted=sum(r["q1"] in QUOTED and r["q2"] in QUOTED for r in rows),
        explained=len(ex),
        means_by_reader=[dict(Counter(r["m1"] for r in rows)), dict(Counter(r["m2"] for r in rows))],
        kappa=dict(quoted=kappa([r1[i]["quoted"] for i in ids], [r2[i]["quoted"] for i in ids]),
                   explains=kappa([r1[i]["explains"] for i in ids], [r2[i]["explains"] for i in ids]),
                   means=kappa([r1[i]["means"] for i in ids], [r2[i]["means"] for i in ids])),
        test1=t1, test2=t2,
        any_M_or_L=[r["place_id"] for r in rows if {r["m1"], r["m2"]} & {"M", "L"}],
        qayyum_explained=[r["place_id"] for r in ex if r["source"] == "BB00002"],
    )
    (HERE / f"{PRE}result.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    fields = ["place_id", "pin", "paragraph", "source", "source_paragraph", "length", "marked", "q1", "q2", "e1", "e2",
              "m1", "m2", "about1", "about2", "explained", "note1", "note2"]
    with open(HERE / f"{PRE}explained.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(sorted(rows, key=lambda r: r["place_id"]))
    print(json.dumps(result, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
