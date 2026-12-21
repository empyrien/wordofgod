"""Repeat the positions, blind calls, readings and census in a clean directory."""

from pathlib import Path
import sys
from collections import Counter
from tempfile import TemporaryDirectory
import predict_pairs as d
import pair_contexts as m
import three_pairs as t
import sums202 as a
from roster import corpus  # noqa: E402


def validate(base, folder):
    assert t.positions(t.TWELVE) == t.CORE
    assert t.positions(t.TWELVE, 1, True) == (t.CORE[0], ((9, 10), (12, 1)))
    assert (
        list(d.pairs("new", 99, ["اربعة", "بعد", "ثلاثة"]))[0]["prediction"]
        == "علي محمد"
    )
    assert list(d.pairs("new", 99, ["4", "قبل", "3"]))[0]["prediction"] == "محمد علي"
    assert (
        list(d.pairs("new", 99, ["سه", "گوش", "پس", "از", "چهارگوش"]))[0]["prediction"]
        == "محمد علي"
    )
    assert not list(d.pairs("new", 1, ["3"] + ["و"] * 9 + ["4"]))
    assert m.ordered("محمد بن علي و محمد".split()) == [
        (0, 2, "MA", "filial"),
        (2, 4, "AM", "linked"),
    ]
    assert not m.WITR.fullmatch("اوتار")
    assert len(a.ABC) == len(set(a.ABC)) == 28
    assert a.spell(2, 202) == ["بر", "رب"]
    assert len(a.spell(3, 606)) == 30
    e = t.equations()
    assert e["values"]["بسم"] == 102 and e["values"]["البسم"] == 133
    assert e["values"]["علي"] == 110 and e["values"]["محمد"] == 92
    assert e["checks"]["bare"]["three"] == e["checks"]["bare"]["witr"] == 606
    assert e["checks"]["articles"]["witr"] == 637
    assert e["checks"]["bare_doubled"]["three"] == 756
    with TemporaryDirectory() as tmp:
        o = Path(tmp)
        steps, counts, lists = t.run(o)
        assert len(lists) == 35 and all(r["same_three"] for r in lists)
        assert [
            r["step"]
            for r in steps
            if r["series"] == "twelve" and (r["n_AM"], r["n_MA"]) == (2, 1)
        ] == [1]
        assert [(r["n"], r["both"], r["same_positions"]) for r in counts[:2]] == [
            (27720, 3096, 16),
            (2520, 306, 1),
        ]
        mask = d.mask(base, folder, o)
        assert len(mask) == 895
        main = [r for r in mask if r["pin"].startswith(("BB", "BH"))]
        notes = d.c.read(d.HERE / "readings.csv")
        for a1, b1 in zip(notes, main, strict=True):
            assert (
                a1["pin"],
                int(a1["paragraph"]),
                int(a1["first"]),
                int(a1["last"]),
                a1["call"],
                int(a1["previous"]),
            ) == tuple(
                b1[k] for k in ("pin", "p", "first", "last", "prediction", "old")
            )
            assert a1["context"]
        commands = [r for r in main if r["category"] == "explicit"]
        assert (
            len(main) == 108 and len(commands) == 10 and all(r["old"] for r in commands)
        )
        assert len({(r["pin"], r["p"]) for r in commands}) == 9
        wt, rev, named, verses, duals, decided, roots, totals = m.collect(
            base, folder, o, mask
        )
        a.sums(o, roots)
        assert [len(x) for x in (wt, rev, named, verses, duals, decided)] == [
            181,
            132,
            2705,
            21,
            934,
            895,
        ]
        assert sum(r["witr"] for r in totals) == 181
        assert Counter(
            r["pin"][:2] for r in wt if r["letter_number"] and r["three"]
        ) == {"SA": 8, "SK": 3, "BB": 5}
        assert sum(r["pin"].startswith("BH") and r["three"] for r in wt) == 0
        assert [(r["pin"], r["p"]) for r in wt if r["two_names"]] == [("BB00032", 19)]
        assert not any(r["witr"] for r in rev)
        assert [(r["pin"], r["p"]) for r in rev if r["three"]] == [("BB00032", 20)]
        assert [r["p"] for r in wt if r["pin"] == "BB00032"] == [19, 26, 28]
        assert all(
            r["same_order"] == 0 and r["other_order"] == 0
            for r in decided
            if r["pin"].startswith("BH")
        )
        assert len(list(o.iterdir())) == 14
        for f in o.iterdir():
            assert f.read_bytes() == (d.HERE / f.name).read_bytes(), f.name
    for k, w, at in corpus(base, folder):
        if k != "BB00032":
            continue
        i = at.index((19, 54))
        assert [w[i + h] for h in (0, 60, 63)] == ["الوتر", "الرب", "البر"]
        assert w[at.index((19, 10)) : at.index((19, 13))] == ["علي", "و", "محمد"]
        assert w[at.index((19, 25)) : at.index((19, 28))] == ["محمد", "و", "علي"]
        break
    else:
        raise AssertionError("Missing commentary")
    print("All fourteen data files reproduced and locations checked.")


if __name__ == "__main__":
    validate(*map(Path, sys.argv[1:]))
