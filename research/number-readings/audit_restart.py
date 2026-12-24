#!/usr/bin/env python3
"""Check recurring normalized destination words directly against the pinned archives.

Usage: python3 -B audit_restart.py COLLECTION OUTPUT.csv
"""
from collections import Counter, defaultdict
from csv import DictReader, DictWriter
from functools import lru_cache
from pathlib import Path
import sys

from audit_land import inventory, TABLE

HERE = Path(__file__).resolve().parent
DESTINATION = "BH00002"
ADDRESSES = (1313, 1319, 1584, 1590, 1703, 1709, 2049, 2055, 2119)
CASES = {5: ADDRESSES[-5:], 6: ADDRESSES[2:8], 7: ADDRESSES[-7:], 9: ADDRESSES}


def words(raw):
    return [word for paragraph in inventory.paragraphs(raw)
            for word in inventory.normalize(paragraph).split()]


@lru_cache(maxsize=None)
def word_value(word):
    try:
        return sum(TABLE[letter] for letter in word)
    except KeyError:
        return 0


def requests(destination):
    locations = defaultdict(set)
    for position, word in enumerate(destination, 1):
        locations[word].add(position)
    # Each first step indexes every matching ordered first pair. Later
    # steps are checked directly against position sets, without expanding
    # the Cartesian product of all occurrences of the designated words.
    index = defaultdict(list)
    for case, addresses in CASES.items():
        first, second, *tail = [locations[destination[p - 1]] for p in addresses]
        for left in first:
            for right in second:
                if right > left:
                    index[right - left].append((case, left, right, tail))
    return index


def lead(values, i, address):
    """Search from the unit immediately before the first internal gap."""
    for j in range(i - 1, -1, -1):
        step = values[j]
        if step <= 0:
            break
        address -= step
        if address == 0:
            return j + 1
        if address < 0:
            break
    return ""


def scan(pin, unit, values, index):
    lookup = index.get
    for i, step in enumerate(values):
        candidates = lookup(step)
        if not candidates:
            continue
        for case, left, right, tail in candidates:
            if i + 1 + len(tail) > len(values):
                continue
            position = right
            positions = [left, right]
            for j, allowed in enumerate(tail, i + 1):
                next_step = values[j]
                position += next_step
                if next_step <= 0 or position not in allowed:
                    break
                positions.append(position)
            else:
                yield dict(case=case, unit=unit, source=pin, index=i + 1,
                           positions=" ".join(map(str, positions)),
                           start=lead(values, i, left))


def run(collection: Path, out: Path):
    with (HERE.parent / "text-families" / "components.csv").open(encoding="utf-8", newline="") as file:
        families = {row["pin"]: row["main"] for row in DictReader(file)}
    for pin, _, raw in inventory.records(collection, prefix="BH"):
        if pin == DESTINATION:
            index = requests(words(raw))
            break
    else:
        raise ValueError(f"Missing destination {DESTINATION}")
    letter_index = {step: index[step] for step in set(TABLE.values()) if step in index}
    records = Counter()
    rows = []
    for pin, _, raw in inventory.records(collection):
        if families[pin] == families[DESTINATION]:
            continue
        records[pin[:2]] += 1
        tokens = words(raw)
        rows.extend(scan(pin, "word", [word_value(word) for word in tokens], index))
        rows.extend(scan(pin, "letter", [TABLE.get(letter, 0) for word in tokens for letter in word],
                         letter_index))
    fields = ("case", "unit", "source", "index", "positions", "start")
    with out.open("x", encoding="utf-8", newline="") as file:
        writer = DictWriter(file, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(sorted(rows, key=lambda row: tuple(row[field] for field in fields[:-1])))
    print("Records:", records)
    print("Matches:", Counter((row["case"], row["unit"]) for row in rows))
    print("With earlier start:", Counter((row["case"], row["unit"]) for row in rows if row["start"]))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    run(*map(Path, sys.argv[1:]))
