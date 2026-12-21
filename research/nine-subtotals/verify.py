"""Recompute tables with data held apart and check the constrained edits independently."""

from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from itertools import combinations
from rows import HERE, c, choices, run, value


def one_edit(old, new):
    if len(old) > len(new):
        return one_edit(new, old)
    if len(new) == len(old):
        return sum(i != j for i, j in zip(old, new, strict=True)) == 1
    return len(new) == len(old) + 1 and any(
        old == new[:j] + new[j + 1 :] for j in range(len(new))
    )


def check(base, school):
    with TemporaryDirectory() as t:
        d = Path(t)
        rows, totals, report = run(base, d)
        files = {p.name for p in d.iterdir()}
        assert files == {
            "calculations.csv",
            "repairs.csv",
            "choices.csv",
            "crosschecks.json",
            "products.csv",
        }
        for f in sorted(files):
            assert (d / f).read_bytes() == (HERE / f).read_bytes(), f
        initial = rows[::2]
        complete = rows[1::2]
        assert [x["figure_sum"] for x in initial] == [
            34,
            36,
            36,
            48,
            50,
            72,
            84,
            96,
            108,
        ]
        assert [x["figure_sum"] for x in complete] == [
            32,
            40,
            36,
            48,
            60,
            72,
            84,
            96,
            108,
        ]
        assert all(x["figure_sum"] == x["abjad"] for x in complete)
        assert [x["d"] for x in initial if x["abjad"] != x["PI_total"]] == [6]
        assert report["word_sum"] == 662 == value("متكبر")
        assert report["most_ways"] == [288, 480, 576]
        assert [
            int(r["figure"])
            for r in c.read(d / "products.csv")
            if r["PI_value"] == "576"
        ] == [6, 8, 12, 18]
        assert report["writing_zeroes"] == 30 and report["places"] == (9, 18, 27, 4)
        assert report["BH00132_paragraph26"] == [1, 10, 11, 100, 101, 110, 111]
        assert report["numbers_in_rest"]["BH00132"] == {}
        assert [value(w) for w in ("حق", "طرز", "شيدود", "المستغيث", "هو")] == [
            108,
            216,
            324,
            2041,
            11,
        ]
        repairs = c.read(d / "repairs.csv")
        for i, r in enumerate(initial, 1):
            # No decimal masks. Scan every eligible integer under the named limit.
            target = r["abjad"]
            all_terms = tuple(
                x for x in range(2041, 0, -1) if set(str(x)) <= set("0" + str(i))
            )
            assert all_terms == choices(i, 2041)
            raw = tuple(map(int, r["terms"].split()))
            poss = [
                seq
                for n in (len(raw) - 1, len(raw), len(raw) + 1)
                for seq in combinations(all_terms, n)
                if one_edit(raw, seq)
            ]
            valid = [
                seq
                for seq in poss
                if sum(str(x).count(str(i)) * i for x in seq) == target
            ]
            listed = [
                tuple(map(int, x["result"].split()))
                for x in repairs
                if x["d"] == str(i) and x["ordered"] == x["distinct"] == "1"
            ]
            assert len(poss) == totals[i - 1]["both_no_goal"]
            assert valid == listed == ([all_terms] if i in (1, 2, 5) else [])
        from leaves import run_leaf
        from headings import run_head, scan

        assert ("above", 0, 5, "ماجد مجزي باسط وازع") in scan(
            "ماجد مجزي يا باسط وازع".split()
        )
        assert not scan("ماجد 1 مجزي".split())
        counts, runs = run_head(base, school, d)
        assert sum(v["documents"] for v in counts.values()) == 23519
        assert [
            (r["record"], r["p"], r["first_token"]) for r in runs if r["length"] == 4
        ] == [("BB00005", 1509, 16)]
        assert {r["record"] for r in runs if r["labels"] == "باسط وازع"} == {"BB00108"}
        hits, grid, meta = run_leaf(base, d)
        assert len(grid) == 59 and sum(x["equal"] for x in grid) == 32
        assert sum(x["exact"] for x in grid if x["figure"] == 1) == 9
        assert sum(x["exact"] for x in grid if 2 <= x["figure"] <= 4) == 17
        assert [(x["record"], x["best_p"]) for x in hits if x["p"] in (22, 23)] == [
            ("BB00005", 1540),
            ("BB00005", 1539),
        ]
        assert any(
            x["record"] == "BB00005"
            and x["best_p"] == 1540
            and x["p"] == 40
            and x["longest"] == 63
            for x in hits
        )
        assert len(meta["sizes"]) == 46
        assert [
            int(z["column"])
            for z in c.read(d / "fixed_offset.csv")
            if z["exact"] == "1" and z["known"] == "0"
        ] == [10, 11]
        remain = {p.name for p in d.iterdir()} - files
        assert remain == {
            "catalogue.json",
            "source_candidates.csv",
            "name_runs.json",
            "fixed_offset.csv",
            "slots.csv",
        }
        for f in remain:
            assert (d / f).read_bytes() == (HERE / f).read_bytes(), f
    print(
        "Reproduced ten files. Digit constraints, 209 positions, 59 parallel cells, phrase search and source checks passed."
    )


if __name__ == "__main__":
    check(*map(Path, sys.argv[1:]))
