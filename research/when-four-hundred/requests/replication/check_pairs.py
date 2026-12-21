#!/usr/bin/env python3
"""Audit stored whole-word forecasts using exact matches. Standard library only."""
import argparse
import csv
import gzip
from hashlib import sha256
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, zip_longest
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT = HERE.parent
# These are the two *frozen* files. Recompressing the same rows changes a file hash.
DIGESTS = {
    "pair-guesses.csv.gz": "6fcce8d6431437d3caf83fd1e0678f9f21e6c919fd4eb9b7a87d485bdb6c45c4",
    "pair-answers.csv.gz": "3de7e78eef4b8df0565dee3fb208fb83d7f314a7dfeec0b657d1305d33883f01",
}
KEY = ("id", "at", "test", "source", "width")
LOCATION = ("id", "at")
ABJAD = dict(zip("ابجدهوزحطيكلمنسعفصقرشتثخذضظغ",
                  (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 30, 40, 50,
                   60, 70, 80, 90, 100, 200, 300, 400, 500, 600, 700,
                   800, 900, 1000)))


def price(word):
    if not word or not all(letter in ABJAD for letter in word):
        return ""
    return str(sum(ABJAD[letter] for letter in word))


def fields(row, keys):
    return tuple(row[key] for key in keys)


def read_pairs(folder):
    with gzip.open(folder / "pair-guesses.csv.gz", "rt", encoding="utf-8") as guesses, gzip.open(
        folder / "pair-answers.csv.gz", "rt", encoding="utf-8"
    ) as answers:
        seen_keys = set()
        words = {}
        for guess, answer in zip_longest(csv.DictReader(guesses), csv.DictReader(answers)):
            assert guess is not None and answer is not None, "unequal files"
            key = fields(guess, KEY)
            assert key == fields(answer, KEY) and key not in seen_keys, key
            seen_keys.add(key)
            row = {**guess, **answer}
            position = fields(row, LOCATION)
            assert words.setdefault(position, row["actual"]) == row["actual"], position
            assert row["tail"][-1] == row["side"]
            assert len(row["tail"].split()) == int(row["width"])
            assert row["side"] in {"ك", "ه"}
            assert row["example"].split(".")[0] != row["id"]
            short, long = row["short"], row["short"] + "ت"
            assert len(short) == 3 and row["long"] == long
            adding = row["side"] == "ك"
            assert row["guess"] == (long if adding else short)
            assert row["donor"] == (short if adding else long)
            assert int(row["change"]) == (400 if adding else -400)
            assert price(row["actual"]) == row["observed"], row
            assert price(row["guess"]) == row["expected"], row
            if row["expected"]:
                assert int(price(row["guess"])) - int(price(row["donor"])) == int(row["change"])
            yield row


def first(rows, keys):
    seen = set()
    for row in rows:
        key = fields(row, keys)
        if key not in seen:
            seen.add(key)
            yield row


def compare(rows, control):
    outcomes = Counter((r["actual"] == r["guess"], r["actual"] == r[control]) for r in rows)
    win, loss = outcomes[True, False], outcomes[False, True]
    both, neither = outcomes[True, True], outcomes[False, False]
    total = win + loss
    edge = min(loss, win - 1)
    term = subtotal = 1 if edge >= 0 else 0
    for i in range(1, edge + 1):
        term = term * (total - i + 1) // i
        subtotal += term
    tail = Fraction(subtotal, 2 ** total)
    if loss > win - 1:
        tail = 1 - tail
    return win + both, loss + both, win, loss, both, neither, tail


def score(label, rows):
    own, ordinary, win, loss, both, neither, tail = compare(rows, "ordinary")
    either = sum(r["actual"] in (r["short"], r["long"]) for r in rows)
    equal_price = sum(bool(r["expected"]) and r["expected"] == r["observed"] for r in rows)
    opposite = compare(rows, "opposite")
    work_count = len({r["id"] for r in rows})
    position_count = len({fields(r, LOCATION) for r in rows})
    print(f"{label}: {own}/{len(rows)} vs ordinary {ordinary}/{len(rows)}"
          f" ({win} win, {loss} loss, {both} both, {neither} neither,"
          f" {float(tail):.6g} tail)."
          f" Opposite {opposite[1]}/{len(rows)} ({opposite[2]} win, {opposite[3]} loss,"
          f" {float(opposite[-1]):.6g} tail)."
          f" {position_count} positions, {work_count} works, {either} either form,"
          f" {equal_price} equal prices.")


def overlap(label, groups):
    sets = {name: {fields(r, LOCATION) for r in rows} for name, rows in groups.items()}
    hits = {name: {fields(r, LOCATION) for r in rows if r["actual"] == r["guess"]}
            for name, rows in groups.items()}
    print(f"{label} unique positions: {len(set().union(*sets.values()))}")
    for left, right in combinations(groups, 2):
        print(f"  {left} with {right}: {len(sets[left] & sets[right])} positions,"
              f" {len(hits[left] & hits[right])} hits shared")


def archive_positions(prior_log):
    # A missing, partial or unrelated log must never look like a clear screen.
    lines = prior_log.read_text(encoding="utf-8").splitlines()
    expected = (HERE / "earlier.txt").read_bytes()
    if sha256(expected).hexdigest() != "295800a17d89def49d42be5519eb37366ed728daf93f98ad0aba3dc659e1181d":
        raise SystemExit("Restore the archived earlier.txt for this replication")
    if lines != expected.decode("utf-8").splitlines():
        raise SystemExit("The prior-use scan differs. Compare it with earlier.txt before scoring.")
    excluded = [tuple(line.split()[:2]) for line in lines
                if len(line.split()) > 5 and line.split()[2] == "any"
                and line.split()[0].startswith("BH")]
    assert len(excluded) == len(set(excluded)) == 11
    return set(excluded)


def audit(folder, prior_log):
    if not __debug__:
        raise SystemExit("Enable assertions to run this audit")
    for name, expected in DIGESTS.items():
        if sha256((folder / name).read_bytes()).hexdigest() != expected:
            raise SystemExit(f"Expected the archived version of {name}")
    exclusions = archive_positions(prior_log)
    rows = list(read_pairs(folder))
    assert len(rows) == 49029 and len({fields(r, LOCATION) for r in rows}) == 24577
    print(f"{len(rows)} aligned proposals, {len({fields(r, LOCATION) for r in rows})} positions")
    groups = defaultdict(list)
    for row in rows:
        groups[row["test"], row["source"]].append(row)
    for (test, source), part in sorted(groups.items()):
        score(f"{test}/{source}/all", part)
        score(f"{test}/{source}/strict", [r for r in part if r["strict"] == "1"])
        if test == "qad":
            score(f"{test}/{source}/unmarked", [r for r in part if r["unmarked"] == "1"])
    strict = [r for r in groups["any", "BB"] if r["strict"] == "1"]
    first_works = list(first(strict, ("id",)))
    score("any/BB/strict first per work", first_works)
    for change in ("400", "-400"):
        score(f"any/BB/strict {change}", [r for r in strict if r["change"] == change])
    overlap("all Báb tests", {test: part for (test, source), part in groups.items() if source == "BB"})
    overlap("strict unrestricted source pools", {
        source: [r for r in part if r["strict"] == "1"]
        for (test, source), part in groups.items() if test == "any"
    })
    specific = {fields(r, LOCATION) for r in groups["specific", "BB"]}
    assert specific <= {fields(r, LOCATION) for r in groups["qad", "BB"]}
    assert {fields(r, LOCATION) for r in groups["qad", "BB"]} <= {
        fields(r, LOCATION) for r in groups["same", "BB"]
    }
    print("Exact primary LOO hits and strict unrestricted Báb hits:")
    for row in groups["qad", "LOO"] + strict:
        if row["guess"] == row["actual"]:
            print(" ", *fields(row, ("id", "at", "example", "left", "actual", "tail",
                                     "ordinary", "opposite")), row["earlier"] or "—")
    hits = [r for r in strict if r["actual"] == r["guess"]]
    print("Strict unrestricted Báb hits grouped by donor and immediate target wording:")
    for key, count in Counter(fields(r, ("example", "left", "actual", "tail")) for r in hits).items():
        print(" ", count, *key)
    assert len(strict) == 101
    assert exclusions <= {fields(r, LOCATION) for r in strict}
    kept = [r for r in strict if fields(r, LOCATION) not in exclusions]
    score("any/BB/strict after excluding archive matches", kept)
    print("  Shared candidate rows with first-per-work screen:",
          len({fields(r, KEY) for r in kept} & {fields(r, KEY) for r in first_works}))
    print("  Remaining hits:", [fields(r, LOCATION) for r in kept if r["actual"] == r["guess"]])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", nargs="?", type=Path, default=DEFAULT)
    parser.add_argument("--prior-log", type=Path, default=HERE / "earlier.txt",
                        help="Compare a fresh prior.py log with the archived one before the recount")
    arguments = parser.parse_args()
    audit(arguments.folder, arguments.prior_log)
