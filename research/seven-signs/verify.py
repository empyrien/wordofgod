"""Verify form recognition, the watch lists, exact locations and clean replication."""

import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from math import comb
import three_books as b
import roster as r


def joint(rows):
    found = []
    for x in rows:
        if (x["count"], x["person"]) != ("3", "M"):
            continue
        for y in rows:
            if (y["count"], y["person"]) != ("4", "A") or x["pin"] != y["pin"]:
                continue
            if not x["p"] == y["p"] == x["end_p"] == y["end_p"]:
                continue
            a = min(x["start"], y["start"])
            d = max(x["end"], y["end"])
            if d - a < 100:
                found.append((x["pin"], x["p"], a, d))
    return sorted(found)


def tests():
    for form, code in [
        ("التورية", "T"),
        ("التوراة", "T"),
        ("از", ""),
        ("الانجيل", "G"),
        ("الفرقان", "Q"),
        ("بالقران", "Q"),
        ("والقران", "Q"),
        ("بالانجيل", "G"),
        ("سه", "3"),
        ("اربعة", "4"),
        ("وخمسة", "5"),
        ("منكوسة", "inv"),
    ]:
        if code:
            assert code in b.classify(form)
        else:
            assert not b.classify(form)
    assert b.assignment({"3": [0], "4": [3], "5": [7]}, (1, 4, 8), "345") == "-1 -1 -1"
    assert not b.assignment({"3": [0], "4": [3], "5": [7]}, (1, 4, 8), "445")
    assert not b.assignment({"3": [0], "4": [3], "5": [99]}, (1, 4, 100), "345")
    assert tuple(b.triplets({"T": [5], "G": [2], "Q": [101]})) == ((5, 2, 101),)
    assert not tuple(b.triplets({"T": [5], "G": [2], "Q": [102]}))
    assert (
        "".join(
            k for a, d, k in r.extract("محمد و علي و م ح م د و الحسن والحسين".split())
        )
        == "MAMHS"
    )
    assert r.label(r.TWELVE) == "AOOAMOOAMAOM"
    assert r.arrangements(r.TWELVE) == r.arrangements(
        r.label(r.TWELVE)
    ) * r.arrangements(r.OTHER)
    assert r.arrangements(r.label(r.TWELVE)) == comb(12, 3) * comb(9, 4)
    assert r.arrangements(r.OTHER) == 60


def main(base, school):
    tests()
    with TemporaryDirectory() as td:
        out = Path(td)
        results, counts = r.main(base, school, out)
        data = json.loads((out / "constraint.json").read_text())
        assert data["indices"] == r.PLACES
        assert (
            data["letters"] == 13
            and data["ordered_sign_assignments"] == "MAHSFAMJUAMAHM"
        )
        assert len(results) == 35
        assert all(z["exact"] for z in results)
        assert {z["pin"] for z in results if z["mode"] == "all"} == set(
            "BB00008 BB00019 BB00041 BB00067 BB00076 BB00120 BB00128 BB00138 BB00145 BB00467 BB00493".split()
        )
        assert len([z for z in results if z["mode"] == "all"]) == 11
        assert [
            (v["pin"], v["p"], v["end_p"]) for v in results if v["boundary"] == "across"
        ] == [("BB00011", 154, 156)]
        assert {
            t["section"]: t["windows"]
            for t in counts
            if t["mode"] == "all" and t["boundary"] == "inside"
        } == dict(AB=6, BB=476, BH=2, SA=9576, SK=9347)
        tr, nm, sg = b.main(base, school, out)
        assert len(tr) == 259 and len(nm) == 1025 and len(sg) == 321
        assert sum(bool(t["345"]) for t in tr) == 9
        assert sum(bool(t["445"]) for t in tr) == 2
        assert not any(t["625"] for t in tr)
        assert [
            (t["pin"], t["p"], t["345"])
            for t in tr
            if t["pin"][:2] in ("BB", "BH") and t["markers"]
        ] == [("BB00105", 13, "-2 -2 -2")]
        assert {(t["pin"], t["p"]) for t in tr if t["445"]} == {
            ("SK062", 15),
            ("SK062", 25),
        }
        assert joint(nm) == [
            ("SK071", 23, 28, 46),
            ("SK139", 26, 131, 144),
            ("SK139", 26, 131, 145),
        ]
        assert sum(t["kind"] == "inverted_waw" for t in sg) == 16
        assert len(list(out.iterdir())) == 8
        for fp in out.iterdir():
            assert fp.read_bytes() == (r.HERE / fp.name).read_bytes(), fp.name
    print("Eight outputs reproduced.")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
