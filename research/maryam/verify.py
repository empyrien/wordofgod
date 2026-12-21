"""Recalculate the observations, all controls, chapter and local counts."""

from itertools import pairwise
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import squares
import echo
import spellings


def independent(qfile):
    # A second parser with raw letters and explicit skips, no window generators.
    def text(v):
        return "".join(spellings.word(token, "base") for token in v["text"].split())

    def value(v):
        return sum(spellings.TABLE[c] for c in v)

    fixed = []
    candidate = []
    for ch in json.loads(qfile.read_bytes()):
        n = ch["id"]
        vals = [value(text(v)) for v in ch["verses"]]
        for j, (x, y) in enumerate(pairwise(vals), 1):
            if x + y == 2304:
                fixed.append((n, j))
        if any(g * g == vals[0] + vals[1] for g in range(1, 300)):
            candidate.append(n)
        if n == 19:
            assert vals[:2] == [195, 2109]
            assert list(map(len, map(text, ch["verses"][:2]))) == [5, 19]
        if n == 42:
            assert vals[:2] == [48, 230]
    assert candidate == [19, 109]
    assert fixed == [(19, 1), (77, 14)]


def main(base, school, qfile):
    if not __debug__:
        raise ValueError("Assertions required")
    independent(qfile)
    with TemporaryDirectory() as d:
        out = Path(d)
        rows, hits, later = squares.main(base, school, qfile, out)
        assert len(rows) == 114 * 2 + 29
        assert [
            (r["chapter"], r["root"]) for r in rows if r["mode"] == "two" and r["root"]
        ] == [(19, 48), (109, 35)]
        assert {r["chapter"] for r in rows if r["match"]} == {19}
        assert [(r["chapter"], r["first"]) for r in hits] == [(19, 1), (77, 14)]
        previous = squares.c.read(squares.HERE.parent / "masud" / "cues.csv")
        assert len(later) == len(previous) == 81
        for record, old in zip(later, previous, strict=True):
            assert record["pin"] == old["pin"] and str(record["p"]) == old["p"]
            assert (
                record["start"] == old["opening"]
                and record["following"] == old["first_five"]
            )
            assert record["value"] is not None and record["hit"] == 0
        vs, stats, loc, heads, words = echo.main(base, qfile, out)
        assert sum(r["end"] for r in vs) == 47
        assert sum(r["preceded_by_allah"] for r in vs) == 18
        assert [(r["pin"], r["p"]) for r in vs if r["titles"] and r["direct"]] == [
            ("Q42", 3)
        ]
        assert [(r["pin"], r["p"]) for r in loc if r["relevant"]] == [("BB00002", 1908)]
        assert [r["chapter"] for r in heads if r["titles"]] == [53, 69, 80, 87]
        assert [r["chapter"] for r in heads if r["kh"]] == [41, 45, 69, 80, 102]
        old_pairs = squares.c.read(squares.HERE.parent / "masud" / "all-pairs.csv")
        assert {(r["pin"], r["p"], r["word"]) for r in words} == {
            (r["pin"], int(r["p"]), int(r["word"]))
            for r in old_pairs
            if r["pair"] == "ربك عبده"
        }
        assert len(words) == 14 and not any(r["hit"] or r["same"] for r in words)
        assert sum(r["frame"] for r in words if r["pin"].startswith("BH")) == 10
        assert {r["pin"] for r in words if r["word_after"] == "عليا"} == {
            "BH03825",
            "BB00002",
        }
        names = {
            f.name for f in squares.HERE.iterdir() if f.suffix in (".csv", ".json")
        }
        assert names == {f.name for f in out.iterdir()}
        for f in names:
            assert (out / f).read_bytes() == (squares.HERE / f).read_bytes(), f
        print(
            len(names),
            "data files reproduced exactly. Independent two-verse calculations agree.",
        )


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
