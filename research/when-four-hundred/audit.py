"""Check the stored results using the standard library alone, without reading the corpora."""

from collections import Counter
import csv
from fractions import Fraction
import gzip
import json
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = {"recorded", "unlisted"}
SHORT, LONG = "اشرق", "اشرقت"
# Independently transcribed. Unvalued characters never become zeros.
VAL = dict(
    ا=1,
    ب=2,
    ج=3,
    د=4,
    ه=5,
    و=6,
    ز=7,
    ح=8,
    ط=9,
    ي=10,
    ك=20,
    ل=30,
    م=40,
    ن=50,
    س=60,
    ع=70,
    ف=80,
    ص=90,
    ق=100,
    ر=200,
    ش=300,
    ت=400,
    ث=500,
    خ=600,
    ذ=700,
    ض=800,
    ظ=900,
    غ=1000,
)


def value(word):
    if word and all(t in VAL for t in word):
        return sum(VAL[t] for t in word)


def table(name):
    p = ROOT / (name + ".csv")
    if not p.exists():
        p = p.with_suffix(".csv.gz")
    with (gzip.open if p.suffix == ".gz" else open)(
        p, mode="rt", newline="", encoding="utf-8"
    ) as f:
        stream = csv.reader(f, strict=True)
        fields = next(stream)
        assert all(fields) and len(set(fields)) == len(fields), name
        for row in stream:
            yield dict(zip(fields, row, strict=True))


def paired(label, suffix="guesses"):
    pred, ans = (
        ("predictions", "answers")
        if not label
        else (
            label + "-" + suffix,
            label + ("-answers" if suffix == "guesses" else "-both"),
        )
    )
    for a, b in zip(table(pred), table(ans), strict=True):
        for key in (set(a) & set(b)) - {"bab", "usual"}:
            assert a[key] == b[key], (pred, key, a, b)
        yield a | b


def first(rows):
    ids = set()
    for r in rows:
        if r["id"] not in ids:
            ids.add(r["id"])
            yield r


def exact_tail(w, losses):
    return Fraction(
        sum(comb(w + losses, k) for k in range(w, w + losses + 1)), 2 ** (w + losses)
    )


def arithmetic():
    for words, prices in [
        ("بيان تبيان البيان التبيان شمس الشمس ت", [63, 463, 94, 494, 400, 431, 400]),
        ("انت انك ان هو انا", [451, 71, 51, 11, 52]),
        (
            "طلع طلعت شهد شهدت اعترف اعترفت اقر اقرت",
            [109, 509, 309, 709, 751, 1151, 301, 701],
        ),
        ("جل جلت قر قرت ماج هطل هطلت ماجت", [33, 433, 300, 700, 44, 44, 444, 444]),
        ("القمر الشمس كان قال يكون يقول قد", [371, 431, 71, 131, 86, 146, 104]),
        (
            "اشرق اشرقت شرقت ظهور الف علي علا عليك",
            [601, 1001, 1000, 1111, 111, 110, 101, 130],
        ),
    ]:
        assert [value(t) for t in words.split()] == prices
    assert value("ة") is None and value("ء") is None
    assert value(LONG) + value("علي") == value("ظهور") == 1000 + value("الف")
    assert value(LONG) + value("علا") == 1102
    assert value(LONG) + value("عليك") == 1131


def horizon(js):
    rows = list(paired("horizon"))
    for r in rows:
        assert int(r["hit"]) == (r["actual"] == r["guess"])
    clean = [r for r in rows if r["strict"] == "1" and r["kind"] == "pair"]
    assert len(clean) == 6 and all(r["hit"] == "0" for r in clean)
    for (layout, kind), (h, n) in {
        ("direct", "pair"): (104, 937),
        ("inverted", "pair"): (11, 358),
        ("direct", "core"): (149, 226),
        ("inverted", "core"): (25, 42),
        ("direct", "extended"): (83, 514),
        ("inverted", "extended"): (8, 20),
    }.items():
        z = list(first(r for r in rows if r["layout"] == layout and r["kind"] == kind))
        assert (sum(int(r["hit"]) for r in z), len(z)) == (h, n)
        assert (
            js["horizon"]["results"]["sites"][f"all.{layout}.{kind}"]["first"]["right"]
            == h
        )
    p = [r for r in paired("horizon", "pairs") if r["arm"] == "any"]
    assert len(p) == 28 and len({r["id"] for r in p}) == 28
    assert Counter(r["sign"] for r in p) == {"+": 9, "-": 19}
    assert Counter(r["sign"] for r in p if r["guess"] == r["actual"]) == {
        "+": 3,
        "-": 5,
    }
    assert sum(r["oldlight"] == "0" for r in p) == 2
    for r in p:
        x, y = r["actual"].split(" | ")
        change = value(y) - value(x) if value(x) and value(y) else None
        correct = r["actual"] == r["guess"]
        assert (
            correct
            == (r["hit"] == "1")
            == (r["final_t"] == "1")
            == (change == (400 if r["sign"] == "+" else -400))
        )
        if correct:
            assert r["oldlight"] == "1"
    assert exact_tail(8, 0) == Fraction(1, 256)


def subject(js):
    face = list(paired("face"))
    narrow = [
        r
        for r in face
        if r["kind"] == "face" and r["end"] == "horizon" and r["id"].startswith("BH")
    ]
    assert len(narrow) == 11
    assert Counter((r["guess"], r["actual"]) for r in narrow) == {
        (SHORT, SHORT): 7,
        (LONG, SHORT): 2,
        (LONG, LONG): 2,
    }
    assert {r["id"] for r in narrow if r["guess"] != r["actual"]} == {
        "BH09350",
        "BH01658",
    }
    pairs = [
        r for r in paired("face", "pairs") if r["scope"] == "all.face.horizon.four"
    ]
    assert (
        len(pairs) == 4 and len({r[k] for r in pairs for k in ("first", "second")}) == 8
    )
    assert [(r["first"], r["second"]) for r in pairs if r["guess"] == r["actual"]] == [
        ("BH00098", "BH03138"),
        ("BH01739", "BH05429"),
    ]
    all_h = [r for r in paired("elsewhere") if r["end"] == "horizon"]
    assert Counter(r["panel"] for r in all_h) == dict(BH=41, AB=1, BRL=8, INBA=10)
    assert all(r["reuse"] == "1" for r in all_h if r["panel"] in {"INBA", "BRL"})
    z = [r for r in all_h if r["panel"] == "BH"]
    assert {(r["id"], r["at"], r["guess"], r["actual"]) for r in z} == {
        (r["id"], r["at"], r["guess"], r["actual"])
        for r in face
        if r["kind"] in {"short", "long"}
        and r["end"] == "horizon"
        and r["group"] != "BB"
    }
    assert len({r["id"] for r in z}) == 41 and len({r["masked"] for r in z}) == 41
    assert {
        r["id"]: (r["at"], r["z"], r["actual"], r["ledger"])
        for r in z
        if r["id"] in {"BH01739", "BH05429"}
    } == {
        "BH01739": ("3.46", "الوجه", SHORT, ""),
        "BH05429": ("4.15", "انوار", LONG, ""),
    }
    for r in z:
        assert r["guess"] == (LONG if r["z"].endswith(("شمس", "انوار")) else SHORT)
        assert r["literal"] == (LONG if value(r["z"]) == 400 else SHORT)
    for subset, values, site in [
        (z, (33, 18, 17, 24, 33), "all"),
        ([r for r in z if not r["ledger"]], (19, 12, 7, 10, 18), "no_ledger"),
    ]:
        totals = js["elsewhere"]["results"]["BH"][site]
        assert len(subset) == totals["n"]
        for key, expected in zip(
            ("guess", "plus", "minus", "literal", "sun"), values, strict=True
        ):
            score = Counter()
            for r in subset:
                other = {"plus": LONG, "minus": SHORT}.get(key, r.get(key))
                score[r["guess"] == r["actual"], other == r["actual"]] += 1
            assert score[True, True] + score[False, True] == expected
            if key != "guess":
                check = totals[key + ("_hit" if key in ("literal", "sun") else "")]
                assert check["p"] == float(
                    exact_tail(score[True, False], score[False, True])
                )
    solar = [r for r in z if r["z"].endswith("شمس")]
    assert all(r["actual"] == LONG for r in solar)
    assert Counter(r["z"] for r in solar) == {
        "شمس": 7,
        "الشمس": 6,
        "لشمس": 2,
        "بشمس": 1,
    }
    assert len([r for r in solar if not r["ledger"]]) == 11
    print(
        "Horizon and subject tests agree, including 33/41, 19/22 and the four disjoint pairs."
    )


def nouns_and_calls(js):
    original = list(paired(""))
    for name, area in (("base", BASE), ("added", {"added"})):
        for method, scores in js["scores"].items():
            z = [
                r
                for r in original
                if r["test"] == method and r["first"] == "1" and r["group"] in area
            ]
            a = scores[name]
            assert len(z) == a["n"]
            assert sum(r["forecast"] == r["actual"] for r in z) == a.get("correct", 0)
            assert sum(r["baseline"] == r["actual"] for r in z) == a.get("baseline", 0)
    firsts = [
        r
        for r in original
        if r["first"] == "1" and r["group"] in BASE and r["test"] == "paired_stem"
    ]
    assert len(firsts) == 55 and sum(r["observed"] == "same" for r in firsts) == 43
    assert {
        r["id"]
        for r in original
        if r["test"] == "noun" and r["group"] == "added" and r["first"] == "1"
    } >= {"BH01241"}
    variants = list(table("variants"))
    assert Counter(r["delta"] for r in variants if r["delta"] in ("400", "-400")) == {
        "400": 18,
        "-400": 27,
    }
    changes = [
        r for r in variants if r["inventory"] == "التبيان" and r["library"] == "البيان"
    ]
    assert {r["id"] for r in changes} == {"BH08352", "BH00425"}
    assert (
        sum(
            r["inventory"] == r["library"] and r["inventory"] in ("البيان", "التبيان")
            for r in variants
        )
        == 1080
    )
    assert sum(r["change"] in ("lib_add", "lib_drop") for r in variants) == 41
    assert js["variants"]["comparison"]["5"]["sites"] == 800099
    for name in ["call", "five", "parallel", "rain"]:
        rows = list(paired(name))
        for r in rows:
            outcome = r["delta"] if r["test"] == "number" else r["actual"]
            assert bool(int(r["right"])) == bool(
                r["forecast"] and r["forecast"] == outcome
            )
        if name == "rain":
            a = [
                r
                for r in rows
                if r["test"] == "ahead"
                and r["panel"] == "BH"
                and r["fmt"] == "separate"
            ]
            assert len(a) == 263 and sum(int(r["right"]) for r in a) == 0
            assert Counter(r["sign"] for r in a) == {"+": 256, "-": 7}
            assert sum(int(r["usual"]) for r in a if r["sign"] == "+") == 129
            continue
        for key, items in {
            "call": {"both": (11, 0, 0), "immediate": (95, 12, 45)},
            "parallel": {"number": (194, 0, 84), "title": (39, 0, 38)},
            "five": {"close": (27, 3, 7), "inside": (1, 0, 0)},
        }[name].items():
            z = [
                r
                for r in rows
                if r["test"] == key
                and r["first"] == "1"
                and (
                    (r["panel"] == "BH")
                    if name == "five"
                    else (
                        r["group"] in BASE and r.get("part", "evaluate") == "evaluate"
                    )
                )
            ]
            assert (
                len(z),
                sum(int(r["right"]) for r in z),
                sum(int(r["base"]) for r in z),
            ) == items


def lights_and_letters(js):
    matches = [
        r
        for r in paired("lights")
        if r["category"] == "pair" and r["group"] in BASE and r["first"] == "1"
    ]
    assert len(matches) == 49 and not any(r["actual"] == r["forecast"] for r in matches)
    assert [(r["id"], r["actual"]) for r in matches if r["signed"] == "1"] == [
        ("BH08342", "شهد شهدت")
    ]
    refrains = [r for r in paired("witness") if r["mode"] == "refrain"]
    assert Counter(
        "BH" if r["id"].startswith("BH") and r["panel"] != "source" else r["panel"]
        for r in refrains
    ) == {"source": 6, "BH": 2440, "BB": 1646}
    assert [
        (r["id"], r["anchor"], r["written"], r["delta"])
        for r in refrains
        if r["comparison"] in {"+", "-"}
    ] == [
        ("BH08342", "2.7", "400", "400"),
        ("BH08342", "2.19", "406", "400"),
        ("BH08342", "2.33", "400", "400"),
    ]
    assert 1 / comb(6, 3) == 0.05
    a = [r for r in table("sixty-frames") if r["panel"] in {"added", "exposed", "base"}]
    for key, num in (("full", 206), ("broad", 845)):
        freq = Counter((r["a"], r["b"]) for r in a if r["frame"] == key)
        assert freq["كان", "يكون"] == num and freq["قال", "يقول"] == 0
    assert (
        sum(
            r["equal"] == "1" and r["panel"] in {"added", "exposed", "base"}
            for r in table("sixty-lines")
        )
        == 9
    )
    s = [
        r
        for r in table("named-sites")
        if r["panel"] == "BB" and r["sign"] in {"+", "-"}
    ]
    assert [(r["id"], r["sign"]) for r in s if r["article"] == "1"] == [
        ("BB00047", "-"),
        ("BB00012", "+"),
    ]
    assert Counter((r["first"], r["second"]) for r in s if r["sign"] == "-") == {
        ("انت", "ان"): 14,
        ("همت", "هم"): 1,
    }
    assert sum(t["tokens"] for t in js["named"]["totals"].values()) == 31650071
    a = Counter()
    for r in paired("named"):
        assert int(r["right"]) == (r["forecast"] == r["answer"])
        if (
            r["panel"] in {"BB", "BH"}
            and r["early"] == "0"
            and r["form"] == "detach"
            and r["kind"] == "full"
            and r["first"] == "1"
        ):
            assert r["right"] == "0"
            a[r["panel"], r["slot"], r["sign"]] += 1
    for panel, count in [("BB", [6, 110, 63, 16]), ("BH", [5, 550, 154, 16])]:
        assert [
            a[panel, slot, sign] for slot, sign in ("M-", "N+", "M+", "N-")
        ] == count


def praise_and_dots():
    p = [
        r
        for r in paired("praise")
        if r["vocab"] == "core" and r["part"] == "evaluation"
    ]
    offered = list(first(r for r in p if r["actual"] in {"جل", "جلت"}))
    assert len(offered) == 1114 and [
        r["id"] for r in offered if r["actual"] != r["forecast"]
    ] == ["BH01381"]
    near = list(
        first(
            r
            for r in p
            if r["group"] == "unlisted"
            and r["prior"] == "0"
            and r["check"] == "clear"
            and r["frame"] in ("الله", "الحق", "حق")
        )
    )
    assert len(near) == 52 and sum(r["actual"] == r["forecast"] for r in near) == 30
    duos = list(paired("praise", "pairs"))
    for group, result in [
        ("strict.core.name", (9, 0, 6)),
        ("all.core.name", (276, 6, 200)),
    ]:
        r = [z for z in duos if z["test"] == group]
        assert (
            len(r),
            sum(t["actual"] == t["forecast"] for t in r),
            sum(t["actual"] == t["ordinary"] for t in r),
        ) == result
    point = {c: i for i, cs in enumerate(("", "بجخذزضظغفن", "تقية", "ثش")) for c in cs}

    def dots(s):
        return sum(point.get(t, 0) for t in s)

    assert [
        dots(s) for s in ("عن افق", "البيان", "شمس الحكمة و", "التبيان", "نزلنا")
    ] == [4, 4, 5, 6, 3]
    assert value("المقتدر") == 775 and value("نزلنا") == 138
    d = [r for r in paired("dots") if r["group"] in BASE and r["rule"] == "canonical"]
    open_words = [r for r in d if r["kind"] == "open" and r["center"] == "5"]
    assert len(open_words) == 41 and sum(r["front"] == "4" for r in open_words) == 5
    assert all(r["points"] != r["expect"] and r["signed"] == "0" for r in open_words)
    trials = list(first(r for r in d if r["sign"] and r["kind"] == "binary"))
    assert len(trials) == 160 and sum(t["actual"] == t["word"] for t in trials) == 56
    assert sum(t["actual"] == "البيان" for t in trials) == 159


def rain_and_ranks(js):
    k = Counter()
    for row in paired("ranks"):
        if (
            row["fmt"] != "separate"
            or row["test"] != "rank4"
            or row["first"] != "1"
            or row["group"] not in BASE
        ):
            continue
        k["n"] += 1
        for tag, field in [
            ("right", "forecast"),
            ("common", "bab"),
            ("copy", "initial"),
        ]:
            matched = row["number"] == row[field]
            assert int(row[tag]) == matched
            k[tag] += matched
    assert k == dict(n=3683, right=1, copy=26, common=159)
    # Match the right noun. Enumerate where the two left positions could sit
    # among the right-hand values instead of shuffling the right-hand column.
    rows = list(table("nature"))
    assert len(rows) == 552
    assert {r["id"] for r in rows if {r["a"], r["b"]} == {"ماج", "هطلت"}} == {
        "BH04856",
        "BH09187",
        "BH10312",
    }

    def configurations(noun, left, right):
        group = [r for r in rows if r["noun2"] == noun]
        a = sum(r["a"] == left for r in group)
        b = sum(r["b"] == right for r in group)
        n = len(group)
        assert (n, b, a) in ((10, 5, 2), (71, 28, 2))
        return {
            i: Fraction(comb(b, i) * comb(n - b, a - i), comb(n, a))
            for i in range(a + 1)
        }

    x = configurations("امطار", "ماج", "هطلت")
    y = configurations("بحر", "هطلت", "ماج")
    assert sum(x.values()) == sum(y.values()) == 1
    assert sum(
        i * j for a, i in x.items() for b, j in y.items() if a + b >= 3
    ) == Fraction(722, 3195)
    assert js["nature"]["all"]["sea_rain"]["tail"] == 0.2317
    print(
        "Value, distance, name, dot, address, reading and letter controls agree. Rain tail = 722/3195."
    )


def thousand():
    words = list(table("thousand-words"))
    assert all(value(r["word"]) == 1001 for r in words)
    special = [
        r
        for r in words
        if r["word"].startswith("ا") and sorted(r["word"][1:]) == sorted("شرقت")
    ]
    assert len({r["panel"] for r in special}) == len(special) == 8 and {
        r["word"] for r in special
    } == {LONG}
    assert all(
        sum(r["panel"] == panel for r in words) == n
        for panel, n in [("BB", 39), ("BH", 37)]
    )
    tests = [r for r in paired("thousand") if r["panel"] == "BH" and r["early"] == "0"]
    for test, n, h in [
        ("long", 1178, 7),
        ("short", 978, 5),
        ("alif", 2, 0),
        ("relative", 21, 0),
        ("letters", 1, 0),
        ("sun", 23, 14),
        ("sun_on", 23, 0),
        ("light", 5, 3),
        ("light_on", 5, 0),
    ]:
        rows = [r for r in tests if r["test"] == test]
        assert len(rows) == n and sum(t["actual"] == t["guess"] for t in rows) == h
        assert (
            sum(value(t["actual"].replace(" ", "")) == int(t["price"]) for t in rows)
            == h
        )
    assert [
        r["actual"] for r in tests if r["strict"] == "1" and r["test"] == "long"
    ] == ["من", "من", "الاذكار", "و"]
    assert Counter(r["id"] for r in table("upon-phrases") if r["form"] == "linked") == {
        "BB00006": 1,
        "BB00067": 1,
        "ET05v25": 1,
        "ET05v43": 1,
    }
    words = [r for r in paired("upon") if r["test"] == "muhammad" and r["early"] == "0"]
    for p, n in [("BB", 307), ("BH", 72)]:
        z = [r for r in words if r["panel"] == p]
        assert len(z) == n and all(value(r["actual"]) not in (601, 1001) for r in z)
    print(
        "Both final-alif conventions and the 0/72 and 0/307 continuation checks agree."
    )


def run():
    if not __debug__:
        raise SystemExit("Use an interpreter with assertions enabled.")
    js = {
        p.stem: json.loads(p.read_text(encoding="utf-8")) for p in ROOT.glob("*.json")
    }
    sizes = {
        p.name.split(".")[0]: sum(1 for r in table(p.name.split(".")[0]))
        for p in ROOT.glob("*.csv*")
    }
    assert len(js) == 22 and len(sizes) == 54 and sum(sizes.values()) == 1103432
    print(
        f"Read {len(js)} JSON files and {sum(sizes.values()):,} rows in {len(sizes)} tables."
    )
    arithmetic()
    subject(js)
    horizon(js)
    nouns_and_calls(js)
    lights_and_letters(js)
    praise_and_dots()
    rain_and_ranks(js)
    thousand()
    print("Independent checks passed.")


if __name__ == "__main__":
    run()
