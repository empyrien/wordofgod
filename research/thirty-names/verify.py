"""Verify the two fixed searches, independent brute-force controls and manual calls."""

import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from random import Random


import initials as i
import across as a
from headings import checks
from letters import mentions


def reference(words, o):
    return [
        (j, errors)
        for j in range(len(words) - len(o) + 1)
        if len(errors := i.diff(words[j : j + len(o)], o)) <= 3
    ]


def cases():
    w = "ويا الله يا موسي فباسمك يا مشكور وباسمك رب باسمك يا".split()
    assert a.calls(w) == dict(ya=[1, 3, 6], by=[6, 8], by_ya=[6])
    assert i.diff(["لطيف", "لاطف"], ["ل", "لا"]) == []
    assert i.diff(["لطيف"], ["لا"]) == [1]
    assert i.bare("الله") == "له"
    rng = Random(83)
    for label, o in a.CHECK.items():
        for count in range(7):
            sample = ["0"] + list(o) + ["0"] + list(o)
            for t in rng.sample(range(1, len(o) + 1), count):
                sample[t] = "0"
            seq = i.seqcode(sample)
            assert list(i.full(sample, seq, o)) == reference(sample, o)
            assert a.best_run(seq, sample, [o]) == len(o)
            runs = list(i.short(sample, seq, a.SEEDS, a.CHECK))
            assert (len(o) + 2, label, 0, len(o)) in runs
            assert all(
                not i.diff(sample[k : k + n], a.CHECK[name][j : j + n])
                for k, name, j, n in runs
            )


def validate(base, school):
    cases()
    with TemporaryDirectory() as tmp:
        out = Path(tmp)
        source, longrows, shorts, totals = i.census(base, school, out)
        assert source["words"] == [r["pi"] for r in i.c.read(i.HERE / "readings.csv")]
        assert source["index"] == list(range(7, 124, 4))
        assert {x["pin"] for x in longrows} == {"BB00038", "SA058", "SK005", "SK082"}
        assert {x["pin"] for x in longrows if not x["errors"]} == {"SA058"}
        assert not any(x["pin"].startswith("BH") for x in shorts)
        assert len(shorts) == 71 and len(longrows) == 19
        assert {r["p"] for r in shorts if r["kind"] in i.PLAIN} == {77}
        main = checks(out)
        assert main["pi"]["comparison"]["hija30"] == [13]
        assert not main["only13"]["comparison"]["hija30"]
        assert main["other"]["comparison"]["hija30"] == [28]
        assert [len(x["either"]) for x in main.values()] == [18, 19, 18, 17]
        assert all(len(x["headings"]) == 3 for x in main.values())
        matches, tots, best, pairs = a.main(base, school, out)
        assert {r["pin"] for r in matches} == {"BB00038"}
        ya = next(r for r in tots if r["panel"] == "BH" and r["kind"] == "ya")
        assert (ya["eligible8"], ya["eligible30"], ya["count30"]) == (884, 122, 2893)
        assert max(x["best"] for x in best if x["panel"] == "BH") == 4
        assert sorted((x["pin"], x["gap"]) for x in pairs) == [
            ("BB00038", 8),
            ("BH00505", 1),
        ]
        assert len(mentions(base, school, out)) == 80
        expected = {
            p.name
            for p in i.HERE.iterdir()
            if p.suffix in (".csv", ".json")
            and p.name not in ("glosses.csv", "readings.csv")
        }
        assert {p.name for p in out.iterdir()} == expected
        for p in out.iterdir():
            assert p.read_bytes() == (i.HERE / p.name).read_bytes(), p.name
        print(
            len(expected),
            "outputs reproduced. Handwriting and gloss choices require source inspection.",
        )


if __name__ == "__main__":
    validate(*map(Path, sys.argv[1:]))
