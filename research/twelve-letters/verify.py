"""Independent invariants and byte comparison for the historical letter inventories."""

from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import twelve as t
import word_runs12 as w


def test():
    words = t.names(t.TWELVE)
    assert sum(map(len, words)) == 42
    assert t.LETTERS == "عليحسنمدجفرو" and len(t.LETTERS) == 12
    assert t.value(t.LETTERS) == 561
    assert t.value(t.CONTROL) == 693 and t.value(t.FOUR) == 575
    assert {name for name in words if set(name) & set("جفر")} == {"جعفر"}
    assert all(
        "".join(x for x in t.clean(t.PHRASES[k]) if x in "جفر") not in ("جفر", "رفج")
        for k in ("najaf", "persian_report", "kafami_print")
    )
    assert (
        t.signature(t.clean(t.PHRASES["najaf"]))
        == t.signature(t.LETTERS)
        == t.signature(t.clean(t.PHRASES["kafami_print"]))
        == t.signature(t.clean(t.PHRASES["persian_report"]))
    )
    assert t.base("رؤوف") == "رووف"
    assert t.clean(t.PHRASES["beirut"]).count("و") == 2
    assert t.clean(t.PHRASES["kafami_other_conjecture"]) + "ن" != t.LETTERS
    assert Counter(t.clean(t.PHRASES["kafami_other_conjecture"]) + "ن") == Counter(
        t.LETTERS
    )
    assert set(t.FOUR + "ا") == set("".join(t.names(t.FOURTEEN)).translate(t.SECOND))
    small = ["abc", "cd", "bd", "abc", "bd"]
    keys, folded, ending = t.generate(small)
    assert len(keys) == 3
    for fn, values in [(t.distinct, folded), (t.last, ending)]:
        assert set(values) == {fn("".join(p)) for p in permutations(small)}
    r, d = t.inventory()
    assert [x["distinct"] for x in r] == [13, 12, 12, 16, 15, 15]
    assert [(row["dotted_positions"], row["points"]) for row in d] == [
        (10, 15),
        (6, 7),
        (12, 18),
        (11, 16),
        (8, 10),
        (7, 8),
    ]
    stats = defaultdict(Counter)
    e = []
    h = []
    s = []
    for i, phrase in enumerate(t.PHRASES.values()):
        w.analyze("probe", "example", i, phrase.split(), stats, e, h, s)
    assert len(e) == 2 * len(t.PHRASES)
    assert (
        stats["probe", "base"]["twelve_all"] == 4
    )  # Includes the four words after ṭā hā.
    assert stats["probe", "diagnostic"]["initials_four"] == 1
    assert stats["probe", "base"]["fourteen_all"] == 1
    assert stats["probe", "base"]["full"] == 4
    w.analyze(
        "wrap",
        "example",
        1,
        ["ء"] + t.PHRASES["najaf"].split() + ["42"],
        stats,
        e,
        h,
        s,
    )
    assert all(stats["wrap", mode]["full"] == 1 for mode in ("base", "diagnostic"))
    w.analyze("break", "example", 1, "علي حسن ء مجد رؤف".split(), stats, e, h, s)
    assert all(
        stats["break", mode]["twelve_all"] == 0 for mode in ("base", "diagnostic")
    )
    w.analyze("spaced", "example", 1, list(t.LETTERS), stats, e, h, s)
    assert (
        stats["spaced", "base"]["twelve_all"] == 1
        and not stats["spaced", "base"]["full"]
    )


def main(base, school, qfile):
    test()
    with TemporaryDirectory() as d:
        out = Path(d)
        report = t.main(out)
        assert (
            report["name_orders"],
            report["first"],
            report["last"],
            report["distinct_including_reversed"],
        ) == (720, 220, 180, 800)
        assert not any(any(rec.values()) for rec in report["phrase_matches"].values())
        totals, exacts, hits, short = w.main(base, school, qfile, out)
        assert len(hits) == 38 and len(exacts) == 30 and len(short) == 3
        assert all(t["inventory"] == "initials" for t in hits)
        assert all(t["key"] == "initials_control" for t in exacts)
        assert not any(
            r["full"] or r["fourteen_all"] or r["twelve_all"] for r in totals
        )
        assert sorted((r["pin"], r["p"], r["retained"]) for r in short) == [
            ("BH04423", 3, 6),
            ("SK086", 19, 7),
            ("SK086", 20, 7),
        ]
        bb = [t for t in hits if t["mode"] == "base" and t["pin"].startswith("BB")]
        assert len(bb) == 9 and [t["pin"] for t in bb if not t["exact"]] == ["BB00677"]
        for r in totals:
            assert r["all"] >= r["twelve"] >= r["sum"] >= r["unique"] >= r["full"]
        assert len(list(out.iterdir())) == 9
        for path in out.iterdir():
            assert path.read_bytes() == (t.HERE / path.name).read_bytes(), path.name
    print("Nine results reproduced.")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
