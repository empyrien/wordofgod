"""Score the frozen bound-copies scale using the released anonymized ratings."""
import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def ratings(filename):
    result = {}
    for line in (ROOT / filename).read_text(encoding="utf-8").splitlines():
        item, level, quoted, respect, comment = line.split("|", 4)
        assert item not in result and level in {"0", "1", "2", "3", "R", "N"}
        result[item] = (level, respect)
    return result


def main():
    with (ROOT / "labels.csv").open(encoding="utf-8", newline="") as source:
        labels = list(csv.DictReader(source))
    first, second = ratings("first.psv"), ratings("second.psv")
    ids = [row["card"] for row in labels]
    assert len(ids) == len(set(ids)) == 50 and set(ids) == first.keys() == second.keys()
    results = {
        "n": len(ids),
        "first_levels": dict(sorted(Counter(first[x][0] for x in ids).items())),
        "second_levels": dict(sorted(Counter(second[x][0] for x in ids).items())),
        "agreement": sum(first[x][0] == second[x][0] for x in ids),
        "both_level3": [x for x in ids if first[x][0] == second[x][0] == "3"],
        "either_level3": [x for x in ids if "3" in (first[x][0], second[x][0])],
        "both_other_shared_objects": {level: [x for x in ids
            if first[x][0] == second[x][0] == level] for level in ("2", "R", "N")},
        "disagreement": [[x, first[x][0], second[x][0]]
                         for x in ids if first[x][0] != second[x][0]],
        "one_texts": [[row["card"], first[row["card"]][1], second[row["card"]][1]]
                      for row in labels if row["label"] == "one_texts"],
        "labels": dict(sorted(Counter(row["label"] for row in labels).items())),
    }
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
