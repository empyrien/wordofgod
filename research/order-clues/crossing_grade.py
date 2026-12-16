"""Recompute common spans and the simple filter before interpreting the glosses."""

from hashlib import sha256
from pathlib import Path
import json
import sys

from number_lookup import write

READERS = (("north", "south"), ("east", "west"))


def votes(folder):
    for sheet, readers in enumerate(READERS):
        for reader in readers:
            lines = (folder / (reader + ".tsv")).read_text().splitlines()
            for line in lines:
                key, kind, lo, hi, gloss = line.split("\t", 4)
                assert kind in ["L", "N", "F", "P"]
                a, b = int(lo), int(hi)
                if kind in ["L", "N"]:
                    assert a == b == 0
                else:
                    assert 1 <= a <= b <= 8
                yield key, sheet, reader, [kind, a, b, gloss]


def overlap(row):
    a, b = row.values()
    start, end = max(a[1], b[1]), min(a[2], b[2])
    return [start, end] if start and start <= end else [0, 0]


def gate(row):
    start, end = overlap(row)
    return start in (1, 2) and end >= 7


def evaluate(labels, ratings):
    assert labels.keys() == ratings.keys()
    result = {}
    for key, label in labels.items():
        row = ratings[key]
        assert set(row) == set(READERS[label["sheet"]])
        group = str(label["remainder"]) + "-" + label["role"]
        result.setdefault(group, {})[key] = dict(
            span=overlap(row), passes_length=gate(row)
        )
    return result


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    packet = json.loads((folder / "crossing-packets.json").read_text())
    labels = packet["labels"]
    if len(sys.argv) > 2:
        ratings = {}
        raw = Path(sys.argv[2])
        for i, h in enumerate(packet["hashes"]):
            assert sha256((raw / f"blind-{i}.tsv").read_bytes()).hexdigest() == h
        for key, sheet, reader, value in votes(raw):
            assert labels[key]["sheet"] == sheet
            row = ratings.setdefault(key, {})
            assert reader not in row
            row[reader] = value
        write(ratings, folder / "crossing-votes.json")
    ratings = json.loads((folder / "crossing-votes.json").read_text())
    for group, outcomes in evaluate(labels, ratings).items():
        print(
            group, len(outcomes), [k for k, v in outcomes.items() if v["passes_length"]]
        )
