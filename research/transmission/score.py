"""Score the frozen transmission scale using the released anonymized ratings."""
import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def ratings(filename):
    result = {}
    for line in (ROOT / filename).read_text(encoding="utf-8").splitlines():
        item, level, volume, comment = line.split("|", 3)
        assert item not in result and level in "01234" and volume in {"Y", "N", "U"}
        result[item] = (int(level), volume)
    return result


def main():
    with (ROOT / "labels.csv").open(encoding="utf-8", newline="") as source:
        labels = list(csv.DictReader(source))
    first, second = ratings("first.psv"), ratings("second.psv")
    ids = [row["item"] for row in labels]
    assert len(ids) == len(set(ids)) == 44 and set(ids) == first.keys() == second.keys()
    output = {}
    for group in ("census", "comparison", "follow_up"):
        items = [row["item"] for row in labels if row["group"] == group]
        output[group] = {
            "n": len(items),
            "first_levels": dict(sorted(Counter(first[x][0] for x in items).items())),
            "second_levels": dict(sorted(Counter(second[x][0] for x in items).items())),
            "agreement": sum(first[x][0] == second[x][0] for x in items),
            "both_report": [x for x in items if min(first[x][0], second[x][0]) >= 3],
            "both_level2_or_more": [x for x in items if min(first[x][0], second[x][0]) >= 2],
            "disagreement": [[x, first[x][0], second[x][0]]
                             for x in items if first[x][0] != second[x][0]],
            "volume_yes_either": [x for x in items if "Y" in (first[x][1], second[x][1])],
            "volume_disagreement": [[x, first[x][1], second[x][1]]
                                    for x in items if first[x][1] != second[x][1]],
        }
    assert [output[g]["n"] for g in ("census", "comparison", "follow_up")] == [30, 10, 4]
    output["comparison_threshold_exceeded"] = len(output["comparison"]["both_level2_or_more"]) > 2
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
