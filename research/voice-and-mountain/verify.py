"""Rebuild both planned and descriptive tables, then check the reported readings."""

from pathlib import Path
from tempfile import TemporaryDirectory
from math import comb, isclose
from collections import Counter
import sys
import images
import variants


def main(base):
    if not __debug__:
        raise ValueError("Assertions are required")
    with TemporaryDirectory() as d:
        out = Path(d)
        stats, counts, echoes = images.main(base, out)
        hits, sensitivity, summary = variants.main(base, out)
        expected = {
            p.name for p in images.HERE.iterdir() if p.suffix in (".csv", ".json")
        }
        assert expected == {p.name for p in out.iterdir()}
        for name in sorted(expected):
            assert (out / name).read_bytes() == (images.HERE / name).read_bytes(), name
        print(len(expected), "tables reproduced byte for byte.")
        assert len(images.EXCLUDE) == 709
        rows = {(r["window"], r["scope"], r["sample"]): r for r in stats}
        for scope, three, nine in (
            ("BB", (14, 8, 7), (16, 9, 8)),
            ("BH", (127, 85, 119), (166, 92, 155)),
            ("both", (141, 93, 126), (182, 101, 163)),
            ("AB", (35, 29, 29), (38, 30, 32)),
        ):
            for w, (n, ok, always) in ((3, three), (9, nine)):
                r = rows[(w, scope, "work")]
                assert (r["n"], r["correct"], r["constant"]) == (n, ok, always)
                assert not r["passed"]
        r = rows[(3, "both", "work")]
        # All 15 naturally occurring shins are in the 63 shin predictions.
        assert (r["shin_correct"], r["dad_correct"]) == (15, 78)
        assert isclose(r["tail"], comb(63, 15) / comb(141, 15), rel_tol=1e-12)
        cov = next(r for r in counts if r["window"] == 3 and r["scope"] == "both")
        assert (cov["marks"], cov["abstain_words"], cov["marked_without_call"]) == (
            855,
            701,
            529,
        )
        assert all(
            r["correct"] < r["constant"] for r in sensitivity if r["scope"] == "both"
        )
        assert not {r["pin"] for r in images.c.read(out / "first.csv")} & images.EXCLUDE
        strict = [r for r in echoes if r["frame"]]
        assert len(strict) == 8
        assert all(
            r["mountain"] and r["descent"] and r["word"] == "خاشعا" for r in strict
        )
        assert Counter(r["next_word"] for r in strict) == {"متصدعا": 7, "خاضعا": 1}
        assert sum(r["likeness"] for r in strict) == 7
        assert [r["pin"] for r in echoes if r["extra_join"]] == ["BB00001"]
        assert [(r["pin"], r["p"]) for r in strict if r["sovereignty"]] == [
            ("BH01816", 2)
        ]
        full = [r for r in hits if r["anchor"] == "every"]
        assert len(full) == 17 and sum(r["oath"] for r in full) == 5
        assert [(r["pin"], r["p"]) for r in full if r["descent"] and r["oath"]] == [
            ("BB00002", 978),
            ("BH01816", 2),
        ]
        assert [r["pin"] for r in hits if r["anchor"] == "frame" and r["sequence"]] == [
            "BB00441",
            "BB00506",
            "BH01816",
        ]
        assert [r["pin"] for r in hits if r["anchor"] == "shin_first"] == [
            "BB00077",
            "BH01816",
        ]
        assert {r["pin"] for r in hits if r["anchor"] == "frame"} == {
            r["pin"] for r in echoes if r["frame"] or r["extra_join"]
        }
        print(
            "Coverage, choices, exact probability, joins, exceptions and continuation checked."
        )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
