"""Rebuild the concordances and check interval boundaries independently."""

from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
from letters import HERE, main, condense, windows, ALPHA, chain, value
from inclusion import read

FILES = (
    "intervals.csv",
    "literal.csv",
    "near.csv",
    "runs.csv",
    "counts.csv",
    "passages.csv",
    "slot.csv",
    "arrangements.csv",
    "triples.csv",
    "coverage.json",
)


def check():
    # Compare the linear scan with independent exhaustive enumeration on small examples.
    for terms in product(("", "A", "H", "AH"), repeat=5):
        for width in (1, 3, 5):

            def covers(a, b):
                return set("AH") <= set("".join(terms[a:b]))

            expected = {
                (a, b)
                for a in range(5)
                for b in range(a, min(5, a + width))
                if covers(a, b + 1) and not covers(a + 1, b + 1) and not covers(a, b)
            }
            assert set(windows(list(enumerate(terms)), "AH", width)) == expected
    for s, mode in [
        ("1 و 2 4 8", "digit"),
        ("بيان ح د ب ا", "letter"),
        ("الف و باء و الدال و الحاء", "name"),
        ("هشت چهار دو يك", "word"),
    ]:
        assert any(x[2] == mode for x in condense(s.split()))
    assert not list(condense("ا ب ج د ه و ز ح".split()))
    for n in ("باء", "ياء", "س"):
        tokens = f"الحاء تكرار الدال و الدال تكرار ال{n} وال{n} تكرار الالف".split()
        found = list(chain("Z", tokens, [(2, i + 1) for i in range(len(tokens))]))
        assert len(found) == found[0]["pivots_equal"] == 1
    assert len(set(ALPHA)) == 28
    assert [v for v in ALPHA if value(v) ** 2 == 4] == ["ب"]
    assert value("حمد") == 52 and value("محمد") == 92 and value("واحد") == 19


def verify(base, school):
    check()
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        main(base, school, d)
        assert {p.name for p in d.iterdir()} == set(FILES)
        for f in FILES:
            assert (d / f).read_bytes() == (HERE / f).read_bytes(), f
        rows = read(d / "intervals.csv")

        def keys(s, limit=128):
            return {
                r["pin"]
                for r in rows
                if r["screen"] == s and r["strong"] == "1" and int(r["width"]) <= limit
            }

        assert keys("centre") == {"SK070", "SK139"}
        assert {x for x in keys("relation") if x.startswith(("BB", "BH", "AB"))} == {
            "BB00014",
            "BH00001",
        }
        assert not any(x.startswith(("BB", "BH", "AB")) for x in keys("five"))
        assert [(r["pin"], r["p"]) for r in read(d / "triples.csv")] == [
            ("BB00022", "85")
        ]
        assert not [r for r in read(d / "runs.csv") if r["mode"] == "digit"]
        assert len(read(d / "arrangements.csv")) == 18
        print(
            "10 files match. Verified 28 choices, both letter arrangements, all-record coverage and minimal interval search."
        )


if __name__ == "__main__":
    verify(*map(Path, sys.argv[1:]))
