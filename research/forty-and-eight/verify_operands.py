"""Recreate operand tables and independently check interval minimization."""

import argparse
import csv
from itertools import product
import json
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

from operand_search import (
    CHANNELS,
    HERE,
    Hit,
    classify,
    find_hits,
    intervals,
    numbered_texts,
    overlap_groups,
    run,
)

FILES = {"operands.csv", "operands-320.csv", "operands-counts.json"}


def brute_force(hits, channel):
    left = [h for h in hits if h.kind in ("forty", "joined")]
    right = [h for h in hits if h.kind in ("eight", "joined")]
    cues = [h for h in hits if h.kind == channel]
    covers = {
        (min(h.start for h in triple), max(h.end for h in triple))
        for triple in product(left, right, cues)
    }
    return sorted(
        (a, b)
        for a, b in covers
        if b - a < 256
        and not any(a <= c and d <= b and (a, b) != (c, d) for c, d in covers)
    )


def check_rules():
    rnd = Random(408)
    kinds = ("forty", "eight", "joined", *CHANNELS)
    for _ in range(1000):
        hits = []
        for _ in range(rnd.randrange(28)):
            start = rnd.randrange(350)
            hits.append(Hit(start, start + rnd.randrange(3), rnd.choice(kinds), "", ""))
        for channel in CHANNELS:
            assert list(intervals(hits, channel)) == brute_force(hits, channel)

    assert classify("ه") == classify("هاء") == classify("الم") == ()
    assert classify("الحاء") == (("eight", "letter_name"),)
    assert classify("والميم") == (("forty", "letter_name"),)
    assert classify("مح") == ()
    assert classify("وحم") == (("joined", "joined_letters"),)
    assert classify("التكرار") == (("repetition", "word"),)
    assert classify("فتضربها") == (("multiplication", "word"),)
    assert list(overlap_groups([(0, 10, "a"), (10, 12, "b"), (13, 14, "a")])) == [
        ((0, 10, "a"), 1),
        ((10, 12, "b"), 1),
        ((13, 14, "a"), 2),
    ]

    cases = (
        ("أربعين في ثمانية", "multiplication", 3, "between_operands"),
        ("حَاء في ال ميم", "multiplication", 4, "between_operands"),
        ("ال ميم و ال حاء فتضرب", "multiplication", 5, "word"),
        ("چهل در هشت", "multiplication", 3, "between_operands"),
        ("۴۰×٨", "multiplication", 2, "written_sign"),
        ("۴۰ ٨ ٣٢٠", "product", 3, "arabic"),
        ("چهل و هشت سه صد و بیست", "product", 7, "fa"),
        ("أربعون وثمانية ثلاثمائة وعشرون", "product", 4, "ar"),
        ("حاء و میم بالتكرار", "repetition", 4, "word"),
        ("میم و هاء ضرب", "multiplication", None, None),
    )
    for source, channel, width, form in cases:
        rows = [(1, source)]
        _, words, at, digits = next(numbered_texts([("example", rows)]))
        found = find_hits(words, at, digits, rows)
        actual = [end - start + 1 for start, end in intervals(found, channel)]
        assert actual == ([] if width is None else [width]), (source, found)
        if form is not None:
            assert any(h.kind == channel and h.form == form for h in found), source

    for distance in (63, 64, 255, 256):
        hits = [
            Hit(0, 0, "joined", "", ""),
            Hit(distance, distance, "multiplication", "", ""),
        ]
        assert list(intervals(hits, "multiplication")) == (
            [(0, distance)] if distance < 256 else []
        )


def verify(base, school):
    check_rules()
    with TemporaryDirectory() as directory:
        out = Path(directory)
        run(base, school, out)
        assert {p.name for p in out.iterdir()} == FILES
        for name in sorted(FILES):
            assert (out / name).read_bytes() == (HERE / name).read_bytes(), name
        counts = json.loads((out / "operands-counts.json").read_text(encoding="utf8"))
        assert {k: v["records"] for k, v in counts.items()} == {
            "BB": 651,
            "BH": 11661,
            "AB": 10908,
            "SA": 150,
            "SK": 149,
        }
        assert all(v["256"]["product"]["windows"] == 0 for v in counts.values())
        with (out / "operands-320.csv").open(encoding="utf8") as f:
            assert {
                (r["pin"], r["p"], r["possible_compound"]) for r in csv.DictReader(f)
            } == {
                ("BB00005", "1516", "0"),
                ("BB00005", "1517", "0"),
                ("BB00005", "1518", "0"),
                ("AB00822", "1", "1"),
            }
        with (out / "operands.csv").open(encoding="utf8") as f:
            rows = list(csv.DictReader(f))
        assert all(bool(r["overlap_group_64"]) == (int(r["width"]) <= 64) for r in rows)
        assert any(
            (r["pin"], r["p"], r["start"], r["end"], r["channel"])
            == ("SK029", "36", "720", "722", "multiplication")
            for r in rows
        )
    print("Regenerated all three operand tables and verified the search rules.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection", type=Path)
    parser.add_argument("school", type=Path)
    args = parser.parse_args()
    verify(args.collection, args.school)
