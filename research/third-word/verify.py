"""Repeat the text searches, arithmetic and concordance from a clean directory."""

from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import passages as p
import intervening_labels
import nun


def tests():
    for n, w in [
        (328, "ثلاثمائة وثمانية وعشرون"),
        (329, "تسع وعشرون وثلثمائة"),
        (454, "چهارصد و پنجاه و چهار"),
        (288, "مئتين وثمان وثمانين"),
        (289, "مائتان وتسعة وثمانون"),
        (785, "سبعماة وخمس وثمانين"),
        (786, "هفتصد و هشتاد و شش"),
        (787, "سبع وثمانين وسبعمائة"),
        (298, "٢٩٨"),
        (328, "۳۲۸"),
    ]:
        assert [v for _, v, _ in p.numbers(p.normalized(w))] == [n], w
    assert not list(p.numbers(p.normalized("۱۳۲۸ ۳۲۸۰ ٤٬٣٢٨")))
    assert list(p.gaps("كل شكل هكذا و ذلك"))[0]["kind"] == "and"
    assert list(p.gaps("و اول رقم هكذا 66 و ذلك"))[0]["kind"] == "digits"
    assert not list(p.gaps("عدد " + "و " * 12 + "هكذا و اول"))
    assert sorted(p.tags(p.anchors("ضرب عدة هو في حرف الواو الستة في احد عشر"))) == [
        "factors",
        "letters",
    ]
    assert p.value("هو") * p.value("و") == p.value("الله") == 66
    assert p.value("محمد") - p.value("ملك") == 2
    assert p.value("الرحمن") - 1 == p.value("لرحمن") == 328
    assert p.value("محمدرسولالله") == 454
    assert sum(map(int, str(454))) == sum(map(int, str(328))) == 13


def main(base, school):
    tests()
    with TemporaryDirectory() as td:
        out = Path(td)
        nums, spans, examples, actual = p.main(base, school, out)
        assert [(r["pin"], r["p"]) for r in nums if r["n"] in (328, 329, 454)] == [
            ("BB00032", 45)
        ]
        assert len(nums) == 9
        assert [r["number"] for r in actual] == ["102", "328", "1114", "304"]
        assert [(r["pin"], r["p"]) for r in examples if r["kind"] == "and"] == [
            ("BB00105", 13),
            ("BB00032", 26),
            ("BB00090", 18),
        ]
        assert len(examples) == 11
        assert {
            (r["pin"], r["p"])
            for r in spans
            if r["pin"].startswith(("BB", "BH"))
            and r["p"] == r["end"]
            and r["tag"] != "omission"
        } == {("BB00008", 354), ("BB00032", 26), ("BH00151", 32)}
        assert len(spans) == 337
        records, tallies = nun.main(base, school, out)
        assert not any("رحمن" in r["series"] for r in records)
        assert [
            t["n"]
            for t in tallies
            if t["mode"] == "exact"
            and t["scope"] == "all"
            and t["section"] in ("BB", "BH")
        ] == [96, 178]
        by_book = p.Counter(
            r["pin"]
            for r in records
            if r["pin"].startswith(("BB", "BH"))
            and r["mode"] == "exact"
            and "نور+1" in r["window"].split()
        )
        assert by_book == {"BB00007": 7, "BB00010": 4, "BB00504": 1}
        diagnostic = intervening_labels.main(base, school, out)
        assert {(r["pin"], r["p"]) for r in diagnostic} == {
            ("SA003", 154),
            ("BB00032", 46),
        }
        assert all(r["letters"] == "رحم" for r in diagnostic)
        names = {f.name for f in p.HERE.iterdir() if f.suffix in (".csv", ".json")}
        assert {f.name for f in out.iterdir()} == names
        for n in names:
            assert (p.HERE / n).read_bytes() == (out / n).read_bytes(), n
        print(len(names), "files reproduced and selected locations verified.")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
