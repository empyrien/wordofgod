"""Replay study.py in a temporary folder, compare every saved file, and check the reading pack.

From the repository root: python3 -B research/opus-studies/verify.py .work/collection
It prints no text from the pack or from a withheld piece.
"""

from collections import Counter, defaultdict
import csv
from pathlib import Path
import sys
import tempfile

import study
from study import HERE

FILES = ("frozen.json counts.json plantings.csv controls.csv result.json joins.csv known.csv "
         "key/runs.csv key/withheld.csv key/items.csv pack/items.csv").split()


def table(name):
    with (HERE / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def pack(collection):
    """Four versions a set, no identifiers, the withheld pieces as logged and absent from the items."""
    items, key = table("pack/items.csv"), {k["item"]: k for k in table("key/items.csv")}
    versions = defaultdict(Counter)
    for item in items:
        words = item["text"].replace(study.MARK, "").split()
        assert words and all(len(study.spell(w)) == 1 for w in words), item["item"]
        assert not any(c.isascii() and c.isalnum() for c in item["text"]), item["item"]
        versions[key[item["item"]]["set"]][key[item["item"]]["version"]] += 1
    assert all(v == Counter(("real", "wrong 1", "wrong 2", "continuous")) for v in versions.values())
    withheld = [row for row in table("key/withheld.csv") if row["from_at"]]
    raw = study.paragraphs_of(collection, {row["record"] for row in withheld})
    for row in withheld:
        (p, w), (q, x) = (map(int, row[at].split(".")) for at in ("from_at", "to_at"))
        kept = []
        for n in range(p, q + 1):
            for place, word in enumerate(study.spell(raw[row["record"]][n - 1]), 1):
                if (p, w) <= (n, place) <= (q, x) and study.bare(word):
                    kept.append(study.bare(word))
        assert len(kept) == int(row["words"]) and study.digest(" ".join(kept)) == row["digest"], row["set"]
        opening = f" {' '.join(kept[:study.PIECE])} "
        for item in items:
            if key[item["item"]]["set"] == row["set"]:
                shown = " ".join(filter(None, map(study.bare, study.spell(item["text"]))))
                assert opening not in f" {shown} ", item["item"]
    return len(items), len(withheld)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        study.run(sys.argv[1], Path(folder))
        for name in FILES:
            assert (Path(folder) / name).read_bytes() == (HERE / name).read_bytes(), name
    print(len(FILES), "saved files reproduced byte for byte under Python", sys.version.split()[0])
    print("%d items and %d withheld pieces pass" % pack(sys.argv[1]))
