"""Synthetic forecasts. No real outcomes required to test the test."""

from four_places import ROWS, orientation, blocks, grouped, search
from five import examine
from parallel import insertion, details, sites
from hearing import collect, split, FORMS
from measure import total


def samples(text, test):
    ps = {i: t.split() for i, t in enumerate(text.split("|"), 1)}
    return [
        (item["forecast"], actual, tag)
        for item, actual, tag in collect(ps)
        if item["test"] == test
    ]


def hearings():
    assert samples("سمع النداء | انك اذا بلغت و عرفت ربك", "echo") == [
        ("سمعت ندائي", "عرفت ربك", "")
    ]
    assert samples("سمع نداء الله | انك اذا بلغت و سمعت ندائي", "echo_word") == [
        ("سمعت", "سمعت", "")
    ]
    assert samples("سمع المظلوم ندائك | انك اذا بلغت و", "echo") == [
        ("سمعت ندائي", "∅ ∅", "")
    ]
    assert not samples("سمع النداء | انك اذا بلغت | انك اذا بلغت و سمعت ندائي", "echo")
    assert not samples("سمع النداء | انك اذا و سمعت ندائي", "echo")
    assert samples("سمع المظلوم ندائك | سمعت ندائي", "both") == [
        ("سمع المظلوم سمعت", "سمع المظلوم سمعت", "")
    ]
    assert samples("سمعت ندائي | سمع المظلوم نداءك", "both") == [
        ("سمعت سمع المظلوم", "سمعت سمع المظلوم", "")
    ]
    assert samples("ندائي | نداءك", "both") == [("سمعت سمع المظلوم", "∅ ∅ ∅", "")]
    assert not samples("ندائي قبلك ندائك", "both")
    assert not samples("ندائي " + "س " * 120 + "ندائك", "both")
    assert samples("ندائي " + "س " * 119 + "ندائك", "both")
    assert samples("اسمع سمع | سمعت", "trio") == [("سمع سمعت", "سمع سمعت", "02")]
    assert samples("اسمع اسمع اسمعت", "trio") == [("سمع سمعت", "اسمع اسمعت", "13")]
    assert {split("BH%05d" % i) for i in range(50)} == {"evaluate", "calibrate"}
    assert all(total(f[2]) - total(f[1]) == 21 * 19 for f in FORMS.values())


def frames(text, test):
    ps = {i: t.split() for i, t in enumerate(text.split("|"), 1)}
    return [
        (q["forecast"], y["actual"], y["right"])
        for item in sites(ps)
        if item[0] == test
        for q, y in [details(item, ps, {})]
    ]


def parallel():
    assert insertion("البيان", "التبيان")
    assert not insertion("البيان", "التبيات")
    assert frames("اهل البيان و افق البيان", "title") == [
        ("البيان التبيان", "البيان البيان", 0)
    ]
    assert frames("افق التبيان | نزل في البيان", "title") == [
        ("التبيان البيان", "التبيان البيان", 1)
    ]
    assert frames("الذكر و التبيان | الذكر و البيان", "coordination") == [
        ("البيان", "البيان", 1)
    ]
    assert frames("الذكر و التبيان | الذكر و", "coordination") == [("البيان", "∅", 0)]
    assert frames("هو في ذلك خلق | انت في ذلك خلقت", "number") == [
        ("400", "خلق خلقت", 1)
    ]
    assert frames("انت في ذلك التبيان | هو في ذلك البيان", "number") == [
        ("-400", "التبيان البيان", 1)
    ]
    assert not frames("هو في ذلك انت في ذلك كتب", "number")


def address_tests():
    def extract(text):
        rows, obs, counts, sub = examine(
            "demo",
            "unlisted",
            {1: text.split()},
            set(),
            {"head": "ايها", "ahl": "الارض", "any": "الارض"},
        )
        return {
            item["test"]: (item["forecast"], ans["actual"]) for item, ans in rows
        }, obs

    text = "يا اولي الابصار يا ملا الاحباب ملكوت البيان انظروا يا اهل التبيان استمعوا يا ملا الاصحاب يا اولي الالباب"
    cases, obs = extract(text)
    assert cases["close"] == ("اولي", "اولي") and cases["middle"] == (
        "التبيان",
        "التبيان",
    )
    assert cases["world_people"] == cases["world_call"] == cases["middle"]
    assert cases["finish"] == cases["outside"] == ("يا اولي الالباب", "يا اولي الالباب")
    assert cases["inside"] == ("يا ملا الاصحاب", "يا ملا الاصحاب")
    assert (
        cases["look"]
        == cases["look_people"]
        == cases["after_tibyan"]
        == ("استمعوا", "استمعوا")
    )
    assert next(s for s in obs if s["kind"] == "window")["result"] == "ABCBA"
    cases, _ = extract(text.replace("يا اولي الالباب", "يا صاحب الفضل"))
    assert cases["close"] == ("اولي", "صاحب") and "middle" not in cases
    cases, _ = extract("عالم التبيان يا اولي الابصار يا اهل الارض")
    assert "world_call" not in cases and cases["world_people"] == ("البيان", "الارض")
    cases, _ = extract("عالم البيان " + "م " * 40 + "يا اهل التبيان")
    assert not cases
    cases, obs = extract("قد و قد و قد و قد و قد و قد و كذلك")
    assert len(obs) == 1 and obs[0]["cue"] == "2 2 2 2 2 2"


def four_positions():
    assert ROWS[4] == (4, 40, 44, 400, 404, 440, 444)
    assert list(blocks(ROWS[4])) == [(4, "+", 3, 1)]
    assert list(blocks(ROWS[4][::-1])) == [(4, "-", 3, 1)]
    assert list(blocks((4, 40, 17, 400, 404, 440, 400))) == [(4, "+", 2, 0)]
    assert list(grouped("ا و ب و ج".split())) == ["ا", "وب", "وج"]
    assert ("rank4", 440) in set(orientation("لي", False))
    assert ("rank4", 40) in set(orientation("تلي", False))
    assert ("nouns", 494) in set(orientation("البيان", True))
    assert ("extension", 494) in set(orientation("صد", False))
    assert ("rank4", 0) not in set(orientation("شمس", False))
    source = [
        ("BB", "seed", {1: ["لي"] * 9}, ""),
        ("unlisted", "demo", {1: "لي ف ا ص تلي ز ي د".split()}, ""),
    ]
    rows, ans, count, hits = search(source, True)
    assert any(
        r["test"] == "rank4" and a["gaps"] == "0001000" and a["right"]
        for r, a in zip(rows, ans)
    )
    assert rows == search(source, False)[0]


if __name__ == "__main__":
    hearings()
    parallel()
    address_tests()
    four_positions()
    print("All follow-up controls pass")
