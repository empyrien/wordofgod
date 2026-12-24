"""Score the blind readings of INBA 29 against the typed text and the names-order rule.

usage: python3 score.py places.json readings.json results.csv results.json
"""

import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "names-order"))
import check  # noqa: E402


def norm(word):
    if "?" in word:
        return "?"
    found = check.words(word)
    return "".join(found)


def triple(answer):
    if not answer or not all(answer.get(k) for k in ("w1", "w2", "w3")):
        return None
    return " ".join(norm(answer[k]) for k in ("w1", "w2", "w3"))


def clopper_pearson_upper(k, n, alpha=0.05):
    """One-sided upper bound for a binomial share, by bisection."""
    from math import comb
    if k == n:
        return 1.0
    lo, hi = k / n, 1.0
    for _ in range(100):
        mid = (lo + hi) / 2
        tail = sum(comb(n, i) * mid ** i * (1 - mid) ** (n - i) for i in range(k + 1))
        lo, hi = (mid, hi) if tail > alpha else (lo, mid)
    return round(hi, 3)


def main():
    places = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))["places"]
    readings = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    by_reader = {}
    for block in readings["readers"]:
        for answer in block["answers"]:
            by_reader.setdefault(answer["place"], {})[block["reader"]] = answer
    rows = []
    for p in places:
        answers = by_reader.get(p["place"], {})
        a, b = triple(answers.get("A")), triple(answers.get("B"))
        predicted, typed = p["predicted"], " ".join(norm(w) for w in p["typed"].split())
        if a is None or b is None or a != b:
            verdict = "unresolved"
        elif a == typed:
            verdict = "as typed"
        elif a == predicted:
            verdict = "as predicted"
        else:
            verdict = "other"
        rows.append({
            "place": p["place"], "kind": p["kind"], "opening_page": p["opening_page"],
            "epithet": p["epithet"], "predicted": predicted, "typed": p["typed"],
            "reader_a": a or "", "reader_b": b or "", "verdict": verdict,
        })
    with open(sys.argv[3], "w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(sorted(rows, key=lambda r: (r["kind"], r["opening_page"])))
    summary = {}
    for kind in ("test", "replication", "control"):
        part = [r for r in rows if r["kind"] == kind]
        summary[kind] = {v: sum(r["verdict"] == v for r in part)
                         for v in ("as predicted", "as typed", "other", "unresolved")}
        summary[kind]["places"] = len(part)
    controls = [r for r in rows if r["kind"] == "control" and r["verdict"] != "unresolved"]
    lacking = sum(r["verdict"] == "other" for r in controls)
    summary["control_bound"] = {
        "resolved": len(controls), "manuscript_differs": lacking,
        "one_sided_95_upper_share": clopper_pearson_upper(lacking, len(controls)) if controls else None,
    }
    Path(sys.argv[4]).write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
