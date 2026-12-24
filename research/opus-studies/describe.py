"""Describe the saved output of study.py. Written after the result was known. It tests nothing.

From the repository root: python3 -B research/opus-studies/describe.py .work/collection
It writes description.json and key/run-ends.csv. It never opens a withheld piece.
"""

from collections import Counter, defaultdict
import csv
from pathlib import Path
import sys

import study
from study import HERE

# Words that rarely end an Arabic clause. A piece ending on one was probably cut short by the labels.
OPEN = "يا كل من مع في الي عن ما لا ان الا ثم او قد لم لن اذا لو كما بما عما مما الذي التي الذين"


def table(name):
    with (HERE / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def score_to_beat(collection, tested):
    """The same 99,999 shuffles as in the test. D had to be above their 1,000th largest value for p <= .01."""
    texts, names = study.load(collection)
    debug = {t.family for t in texts if t.pin in study.DEBUG}
    counts = [study.Counts([t for t in texts if t.half != h and t.family not in debug], names) for h in (0, 1)]
    by_pin, groups = {t.pin: t for t in texts}, defaultdict(list)
    for join in tested:
        groups[int(join["group"])].append(join)
    where, sums = {}, []
    for number in sorted(groups):
        text = by_pin[groups[number][0]["record"]]
        if text.pin not in where:
            where[text.pin] = {text.at(i): i for i in range(len(text.words))}
        lasts, firsts = ([text.words[where[text.pin][j[side]]] for j in groups[number]]
                         for side in ("last_at", "first_at"))
        sums.append(study.order_sums(study.table(counts[text.half], lasts, firsts)))
    shuffles = sorted(study.shuffled(sums, study.SHUFFLES, study.dice("shuffle")), reverse=True)
    middle = sum(shuffles) / len(shuffles)
    spread = (sum((x - middle) ** 2 for x in shuffles) / len(shuffles)) ** .5
    n = len(tested)
    return {"D_again": round(sum(s[0] for s in sums) / n, 6), "D_to_beat": round(shuffles[999] / n, 6),
            "standard_deviation_of_shuffled_D": round(spread / n, 6)}


def describe(collection):
    joins = table("joins.csv")
    tested = [j for j in joins if j["status"] == "tested"]
    opened = set(study.spell(OPEN))

    # Neighboring joins, and how often two high scores would meet if they fell independently
    place = {(j["record"], int(j["piece"])): j for j in tested}
    pairs = [(j, place[record, piece + 1]) for (record, piece), j in place.items() if (record, piece + 1) in place]
    high = [[float(j["score"]) >= study.RUN_SCORE for j in side] for side in zip(*pairs)]

    # Why each run in the pack ended, from the join that leads to its withheld piece
    leading = {(j["record"], j["first_at"]): j for j in joins}
    ends = []
    for piece in table("key/withheld.csv"):
        join = leading.get((piece["record"], piece["from_at"]))
        ends.append((piece["set"], "no further piece" if not piece["from_at"] else
                     "the gap broke the rule" if join is None else
                     f"the next join was {join['status']}" if join["status"] != "tested" else
                     "the next join scored under 2" if float(join["score"]) < study.RUN_SCORE else
                     "the run was cut to six joins"))
    study.write_rows(HERE / "key/run-ends.csv", "set why_the_run_ended", ends)

    # My reading of the 40 joins in edges.csv
    audit = table("edge-audit.csv")
    assert [(a["item"], a["record"]) for a in audit] == [(e["item"], e["record"]) for e in table("edges.csv")]

    # Edge words that lost an opening و
    wanted = defaultdict(set)
    for j in tested:
        for side in ("last_at", "first_at"):
            paragraph, word = map(int, j[side].split("."))
            wanted[j["record"], paragraph].add((side, word))
    lost, shapes = Counter(), Counter()
    for pin, _, paragraphs in study.inclusion.readings(Path(collection)):
        for number, paragraph in paragraphs:
            if (pin, number) in wanted:
                words = study.spell(paragraph)
                for side, word in sorted(wanted[pin, number]):
                    if study.bare(words[word - 1]) != words[word - 1]:
                        lost[side] += 1
                        shapes[words[word - 1]] += 1

    others = Counter()
    for row in table("known.csv"):
        n = int(row["other_records"])
        others["1" if n == 1 else "2-5" if n < 6 else "6-20" if n < 21 else "over 20"] += 1
    plantings = table("plantings.csv")
    by_share = {}
    for share in study.SHARES:
        rows = [r for r in plantings if int(r["share_percent"]) == share]
        d = [float(r["D"]) for r in rows]
        by_share[f"{share}%"] = {
            "found": sum(int(r["found"]) for r in rows), "of": len(rows), "lowest_D": min(d), "highest_D": max(d),
            "joins_planted": sum(int(r["joins_planted"]) for r in rows),
            "joins_with_both_edges_exact": sum(int(r["joins_exact"]) for r in rows)}
    return {
        "status": "description made after the result, no test",
        "tested_joins": len(tested),
        "sensitivity": score_to_beat(collection, tested),
        "common_last_words": Counter(j["last"] for j in tested).most_common(12),
        "common_first_words": Counter(j["first"] for j in tested).most_common(12),
        "pieces_ending_on_an_open_word": {
            "joins": sum(j["last"] in opened for j in tested), "words": " ".join(sorted(opened))},
        "edges_that_lost_و": {"last": lost["last_at"], "first": lost["first_at"],
                              "common_forms": shapes.most_common(15)},
        "neighboring_joins": {
            "pairs": len(pairs), "both_score_2_or_more": sum(map(all, zip(*high))),
            "expected_if_independent": round(sum(high[0]) * sum(high[1]) / len(pairs), 1)},
        "why_the_runs_in_the_pack_ended": dict(sorted(Counter(why for _, why in ends).items())),
        "audit_of_40_joins": {
            "end_edge": dict(sorted(Counter(a["end_edge"] for a in audit).items())),
            "start_edge": dict(sorted(Counter(a["start_edge"] for a in audit).items())),
            "both_right": sum(a["end_edge"] == a["start_edge"] == "right" for a in audit),
            "arabic_finished_by": dict(sorted(Counter(a["arabic_finished_by"] for a in audit).items()))},
        "known_joins_by_number_of_other_records": dict(sorted(others.items())),
        "plantings": by_share,
    }


if __name__ == "__main__":
    study.write_json(HERE / "description.json", describe(sys.argv[1]))
    print((HERE / "description.json").read_text(encoding="utf-8"))
