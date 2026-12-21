"""Reproduce both explorations and exercise the window boundaries."""

from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import each
import writing as w
from turns import normalized


def spans(text, keys=w.LANG):
    return list(w.chains(w.classify(normalized(text).split()), keys))


def samples():
    assert (
        len(
            spans(
                "النقطة ثم الألف ثم الألف المبسوطة والحروف والكلمة ثم الكلمات المركبة ثم آثار الكلمات"
            )
        )
        == 1
    )
    assert (
        len(
            spans(
                "النقطة والألف المبسوطة ثم الحروف والكلمة ثم الكلمات المركبة ثم أثر الكلمات"
            )
        )
        == 0
    )  # shared alif
    assert len(spans("بالنقطة والألف والباء", w.LANG[:3])) == 1
    assert len(spans("نقطه و الف و الف منبسطه", w.LANG[:3])) == 1
    assert spans("الكلمات المركبة " + "من " * 188 + "أثر الكلمات", w.LANG[-2:])
    assert not spans("الكلمات المركبة " + "من " * 189 + "أثر الكلمات", w.LANG[-2:])
    assert spans("جنة الثامن ثم ثمانية", ("eighth_gen", "eight"))
    assert spans("هشتم بهشت هشت", ("eighth_gen", "eight"))
    assert not spans("جنة الثمانية", ("eighth_gen",))
    words = normalized(
        "ولكل سلسلة من سلاسل الثمانية المشية الإرادة القدر القضاء الإذن الأجل الكتاب"
    ).split()
    at = [(1, i + 1) if i < 5 else (2, i - 4) for i, _ in enumerate(words)]
    assert next(each.near(words, at, w.classify(words)))["in_pair_with_eight"] == 1
    at = [(1 if p == 1 else 3, i) for p, i in at]
    assert next(each.near(words, at, w.classify(words)))["in_widest_window"] == 0


def verify(base, school):
    samples()
    with TemporaryDirectory() as directory:
        dest = Path(directory)
        study = w.compute(base, school, dest)
        second = each.compute(base, school, dest)
        assert study["continuation"]["first_three_lexical"] == ["1", "5", "6"]
        assert study["continuation"]["eighth_ordinal_after"] == 0
        assert (second["near"], second["widest"], second["chains"]["BB"]) == (6, 0, 15)
        assert (
            sum(v["all_seven"] for v in study["panels"].values())
            == study["panels"]["BB"]["all_seven"]
            == 1
        )
        assert study["panels"]["BH"]["first_three_records"] == 5
        for file in (
            "kawthar.csv",
            "positions.csv",
            "sequences.csv",
            "totals.json",
            "recognition.csv",
            "each.csv",
            "each.json",
        ):
            assert (w.HERE / file).read_bytes() == (dest / file).read_bytes(), file
        print("Boundary checks and all seven files passed.")


if __name__ == "__main__":
    verify(*map(Path, sys.argv[1:]))
