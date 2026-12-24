#!/usr/bin/env python3
"""Independently count cumulative landing openings from the pinned PI texts.

python3 -B audit_land.py RAW VOLUME COLLECTION SAMPLE OUTPUT.csv

Only destinations are taken from land_select.sections. The source streams
are rebuilt from the inventory archives, without using the prepared sources
or the lookup algorithm. All matching starts are counted before continuation
and edition checks; each candidate is tested against inclusive address bounds.
"""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
import csv
import json
import sys

from land_select import sections, inv as inventory

HERE = Path(__file__).resolve().parent
TABLE = dict(zip("ابجدهوزحطيكلمنسعفصقرشتثخذضظغ",
                 [*range(1, 10), *range(10, 100, 10), *range(100, 1001, 100)]))
TABLE.update(dict(zip("ءةپچژگؤئٴ", (1, 5, 2, 3, 7, 20, 6, 10, 1))))
ALLOWED = tuple(sorted(set(TABLE.values())))


def rows(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def bounds(positions, words, method):
    if method == "word":
        return tuple((i, i) for i in positions)
    ends = (0, *accumulate(len(inventory.normalize(w)) for w in words))
    return tuple((ends[i-1]+1, ends[i]) for i in positions)


def prefixes(address_bounds):
    """Enumerate only three-letter prefixes satisfying the first three bounds."""
    first, second, third = address_bounds[:3]
    for a in ALLOWED:
        if not first[0] <= a <= first[1]:
            continue
        for b in ALLOWED:
            if not second[0] <= a+b <= second[1]:
                continue
            for c in ALLOWED:
                if third[0] <= a+b+c <= third[1]:
                    yield (a, b, c)


def index_request(index, seed, method, excluded, address_bounds):
    for prefix in prefixes(address_bounds):
        index[prefix].append((seed, method, excluded, address_bounds[3:], sum(prefix)))


def scan(values, pin, family, index, hits):
    """A rolling three-letter lookup followed by exact tail interval checks."""
    near = index.get
    length = len(values)
    for i, triple in enumerate(zip(values, values[1:], values[2:])):
        entries = near(triple)
        if not entries:
            continue
        for seed, method, excluded, tail, total in entries:
            if excluded == family or i+3+len(tail) > length:
                continue
            j = i+3
            for lo, hi in tail:
                step = values[j]
                total += step
                if not step or not lo <= total <= hi:
                    break
                j += 1
            else:
                hits[seed, method].append((pin, i+1))


def requests(raw, volume, sample, family):
    destinations = {data["code"]: (data, pi) for data, pi, _ in sections(raw, volume)}
    index = defaultdict(list)
    hits = {}
    for row in rows(sample / "frozen.csv"):
        seed = int(row["seed"])
        meta, words = destinations[row["code"]]
        positions = tuple(map(int, row["positions"].split()))
        if (len(positions) != int(row["n"]) or len(positions) not in (5, 6)
                or positions[0] < 1 or positions[-1] > len(words)
                or any(a >= b for a, b in zip(positions, positions[1:]))):
            raise ValueError(f"Invalid requested positions: {seed}")
        opening = " ".join(words[i-1] for i in positions)
        if sha256(opening.encode()).hexdigest() != row["digest"]:
            raise ValueError(f"Different destination opening: {seed}")
        for method in ("letter", "word"):
            key = seed, method
            if key in hits:
                raise ValueError(f"Duplicate seed: {seed}")
            hits[key] = []
            index_request(index, seed, method, family[meta["target"]],
                          bounds(positions, words, method))
    return index, hits


def digest(sites):
    h = sha256()
    for pin, start in sorted(sites):
        h.update(f"{pin}:{start}\n".encode())
    return h.hexdigest()


def sanity():
    assert TABLE["ء"] == TABLE["ٴ"] == TABLE["ا"] == 1
    assert sum(map(TABLE.__getitem__, "الله")) == 66
    words = ("ابج", "ابجد", "اب", "ابجده")
    intervals = bounds((1, 2, 4), words, "letter")
    assert intervals == ((1, 3), (4, 7), (10, 14))
    assert (2, 5, 3) in set(prefixes(intervals))
    assert (2, 5, 1) not in set(prefixes(intervals))
    intervals = bounds((1, 3, 4, 5, 6), ("اب", "ا", "اب", "ا", "اب", "ا"), "letter")
    assert intervals == ((1, 2), (4, 5), (6, 6), (7, 8), (9, 9))
    index = defaultdict(list)
    index_request(index, 1, "letter", "excluded", intervals)
    index_request(index, 1, "word", "excluded",
                  bounds((1, 3, 4, 5, 6), (), "word"))
    for values in ((1, 4, 1, 1, 2, 1, 2, 1, 1, 1), (1, 2, 1, 1, 1, 0, 1),
                   (2, 2, 2, 1, 2, 2, 3, 1, 2, 1), (1, 2, 1, 1, 1)):
        actual = defaultdict(list)
        scan(values, "record", "eligible", index, actual)
        for method, tests in (("letter", intervals), ("word", ((1, 1), (3, 3), (4, 4), (5, 5), (6, 6)))):
            expected = []
            for start in range(len(values)):
                steps = values[start:start+len(tests)]
                if len(steps) == len(tests) and all(steps) and all(
                        lo <= p <= hi for (lo, hi), p in zip(tests, accumulate(steps))):
                    expected.append(("record", start+1))
            assert actual[1, method] == expected
        excluded = defaultdict(list)
        scan(values, "record", "excluded", index, excluded)
        assert not excluded
    assert digest([("BB00001", 20), ("BB00001", 2), ("BH00001", 1)]) == sha256(
        b"BB00001:2\nBB00001:20\nBH00001:1\n").hexdigest()


def run(raw, volume, collection, sample, output):
    sanity()
    manifest = json.loads((HERE / "prepared.json").read_text(encoding="utf-8"))
    if inventory.SNAPSHOT["commit"] != manifest["revision"]:
        raise ValueError("Different archive revision")
    family = {r["pin"]: r["main"] for r in
              rows(HERE.parent / "text-families" / "components.csv")}
    index, hits = requests(raw, volume, sample, family)
    records = Counter()
    word_totals = Counter()
    for pin, _, source in inventory.records(collection):
        author = pin[:2]
        values = []
        for paragraph in inventory.paragraphs(source):
            words = inventory.normalize(paragraph).split()
            word_totals[author] += len(words)
            values.extend(TABLE.get(letter, 0) for w in words for letter in w)
        records[author] += 1
        scan(values, pin, family[pin], index, hits)
    for author in ("BB", "BH"):
        if (records[author] != manifest["records"][author] or
                word_totals[author] != manifest["words"][author]):
            raise ValueError(f"Archive coverage differs: {author}")
    with output.open("x", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(("seed", "method", "hits", "digest"))
        for key, sites in sorted(hits.items()):
            if len(set(sites)) != len(sites):
                raise ValueError(f"Duplicate source locations: {key}")
            writer.writerow((*key, len(sites), digest(sites)))


if __name__ == "__main__":
    if len(sys.argv) != 6:
        raise SystemExit(__doc__)
    run(*map(Path, sys.argv[1:]))
