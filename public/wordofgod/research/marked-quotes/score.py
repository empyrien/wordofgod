"""Score the two readers' codes for the marked places, after protocol.md.

Usage: python3 score.py
Reads places.csv, reader-1.jsonl and reader-2.jsonl here, and the codes of the short-quotation study for the
comparison group. Writes result.json and explained.csv.
"""
import csv
import importlib.util
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SQ = HERE.parent / "short-quotes"
_spec = importlib.util.spec_from_file_location("short_quotes_score", SQ / "score.py")
sq = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sq)
QUOTED, kappa, fisher_greater = sq.QUOTED, sq.kappa, sq.fisher_greater


def read(name):
    with open(HERE / name, encoding="utf-8") as f:
        return {r["id"]: r for r in map(json.loads, filter(str.strip, f))}


def earlier():
    """Explained quotations of the short-quotation study, both stages, from its explained tables."""
    rows = []
    for name in ["explained.csv", "stage2-explained.csv"]:
        with open(SQ / name, encoding="utf-8") as f:
            rows += [r for r in csv.DictReader(f) if r["explained"] == "1"]
    return rows


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    out, top = [0.0] * len(ps), 0.0
    for k, i in enumerate(order):
        top = max(top, min(1.0, (len(ps) - k) * ps[i]))
        out[i] = round(top, 4)
    return out


def main():
    with open(HERE / "places.csv", encoding="utf-8") as f:
        places = list(csv.DictReader(f))
    r1, r2 = read("reader-1.jsonl"), read("reader-2.jsonl")
    assert all(p["place_id"] in r1 and p["place_id"] in r2 for p in places), "a reader skipped a place"
    ids = [p["place_id"] for p in places]
    rows = []
    for p in places:
        a, b = r1[p["place_id"]], r2[p["place_id"]]
        explained = a["quoted"] in QUOTED and b["quoted"] in QUOTED and a["explains"] == "Y" and b["explains"] == "Y"
        rows.append(dict(p, q1=a["quoted"], q2=b["quoted"], e1=a["explains"], e2=b["explains"], m1=a["means"], m2=b["means"],
                         about1=a["about"], about2=b["about"], note1=a.get("note", ""), note2=b.get("note", ""),
                         explained=int(explained), any_L=int("L" in (a["means"], b["means"])),
                         both_L=int(a["means"] == b["means"] == "L")))
    ex = [r for r in rows if r["explained"]]
    old = earlier()
    unmarked = [r for r in old if r["marked"] == "0"]
    old_marked = [r for r in old if r["marked"] == "1"]
    tests = {}
    if len(ex) >= 5:
        for name, key in [("test1_any_reader", "any_L"), ("test2_both_readers", "both_L")]:
            a = sum(r[key] for r in ex)
            if key == "any_L":
                c = sum("L" in (r["m1"], r["m2"]) for r in unmarked)
            else:
                c = sum(r["m1"] == r["m2"] == "L" for r in unmarked)
            p = fisher_greater(a, len(ex) - a, c, len(unmarked) - c)
            tests[name] = dict(marked_explained=len(ex), marked_L=a, unmarked_explained=len(unmarked), unmarked_L=c,
                               p=round(p, 4))
        for t, adj in zip(tests.values(), holm([t["p"] for t in tests.values()])):
            t["p_holm"] = adj
            t["supported"] = adj < .05
    else:
        tests["decided"] = False
        tests["reason"] = f"{len(ex)} explained quotations, 5 needed"
    pooled = ex + old_marked
    result = dict(
        places=len(rows),
        cued=sum(r["cued"] == "1" for r in rows),
        quoted_by_reader=[dict(Counter(r["q1"] for r in rows)), dict(Counter(r["q2"] for r in rows))],
        both_A=sum(r["q1"] == "A" and r["q2"] == "A" for r in rows),
        both_W=sum(r["q1"] == "W" and r["q2"] == "W" for r in rows),
        both_quoted=sum(r["q1"] in QUOTED and r["q2"] in QUOTED for r in rows),
        explained=len(ex),
        explained_cued=sum(r["cued"] == "1" for r in ex),
        means_by_reader=[dict(Counter(r["m1"] for r in rows)), dict(Counter(r["m2"] for r in rows))],
        kappa=dict(quoted=kappa([r1[i]["quoted"] for i in ids], [r2[i]["quoted"] for i in ids]),
                   explains=kappa([r1[i]["explains"] for i in ids], [r2[i]["explains"] for i in ids]),
                   means=kappa([r1[i]["means"] for i in ids], [r2[i]["means"] for i in ids])),
        tests=tests,
        pooled_with_earlier_marked=dict(explained=len(pooled),
                                        any_L=sum(int(r.get("any_L", "L" in (r["m1"], r["m2"]))) for r in pooled)),
        any_M_or_L=[r["place_id"] for r in rows if {r["m1"], r["m2"]} & {"M", "L"}],
    )
    (HERE / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    fields = ["place_id", "pin", "paragraph", "source", "source_paragraph", "length", "marker", "cued", "q1", "q2", "e1",
              "e2", "m1", "m2", "about1", "about2", "explained", "any_L", "both_L", "note1", "note2"]
    with open(HERE / "explained.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(sorted(rows, key=lambda r: r["place_id"]))
    print(json.dumps(result, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
