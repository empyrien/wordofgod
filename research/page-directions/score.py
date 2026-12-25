"""Replay the two masked ratings and retain audited placement agreement."""
import csv
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read_ratings(name):
    ratings = {}
    for line in (ROOT / name).read_text(encoding="utf-8").splitlines():
        number, level, pairs, order, note = line.split("|", 4)
        if number in ratings or level not in {"0", "1", "2", "3", "4", "D", "P"}:
            raise ValueError("Invalid rating: " + number)
        ratings[number] = level
    return ratings


def main():
    with (ROOT / "labels.csv").open(encoding="utf-8", newline="") as handle:
        cards = list(csv.DictReader(handle))
    first = read_ratings("first.psv")
    second = read_ratings("second.psv")
    numbers = [card["id"] for card in cards]
    if numbers != [f"C{i:02d}" for i in range(1, len(cards) + 1)]:
        raise ValueError("Unexpected card order")
    if numbers != list(first) or numbers != list(second):
        raise ValueError("Rating packet mismatch")
    # Manual adjudication of the recorded pairs, without changing either
    # reader's level: both describe four dots above and four alifs below.
    same_pairs = {"C04"}
    levels = Counter()
    groups = defaultdict(Counter)
    hits, descriptions, actions, disputes = [], [], [], []
    both_placement = set()
    for card in cards:
        number = card["id"]
        a, b = first[number], second[number]
        grouping = ("main" if card["group"] in {"paired_places", "two_places"} else "other_labels")
        counts = groups[grouping]
        counts["cards"] += 1
        levels[a + "/" + b] += 1
        result = {key: card[key] for key in ("id", "pin", "paragraph", "group")}
        if a in {"3", "4"} and b in {"3", "4"}:
            both_placement.add(number)
            if number in same_pairs:
                hits.append(result)
                counts["same_pairs_consensus"] += 1
        if a == b == "P":
            actions.append(result)
        if a == b == "D":
            descriptions.append(result)
        if (a in {"3", "4"}) != (b in {"3", "4"}):
            disputes.append({**result, "levels": [a, b]})
    if both_placement != same_pairs:
        raise ValueError("Review any changed placement pair judgments")
    for counts in groups.values():
        counts["same_pairs_consensus"] += 0
        counts["no_consensus_placement"] = counts["cards"] - counts["same_pairs_consensus"]
    census = json.loads((ROOT / "results.json").read_text(encoding="utf-8"))
    comparison = census["displaced_window_test_BB_BH"]
    a, b = comparison["only_near_writing_direction"], comparison["only_in_displaced_window"]
    n = a + b
    p = None
    if n >= comparison["minimum_unequal_families"]:
        p = min(1.0, 2 * sum(math.comb(n, k) for k in range(min(a, b) + 1)) / 2 ** n)
    if p != comparison["exact_two_sided_p"]:
        raise ValueError("Displaced-window comparison mismatch")
    output = {
        "cards": len(cards),
        "level_pairs": dict(sorted(levels.items())),
        "by_label": dict(sorted(Counter(card["group"] for card in cards).items())),
        "groups": groups,
        "both_placement_same_pairs": hits,
        "one_reader_placement": disputes,
        "both_page_action": actions,
        "both_description": descriptions,
        "comparison": comparison,
        "all_other_cards": len(cards) - len(hits),
    }
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
