"""Rebuild the passage audit and confirm that brackets cannot insert false words."""

from pathlib import Path
from tempfile import TemporaryDirectory
import sys
from context import HERE, GAP, LINGER, TEXT, c, contexts, join_waw, run

assert contexts("لم يبق ذكر الا ذكره".split())[0]["right_offset"] == 1
assert contexts("لم ذكر الا ذكره".split())[0]["right_offset"] == 0
assert contexts("فلم يكن قد بقي ذكر الا ذكره".split())[0]["right_offset"] == 3
assert join_waw("فیك لَمْ یَبْقَ") == "فيك لم يبق"
assert "يبق" != join_waw("يَبْقَى")
base = Path(sys.argv[1])
with TemporaryDirectory() as td:
    folder = Path(td)
    summary = run(base, folder)
    expected = {"brackets.csv", "survey.json", "continuations.csv", "fragments.csv"}
    assert expected == {p.name for p in folder.iterdir()}
    for f in expected:
        assert (folder / f).read_bytes() == (HERE / f).read_bytes(), f
    rows = c.read(folder / "brackets.csv")
    assert (
        len(rows) == sum(x["scope"]["bracketed_spots"] for x in summary.values()) == 160
    )
    punc = [
        r for r in rows if r["before"] == "لان فيك لم" and r["after"] == "ذكر الا ذكره"
    ]
    assert [(r["record"], r["paragraph"], r["marker"]) for r in punc] == [
        ("BB00349", "11", "[......]")
    ]
    cc = c.read(folder / "continuations.csv")
    assert {r["record"] for r in cc if r["particle"] == "لم"} == {"BB00349", "BB00108"}
    assert [(r["record"], r["between"]) for r in cc if r["right_offset"] != ""] == [
        ("BB00008", "ار")
    ]
    for data in summary.values():
        assert data["term_hits"][TEXT] == data["term_hits"][LINGER] == 0
    for k, _, raw in c.inv.records(base, "BB"):
        if k == "BB00349":
            p = c.inv.paragraphs(raw)[10]
            assert join_waw(GAP.sub("يبق", p)).startswith(TEXT + " ")
            assert len(GAP.findall(p)) == 1
        if k == "BB00108":
            p = join_waw(c.inv.paragraphs(raw)[34])
            assert "لان فيك لم يبق كل اركانها" in p
    print(
        "Checked all bracket markers, contexts, and the single-word substitution against the inventory."
    )
