"""Check the two passes using independent forms, all orders and a short brute-force case."""

import json
from pathlib import Path
import sys
from collections import Counter, defaultdict
from itertools import product
from tempfile import TemporaryDirectory
from random import Random
from turns import HERE, PAIR, MODES, forms, compute, stream, addresses, triples
import mirror as m
import neighbors as n


def check_words():
    for mode, table in m.MATCH.items():
        for term, tag in table.items():
            assert PAIR["BR".index(tag)] in forms(term, mode)
        for term in set().union(*m.MATCH.values()) | {
            "كبركمه",
            "للبرك",
            "لالبر",
            "بركها",
            "ببرها",
            "وبربي",
            "بالبر",
            "بالرب",
            "برك",
            "وكراب",
            "42",
            "ررب",
            "البره",
        }:
            for ch, name in zip("BR", PAIR):
                assert (name in forms(term, mode)) == (table.get(term) == ch), (
                    term,
                    mode,
                    name,
                )
    assert "بر" not in forms("كبر", "close") and "بر" in forms("كبر", "broad")
    assert n.COUNTS.fullmatch("مائتان و اثنان")
    assert n.COUNTS.fullmatch("ستة و ستمائة")
    assert not n.COUNTS.search("تلك 183 صفحة")


def check_short():
    rng = Random(41)
    for mode in MODES:
        for _ in range(80):
            w = rng.choices(
                [
                    "بر",
                    "البر",
                    "الرب",
                    "ربك",
                    "رب",
                    "يا",
                    "ويا",
                    "ربنا",
                    "من",
                    "برك",
                    "اين",
                    "الي",
                    "منه",
                    "نمه",
                    "حس",
                    "حسن",
                    "كبر",
                ],
                k=35,
            )
            coords = [(1, i + 1) for i in range(len(w))]
            after, _ = addresses("TS", w, coords, defaultdict(Counter), [], [])
            selected = []
            totals = defaultdict(Counter)
            triples(
                "TS",
                w,
                coords,
                mode,
                stream(w, mode),
                after,
                totals,
                defaultdict(Counter),
                selected,
                [],
                [],
            )
            table = m.MATCH[mode]
            expect = []
            for i in range(len(w)):
                seq = [(j, table[w[j]]) for j in range(i, len(w)) if w[j] in table]
                if len(seq) < 3 or seq[0][0] != i or seq[2][0] - i >= 10:
                    continue
                k = seq[0][1]
                if seq[1][1] == k and seq[2][1] != k:
                    expect.append(
                        (
                            i + 1,
                            seq[2][0] + 1,
                            "".join("X" if s == k else "R" for j, s in seq[:5]),
                        )
                    )
            assert expect == [(t["start"], t["end"], t["pattern"]) for t in selected]


def verify(base, school, qfile):
    check_words()
    check_short()
    with TemporaryDirectory() as tmp:
        dest = Path(tmp)
        first = compute(base, school, qfile, dest)
        roll, second = m.run(base, school, qfile, dest)
        totals, places, nearest = n.gather(base, school, qfile, dest)
        for t in first["br"]:
            k = t["panel"], t["rule"]
            for three in map("".join, product("BR", repeat=3)):
                assert t[three] == roll[k][three], (k, three)
            assert t["triples"] == sum(roll[k].values())
            assert t["turns"] == t["BBR"] + t["RRB"]
        assert sum(t["opposed"] for t in totals) == sum(
            t["opposed"] for t in first["br"]
        )
        assert not sum(t["solutions"] for t in totals)
        assert Counter(
            r["pin"]
            for r in nearest
            if r["rule"] == "close" and r["both_articles"] and r["pin"].startswith("BB")
        ) == {"BB00076": 2, "BB00032": 1}
        assert {r["pin"] for r in first["reversed"] if r["raw"] or r["same"]} == {
            "BH00505"
        }
        assert len(first["ayn"]) == 6 and len(first["reversed"]) == 10
        assert {r["pin"] for r in second["extra"]} == {"BH00505"}
        assert sum(r["both"] for r in first["all"]) == 2
        assert all(r["both_after"] == r["both"] for r in first["all"])
        assert {
            r["pin"]
            for r in second["quartets"]
            if r["order"] == "BBRB" and r["pin"].startswith(("BH", "BB"))
        } == set()
        assert any(
            r["pin"] == "BB00076"
            and r["rule"] == "close"
            and r["order"] == "BRBB"
            and r["width"] == 16
            for r in second["quartets"]
        )
        assert any(
            r["pin"] == "BH00505"
            and r["rule"] == "close"
            and r["order"] == "BBRR"
            and r["width"] == 28
            for r in second["quartets"]
        )
        assert len(places) == 13
        assert [r["total"] for r in m.arithmetic()] == [606, 1008, 657, 1059]
        assert [
            x["marker_number"] for x in json.loads((dest / "frames.json").read_bytes())
        ] == [9, 10, 11, 12]
        outputs = {p.name for p in HERE.iterdir() if p.suffix in (".json", ".csv")}
        assert {p.name for p in dest.iterdir()} == outputs
        for name in sorted(outputs):
            assert (dest / name).read_bytes() == (HERE / name).read_bytes(), name
        print(
            len(outputs),
            "tables and data files reproduced. Handwriting, vocalization and interpretation require review.",
        )


if __name__ == "__main__":
    verify(*map(Path, sys.argv[1:]))
