"""A second implementation starting from displayed word forms and archived positions.

Repeat the three-word match table and validate the complete readings, without
importing the selection functions. This shares the inventory and normalization.
"""

import csv
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "blind"))
from predict import normalize

ALPHABET = {
    c: (i + 1) * scale
    for scale, row in ((1, "ابجدهوزحط"), (10, "يكلمنسعفص"), (100, "قرشتثخذضظ"), (1000, "غ"))
    for i, c in enumerate(row)
}
ALPHABET.update({"ء": 1, "ة": 5, "پ": 2, "چ": 3, "ژ": 7, "گ": 20, "ؤ": 6, "ئ": 10, "ٴ": 1})


def csvrows(path):
    with path.open(encoding="utf-8") as stream:
        yield from csv.DictReader(stream)


@lru_cache(maxsize=None)
def instruction(word):
    folded = normalize(word)
    assert folded and " " not in folded
    if not all(ch in ALPHABET for ch in folded):
        return (0, len(folded))
    value = sum(ALPHABET[ch] for ch in folded)
    while value > 9:
        value = sum(int(d) for d in str(value))
    return (value, len(folded))


def numbers(key):
    return tuple(map(int, key.split()))


def address(steps, base):
    selected = []
    index = base + 1
    for a, b in steps:
        index += a
        for _ in range(b):
            selected.append(index)
            index += 1
    return tuple(selected)


def check(raw, out):
    def get(name):
        return list(csvrows(out / (name + ".csv")))

    matches = {numbers(r["pattern"]): r for r in get("measures")}
    desired = {numbers(r[t]) for r in get("matches") for t in ("edit", "comparison") if r[t]}
    first = {}
    for entry in csvrows(raw / "records.csv"):
        if entry["panel"] == "BB":
            family = entry["family"]
            first[family] = min(first.get(family, entry["pin"]), entry["pin"])
    families = {v: k for k, v in first.items()}
    expected = Counter(
        (
            r["pin"],
            int(r["paragraph"]),
            int(r["in_paragraph"]),
            int(r["first"]),
            numbers(r["pattern"]),
        )
        for r in get("sources")
    )
    assert all(count == 1 for count in expected.values())
    counts = Counter()
    sites = defaultdict(set)
    reduced = Counter()
    starts = defaultdict(list)
    for r in get("starts"):
        starts[r["bb"], int(r["paragraph"])].append(r)
    targets = {r["id"]: r for r in get("targets")}
    chosen = {}
    iterations = 0
    offs = Counter()
    with (raw / "forms.tsv").open(encoding="utf-8") as data:
        for line in data:
            if line[:7] not in families:
                continue
            p, j, *surface = line.rstrip("\n").split("\t")
            family = families[p]
            rows = list(map(instruction, surface))
            for r in starts[p, int(j)]:
                i = int(r["first"]) - offs[p] - 1
                assert i >= 0
                assert tuple(v for step in rows[i : i + 3] for v in step) == numbers(r["pattern"])
                chosen[r["item"]] = rows[i : i + 9]
            for i in range(len(rows) - 2):
                iterations += 1
                pattern = rows[i] + rows[i + 1] + rows[i + 2]
                if pattern not in matches:
                    continue
                counts[pattern] += 1
                sites[pattern].add(family)
                if family != "BB00060":
                    reduced[pattern] += 1
                if pattern in desired:
                    k = (p, int(j), i + 1, offs[p] + i + 1, pattern)
                    assert expected.pop(k) == 1
            offs[p] += len(rows)
    assert not expected
    assert iterations == sum(int(r["windows"]) for r in get("source-census"))
    for k, r in matches.items():
        assert (counts[k], len(sites[k]), reduced[k]) == tuple(
            int(r[n]) for n in ("hits", "families", "excluding_shared")
        )
    total = 0
    for stage, cap in [("openinga", 3), ("openingb", 3), ("furthershort", 6), ("furtherlong", 9)]:
        if not (out / (stage + "-key.csv")).exists():
            continue
        for r in get(stage + "-key"):
            if r["item"] not in chosen or r["arm"] not in ("main", "edit"):
                continue
            template = targets[r["group"]]
            assert template["pin"] == r["pin"]
            assert len(chosen[r["item"]]) >= cap
            assert address(chosen[r["item"]][:cap], int(template["offset"])) == numbers(
                r["positions"]
            )
            total += 1
    print(
        "Confirmed",
        iterations,
        "windows,",
        len(matches),
        "specifications,",
        total,
        "chosen readings",
    )


if __name__ == "__main__":
    check(*map(Path, sys.argv[1:3]))
