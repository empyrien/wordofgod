"""Synthetic forecasts. No real outcomes required to test the test."""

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


if __name__ == "__main__":
    hearings()
    print("Hearing controls pass")
