"""Quick review of the saved record without any private files, downloads or model use.

This checks internal consistency. For original texts and programs use replay.py.
"""
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(path):
    return json.loads((HERE / path).read_text(encoding="utf-8"))


def rows(path):
    with (HERE / path).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source, delimiter="\t" if path.endswith(".tsv") else ","))


def main():
    if not __debug__:
        raise SystemExit("Do not suppress assertions")
    scores = read("evidence/tests.json")
    ranks = {"A": 1.0}
    assert scores["A"]["score"] == 0
    for key, field in zip("BCD", ["score", "count", "ratio"]):
        study = scores[key]
        assert len(study["controls"]) == 99
        ranks[key] = (1 + sum(n >= study[field] for n in study["controls"])) / 100
    prior = 0
    for i, (key, p) in enumerate(sorted(ranks.items(), key=lambda z: z[1])):
        prior = min(1.0, max(prior, (4-i)*p))
        assert p == scores[key]["p"] and abs(prior - scores[key]["adjusted"]) < 1e-9
    assert len({r["file"] for r in rows("evidence/files.csv")}) == 751
    for name, expected in read("evidence/frozen.json")["sha256"].items():
        if name in ("rule.py", "study.py", "packet.py", "corpus.py"):
            assert sha256((HERE / name).read_bytes()).hexdigest() == expected
    summary = read("mechanics/summary.json")
    for name, expected in summary["program"].items():
        assert sha256((HERE / name).read_bytes()).hexdigest() == expected
    endings = read("endings.json")
    for key, detail in endings["final"].items():
        entry = summary["pairings"][key]
        assert entry["as_run"]["passages"] == detail["passages"] == scores["C"]["controls"][int(key)-1]
        assert detail["removed"] == entry["phrases"]["gained_by_each_phrase"]
        assert detail["left"] == entry["phrases"]["left"]
    assert summary["only_this_link"]["passages"] == endings["single_link"]["counted"]
    data = rows("shared-grammar/counts.csv")
    assert len(data) == 100
    for r in rows("shared-grammar/rank.csv"):
        label, real = r["measure"], int(r["real"])
        assert int(data[0][label]) == real
        assert sum(int(q[label]) >= real for q in data[1:]) == int(r["as_many_or_more"])
    print("Four ranks and corrections, 100 grammar counts and final-letter comparisons agree.")

    sheets = rows("positions/sets.csv")
    assert len(sheets) == 58
    controls = Counter()
    verdict = read("readings/followup/verdict.json")
    for r in sheets:
        if not r["reads"]:
            assert not r["reader_1"] and not r["reader_2"] and not r["both_continue"]
            continue
        assert verdict["sets"][r["id"]]["reads"] == bool(int(r["reads"]))
        for name in ["reads", "next_tested", "both_continue"]:
            controls[r["kind"], name] += int(r[name])
    for r in rows("positions/coverage.csv"):
        for col in ["reads", "next_tested", "both_continue"]:
            assert int(r[col]) == controls[r["group"], col]
    assert {r["id"] for r in sheets if r["kind"] == "real" and r["both_continue"] == "1"} == {"F07", "F11"}
    checks = {r["id"]: r["reading"] for r in rows("readings/image-response.tsv")}
    areas = rows("readings/regions.csv")
    assert len(checks) == len(areas) == 9
    for area in areas:
        dotted = area["position"] == "dotted" or (area["position"] == "target" and area["scan"] == "p138")
        assert checks[area["id"]] == ("ghayn" if dotted else "ayn")
    print("58 proposed sets, missing assessments, 26 assessed sets and nine recorded letter readings agree.")

    leave_out = rows("readings/influence/leave-one.csv")
    total = read("readings/influence/summary.json")
    dot = read("readings/dot/summary.json")
    for key in ["F07", "F11", "F14"]:
        detail = total[key]
        matches = [r for r in leave_out if r["set"] == key]
        assert len(matches) == len({r["family"] for r in matches}) == 8040
        assert sum(int(r["gain"]) <= 0 for r in matches) == detail["nonpositive_gain"]
        assert sum(int(r["score"]) < 22_000_000 for r in matches) == detail["below"]
        assert sum(int(r["gain"]) <= detail["without"][1] for r in matches) == detail["next_as_low"]
        assert [int(r["gain"]) for r in matches if r["family"] == "BB00003"] == [detail["without"][1]]
        assert dot[key]["baseline"] == detail["baseline"]
        for mode in ("baseline", "alternative"):
            entries = [r for r in rows("readings/dot/detail.csv") if r["set"] == key and r["spelling"] == mode]
            assert sum(r["continuation"] == "1" for r in entries) == 8
            for i in (0, 1):
                assert sum(int(r["contribution"] or 0) for r in entries if int(r["continuation"]) == i) == dot[key][mode][i]
    assert {(r["family"], r["set"]) for r in leave_out if r["set"] == "F11" and int(r["gain"]) <= 0} == {
        ("BB00003", "F11")}
    print("24,120 reference omissions and both sets of transition contributions agree.")


if __name__ == "__main__":
    main()
