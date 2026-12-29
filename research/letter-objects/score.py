"""Score test 2 of protocol.md from the readers' codes, and join test 1.

python3 score.py   reads places.csv, test1.json and readers-*.jsonl here; writes codes.csv and result.json.
Readers 1 and 2 read P001-P050, readers 3 and 4 read P051-P100. Each place has a first and a second reader.
"""
import csv
import json
import math
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
THIRD = 1 / 3


def load(name):
    with open(HERE / name, encoding="utf-8") as f:
        return {r["id"]: r for r in map(json.loads, filter(str.strip, f))}


def binom_cdf(k, n, p):
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1))


def upper(k, n, alpha=.05):
    """One-sided Clopper-Pearson upper bound."""
    if k == n:
        return 1.0
    lo, hi = k / n, 1.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if binom_cdf(k, n, mid) > alpha:
            lo = mid
        else:
            hi = mid
    return hi


def kappa(pairs):
    n = len(pairs)
    if not n:
        return None
    po = sum(a == b for a, b in pairs) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[x] * cb[x] for x in set(ca) | set(cb)) / n / n
    return round((po - pe) / (1 - pe), 2) if pe < 1 else 1.0


def main():
    with open(HERE / "places.csv", encoding="utf-8") as f:
        places = list(csv.DictReader(f))
    first = {**load("readers-1.jsonl"), **load("readers-3.jsonl")}
    second = {**load("readers-2.jsonl"), **load("readers-4.jsonl")}
    rows, steps = [], []
    for p in places:
        a, b = first[p["place_id"]], second[p["place_id"]]
        sa, sb = a["step"].strip().upper(), b["step"].strip().upper()
        ra = a.get("source", "").strip().upper() if sa == "Y" else ""
        rb = b.get("source", "").strip().upper() if sb == "Y" else ""
        agreed = sa == sb == "Y"
        source = ra if agreed and ra == rb else ""
        rows.append(dict(place_id=p["place_id"], text=p["text"], paragraph=p["paragraph"], touch=p["touch"],
                         step_1=sa, step_2=sb, source_1=ra, source_2=rb, object_1=a.get("object", ""),
                         object_2=b.get("object", ""), agreed_step=int(agreed), agreed_source=source))
        if agreed:
            steps.append(rows[-1])
    with open(HERE / "codes.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    n = len(steps)
    k = sum(r["agreed_source"] == "A" for r in steps)
    test1 = json.loads((HERE / "test1.json").read_text(encoding="utf-8"))
    p2 = binom_cdf(k, n, THIRD) if n else None
    ub = upper(k, n) if n else None
    if n < 10:
        decision = "cannot decide: fewer than 10 agreed steps"
    elif k / n >= THIRD:
        decision = "usual object"
    elif ub < THIRD:
        decision = "not a usual object"
    else:
        decision = "cannot decide"
    ps = sorted([("test1", test1["p_more"]), ("test2", p2 if p2 is not None else 1.0)], key=lambda x: x[1])
    holm, run = {}, 0.0
    for i, (name, p) in enumerate(ps):
        run = max(run, min(1.0, p * (len(ps) - i)))
        holm[name] = round(run, 5)
    either = sum("A" in (r["source_1"], r["source_2"]) for r in rows)
    result = dict(
        places=len(rows),
        steps_reader_1=sum(r["step_1"] == "Y" for r in rows), steps_reader_2=sum(r["step_2"] == "Y" for r in rows),
        agreed_steps=n, agreed_source=sum(bool(r["agreed_source"]) for r in steps),
        sources=dict(Counter(r["agreed_source"] or "disagree" for r in steps)),
        A_by_either_reader_any_place=either,
        test1=test1,
        test2=dict(k=k, n=n, share=round(k / n, 3) if n else None, upper95=round(ub, 3) if ub is not None else None,
                   p_below_third=round(p2, 5) if p2 is not None else None, decision=decision),
        holm=holm,
        kappa_step=kappa([(r["step_1"], r["step_2"]) for r in rows]),
        kappa_source=kappa([(r["source_1"], r["source_2"]) for r in steps]),
        agreed_steps_touching_bab=sum(r["touch"] == "1" for r in steps),
    )
    (HERE / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
