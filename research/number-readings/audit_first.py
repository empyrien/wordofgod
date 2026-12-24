#!/usr/bin/env python3
"""Independently count exact frozen leads in the pinned PI archive.

python3 -B audit_first.py COLLECTION FIRST_SAMPLE NEW_OUTPUT.csv

No search cache is used. Each record is normalized once and scanned in both
units, across paragraph boundaries but never across records.
"""
from collections import defaultdict, Counter
from dataclasses import dataclass, field
from functools import lru_cache
from hashlib import sha256
from itertools import accumulate, permutations
from pathlib import Path
import csv
import json
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
import inventory

TABLE = dict(zip("ابجدهوزحطيكلمنسعفصقرشتثخذضظغ",
                 [*range(1, 10), *range(10, 100, 10), *range(100, 1001, 100)]))
TABLE.update(dict(zip("ءةپچژگؤئٴ", (1, 5, 2, 3, 7, 20, 6, 10, 1))))
FOLDS = str.maketrans("آأإٱیکىۀ", "اااايكيه")
ALLOWED = set(range(1, 11)) | set(range(20, 100, 10))


def rows(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


@lru_cache(maxsize=4096)
def normalize_char(c):
    if c in "ـ\u200c\u200d" or unicodedata.category(c).startswith("M"):
        return ""
    if c.isalpha() and "ARABIC" in unicodedata.name(c, ""):
        return c
    return " "


def words(text):
    text = unicodedata.normalize("NFKC", text).translate(FOLDS)
    return "".join(map(normalize_char, text)).split()


@lru_cache(maxsize=200000)
def word_numbers(word):
    letters = tuple(TABLE.get(c, 0) for c in word)
    return letters, sum(letters) if all(letters) else 0


def gaps(positions):
    return tuple(b-a for a, b in zip((0,) + positions, positions))


def rival(positions):
    original = gaps(positions)
    alternatives = []
    for moves in set(permutations(x for x in original[1:] if x != 1)):
        reordered = iter(moves)
        steps = [original[0]]
        steps.extend(1 if x == 1 else next(reordered) for x in original[1:])
        candidate = tuple(accumulate(steps))
        ties = sum(a == b for a, b in zip(positions, candidate))
        digest = sha256(" ".join(map(str, candidate)).encode()).hexdigest()
        alternatives.append((ties, digest, candidate))
    return min(alternatives)[2]


@dataclass
class Count:
    hits: int = 0
    bb: int = 0
    plus6: int = 0
    plus12: int = 0
    distinct6: set = field(default_factory=set)
    distinct12: set = field(default_factory=set)

    def add(self, author, moves, remaining):
        self.hits += 1
        self.bb += author == "BB"
        for length in (6, 12):
            continuation = tuple(moves[:length])
            if len(continuation) != length or not all(continuation):
                break
            if sum(continuation) > remaining:
                break
            if length == 6:
                self.plus6 += 1
                self.distinct6.add(continuation)
            else:
                self.plus12 += 1
                self.distinct12.add(continuation)

    def fields(self):
        return (self.hits, self.bb, self.plus6, self.plus12,
                len(self.distinct6), len(self.distinct12))


def numbers(text):
    return tuple(map(int, text.split()))


def read_requests(folder, family):
    targets = {r["code"]: r for r in rows(folder / "targets.csv")}
    requests = defaultdict(list)
    counts = {}
    for row in rows(folder / "frozen.csv"):
        target = targets[row["code"]]
        positions = numbers(row["actual"])
        steps = gaps(positions)
        if len(steps) != int(row["n"]) or len(steps) not in (4, 5, 6):
            raise ValueError(f"Incorrect opening length: {row['id']}")
        if positions[-1] > int(target["words"]) or any(x not in ALLOWED for x in steps):
            raise ValueError(f"Invalid opening positions: {row['id']}")
        if steps[1:].count(1) > min(2, len(steps) - 3):
            raise ValueError(f"Invalid internal jumps: {row['id']}")
        compared = rival(positions)
        if compared != numbers(row["other"]):
            raise ValueError(f"Comparison positions differ: {row['id']}")
        remaining = int(target["available"]) - positions[-1]
        excluded = family[target["target"]]
        for arm, lead, saved in (("actual", steps, "steps"),
                                 ("other", gaps(compared), "reordered")):
            if lead != numbers(row[saved]):
                raise ValueError(f"Stored jumps differ: {row['id']}, {arm}")
            keys = {}
            for method in ("letter", "word"):
                key = (row["id"], arm, method)
                if key in counts:
                    raise ValueError(f"Duplicate ID: {key[0]}")
                keys[method] = counts[key] = Count()
            requests[bytes(lead)].append((excluded, remaining, keys))
    return targets, requests, counts


def scan(values, source, method, requests):
    # Opening values all fit one byte, but the original numerical stream
    # retains larger known values for the follow-up.
    encoded = bytes(v if v in ALLOWED else 0 for v in values)
    for lead, recipients in requests.items():
        eligible = [(room, keys[method]) for excluded, room, keys in recipients
                    if excluded != source[1]]
        if not eligible:
            continue
        start = encoded.find(lead)
        while start != -1:
            end = start + len(lead)
            next_moves = values[end:end+12]
            for room, counter in eligible:
                counter.add(source[0], next_moves, room)
            start = encoded.find(lead, start+1)


def run(collection, sample, output):
    if output.exists():
        raise FileExistsError(output)
    manifest = json.loads((HERE / "prepared.json").read_text(encoding="utf-8"))
    if inventory.SNAPSHOT["commit"] != manifest["revision"]:
        raise ValueError("Different archive revision")
    family = {r["pin"]: r["main"] for r in
              rows(HERE.parent / "text-families" / "components.csv")}
    targets, requests, counts = read_requests(sample, family)
    target_records = {t["target"]: t for t in targets.values()}
    seen_targets = set()
    records = Counter()
    word_totals = Counter()
    for pin, _, raw in inventory.records(collection):
        author = pin[:2]
        paragraphs = inventory.paragraphs(raw)
        word_stream = []
        letter_stream = []
        target = target_records.get(pin)
        for number, paragraph in enumerate(paragraphs, 1):
            text = words(paragraph)
            if target and number == int(target["para"]):
                before = len(word_stream)
                if len(text) != int(target["words"]):
                    raise ValueError(f"Target paragraph length differs: {pin}")
                seen_targets.add(pin)
            for w in text:
                letters, weight = word_numbers(w)
                letter_stream.extend(letters)
                word_stream.append(weight)
        if target and (pin not in seen_targets or
                       len(word_stream) - before != int(target["available"])):
            raise ValueError(f"Remaining target length differs: {pin}")
        records[author] += 1
        word_totals[author] += len(word_stream)
        source = (author, family[pin])
        scan(letter_stream, source, "letter", requests)
        scan(word_stream, source, "word", requests)
    if seen_targets != set(target_records):
        raise ValueError("Target record missing from archives")
    for author in ("BB", "BH"):
        if (records[author] != manifest["records"][author] or
                word_totals[author] != manifest["words"][author]):
            raise ValueError(f"Archive coverage differs: {author}")
    with output.open("x", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(("id", "arm", "method", "hits", "bb", "plus6",
                         "plus12", "distinct6", "distinct12"))
        for key, count in counts.items():
            writer.writerow((*key, *count.fields()))


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    run(*map(Path, sys.argv[1:]))
