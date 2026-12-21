"""Recompute all seven tables and check the defining boundary and rank cases."""

from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from rhythm import (
    HERE,
    OUTPUTS,
    arguments,
    definite_tens_tail,
    group_tokens,
    measures,
    scan,
)
from geometry_values import classify


def sample_checks():
    words = "و جار ف ذهب و 7 ف سبعة و".split()
    assert [w for w, _, _ in group_tokens(words, "separate")] == words
    assert group_tokens(words, "waw") == [
        ("وجار", 0, 1),
        ("ف", 2, 2),
        ("ذهب", 3, 3),
        ("و", 4, 4),
        ("7", 5, 5),
        ("ف", 6, 6),
        ("سبعة", 7, 7),
        ("و", 8, 8),
    ]
    assert [
        w for w, _, _ in group_tokens(words, "waw-fa")
    ] == "وجار فذهب و 7 ف سبعة و".split()
    assert definite_tens_tail("الاحرف الثمانية والعشرين".split(), 1)
    assert definite_tens_tail("الاحرف الثمانية و العشرين".split(), 1)
    assert not definite_tens_tail("الاحرف الثمانية واصحابها".split(), 1)
    assert not measures(7, 0, 7)["after_multiple_N"]
    assert measures(7, 14, 7)["both_edges"]
    assert not measures(8, 14, 7)["both_edges"]
    assert classify("النيرين") == (351, True, False)
    assert classify("النيران") == (342, False, False)
    assert classify("النوراء") == (289, False, True)
    assert classify("پچژگ") == (32, False, False)


def counts(tables):
    chapter, cues, edges, levels, shapes, ranks, coverage = tables
    assert len({(r["cue_id"], r["mode"]) for r in cues}) == len(cues)
    assert all(
        r["before"] + r["after"] + r["cue_words"] == r["paragraph_words"] for r in cues
    )
    assert all(r["cue_words"] == 2 for r in cues)
    known_cue = [r for r in cues if r["known"]]
    assert [(r["mode"], r["before"], r["after"]) for r in known_cue] == [
        ("separate", 8, 14),
        ("waw", 7, 14),
        ("waw-fa", 7, 14),
    ]
    own_hits = [
        r for r in edges if r["both_edges"] and r["stated_n"] == r["compared_n"]
    ]
    assert len(own_hits) == 4 and {r["scope"] for r in own_hits} == {"known"}
    assert Counter(r["edition"] for r in chapter) == {"PI": 37, "typed-INBA3": 42}
    assert [
        (r["edition"], r["unit"]) for r in chapter if r["exact_starts_final_seven"]
    ] == [
        ("PI", 2189),
        ("typed-INBA3", 36),
    ]
    assert [(r["pin"], r["paragraph"]) for r in levels] == [("SA058", 117)]
    assert all(
        r["shape"] != "triplication" or not r["triangular"]
        for r in shapes
        if r["rank"] == 1 and r["mode"] == "literal"
    )
    assert [
        (r["pin"], r["position"], r["value"])
        for r in shapes
        if r["mode"] == "literal"
        and r["rank"] == 1
        and r["shape"] == "quadrature"
        and r["square"]
    ] == [
        ("BH00335", "11.27", 289),
    ]
    assert [
        (r["position"], r["value"]) for r in shapes if r["known"] and r["rank"] == 1
    ] == [
        ("2188.23", 401),
    ]
    assert all(r["valued"] <= r["rank_present"] <= r["anchors"] for r in ranks)
    assert [(r["panel"], r["records"]) for r in coverage[-2:]] == [
        ("BB-extra", 34),
        ("BH-extra", 244),
    ]


def verify(collection, school, quran, typed_inba):
    sample_checks()
    with TemporaryDirectory() as directory:
        out = Path(directory)
        counts(scan(collection, school, quran, typed_inba, out))
        assert {p.name for p in out.iterdir()} == set(OUTPUTS)
        for name in OUTPUTS:
            assert (out / name).read_bytes() == (HERE / name).read_bytes(), name
    print(f"All {len(OUTPUTS)} tables reproduced byte for byte.")


if __name__ == "__main__":
    args = arguments().parse_args()
    verify(args.collection, args.school_docx, args.quran_json, args.typed_inba3)
