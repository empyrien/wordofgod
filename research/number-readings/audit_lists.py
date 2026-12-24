#!/usr/bin/env python3
"""Count coordinated lists directly from the pinned original-language archives.

Usage: python3 -B audit_lists.py COLLECTION OUTPUT.csv
"""
from collections import Counter
from csv import DictReader, writer
from functools import lru_cache
from itertools import accumulate
from pathlib import Path
import sys

from audit_land import inventory, TABLE

DESTINATIONS = ("BH00002", "BH00012")
PHRASE = ["الله", "انه", "لا"]
HERE = Path(__file__).resolve().parent


@lru_cache(maxsize=None)
def value(word):
    try:
        return sum(TABLE[letter] for letter in word)
    except KeyError:
        return 0


def term(word):
    return len(word) >= 4 and word.startswith("ال")


def lists(words):
    """Find maximal alternating runs and the closest qualifying invocation."""
    invocation = None
    index = 0
    while index < len(words):
        if words[index:index + 3] == PHRASE:
            invocation = index
        if not term(words[index]):
            index += 1
            continue
        start = index
        while (index + 2 < len(words) and words[index + 1] == "و"
               and term(words[index + 2])):
            index += 2
        stop = index + 1
        count = (stop - start + 1) // 2
        if count >= 4 and invocation is not None and start - invocation <= 64:
            yield "prefix", invocation, start, stop, count
        if count >= 5:
            yield "zero", start, start, stop, count
        index = stop


def positions(words, lead, start, stop):
    steps = [value(word) for word in words[lead:stop]]
    if not all(steps):
        return (), ()
    prefix = sum(steps[:start - lead])
    list_steps = steps[start - lead:]
    forward = tuple(accumulate([prefix + list_steps[0], *list_steps[1:]]))
    reverse_steps = list_steps[::-1]
    reverse = tuple(accumulate([prefix + reverse_steps[0], *reverse_steps[1:]]))
    assert forward[-1] == reverse[-1]
    return forward, reverse


def space(numbers):
    return " ".join(map(str, numbers))


def run(collection, output):
    with (HERE.parent / "text-families" / "components.csv").open(encoding="utf-8", newline="") as f:
        family = {row["pin"]: row["main"] for row in DictReader(f)}
    target_lengths = {}
    occurrences = []
    records = Counter()
    totals = Counter()
    for pin, _, source in inventory.records(collection):
        records[pin[:2]] += 1
        length = 0
        for paragraph, raw in enumerate(inventory.paragraphs(source), 1):
            words = inventory.normalize(raw).split()
            length += len(words)
            for method, lead, start, stop, count in lists(words):
                forward, reverse = positions(words, lead, start, stop)
                occurrences.append((method, pin, paragraph, start + 1, count, forward, reverse))
        if pin in DESTINATIONS:
            target_lengths[pin] = length
        totals[pin[:2]] += length
    assert set(target_lengths) == set(DESTINATIONS)
    rows = []
    for method, pin, paragraph, word, count, forward, reverse in occurrences:
        for target in DESTINATIONS:
            if pin == "BH10307":
                status = "known"
            elif family[pin] == family[target]:
                status = "family"
            elif not forward:
                status = "unknown"
            elif forward[-1] > target_lengths[target]:
                status = "past"
            else:
                status = "complete"
            rows.append((method, target, pin, paragraph, word, count, status, space(forward), space(reverse)))
    with output.open("x", encoding="utf-8", newline="") as f:
        out = writer(f, lineterminator="\n")
        out.writerow(("method", "destination", "source", "paragraph", "word", "terms",
                      "status", "positions", "reverse"))
        out.writerows(sorted(rows))
    print("Records:", records, "Words:", totals, "Destinations:", target_lengths)
    print("Results:", Counter((row[0], row[1], row[6]) for row in rows))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    run(*map(Path, sys.argv[1:]))
