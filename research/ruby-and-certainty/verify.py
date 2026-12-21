"""Rebuild the census and compare two independent search implementations."""

from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import sys
import alternate
from census import HERE, GATES, FOUR, c, main, value, inspect, LOOK, WORDS


def inventory_rows(folder, name):
    return [r for r in c.read(folder / name) if r["author"] in ("BB", "BH")]


def crosscheck(folder, recount, broad):
    symbols = set(alternate.PAIRS)
    forms = {
        (r["pin"], int(r["p"]), int(r["i"])): r
        for r in inventory_rows(folder, "nouns.csv")
    }
    pairs = []
    for r in inventory_rows(folder, "in-paragraph.csv"):
        if not broad and r["definite"] != "1":
            continue
        if not FOUR.issuperset(r["pair"]):
            continue
        k = r["pin"]
        p, i, j = map(int, (r["p"], r["i"], r["j"]))
        assert int(r["gap"]) == j - i and int(r["local"]) == int(j - i <= 19)
        x, y = forms[k, p, i], forms[k, p, j]
        code = x["code"] + y["code"]
        if code not in symbols:
            i, j, x, y, code = j, i, y, x, code[::-1]
        assert code in symbols
        pairs.append((k, x["family"], p, code, i, j, j - i, x["token"], y["token"]))
    assert Counter(pairs) == Counter(tuple(r) for r in recount["pairs"])
    if broad:
        bare = [
            (k, r["family"], p, r["code"], i, r["token"])
            for (k, p, i), r in forms.items()
            if r["kind"] == "bare"
        ]
        assert Counter(bare) == Counter(tuple(r) for r in recount["bare"])
    mode = "all" if broad else "definite"
    t = [r for r in inventory_rows(folder, "passages.csv") if r["mode"] == mode]
    assert not any(r["four"] == "1" or r["within80"] == "1" for r in t)
    assert [
        (r["pin"], r["p"], r["pattern"]) for r in t if set("HYI") <= set(r["pattern"])
    ] == [("BB00003", "225", "HYI")]
    assert [
        (r["pin"], r["paragraph"], r["triple"], r["four"])
        for r in recount["paragraphs"]
    ] == [("BB00003", 225, ["HYI"], [])]
    gate = [
        r
        for r in c.read(folder / "units.csv")
        if r["mode"] == mode and r["four"] == "1"
    ]
    assert len(GATES) == recount["gates_checked"] == 176
    assert len(recount["gates"]) == len(gate) == 1
    good = recount["gates"][0]
    assert int(gate[0]["p"]) == good["marker"] == 194
    assert gate[0]["pattern"] == "".join(m[0] for m in good["marks"])
    assert len(good["orders"]) == 7
    print(
        mode,
        len(pairs),
        "paired positions agree,",
        len(good["orders"]),
        "orders in one complete gate.",
    )


def arithmetic():
    for y, n, total in [("الياقوت", "الناسوت", 548), ("الايقان", "الانسان", 193)]:
        assert value(y) == value(n) == total
        assert [(a, b) for a, b in zip(y, n, strict=True) if a != b] == [
            ("ي", "ن"),
            ("ق", "س"),
        ]
        assert inspect(y)[0][0][2] == "يق" and inspect(n)[0][0][2] == "نس"
    assert value("بالياقوت") == 550
    assert value(WORDS["I"]) == 162 and value(WORDS["Y"]) == 517
    assert LOOK["وللانسان"] == ("H", "attached", "ول")
    assert LOOK["بالياقوت"] == ("Y", "attached", "ب")
    assert LOOK["ياقوت"] == ("Y", "bare", "")
    assert "يقين" not in LOOK


def verify(base, school, history, library):
    assert __debug__
    arithmetic()
    with TemporaryDirectory() as tmp:
        out = Path(tmp)
        main(base, school, history, library, out)
        for r in out.iterdir():
            assert (HERE / r.name).read_bytes() == r.read_bytes(), r.name
        for broad in (False, True):
            other = alternate.count(base, HERE.parent, broad)
            crosscheck(out, other, broad)
        all_counts = json.loads((out / "totals.json").read_text())
        assert [
            all_counts[k]["all"]["links"]["IY"]["any"]
            for k in ("BB", "BH", "BRL", "SH", "ET")
        ] == [1, 1, 0, 0, 0]
        print("All published census outputs reproduced.")


if __name__ == "__main__":
    verify(*map(Path, sys.argv[1:]))
