"""Reproduce masked reading keys and score fixed boundaries."""

from grade import validate, write_result
from materials import load
from pathlib import Path
from collections import Counter
import sys


def score(path, cut, h):
    items = load(path)["items"]
    count = Counter()
    for code, row in items.items():
        a, b = row["overlap"]
        if a and a <= cut - h + 1 and b >= cut + h:
            count[row["role"]] += 1
    return dict(count)


def process(work, groups, ratings, out, delimiter, r):
    write_result(Path(work), groups, ratings, out)
    validate(out)
    print(
        "Connected", r, "words each side by both span marks", score(out, delimiter, r)
    )
    for k, it in load(out)["items"].items():
        a, b = it["overlap"]
        if it["role"] == "ordered" or (
            a and a <= delimiter - r + 1 and b >= delimiter + r
        ):
            print(k, it["role"], a, b, it["text"])


if __name__ == "__main__":
    process(
        sys.argv[1],
        ["long"],
        ["lratings1.tsv", "lratings2.tsv"],
        "continuation-readings.json",
        6,
        3,
    )
