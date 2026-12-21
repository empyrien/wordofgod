"""Audit the pairs and triples by direct comparison, plus the frozen sensitivity grids."""

from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import equal
import runs
import spacing
import leave
import repair
import viewer
import csv


def test():
    grid = {
        (1, 1): (17, 17),
        (1, 2): (17, 17),
        (2, 1): (17, 17),
        (3, 1): (17, 16),
        (5, 1): (17, 17),
    }
    assert len(list(equal.equalities("test", grid))) == 9
    assert len(runs.consecutive(grid, 3)) == 2 and not runs.consecutive(grid, 3, True)
    assert spacing.starts([{2}, {2, 3}, {2, 3}, {3}]) == {1: [2], 2: [3]}
    assert spacing.starts([{2}, set(), {2}]) == {}

    # Underidentified relative offset. A single line suffices. Keep
    # every optimal onset, including ones with no affected earlier row.
    match, models = leave.fit([("a", (4, 5), (2, 7), -24)])
    assert (match, len(models)) == (1, 4)
    assert ((),) == tuple(leave.fit([])[1])
    assert leave.fit([("b", (2, 1), (1, 1), 0)]) == (1, [()])


def check_leave(out, rows):
    assert len(rows) == 12
    for rec in rows:
        mask = rec["mask"]
        if mask in ("twelve", "320", "all_same_words"):
            assert rec["models"] == rec["minus_four"] == 13
            assert (
                rec["by_nine"],
                rec["all_four"],
                rec["both"],
                rec["both_and_four"],
            ) == (8, 5, 3, 3)
        elif mask == "rows_8_to_10":
            assert rec["models"] == rec["minus_four"] == 16
        elif mask == "rows_1_to_10":
            assert (
                rec["models"] == 540
                and rec["minus_four"] == 464
                and rec["all_four"] == 130
            )
    with (out / "models.csv").open() as f:
        models = list(csv.DictReader(f))
    for source in ("ocean", "pi"):
        held = [r for r in models if r["source"] == source and r["mask"] == "twelve"]
        assert {r["steps"] for r in held} == {f"5.{i}/-4 7.7/20" for i in range(2, 15)}
        assert {r["steps"] for r in held if int(r["both"])} == {
            f"5.{i}/-4 7.7/20" for i in range(6, 9)
        }


def check_repairs(out):
    rows, options = repair.compute(out)
    trial = [r for r in rows if r["start"] == 8]
    assert len(trial) == 55 and [r["change"] for r in trial[:2]] == [-4, 8]
    assert {(r["col7"], r["change"]) for r in options if r["exact_starts"]} == {
        (0, -4),
        (0, 156),
        (0, 504),
        (20, -4),
        (20, 504),
    }
    assert all((r["change"] == -4) == r["exact"] for r in options)
    for r in rows:
        assert r["product"] + r["change"] == r["total"]
        assert all(
            r["total"] % i == 0 and r["total"] // i in leave.FIRST
            for i in [r["first"], r["second"]]
        )


def main(base):
    test()
    assert viewer.populate(base)
    with TemporaryDirectory() as d:
        out = Path(d)
        study = equal.compute(base, out)
        audit = runs.compute(base, out)
        shifts = spacing.compute(base, out)
        cells = equal.annotate(base)[0]
        for tag, table in equal.grids(cells).items():
            pairs = [
                (a, b, x, y, v)
                for ((a, x), (v, _)), ((b, y), (w, _)) in combinations(
                    sorted(table.items()), 2
                )
                if v is not None and a < b and v == w
            ]
            computed = list(equal.equalities(tag, table))
            assert sorted(pairs) == sorted(
                (
                    r["first_row"],
                    r["second_row"],
                    r["first_col"],
                    r["second_col"],
                    r["number"],
                )
                for r in computed
            )
            assert study["scores"][tag]["pairs"] == len(pairs)
            for spec in (True, False):
                board = [
                    {
                        n
                        for (i, j), (n, s) in table.items()
                        if i == row and n is not None and (not spec or s == n)
                    }
                    for row in range(1, 20)
                ]
                check = {
                    (i, n)
                    for i, numbers in spacing.starts(board).items()
                    for n in numbers
                }
                assert check == {(i, n) for i, n, _ in runs.consecutive(table, 3, spec)}
        s = study["scores"]["pi_reverse"]
        assert s["target"] == [(7, 3), (8, 1)] and s["matches"] == 135
        assert study["scores"]["interleaved"]["matches"] == 165
        for tag in ("pi_reverse", "interleaved"):
            assert (
                shifts["grids"][tag]
                == shifts["grids"][tag + "_words_only"]
                == {1: [96], 2: [144], 4: [240], 8: [320]}
            )
            assert audit[tag]["word_triples"] == 4
        for tag in ("ideal_first_words", "ideal_pi"):
            assert audit[tag]["triples"] == 3
        assert shifts["counts"]["all_onsets"]["trials"] == 23832
        assert shifts["counts"]["joint"]["exact_four"] == 119
        assert shifts["counts"]["known_column_five"]["exact_four"] == 1
        assert sum(v["include_five"] for v in shifts["counts"].values()) == 0
        check_repairs(out)
        held = leave.compute(base, out)
        check_leave(out, held)
        expected = {
            "held.csv",
            "models.csv",
            "fifth-line.csv",
            "excluded-repeat-labels.json",
            "one-cell.csv",
            "one-cell.json",
            "blocks.csv",
            "cells.csv",
            "cross-row.csv",
            "adjacent.csv",
            "counts.json",
            "spans.csv",
            "offsets.csv",
            "offsets.json",
            "doubling-cells.csv",
            "settings.csv",
            "start-sets.csv",
            "doubling.json",
        }
        assert {p.name for p in out.iterdir()} == expected
        for f in sorted(expected):
            assert (equal.HERE / f).read_bytes() == (out / f).read_bytes(), f
        print(
            "Matched 18 data files, all pairs, all runs, offset scans, one-cell changes and 12 withheld fits."
        )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
