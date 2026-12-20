"""Independent standard-library audit of the ledgers. No corpus files or local imports."""

from collections import Counter
import csv
import gzip
import json
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VALUES = dict(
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
READ = {}
G, H = "فتح", "فتحت"
FRONT = "تفتح"


def value(word):
    if word and all(x in VALUES for x in word):
        return sum(VALUES[x] for x in word)


def rows(name):
    p = ROOT / name
    n = 0
    with (gzip.open if name.endswith(".gz") else open)(
        p, "rt", encoding="utf-8", newline=""
    ) as f:
        for r in csv.DictReader(f):
            assert None not in r and None not in r.values(), (p, n)
            n += 1
            yield r
    if name in READ:
        assert READ[name] == n
    READ[name] = n


def bh(name):
    pre = name + "-" if name else ""
    suf = ".csv.gz" if name else ".csv"
    result = []
    for q, a in zip(
        rows(pre + "guesses" + suf), rows(pre + "answers" + suf), strict=True
    ):
        for key in a.keys() & q.keys():
            assert q[key] == a[key], (name, q["id"], key)
        w = a["actual"]
        if "price" in a:
            assert str(value(w) or "") == a["price"], (name, a)
        if "observed" in a:
            if name in ("mirror", "corner"):
                marker = "?" if name == "corner" else "—"
                reading = " ".join(str(value(x) or marker) for x in w.split())
            else:
                reading = str(value(w) or "")
            assert reading == a["observed"], (name, a, reading)
        if name == "":
            assert a["first"] == str(value(w.split()[0]) or "")
        if name == "reckon" and a["delta"] != "":
            assert value(w) - value(q["x"]) == int(a["delta"])
        if (
            q.get("panel") == "BH" or (not name and q["id"].startswith("BH"))
        ) and q.get("known", "0") in ("", "0"):
            result.append(q | a)
    return result


def first(rr):
    seen = set()
    for r in rr:
        if r["id"] not in seen:
            yield r
            seen.add(r["id"])


def only(rr, what):
    return [r for r in rr if r["test"] == what]


def exact(rr, field="guess"):
    return sum(r[field] == r["actual"] for r in rr), len(rr)


def arithmetic():
    for amount, words in [
        (94, "فدي البيان"),
        (494, "فديت التبيان وفتح"),
        (400, "ت شمس"),
        (109, "احصي طلع"),
        (509, "احصيت طلعت"),
        (488, G),
        (888, H + " " + FRONT),
        (704, "قدرت تقدر"),
        (822, "كتبت تكتب"),
        (530, "صليت تصلي"),
        (463, "تبيان"),
        (434, "باياتك"),
    ]:
        assert all(value(word) == amount for word in words.split())
    assert value("فتح") + value("باب") == 493
    assert value("فتحت") + value("ابواب") == 900
    assert value("فديتها") - value("فدي") == 406
    assert value("اعلم") + 399 == value("علمت")
    assert value("اثني") + 400 == value("اثنيت")
    assert value("كن") + value("انت") == value("ان") + value("كنت") == 521
    assert value("جبروت") == 611 and value("ملكوت") == 496
    assert value("قبضة") is None


def original():
    r = bh("")
    both = [a for a in r if a["kind"] == "both+2"]
    assert Counter(x["family"] for x in both) == dict(
        dominion=597, record=24, divine=20
    )
    assert exact(both) == (0, 641)
    assert [
        (a["id"], a["at"], a["actual"])
        for a in r
        if a["kind"].startswith("both") and a["value"] and a["value"] == a["predicted"]
    ] == [("BH00587", "19.18 19.21", "بيان تبيان")]
    assert any(a["id"] == "BH04242" and a["actual"] == "قبضة يمين" for a in both)
    x = bh("corner")
    for key, n in (("rectangle", 37), ("space", 4060), ("four", 2347), ("outer", 13)):
        assert exact(only(x, key)) == (0, n)
    nums = only(x, "value")
    assert len(nums) == 4466 and all(r["values"] != r["observed"] for r in nums)
    assert sorted(
        int(r["gap"]) for r in rows("within-forty.csv.gz") if r["panel"] == "BH"
    ) == [5, 23, 37]


def suns(files):
    v = bh("sunset")
    s = [a for a in only(v, "sun") if a["fmt"] == "written"]
    assert (
        len(s) == 2140
        and len(list(first(s))) == 1330
        and exact(s, "direct") == (0, 2140)
    )
    assert sum(not a["earlier"] for a in s) == 1798
    assert [(a["id"], a["at"]) for a in s if a["add"] and a["add"] == a["price"]] == [
        ("BH00146", "13.38")
    ]
    assert [
        a["id"]
        for a in only(v, "back")
        if a["fmt"] == "written" and a["add"] and a["price"] == a["add"]
    ] == ["BH00421"]
    mirror = bh("mirror")
    for test, n in [("sun", 1407), ("other400", 346), ("sum494", 1158)]:
        assert len(only(mirror, test)) == n
        assert not any(
            x["want"] and x["observed"] == x["want"] + " " + x["want"]
            for x in only(mirror, test)
        )
    assert [(a["id"], a["actual"]) for a in only(mirror, "two")] == [
        ("BH02084", "فديتها فدي")
    ]
    n = only(mirror, "narrow")
    assert exact(n) == (21, 25)
    assert exact([a for a in n if not a["earlier"]]) == (17, 19)
    assert exact(only(mirror, "cue")) == (109, 118)
    assert exact([x for x in only(mirror, "cue") if x["cue"] in ("نفسي", "نفسه")]) == (
        89,
        89,
    )
    assert files["controls"]["narrow"]["first"]["comparisons"]["short"]["p"] == 1 / 16
    assert [
        a["shared"]
        for a in files["mirror-centres"]
        if a["id"] == "BH00421" and a["fmt"] == "written"
    ] == ["17"]


def gates(files):
    q = bh("gate")
    g = only(q, "gate")
    assert exact(g, "model") == (371, 2261)
    assert all(r["model"] == (G if r["cue"] == "باب" else H) for r in g)
    assert exact(list(first(g)), "model") == (303, 1526)
    f = list(first(x for x in g if x["actual"] in (G, H)))
    assert exact(f, "model") == (336, 370)
    assert sum(x["actual"] == G for x in f) == 263
    plus = sum(x["actual"] == x["model"] == H for x in f)
    minus = sum(x["model"] == H and x["actual"] == G for x in f)
    assert (plus, minus) == (88, 15)
    tail = sum(comb(103, i) for i in range(88, 104)) / 2**103
    assert (
        abs(
            tail
            - files["gate-results"]["BH"]["gate_conditional"]["model"]["first"][
                "controls"
            ]["short"]["p"]
        )
        < 1e-24
    )
    assert Counter(a["actual"] for a in g if value(a["actual"]) == 888) == {
        H: 115,
        FRONT: 5,
    }
    assert exact(only(q, "speaker"), "add1") == (1, 170) and exact(
        only(q, "speaker"), "add400"
    ) == (0, 170)
    v = bh("middle")
    before = only(v, "before")
    assert exact(before) == (154, 376)
    assert Counter(a["actual"] for a in before if value(a["actual"]) == 888) == {
        H: 11,
        FRONT: 51,
    }
    assert exact(only(v, "god")) == (7, 11)
    assert exact(only(v, "speech"), "other") == (1, 94)
    p = list(rows("middle-pairs.csv.gz"))
    for scope, good, n in [("open", 18, 79), ("conditional", 19, 24)]:
        pairs = [r for r in p if r["scope"] == scope]
        assert len(pairs) == n
        assert sum((a["first_word"], a["second_word"]) == (G, H) for a in pairs) == good
        assert not any((a["first_word"], a["second_word"]) == (H, G) for a in pairs)
    assert any(
        r["first"] == "BH00616" and r["second"] == "BH05492" and r["delta"] == "400"
        for r in p
    )


def new(files):
    b = bh("bounty")
    z = only(b, "price")
    assert Counter((a["cue"], a["actual"]) for a in z) == {
        ("ان", FRONT): 54,
        ("قد", H): 16,
    }
    assert all(a["observed"] == "888" for a in z)
    assert exact(z) == (70, 70) and exact(list(first(z))) == (69, 69)
    assert sum(a["strict"] == "1" for a in z) == 0
    assert exact(list(first(a for a in only(b, "base") if a["kind"] == "both"))) == (
        1120,
        1211,
    )
    assert exact(list(first(only(b, "base")))) == (1757, 3294)
    assert exact(only(b, "gate")) == (23, 283)
    assert exact(only(b, "prep")) == (1, 20)
    assert exact(only(b, "next")) == (5, 113)
    pairs = list(rows("bounty-pairs.csv.gz"))
    assert Counter((a["same"], a["exact"]) for a in pairs) == {
        ("0", "0"): 84,
        ("0", "1"): 35,
        ("1", "0"): 13,
        ("1", "1"): 6,
    }
    t = only(b, "transfer")
    x = [a for a in t if a["gap"] == "2"]
    assert exact(x) == (173, 3954) and exact(list(first(x))) == (111, 2491)
    strict = [a for a in x if a["strict"] == "1"]
    assert exact(strict) == (0, 48) and len(list(first(strict))) == 46
    assert Counter(a["shift"] for a in strict) == {"400": 4, "-400": 7, "0": 37}
    assert all(
        a["observed"] != str(value(a["guess"]))
        for a in strict
        if a["shift"] != "0" and value(a["guess"])
    )
    single = [a for a in t if a["gap"] == "1" and a["strict"] == "1"]
    assert exact(single) == (1, 394)
    assert [
        (a["id"], a["source"], a["guess"]) for a in single if a["guess"] == a["actual"]
    ] == [("BH04512", "قدرت", "تقدر")]
    del b, t, x
    r = bh("reckon")
    a = only(r, "alif")
    u = only(r, "undo")
    assert exact(a) == (19, 11847) and exact(u) == (19, 12976)
    assert exact([x for x in a if x["shift"] == "400"]) == (0, 2846)
    assert exact([x for x in u if x["shift"] == "-400"]) == (0, 2298)
    direct = [x for x in a if x["kind"] == "direct"]
    assert exact(direct) == (0, 75)
    assert Counter(
        (x["x"], x["actual"]) for x in direct if x["shift"] and x["shift"] == x["delta"]
    ) == {("اريد", "تريد"): 14}
    s = [a for a in only(r, "ask") if a["kind"] == "simple"]
    assert exact(s) == (10, 1447) and exact(s, "alternative1") == (134, 1447)
    assert [
        (a["x"], a["actual"])
        for a in s
        if a["id"] == "BH05693" and a["guess"] == a["actual"]
    ] == [(FRONT, H)]
    assert Counter(x["actual"] for x in s if x["alternative1"] == x["actual"]) == {
        "كتبته": 75,
        "قدرته": 58,
        "كشفته": 1,
    }
    assert exact([x for x in only(r, "restore") if x["pronoun"] == "1"]) == (134, 325)
    two = only(r, "two")
    assert exact(two) == (3, 787) and exact(list(first(two))) == (2, 628)
    assert {x["id"] for x in two if x["actual"] == x["guess"]} == {
        "BH00030",
        "BH05137",
        "BH00684",
    }
    assert all(x["actual"] == "كتبت لهم" for x in two if x["actual"] == x["guess"])
    for group, n in [(s, 5), (a, 61), (u, 48), (two, 3)]:
        assert exact([x for x in group if x["strict"] == "1"]) == (0, n)


def main():
    if not __debug__:
        raise RuntimeError("Run without -O to enable all checks")
    files = {
        f.stem: json.loads(f.read_text(encoding="utf-8")) for f in ROOT.glob("*.json")
    }
    assert len(files) == 18
    arithmetic()
    original()
    suns(files)
    gates(files)
    new(files)
    for f in sorted(ROOT.glob("*.csv*")):
        if f.name not in READ:
            for _ in rows(f.name):
                pass
    assert len(READ) == 28
    print(
        f"Checks passed for {len(files)} JSON files and {sum(READ.values()):,} rows in {len(READ)} tables."
    )


if __name__ == "__main__":
    main()
