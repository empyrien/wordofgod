"""Cross-check tables, weighted sequences, the main comparison and positive controls.
This runs last in the isolated replay directory. It needs no corpus files.
"""

from collections import Counter
from pathlib import Path
import csv
import gzip
import json
import math

ROOT = Path(__file__).parent
ABC = dict(
    zip(
        "ابجدهوزحطيكلمنسعفصقرشتثخذضظغء",
        [
            1,
            2,
            3,
            4,
            5,
            6,
            7,
            8,
            9,
            10,
            20,
            30,
            40,
            50,
            60,
            70,
            80,
            90,
            100,
            200,
            300,
            400,
            500,
            600,
            700,
            800,
            900,
            1000,
            1,
        ],
        strict=True,
    )
)


def number(word):
    return sum(ABC[t] for t in word.replace(" ", ""))


def rows(file):
    with (ROOT / (file + ".csv")).open(encoding="utf8", newline="") as f:
        yield from csv.DictReader(f)


def bare(t):
    return t[3:] if t.startswith(("فال", "وال")) else t[2:] if t.startswith("ال") else t


def structure():
    count = 0
    for name in ROOT.iterdir():
        if name.suffix == ".json":
            json.loads(name.read_bytes())
        if name.suffix not in (".csv", ".gz"):
            continue
        with (gzip.open if name.suffix == ".gz" else open)(
            name, "rt", encoding="utf8", newline=""
        ) as f:
            records = csv.reader(f)
            header = next(records)
            assert len(header) == len(set(header)), (name, header)
            for i, r in enumerate(records, 2):
                assert len(r) == len(header), (name, i, len(r), len(header))
        count += 1
    return count


def returns():
    # The pure Python first-completion implementation versus the C++ loop
    # covering all BH words. Check every identifier, value, word and position.
    one = Counter()
    two = Counter()
    for r in rows("nine-comparisons"):
        if not r["source"].startswith("BH"):
            continue
        a, b, c, d, e = r["words"].split()
        assert (a, b) == (e, d)
        f = int(r["factor"])
        v = int(r["base"])
        assert [number(bare(t)) for t in (a, b, c)] == [v, v * f, v * f * f]
        one[
            r["source"], r["positions"], a, b, c, f, v, int(r["span"]), r["internal"], r["counter"]
        ] += 1
    for r in rows("return-words"):
        if r["rule"] != "first":
            continue
        two[
            r["source"],
            r["positions"],
            r["first"],
            r["second"],
            r["middle"],
            int(r["factor"]),
            int(r["base"]),
            int(r["span"]),
            r["updown"],
            r["downup"],
        ] += 1
    assert one == two and one.total() == 175, (
        list((one - two).items())[:1],
        list((two - one).items())[:1],
    )
    for r in rows("return-summary"):
        others = [int(v[r["statistic"]]) for v in rows("return-draws") if v["rule"] == r["mode"]]
        assert len(others) == 1000 and others[0] == int(r["observed"])
        assert sum(n >= others[0] for n in others[1:]) == int(r["at_least"])


def compare():
    assert number("ملك قدوس") == number("مكر") == 260
    assert number("الملك قدوس") == number("المكر") == number("الكرم") == 291
    assert [number(t) for t in "دموع عيني حنين قلبي".split()] == [120, 140, 118, 142]
    assert [number(t) for t in "بهي قدوس مستغفر".split()] == [17, 170, 1780]
    assert [number(t) for t in "نقي نقيي يقين عصي عصا تقي".split()] == [160, 170, 170, 170, 161, 510]
    assert all(
        number(t) == 222 for t in ["ربك", "كبر", "لهو العليم", "هو السميع", "محمد عليك", "من قبل"]
    )
    assert number("هو السميع البصير") == 555
    assert number("ربكفكبر") == 524 and number("كلفيفلك") == 270
    for r in rows("mirror222-mirrors"):
        s = r["whole"]
        assert s == s[::-1] and len(s) == 7 and number(s) == int(r["sum"])
    for r in rows("balance260-ends"):
        a, b, c, d = r["phrases"].split()
        assert (
            number(a + b)
            == number(c + d)
            == number(r["start"])
            == number(r["finish"])
            == int(r["amount"])
        )
        assert len(set([a, b, c, d])) == 4
    checks = [r for r in rows("tears-verbs") if int(r["equal"])]
    assert len(checks) == 1 and checks[0]["source"] == "BH04748"
    assert {
        r["source"]
        for r in rows("ranges-hits")
        if int(r["gap"]) < 40 and int(r["forward"]) and int(r["strict"])
    } == {"BH04748"}
    assert {r["source"] for r in rows("balance260-ends") if r["order"] not in ("123", "other")} == {
        "BH04748"
    }
    assert [(r["source"], r["order"]) for r in rows("scramble-targets")] == [("BH04748", "231")]
    assert {
        r["source"]
        for r in rows("mirror222-frames")
        if r["source"].startswith("BH")
        and r["rule"] == "exact"
        and len(r["first"]) == 2
        and int(r["gap"]) <= 250
    } == {"BH00147", "BH00398", "BH03547"}
    cases = [
        r
        for r in rows("balance260-null")
        if r["panel"] == "BH"
        and r["rule"] == "raw"
        and r["target"] == "مكر"
        and r["event"] == "distinct"
    ]
    p = 1 - math.prod(
        math.comb(int(r["length"]) - int(r["positions"]), int(r["anchors"]))
        / math.comb(int(r["length"]), int(r["anchors"]))
        for r in cases
    )
    assert abs(p - 0.186744299405) < 1e-11
    for k, e in (("BB", 3), ("BH", 0)):
        calls = [
            int(r["correct"])
            for r in rows("ladder-calls")
            if r["source"].startswith(k) and r["correct"]
        ]
        assert sum(calls) == e and len(calls) == (8 if k == "BB" else 7)


if __name__ == "__main__":
    returns()
    compare()
    print(structure(), "tables checked")
