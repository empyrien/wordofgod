"""Recreate the corpus census. Test what follows from the recorded readings."""

from collections import Counter
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import witness as w


def validate(base, school):
    assert w.R == "AMAMAHM" and w.F == "MAFHSJU"
    assert w.FOURTEEN == "MAFHSAMJUAMAHM"
    assert len(w.VAR) == 7
    assert all(w.insertions(s) == [e] for s, e in w.VAR.items())
    assert w.counts(w.R) == dict(AM=2, MA=2)
    assert w.counts("AMAMHM") == dict(AM=2, MA=1)
    assert w.counts("AMMAHM") == dict(AM=1, MA=1)
    assert w.counts("AMAMAMH") == dict(AM=3, MA=2)
    assert Counter(w.R) == Counter("AMAMAMH")
    assert w.insertions("AMAMHM") == ["5A"]
    assert w.insertions("AMAMHM", "AMAHM") == []
    longer = w.FOURTEEN[:9] + "AMAMHM"
    assert [
        i + 1 for i in range(len(longer)) if longer[:i] + longer[i + 1 :] == w.FOURTEEN
    ] == [13]
    assert w.FOURTEEN[9:] == "AMAHM"
    cited = w.c.read(w.HERE / "collation.csv")
    assert len(cited) == 15
    for row in cited:
        v = row["base"]
        assert set(v) <= set(w.PERSON)
        if row["above"]:
            (edit,) = w.insertions(v)
            assert edit == row["above"]
            q = int(edit[0]) - 1
            v = v[:q] + edit[1] + v[q:]
        assert v == row["with_addition"]
    assert [
        r["with_addition"]
        for r in cited
        if r["pin"] == "BB00008" and r["source"] != "PI"
    ] == ["AMAMHM"] + [w.R] * 3
    assert [
        r["base"] for r in cited if r["pin"] == "BB00096" and r["source"] != "PI"
    ] == ["AMAMHM"] + ["AMAHM"] * 3
    assert not any(r["base"] == "AMAMAH" for r in cited if r["pin"] == "BB00677")
    with TemporaryDirectory() as d:
        out = Path(d)
        rows, totals = w.main(base, school, out)
        for p in ("positions.json", "windows.csv", "totals.csv"):
            assert (out / p).read_bytes() == (w.HERE / p).read_bytes(), p
        assert [(r["all_planned"], r["focus_planned"]) for r in totals] == [
            (6, 11),
            (0, 0),
            (0, 0),
            (0, 0),
            (0, 2),
        ]
        assert sum(r["all_last_token"] for r in totals) == 0
        assert [r["pin"] for r in rows if r["kind"] == "last_name"] == [
            "BB00677",
            "BH00261",
        ]
        main = [r for r in rows if r["kind"] == "planned" and r["mode"] == "all"]
        old = w.c.read(w.HERE.parent / "twenty-eight-relations" / "seven-hits.csv")
        for row in main:
            assert any(
                x["id"] == row["pin"]
                and x["order"] == row["signature"]
                and x["positions"].split(".")[0] == str(row["p"])
                for x in old
            )
        for a in cited:
            if a["source"] == "PI":
                assert any(
                    (r["pin"], str(r["p"]), r["signature"])
                    == (a["pin"], a["p"], a["base"])
                    for r in rows
                )
        assert all(
            r["pin"] == "BH00065" and r["signature"] == "AMAMAM"
            for r in rows
            if r["pin"].startswith("BH") and r["kind"] == "other_deletion"
        )
    print(
        "Recreated all three outputs. The 15 manual rows include two readings of one Berlin line."
    )


if __name__ == "__main__":
    validate(*map(Path, sys.argv[1:]))
