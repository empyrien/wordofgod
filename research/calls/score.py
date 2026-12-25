#!/usr/bin/env python3
"""Score the frozen vocative-anchor study from its preserved masked ratings.

Usage: python3 -B score.py > scored.json
Requires Python 3.9+, standard library only. No corpus text or external services.
"""
import csv
import json
from collections import Counter, defaultdict
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STAGES = {"open": (8, 4), "later": (6, 3)}


def table(path, delimiter=","):
    with path.open(encoding="utf-8", newline="") as handle:
        yield from csv.DictReader(handle, delimiter=delimiter)


def load_stage(stage, key):
    width, votes = STAGES[stage]
    identities = {}
    for row in table(ROOT / stage / "ids.csv"):
        identity = (row["deck"], row["id"])
        card = row["card"]
        if identity in identities or key[card]["packet"] != row["deck"][1]:
            raise ValueError("duplicate or incorrect packet assignment")
        identities[identity] = card
    ratings = defaultdict(dict)
    for deck in ("d1a", "d1b", "d2a", "d2b"):
        with (ROOT / stage / (deck + ".psv")).open(encoding="utf-8") as handle:
            for row in csv.reader(handle, delimiter="|"):
                if len(row) != width or any(v not in "YUN" or len(v) != 1
                                            for v in row[1:1 + votes]):
                    raise ValueError("malformed rating: " + repr(row))
                card = identities.pop((deck, row[0]))
                reviewer = deck[-1]
                if reviewer in ratings[card]:
                    raise ValueError("duplicate rating")
                ratings[card][reviewer] = {
                    "accepted": all(v == "Y" for v in row[1:1 + votes]),
                    "relation": row[1 + votes] if stage == "open" else None,
                    "recognition": row[-1] if row[-1] != "-" else None,
                }
    if identities or set(ratings) != set(key) or any(set(r) != {"a", "b"}
                                                    for r in ratings.values()):
        raise ValueError("incomplete ratings")
    return ratings


def sign_test(wins, losses):
    n = wins + losses
    return min(1.0, 2 * sum(comb(n, i) for i in range(min(wins, losses) + 1)) / 2 ** n)


def summarize(cards, grouped):
    result = {}
    for arm, ids in grouped.items():
        result[arm] = {
            "n": len(ids),
            "opening_both_Y": sum(cards[c]["opening_both_Y"] for c in ids),
            "continuation_both_Y": sum(cards[c]["continuation_both_Y"] for c in ids),
            "both_stages_Y": sum(cards[c]["both_stages_Y"] for c in ids),
            "recognition_flagged": sum(bool(cards[c]["recognitions"]) for c in ids),
            "passes": sum(cards[c]["pass"] for c in ids),
        }
    return result


def main():
    key_rows = list(table(ROOT / "key.tsv", "\t"))
    key = {row["card"]: row for row in key_rows}
    if len(key) != len(key_rows):
        raise ValueError("duplicate cards")
    opening = load_stage("open", key)
    later = load_stage("later", key)
    cards = {}
    grouped = defaultdict(list)
    items = defaultdict(dict)
    for card, meta in sorted(key.items()):
        op, tail = opening[card], later[card]
        op_yes = all(v["accepted"] for v in op.values())
        tail_yes = all(v["accepted"] for v in tail.values())
        recognized = {stage + "/" + reviewer: v["recognition"]
                      for stage, ratings in (("open", op), ("later", tail))
                      for reviewer, v in ratings.items() if v["recognition"]}
        cards[card] = {
            "opening_both_Y": op_yes,
            "continuation_both_Y": tail_yes,
            "both_stages_Y": op_yes and tail_yes,
            "opening_non_neighbor_relations_reported": [
                reviewer for reviewer, v in sorted(op.items()) if v["relation"] != "-"
            ],
            "recognitions": recognized,
            "pass": op_yes and tail_yes and not recognized,
        }
        grouped[meta["arm"]].append(card)
        if meta["arm"] != "prose":
            assert meta["arm"] not in items[meta["item"]]
            items[meta["item"]][meta["arm"]] = card
    settings = json.loads((ROOT / "results.json").read_text())
    if len(items) != settings["paired_items"] or len(grouped["prose"]) != settings["prose_cards"]:
        raise ValueError("card counts differ from extraction")
    pair_counts = {}
    for stage in ("opening_both_Y", "continuation_both_Y", "both_stages_Y", "pass"):
        counts = Counter({"intact_only": 0, "control_only": 0, "both": 0, "neither": 0})
        for pair in items.values():
            intact, control = pair["intact"], pair["control"]
            for field in ("item", "lang", "panel", "work", "call_positions"):
                assert key[intact][field] == key[control][field]
            a, b = cards[intact][stage], cards[control][stage]
            counts["both" if a and b else "intact_only" if a else "control_only" if b
                   else "neither"] += 1
        pair_counts[stage] = dict(counts)

    summaries = summarize(cards, grouped)
    minimum_met = len(items) >= settings["settings"]["min_items"]
    prose_passes = summaries["prose"]["passes"]
    primary = pair_counts["pass"]
    p = sign_test(primary["intact_only"], primary["control_only"]) if minimum_met else None
    print(json.dumps({
        "arms": summaries,
        "paired_outcomes": pair_counts,
        "minimum_pairs_met": minimum_met,
        "prose_sensitivity": {
            "n": len(grouped["prose"]),
            "strict_passes": prose_passes,
            "any_passes": prose_passes > 0,
            "all_pass": prose_passes == len(grouped["prose"]),
            "note": "Plan gives no numerical sensitivity threshold; report both."
        },
        "primary_sign_test_two_sided_p": p,
        "cards": cards,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
