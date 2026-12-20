"""Synthetic forecasts. No real outcomes required to test the test."""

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


if __name__ == "__main__":
    hearings()
    parallel()
    print("Hearing and parallel controls pass")
