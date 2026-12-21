#!/usr/bin/env python3
"""Independently enumerate the four definite nouns in the pinned PI originals."""

import argparse
from bisect import bisect
from collections import Counter, defaultdict
import csv
from itertools import permutations, product
import json
from pathlib import Path
import sys

DEFINITE = dict(Y="الياقوت", N="الناسوت", I="الايقان", H="الانسان", A="الانعام")
PAIRS = ("YI", "NH", "YH", "NI", "YN", "IH")
TARGET = "HYI"
ALL_FOUR = "YNIH"


def spellings():
    forms = {}
    for letter, form in DEFINITE.items():
        for conj in ("", "و", "ف"):
            for prep in ("", "ب", "ك", "ل"):
                definite = prep + (form[1:] if prep == "ل" else form)
                grade = "definite_prefixed" if conj or prep else "definite_exact"
                forms[conj + definite] = (letter, grade)
                forms[conj + prep + form[2:]] = (letter, "bare")
    return forms


def subsequence(order, positions, cap=None):
    """Look for a strictly increasing order, optionally with an inclusive word cap."""
    if any(label not in positions for label in order):
        return False
    for start in positions[order[0]]:
        end = start
        for label in order[1:]:
            idx = bisect(positions[label], end)
            if idx == len(positions[label]):
                return False
            end = positions[label][idx]
        if cap is None or end - start + 1 <= cap:
            return True
    return False


def orders(labels, positions, cap=None):
    return [
        "".join(order)
        for order in permutations(labels)
        if subsequence(order, positions, cap)
    ]


def read_rows(path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def count(collection, research, broad):
    sys.path.insert(0, str(research / "partial-inventory"))
    import inventory

    families = {
        row["pin"]: row["main"]
        for row in read_rows(research / "text-families/components.csv")
    }
    markers = {
        int(row["marker"]): row["label"]
        for row in read_rows(research / "names-modes-rhyme/units.csv")
    }
    starts = sorted(markers)
    vocabulary = spellings()
    counts = defaultdict(Counter)
    sets = defaultdict(set)
    paragraph_rows, pair_rows, bare_rows = [], [], []
    gate_words = defaultdict(list)

    for pin, _, raw in inventory.records(collection):
        author, family = pin[:2], families[pin]
        groups = [f"{author}_all"]
        if family == pin:
            groups.append(f"{author}_main")
        for group in groups:
            counts[group]["records"] += 1
        for paragraph, text in enumerate(inventory.paragraphs(raw), 1):
            words = inventory.normalize(text).split()
            positions = defaultdict(list)
            matched = []
            for index, word in enumerate(words, 1):
                if word not in vocabulary:
                    continue
                label, grade = vocabulary[word]
                for group in groups:
                    counts[group][f"{label}_{grade}"] += 1
                if broad and grade == "bare":
                    bare_rows.append([pin, family, paragraph, label, index, word])
                if broad or grade != "bare":
                    positions[label].append(index)
                    matched.append([label, index, word])
            if pin == "BB00003":
                j = bisect(starts, paragraph)
                if j:
                    gate_words[starts[j - 1]].extend(
                        [label, paragraph, index, word]
                        for label, index, word in matched
                        if label in ALL_FOUR
                    )
            four = orders(ALL_FOUR, positions)
            four80 = orders(ALL_FOUR, positions, cap=80) if four else []
            triple = orders(TARGET, positions)
            if four or triple:
                row = dict(
                    pin=pin,
                    family=family,
                    paragraph=paragraph,
                    marks=matched,
                    four=four,
                    four80=four80,
                    triple=triple,
                )
                paragraph_rows.append(row)
            for group in groups:
                for flag, yes in (
                    ("four", four),
                    ("four80", four80),
                    ("triple_any", triple),
                    ("triple_HYI", TARGET in triple),
                    ("triple_IYH", TARGET[::-1] in triple),
                ):
                    if yes:
                        counts[group][flag] += 1
                        sets[group, flag].add(family)
                for order in triple:
                    counts[group][f"triple_order_{order}"] += 1
            for pair in PAIRS:
                left, right = pair
                if left not in positions or right not in positions:
                    continue
                direction_counts = Counter()
                for a, b in product(positions[left], positions[right]):
                    delta = b - a
                    band = "near" if abs(delta) <= 19 else "far"
                    direction = pair if delta > 0 else pair[::-1]
                    direction_counts[band, direction] += 1
                    pair_rows.append(
                        [
                            pin,
                            family,
                            paragraph,
                            pair,
                            a,
                            b,
                            delta,
                            words[a - 1],
                            words[b - 1],
                        ]
                    )
                for group in groups:
                    for (band, direction), n in direction_counts.items():
                        counts[group][f"reading_{direction}_{band}_occurrences"] += n
                    for band, qualifies in [("same", True)] + [
                        (value, any(b == value for b, _ in direction_counts))
                        for value in ("near", "far")
                    ]:
                        if qualifies:
                            sets[group, f"{pair}_{band}_families"].add(family)
                            sets[group, f"{pair}_{band}_records"].add(pin)
                            counts[group][f"{pair}_{band}_paragraphs"] += 1
                            counts[group][f"{pair}_{band}_occurrences"] += sum(
                                n
                                for (b, _), n in direction_counts.items()
                                if band == "same" or band == b
                            )
    gates = []
    for marker in starts:
        marks = gate_words[marker]
        positions = defaultdict(list)
        for index, (label, _, _, _) in enumerate(marks):
            positions[label].append(index)
        four = orders(ALL_FOUR, positions)
        if four:
            gates.append(
                dict(marker=marker, name=markers[marker], orders=four, marks=marks)
            )
    for group in counts:
        for pair in PAIRS:
            for band in ("near", "same", "far"):
                for dim in ("records", "families", "paragraphs", "occurrences"):
                    counts[group].setdefault(f"{pair}_{band}_{dim}", 0)
        for flag in ("four", "four80", "triple_any", "triple_HYI", "triple_IYH"):
            counts[group].setdefault(flag, 0)
            counts[group][f"{flag}_families"] = len(sets[group, flag])
    for (group, key), values in sets.items():
        if key.endswith(("_families", "_records")):
            counts[group][key] = len(values)
    result = {
        "collection_commit": inventory.SNAPSHOT["commit"],
        "counts": counts,
        "paragraphs": sorted(
            paragraph_rows, key=lambda row: (row["pin"], row["paragraph"])
        ),
        "gates_checked": len(starts),
        "gates": gates,
        "pair_columns": [
            "pin",
            "family",
            "paragraph",
            "pair",
            "word1",
            "word2",
            "signed_delta",
            "token1",
            "token2",
        ],
        "pairs": sorted(pair_rows),
    }
    if broad:
        result["bare_columns"] = [
            "pin",
            "family",
            "paragraph",
            "label",
            "word",
            "token",
        ]
        result["bare"] = sorted(bare_rows)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection", type=Path)
    parser.add_argument("research", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--broad",
        action="store_true",
        help="Also accept bare stems in the match census",
    )
    args = parser.parse_args()
    result = count(args.collection, args.research, args.broad)
    with args.output.open("w", encoding="utf-8") as stream:
        json.dump(
            result, stream, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        )
        stream.write("\n")


if __name__ == "__main__":
    main()
