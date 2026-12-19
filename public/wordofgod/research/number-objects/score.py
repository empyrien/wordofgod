"""Score test 2 after protocol.md, with the helpers of the letter-objects study.

python3 score.py   reads places.csv, test1.json, readers-A.jsonl and readers-B.jsonl here;
writes codes.csv and result.json.
Reader A is the first reader of every place, reader B the second (each file joins the four sheets).
"""
import csv
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("letter_objects_score2", HERE.parent / "letter-objects" / "score2.py")
s2 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s2)
sc = s2.sc


def main():
    with open(HERE / "places.csv", encoding="utf-8") as f:
        places = list(csv.DictReader(f))
    first, second = sc.load(str(HERE / "readers-A.jsonl")), sc.load(str(HERE / "readers-B.jsonl"))
    rows = s2.code(places, first, second)
    for r in rows:
        r["number_1"] = str(first[r["place_id"]].get("number", "")) if r["step_1"] == "Y" else ""
        r["number_2"] = str(second[r["place_id"]].get("number", "")) if r["step_2"] == "Y" else ""
    with open(HERE / "codes.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    test1 = json.loads((HERE / "test1.json").read_text(encoding="utf-8"))
    summary = s2.summary(rows)
    p2 = summary["test2"]["p_below_third"]
    ps = sorted([("test1", test1["p_more"]), ("test2", p2 if p2 is not None else 1.0)], key=lambda x: x[1])
    holm, run = {}, 0.0
    for i, (name, p) in enumerate(ps):
        run = max(run, min(1.0, p * (len(ps) - i)))
        holm[name] = float(f"{run:.3g}")
    result = dict(test1=test1, test2=summary, holm=holm)
    (HERE / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
