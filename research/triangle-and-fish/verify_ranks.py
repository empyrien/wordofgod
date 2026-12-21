"""Reproduce the rank scan release and exercise its distance and ordering rules."""

import csv
from itertools import product
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

from rank_scan import (
    HERE,
    ObjectRank,
    Positions,
    Term,
    arguments,
    closest_geometry,
    compute,
    figures,
    ranks,
    stage_sequences,
    tokenize,
    transfer_rows,
    width,
)
from collections import Counter

RELEASED = (
    "ordinal-objects.csv",
    "blind-mim.csv",
    "ordinal-geometry.csv",
    "will-ordinals.csv",
    "six-directions.csv",
    "stage-orders.csv",
    "face-variant.csv",
    "rank-summary.json",
)


def sample_rank():
    written, words, at, clauses = tokenize(
        [
            (
                8,
                "وجهُ السادس، القُبّة السادسة؛ وجنّة الثامن. الآسمان ششم. وجه السادس عشر. الحرف السادس و العشرين.",
            ),
            (10, "والمیم المطموس مثلّث الهيئة مربّع المادة. الإرادة الثانية."),
        ]
    )
    assert words[:5] == ["وجه", "السادس", "القبة", "السادسة", "وجنة"]
    assert at[0] == (8, 1) and clauses[1] != clauses[2]
    _, objects = ranks(written, words, clauses)
    assert [(o.noun.category, o.rank, o.reading) for o in objects] == [
        ("face", 6, "construct_of_the_ordinal"),
        ("dome", 6, "noun_with_ordinal"),
        ("paradise", 8, "construct_of_the_ordinal"),
        ("heaven", 6, "persian_ordinal"),
    ]
    parsed = figures(written, words, clauses)
    assert len(parsed["M"]) == len(parsed["T"]) == len(parsed["Q"]) == 1
    assert parsed["M"][0].spelling == "والمیم المطموس"
    assert not figures(*tokenize([(1, "الميم؛ المطموس")])[:2], [1, 2])["M"]
    assert not ranks(*tokenize([(1, "وجه"), (2, "السادس")])[:2], [1, 2])[1]


def sample_windows():
    numeral = Term(2, 2, "السادسة", "ordinal", "السادسة")
    noun = Term(1, 1, "القبة", "dome", "قبة")
    ordinal = ObjectRank(noun, numeral, 6, "noun_with_ordinal")
    mim = Term(50, 51, "الميم المطموس", "M", "blind_mim")
    triangle = Term(80, 80, "مثلث", "T", "مثلث")
    at = [(1, i + 1) for i in range(193)]
    for last, expected in ((192, "within_192"), (193, "outside_192")):
        bucket = {
            "M": [mim],
            "E": [],
            "T": [triangle],
            "Q": [Term(last, last, "مربع", "Q", "مربع")],
        }
        rows = []
        totals = Counter()
        transfer_rows("TST", at + [(1, 194)], [ordinal], bucket, totals, rows)
        assert len(rows) == 1 and rows[0]["status"] == expected
        assert rows[0]["all_width"] == last
        assert totals["blind_mim_transfer"] == int(last == 192)

    rng = Random(504)
    for _ in range(250):
        left, right = sorted(rng.sample(range(50), 2))
        bar = Term(left, right, "", "M", "")
        others = {
            key: [
                Term(pos, pos + rng.randrange(2), "", key, "")
                for pos in rng.sample(range(50), 6)
            ]
            for key in ("T", "Q")
        }
        got = closest_geometry(
            bar, {key: Positions(terms) for key, terms in others.items()}
        )
        expected = min(
            width((bar, *pair)) for pair in product(others["T"], others["Q"])
        )
        assert width(got) == expected


def sample_stage():
    def ordered(labels, gap):
        return [Term(i * gap, i * gap, "", stage, "") for i, stage in enumerate(labels)]

    for pattern in ("1234567", "7654321", "1234576", "4321765"):
        assert [key for key, _, _ in stage_sequences(ordered(pattern, 15))] == [pattern]
    assert not list(stage_sequences(ordered("1234567", 16)))
    separated = ordered("1234567", 2)
    separated[1] = Term(25, 25, "", "2", "")
    assert not list(stage_sequences(separated))
    assert [key for key, _, _ in stage_sequences(ordered("1234P67", 1))] == ["1234567"]
    assert not list(stage_sequences(ordered("12314567", 1)))


def read(out, name):
    with (out / name).open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def fixed_results(report, out):
    comparison = [r for r in read(out, "blind-mim.csv") if r["status"] == "within_192"]
    assert [(r["pin"], r["rank_kind"], r["all_width"]) for r in comparison] == [
        ("SK006", "dome", "120")
    ]
    assert {r["ordinal_kind"] for r in read(out, "face-variant.csv")} == {
        "face",
        "paradise",
    }
    assert all(r["blind_mim_count"] == "0" for r in read(out, "face-variant.csv"))
    assert {r["geometry_width"] for r in read(out, "face-variant.csv")} == {"13"}
    assert report["BB"]["counts"]["stages_1234567"] == 20
    assert [
        report[panel]["counts"]["second_correspondence"] for panel in ("BB", "SA", "SK")
    ] == [11, 8, 6]
    assert all(
        row["rank"] == "2" and row["kind"] == "ordinal"
        for row in read(out, "will-ordinals.csv")
        if row["context_review"]
    )

    assert all(
        report[panel]["counts"]["stages_7654321"] == 0 for panel in ("BB", "SA", "SK")
    )
    cases = read(out, "stage-orders.csv")
    assert any(
        r["pin"] == "BB00008"
        and r["start"] == "255.36"
        and r["inline_ordinal_mapping"] == "1=1 2=2 3=3 4=4 5=5 6=6 7=7"
        for r in cases
    )


def verify(collection, school, quran):
    sample_rank()
    sample_windows()
    sample_stage()
    with TemporaryDirectory() as directory:
        out = Path(directory)
        report = compute(collection, school, quran, out)
        fixed_results(report, out)
        assert {p.name for p in out.iterdir()} == set(RELEASED)
        for file in RELEASED:
            assert (HERE / file).read_bytes() == (out / file).read_bytes(), file
    print("All eight rank scan outputs reproduced byte for byte.")


if __name__ == "__main__":
    args = arguments()
    verify(args.collection, args.school_docx, args.quran_json)
