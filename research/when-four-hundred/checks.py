"""Small artificial examples with fixed answers, including weak forms and abstentions."""

from collections import Counter
from measure import trials, number, total, ABC


def check():
    samples = [
        ("noun", "بذكر التبيان بعد البيان", "التبيان", 1),
        ("noun", "في معرفة البيان بعد التبيان", "البيان", 1),
        ("pair", "بذكر التبيان بعد البيان", "التبيان البيان", 1),
        ("pair", "في معرفة البيان بعد التبيان", "البيان التبيان", 1),
        ("pair", "عن افق التبيان شمس الحكمة و البيان لتعرفوا", "", 0),
        (
            "pair_plus_after",
            "عن افق التبيان شمس الحكمة و البيان لتعرفوا",
            "التبيان البيان",
            1,
        ),
        ("horizon", "معرفه عن افق التبيان شمس الحكمة و البيان", "التبيان البيان", 1),
        ("horizon", "معرفه عن افق التبيان شمس الحكمة و", "التبيان البيان", 0),
        ("station", "في مقام البيان", "التبيان", 0),
        ("ending", "الحقيقة و البيان", "البيان", 1),
        ("ending", "الحكم و البيان", "التبيان", 0),
        ("stem", "هو الذي خلق", "خلق", 1),
        ("stem", "سبحانك قد خلقت", "خلقت", 1),
        ("stem", "انه الذي اراد", "", 0),
        ("irregular", "انه الذي اراد", "اراد", 1),
        ("whole", "انه هو الذي خلق ثم انت الذي قد خلقت", "خلقت", 1),
        ("whole", "انت الذي اظهرت هو الذي كتب", "اظهر", 0),
        ("paired_stem", "انت الذي اظهرت هو الذي كتب و اظهر", "اظهرت اظهر", 1),
        ("pronoun", "سبحانك لا اله الا هو", "انت", 0),
        ("pronoun", "قل انك لا اله الا انت", "انت", 1),
        ("pronoun", "قل يا رب لا اله الا انت", "انت", 1),
        ("pronoun", "رب لا اله الا انت", "", 0),
    ]
    for name, line, prediction, hit in samples:
        ps = {1: line.split()}
        found = [
            r
            for r in trials("demo", "test", ps, "", {}, Counter())
            if r.meta["test"] == name
        ]
        if not prediction:
            assert found == [], (name, found)
        else:
            assert (
                found[0].meta["forecast"] == prediction
                and found[0].reveal(ps)["hit"] == hit
            ), (name, line, found)
    assert len(ABC) == 28
    assert total("شمس") == 400
    assert number("انك", "انت") == 380
    assert number("هو", "ان") == 40
    assert number("ان", "انت") == 400
    assert number("هو", "انت") == 440
    assert number("انا", "انت") == 399
    assert number("كتب", "كتبت") == 400
    assert number("كتب", "تكتب") == 400
    assert number("اوحيت", "اوحي") == -400
    assert number("قال", "قلت") == 399
    assert number("يكتب", "تكتب") == 390
    print(len(samples), "fixed examples and written counts passed.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    check()
