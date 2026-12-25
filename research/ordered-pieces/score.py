"""Replay the two archived masked ratings against the generated card key."""
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read_ratings(name):
    ratings = {}
    for line in (ROOT / name).read_text(encoding="utf-8").splitlines():
        number, level, different, note = line.split("|", 3)
        if number in ratings or level not in "01234" or different not in {"Y", "N", "U"}:
            raise ValueError("Invalid rating: " + number)
        ratings[number] = (int(level), different)
    return ratings


def main():
    with (ROOT / "labels.csv").open(encoding="utf-8", newline="") as handle:
        cards = list(csv.DictReader(handle))
    first = read_ratings("first.psv")
    second = read_ratings("second.psv")
    numbers = [card["number"] for card in cards]
    if numbers != [str(i) for i in range(1, len(cards) + 1)]:
        raise ValueError("Unexpected card order")
    if numbers != list(first) or numbers != list(second):
        raise ValueError("Rating packet mismatch")
    levels = Counter()
    groups = defaultdict(Counter)
    hits = []
    both_ordered = []
    for card in cards:
        number = card["number"]
        a, b = first[number], second[number]
        strong = card["label"] in {"ordered_pair", "joined_pair"}
        eligible = card["known_notice"] == "0"
        group = "main" if strong else "other_labels"
        counts = groups[group if eligible else "known_notice"]
        counts["cards"] += 1
        levels[f"{a[0]}/{b[0]}"] += 1
        if a[0] >= 3 and b[0] >= 3:
            counts["both_levels_3_or_4"] += 1
            both_ordered.append(number)
            if a[1] == b[1] == "Y" and eligible:
                counts["both_levels_3_or_4_and_different"] += 1
                hits.append({
                    "number": number, "pin": card["pin"], "paragraph": int(card["paragraph"]),
                    "family": card["family"], "passage": card["passage"], "group": group,
                    "machine_different": card["different_selectors"] == "1",
                    "levels": [a[0], b[0]],
                })
    for counts in groups.values():
        counts["both_levels_3_or_4"] += 0
        counts["both_levels_3_or_4_and_different"] += 0
        counts["no_consensus_different_pair"] = counts["cards"] - counts["both_levels_3_or_4_and_different"]
    output = {
        "cards": len(cards),
        "level_pairs": dict(sorted(levels.items())),
        "by_label": dict(sorted(Counter(card["label"] for card in cards).items())),
        "groups": groups,
        "both_levels_3_or_4_cards": both_ordered,
        "reader_hits": hits,
        "reader_hit_families": len({hit["family"] for hit in hits}),
        "reader_hit_passages": len({hit["passage"] for hit in hits}),
        "main_reader_hits_also_machine_different": sum(
            hit["group"] == "main" and hit["machine_different"] for hit in hits),
        "all_other_cards": len(cards) - len(hits),
    }
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
