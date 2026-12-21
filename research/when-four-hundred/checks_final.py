"""Boundary and masking tests for the later reading experiments."""

import lights
import witness
import sixty
import named
import praise
import dots
import horizon
import face
import thousand
import upon
from upon_scores import common
from measure import number


def run():
    assert list(lights.roles("الشمس و القمر".split())) == [("single", (2,))]
    assert ("pair", (1, 4)) in set(lights.roles("ن القمر و س الشمس".split()))
    assert not any(g == "pair" for g, _ in lights.roles("ن القمر الشمس".split()))
    for phrase, sign in [
        ("شهد القمر و شهدت الشمس", "+"),
        ("شهدت الشمس وشهد القمر", "-"),
        ("واقرت الاشياء واقر اللسان", "-"),
        ("شهد القمر وشهد القمر", "="),
    ]:
        w = phrase.split()
        info = witness.read_pair(w, len(w))
        assert witness.change(*info[-2:]) == sign
        assert len(list(named.all_events(w))) == 1
    assert witness.read_pair(["ا", "و", "ب"], 3) is None
    assert witness.extension("جاء", "-") == ""
    assert named.FULL["التاء"] == "ت"
    for conj in ("وما", "و ما"):
        f = list(sixty.formulas(("علي ما كان " + conj + " يكون").split(), 0, 1))
        assert [k for k, r in f] == ["broad", "full"]
        assert all(r["at"] == sixty.BE for _, r in f)
    assert number("كان", "قال") == number("يكون", "يقول") == 60
    assert praise.VOCAB["عظمته"] == ("core", "جلت")
    q = [
        dict(id=f"BH0000{i}", frame="قول", at="2.1", forecast=v)
        for i, v in enumerate(("جل", "جلت", "جل", "جلت", "جل"))
    ]
    assert [(x["id"], y["id"]) for x, y in praise.match(q)] == [
        ("BH00000", "BH00001"),
        ("BH00002", "BH00003"),
    ]
    for a, b in (("البيان", "التبيان"), ("التبيان", "البيان")):
        w = f"عن افق {a} شمس الحكمة و {b}".split()
        assert dots.dot_sum(w, "canonical") == 19 and dots.dot_sum(w, "ha") == 17
        guesses = [r for r in dots.predict(w, 6, "canonical") if r["kind"] == "open"]
        assert guesses[0]["word"] == b and guesses[0]["front"] == 4
        w[6] = "س"
        assert list(dots.predict(w, 6, "canonical")) == guesses
    assert dots.points("ي", "final") == 0 and dots.points("ي") == 2
    assert dots.points("?") is None
    for text, layout in (
        ("ج س الجود من افق", "direct"),
        ("ج من افق العلم س الجود", "inverted"),
    ):
        first = next(horizon.proposals(text.split()))
        assert first[4:] == (layout, "pair", "+")
    assert next(horizon.proposals("ج س التوحيد عن افق".split()))[-1] == "-"
    for word, sign in (("بانوار", "+"), ("عن", "-")):
        w = f"{word} الوجه اذ ا من افق".split()
        z = list(face.suggest(w, 3))
        assert z[0][0] == "face" and z[0][3:] == (sign, "-", "horizon")
        w[3] = "ب"
        assert list(face.suggest(w, 3)) == z
    assert face.subject("بشمس") == "+"
    assert face.subject("ببشمس") == ""
    assert face.subject("وجه") == "-"
    w = "احرف التي قد اشرقت عليك و احيها بحرف الف".split()
    z = {t: i for t, src, i, g, c in thousand.probes(w)}
    assert z["alif"] == z["letters"] == z["relative"] == z["alif_qad"] == (3,)
    assert z["long"] == (4,)
    assert next(thousand.probes(["حرف", "الف"]))[2] == (-4,)
    v = "شمس التي قد اشرقت علي محمد".split()
    assert {t[0] for t in upon.patterns(v)} == {"sun", "two", "muhammad"}
    assert common((w, 3), (v, 3)) == "التي قد اشرقت"
    assert common((w, 3), (v, 3), True) == "التي قد اشرقت علي"
    print("Later synthetic checks passed")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Do not use -O.")
    run()
