"""Check the spelling, the near misses, the operation screen and every result byte."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import two_products as tp
import reference as ref


def tests():
    v = tp.value
    assert (v("ه"), v("و"), v("هو")) == (5, 6, 11)
    assert v("هو") * v("ه") == v("مجيب") == v("محبة") == v("مودة") == 55
    assert v("هو") * v("و") == v("الله") == 66
    assert v("هو") ** 2 == v("مجيبالله") == 121
    assert v("المجيب") == 86 and v("لله") == 65
    assert tp.DIC["المجيب"] == "مجيب" and "الله" in tp.DIC
    assert ("الله", "المجيب") not in tp.TARGETS
    assert len(tp.SPLIT) == 10 and all(sum(pair) == 121 for pair in tp.SPLIT)
    for t, n in [
        ("ضرب هو في الهاء ظهر مجيب", 5),
        ("ضرب هو في 5 فظهر 55", 5),
        ("ضرب الواو في احد عشر كان ستة وستين", 6),
        ("ضرب هو في الواو ظهر الله", 6),
    ]:
        assert any(r["complete"] == 1 and r["factor"] == n for r in tp.mark(t))
    assert not list(tp.mark("يا مجيب الدعاء"))
    assert all(
        ref.TITLE.search(form)
        for form in [
            "تفسير الحمد",
            "وتفسير سورة الفاتحة",
            "بتفسير فاتحة الكتاب",
            "تفسير سوره حمد",
        ]
    )
    assert ref.ASK.fullmatch("للسائل") and ref.REPLY.fullmatch("المجيب")
    assert list(ref.compare("abcdefghij", "bcdefgh")) == [(2, 1, 7)]
    assert not list(ref.compare("abcdef", "abcde"))
    assert ref.SET.search("الميزان وضعه")
    assert ref.RAISE.search("والسماء رفعها")
    assert ref.RAISE.search("رفع السماء")
    assert ref.WORDS66.search("ستة وستين")
    assert ref.WORDS55.search("پنجاه و پنج")


def main(base, school, qfile):
    tests()
    here = Path(__file__).resolve().parent
    with TemporaryDirectory() as d:
        out = Path(d)
        splits, pairs, forms, ops, summary = tp.main(base, school, qfile, out)
        assert (len(splits), len(pairs), len(forms), len(ops), len(summary)) == (
            60,
            2136,
            384,
            852,
            24,
        )
        assert {
            (r["pin"], r["p"])
            for r in ops
            if r["complete"] and r["pin"][:2] in ("BB", "BH", "AB")
        } == {("BB00008", 354), ("BB00032", 26), ("BB00249", 9), ("BB00289", 10)}
        assert sum(bool(r["complete"]) for r in ops) == 17
        assert not any(r["complete"] and r["factor"] == 5 for r in ops)
        assert sum(int(r["factor"] == 5 and r["result"]) for r in ops) == 9
        assert [
            (r["pin"], r["p"], r["order"])
            for r in pairs
            if r["distance"] == r["exact"] == 1
        ] == [("SK033", 13, "6-5")]
        assert {
            (r["pin"], r["p"])
            for r in pairs
            if r["distance"] == 1 and r["section"] in ("BB", "BH")
        } == {("BB00076", 31), ("BH00560", 11), ("BH00055", 16)}
        for s in splits:
            terms = [
                z
                for z in forms
                if z["section"] == s["section"] and z["split"] == s["split"]
            ]
            assert len(terms) == s["distinct"]
            assert sum(z["count"] for z in terms) == s["positions"]
            for z in terms:
                assert [tp.value(z[k]) for k in ("word1", "word2")] == [s["a"], s["b"]]
        for group, n, f, r in [("BB", 1582516, 40, 17), ("BH", 4158753, 292, 29)]:
            rows = [t for t in splits if t["section"] == group]
            assert all(t["eligible"] == n for t in rows)
            assert [t["positions"] for t in rows if t["split"] in (5, 6)] == [f, r]
        assert [
            z["count"]
            for z in forms
            if z["section"] == "BH" and z["word1"] == "محبة" and z["word2"] == "الله"
        ] == [232]
        ref.main(base, qfile, out)
        comp = json.loads((out / "comparison.json").read_text())
        assert (
            not comp["shared"]
            and not any(comp["cues"].values())
            and comp["after"] == 48
        )
        assert {t["pin"] for t in tp.c.read(out / "titles.csv")} == {
            "BB00032",
            "BB00076",
        }
        assert len(tp.c.read(out / "speakers.csv")) == 32
        assert {e["pin"] for e in tp.c.read(out / "echoes.csv")} == {"Q55", "BB00076"}
        assert len(list(out.iterdir())) == 10
        for path in out.iterdir():
            assert path.read_bytes() == (here / path.name).read_bytes(), path.name
    print("All ten tables and summaries reproduced.")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
