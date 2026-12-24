#!/usr/bin/env python3
"""Count the exact frozen whole-word advances directly in the pinned archive.

python3 -B audit_whole.py COLLECTION WHOLE_SAMPLE NEW_OUTPUT.csv
"""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import json
import sys

from audit_first import HERE, inventory, rows, words, word_numbers, gaps, rival, numbers, Count

ALLOWED = frozenset((6, 8, 11, 31, 41, 50, 51, 56, 66, 90, 110, 204))


def read_requests(sample, family):
    targets = {r["code"]: r for r in rows(sample / "targets.csv")}
    requests = defaultdict(list)
    counts = {}
    for row in rows(sample / "frozen.csv"):
        length = int(row["n"])
        if length == 16:
            continue
        target = targets[row["code"]]
        actual = numbers(row["actual"])
        other = numbers(row["other"])
        steps = gaps(actual)
        if (length not in (3, 4, 6) or length != len(actual) or
                actual[-1] > 360 or not set(steps) <= ALLOWED or
                len(set(steps[1:])) < 2 or other != rival(actual)):
            raise ValueError(f"Invalid frozen opening {row['id']}")
        for arm, positions, column in (("actual", actual, "steps"),
                                       ("other", other, "reordered")):
            lead = gaps(positions)
            key = (int(row["id"]), arm)
            if key in counts or lead != numbers(row[column]):
                raise ValueError(f"Duplicate ID or inconsistent advances: {key}")
            counts[key] = Count()
            requests[bytes(lead)].append((family[target["target"]],
                                         int(target["available"]) - positions[-1],
                                         counts[key]))
    return targets, requests, counts


def scan(values, author, family, requests):
    # The frozen advances fit a byte. All other values are excluded from
    # matching, but their full values are kept for continuation.
    encoded = bytes(v if v in ALLOWED else 0 for v in values)
    for lead, recipients in requests.items():
        eligible = [(room, count) for excluded, room, count in recipients
                    if excluded != family]
        if not eligible:
            continue
        start = encoded.find(lead)
        while start != -1:
            end = start + len(lead)
            for room, count in eligible:
                count.add(author, values[end:end + 12], room)
            start = encoded.find(lead, start + 1)


def run(collection, sample, output):
    if output.exists():
        raise FileExistsError(output)
    manifest = json.loads((HERE / "prepared.json").read_text(encoding="utf-8"))
    if inventory.SNAPSHOT["commit"] != manifest["revision"]:
        raise ValueError("Different archive revision")
    families = {r["pin"]: r["main"] for r in
                rows(HERE.parent / "text-families" / "components.csv")}
    targets, requests, counts = read_requests(sample, families)
    remaining_targets = {r["target"]: int(r["available"]) for r in targets.values()}
    records = Counter()
    word_totals = Counter()
    for pin, _, raw in inventory.records(collection):
        author = pin[:2]
        values = [word_numbers(w)[1] for paragraph in inventory.paragraphs(raw)
                  for w in words(paragraph)]
        if pin in remaining_targets and len(values) != remaining_targets.pop(pin):
            raise ValueError(f"Target record length differs: {pin}")
        records[author] += 1
        word_totals[author] += len(values)
        scan(values, author, families[pin], requests)
    if remaining_targets:
        raise ValueError("Target record missing from archives")
    for author in ("BB", "BH"):
        if (records[author] != manifest["records"][author] or
                word_totals[author] != manifest["words"][author]):
            raise ValueError(f"Archive coverage differs: {author}")
    with output.open("x", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(("id", "arm", "method", "hits", "bb", "plus6",
                         "plus12", "distinct6", "distinct12"))
        for (identifier, arm), count in sorted(counts.items()):
            writer.writerow((identifier, arm, "word", *count.fields()))


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    run(*map(Path, sys.argv[1:]))
