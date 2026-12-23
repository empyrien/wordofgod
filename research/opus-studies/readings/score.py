"""Recover the randomized item orders and compare the two independent ratings."""

import csv
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PACKETS = {"one": 20261222, "two": 20261223}
VERSIONS = ("real", "wrong 1", "wrong 2", "continuous")


def read(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t" if path.suffix == ".tsv" else ","))


def scores(items, name, seed):
    order = random.Random(seed).sample(items, len(items))
    forms = read(HERE / (name + ".tsv"))
    assert len(forms) == len(order) and {int(r["id"]) for r in forms} == set(
        range(1, len(order) + 1)
    )
    out = {}
    for row in forms:
        n, score = int(row["id"]), int(row["score"])
        assert 0 <= score <= 4 and row["sense"].strip() and row["continuity"].strip()
        out[order[n - 1]["item"]] = (n, score)
    return out


def main():
    items = read(ROOT / "pack/items.csv")
    keys = read(ROOT / "key/items.csv")
    assert len(items) == len(keys) == len({i["item"] for i in items})
    assert {i["item"] for i in items} == {key["item"] for key in keys}
    labels = {(row["set"], row["version"]): row["item"] for row in keys}
    assert len(labels) == len(keys)
    results = [scores(items, name, seed) for name, seed in PACKETS.items()]
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        [
            "set",
            "items_in_version_order",
            "one_ids",
            "one_scores",
            "two_ids",
            "two_scores",
            "both_prefer_real",
            "both_prefer_real_and_score_3_or_4",
        ]
    )
    for group in sorted({row["set"] for row in keys}):
        codes = [labels[group, version] for version in VERSIONS]
        fields = [group, " ".join(codes)]
        prefer = high = True
        for result in results:
            ids, ratings = zip(*(result[code] for code in codes))
            fields.extend(" ".join(map(str, x)) for x in (ids, ratings))
            prefer &= ratings[0] > max(ratings[1:3])
            high &= ratings[0] >= 3
        writer.writerow(fields + [int(prefer), int(prefer and high)])


if __name__ == "__main__":
    main()
