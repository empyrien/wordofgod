"""Count matched sets, missing responses and the successive reading checks.

Use after results.py. Recount from the masked scores and the two independent
continuation choices, retaining genuine examples and invented choices separately.
"""
import argparse
from collections import Counter, defaultdict
import csv
from pathlib import Path

from printed import table


def load(folder, name):
    with (folder / (name + ".csv")).open(encoding="utf-8", newline="") as src:
        yield from csv.DictReader(src)


def summarize(folder):
    rows = list(load(folder, "sets"))
    groups, ratings, continues = defaultdict(list), defaultdict(dict), defaultdict(dict)
    for r in load(folder, "item-ids"):
        key = (r["reader"], int(r["order"]))
        assert key not in ratings[r["set"]]
        ratings[r["set"]][key] = int(r["score"]) if r["score"] else None
    for r in load(folder, "later"):
        d = continues[r["set"]]
        assert r["reader"] not in d
        d[r["reader"]] = int(r["affirmed"])
        assert not int(r["affirmed"]) or r["right"] == r["chosen"]
    totals = defaultdict(Counter)
    for q in rows:
        if not q["matched_to"]:
            assert not q["reads"] and not any(n is not None for n in ratings[q["id"]].values())
            continue
        groups[int(q["matched_to"])].append(q)
        h = totals[q["kind"]]
        h["proposed"] += 1
        id_ = q["id"]
        marks = ratings[id_]
        assert len(marks) == 6
        if not q["reads"]:
            assert all(n is None for n in marks.values())
            h["withheld"] += 1
            continue
        assert all(n in range(5) for n in marks.values())
        h["assessed"] += 1
        liked, ahead = True, True
        for r in "12":
            a, b, c = [marks[r, i] for i in range(3)]
            assert [a, b, c] == list(map(int, q["reader_" + r].split()))
            liked &= a >= 3
            ahead &= a > max(b, c)
        h["both_high"] += liked
        h["both_ahead"] += ahead
        assert int(q["favored"]) == (liked and ahead)
        assert int(q["reads"]) == (liked and ahead and q["same_assertion"] == "1" and q["ambiguous"] == "0")
        assert len(continues[id_]) == 2 * int(q["next_tested"])
        assert sum(continues[id_].values()) == int(q["chosen_correctly"])
        assert int(q["both_continue"]) == (sum(continues[id_].values()) == 2)
        for col in ("favored", "same_assertion", "ambiguous", "reads", "next_available", "next_tested", "both_continue"):
            h[col] += int(q[col])
    assert len(groups) == 10
    matched = []
    for i, group in sorted(groups.items()):
        target, = [q for q in group if q["kind"] == "real"]
        example, = [q for q in group if q["kind"] == "genuine"]
        alternatives = [q for q in group if q["kind"] == "invented"]
        assert len(alternatives) == (3 if i == 10 else 1)
        assert all((q["author"], q["language"]) == (target["author"], target["language"]) for q in group)
        assert target["length"] == example["length"]
        assert example["changed"] == "0" and example["next_available"] == "1"
        for other in alternatives:
            matched.append([i, target["id"], other["id"], example["id"],
                            int(other["length"]) - int(target["length"]),
                            int(other["changed"]) - int(target["changed"]),
                            int(target["family"] == other["family"]),
                            *[int(bool(s["reads"])) for s in (target, other, example)]])
    table(folder / "matches.csv",
          "sample target comparison genuine length_delta changed_delta same_family target_seen comparison_seen genuine_seen",
          matched)
    names = ("proposed withheld assessed both_high both_ahead favored same_assertion ambiguous reads "
             "next_available next_tested both_continue")
    table(folder / "coverage.csv", "group " + names,
          ([k] + [v[col] for col in names.split()] for k, v in sorted(totals.items())))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions to recount scores")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    summarize(parser.parse_args().folder)
