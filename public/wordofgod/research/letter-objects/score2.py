"""Score the second part (protocol-2.md) and the whole frame.

python3 score2.py   reads places.csv, places-2.csv, test1.json and readers-1.jsonl to readers-12.jsonl here;
writes codes-2.csv (the 446) and result-2.json (the 446 alone and all 546 pooled).
Odd-numbered readers are the first reader of a place, even-numbered the second.
"""
import csv
import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("letter_objects_score", HERE / "score.py")
sc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sc)


def readers(numbers):
    out = {}
    for i in numbers:
        out.update(sc.load(f"readers-{i}.jsonl"))
    return out


def code(places, first, second):
    rows = []
    for p in places:
        if p["place_id"] not in first or p["place_id"] not in second:
            raise ValueError(f"no reading for {p['place_id']}")
        a, b = first[p["place_id"]], second[p["place_id"]]
        sa, sb = a["step"].strip().upper(), b["step"].strip().upper()
        ra = a.get("source", "").strip().upper() if sa == "Y" else ""
        rb = b.get("source", "").strip().upper() if sb == "Y" else ""
        agreed = sa == sb == "Y"
        rows.append(dict(place_id=p["place_id"], text=p["text"], paragraph=p["paragraph"], touch=p["touch"],
                         step_1=sa, step_2=sb, source_1=ra, source_2=rb, object_1=a.get("object", ""),
                         object_2=b.get("object", ""), agreed_step=int(agreed),
                         agreed_source=ra if agreed and ra == rb else ""))
    return rows


def summary(rows):
    steps = [r for r in rows if r["agreed_step"]]
    n, k = len(steps), sum(r["agreed_source"] == "A" for r in steps)
    p = sc.binom_cdf(k, n, sc.THIRD) if n else None
    ub = sc.upper(k, n) if n else None
    if n < 10:
        decision = "cannot decide: fewer than 10 agreed steps"
    elif k / n >= sc.THIRD:
        decision = "usual object"
    elif ub < sc.THIRD:
        decision = "not a usual object"
    else:
        decision = "cannot decide"
    return dict(
        places=len(rows),
        steps_reader_1=sum(r["step_1"] == "Y" for r in rows), steps_reader_2=sum(r["step_2"] == "Y" for r in rows),
        agreed_steps=n, agreed_source=sum(bool(r["agreed_source"]) for r in steps),
        sources=dict(Counter(r["agreed_source"] or "disagree" for r in steps)),
        A_by_either_reader_any_place=sum("A" in (r["source_1"], r["source_2"]) for r in rows),
        agreed_steps_touching_bab=sum(str(r["touch"]) == "1" for r in steps),
        kappa_step=sc.kappa([(r["step_1"], r["step_2"]) for r in rows]),
        kappa_source=sc.kappa([(r["source_1"], r["source_2"]) for r in steps]),
        test2=dict(k=k, n=n, share=round(k / n, 3) if n else None, upper95=round(ub, 3) if ub is not None else None,
                   p_below_third=float(f"{p:.3g}") if p is not None else None, decision=decision),
    )


def main():
    with open(HERE / "places.csv", encoding="utf-8") as f:
        p1 = list(csv.DictReader(f))
    with open(HERE / "places-2.csv", encoding="utf-8") as f:
        p2 = list(csv.DictReader(f))
    rows1 = code(p1, readers([1, 3]), readers([2, 4]))
    rows2 = code(p2, readers([5, 7, 9, 11]), readers([6, 8, 10, 12]))
    with open(HERE / "codes-2.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows2[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows2)
    test1 = json.loads((HERE / "test1.json").read_text(encoding="utf-8"))
    pooled = summary(rows1 + rows2)
    ps = sorted([("test1", test1["p_more"]), ("test2", pooled["test2"]["p_below_third"] if pooled["test2"]["p_below_third"] is not None else 1.0)], key=lambda x: x[1])
    holm, run = {}, 0.0
    for i, (name, p) in enumerate(ps):
        run = max(run, min(1.0, p * (len(ps) - i)))
        holm[name] = float(f"{run:.3g}")
    result = dict(first_100=summary(rows1), other_446=summary(rows2), all_546=pooled, holm=holm)
    (HERE / "result-2.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
