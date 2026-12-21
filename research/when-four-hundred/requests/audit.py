"""Verify the archived request and later-pronoun trials without source downloads."""

import csv
import gzip
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PRICES = dict(
    zip(
        "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ",
        [*range(1, 10), *range(10, 100, 10), *range(100, 1001, 100)],
        strict=True,
    )
)


def value(w):
    if w and set(w) <= PRICES.keys():
        return str(sum(PRICES[x] for x in w))
    return ""


def read(file):
    return json.loads((ROOT / file).read_text(encoding="utf8"))


def records(name):
    with gzip.open(ROOT / (name + ".csv.gz"), "rt", encoding="utf8", newline="") as f:
        yield from csv.DictReader(f)


def opened(series):
    positions = set()
    for q, a in zip(
        records(series + "-guesses"), records(series + "-answers"), strict=True
    ):
        assert None not in q and None not in a
        assert None not in q.values() and None not in a.values()
        assert "actual" not in q and all(a[k] == q[k] for k in a.keys() & q.keys())
        key = (q["id"], q["at"], q["test"], q.get("source"), q.get("width"))
        assert key not in positions
        positions.add(key)
        assert q["strict"] in ("0", "1") and q["unmarked"] in ("0", "1")
        if q["strict"] == "1":
            assert not q["earlier"] and q["unmarked"] == "1"
            if "para" in q:
                assert q["para"] == q["work"] == q["lookback"] == "0"
        if "expected" in a:
            assert a["expected"] == value(q["guess"]) and a["observed"] == value(
                a["actual"]
            )
            if q["donor"] and a["expected"]:
                assert int(a["expected"]) - int(value(q["donor"])) == int(q["change"])
        yield q | a


def unique(rows, k):
    d = {}
    for q in rows:
        d.setdefault(q[k], q)
    return list(d.values())


def verify_scores(rows, s):
    for pick, x in (
        ("all", rows),
        ("first", unique(rows, "id")),
        ("local", unique(rows, "mask")),
    ):
        t = s[pick]
        assert len(x) == t["n"] and len({r["id"] for r in x}) == t["works"]
        assert len({r["mask"] for r in x}) == t["masks"]
        hits = {j for j, r in enumerate(x) if r["guess"] == r["actual"]}
        assert len(hits) == t["exact"]
        prices = [r for r in x if r["observed"] and r["expected"]]
        if "equal" in t:
            assert len(prices) == t["comparable"]
            assert sum(r["observed"] == r["expected"] for r in prices) == t["equal"]
        if "either" in t:
            assert sum(r["actual"] in (r["short"], r["long"]) for r in x) == t["either"]
        for c, stats in t["control"].items():
            ref = {j for j, r in enumerate(x) if r[c] == r["actual"]}
            good, bad = len(hits - ref), len(ref - hits)
            assert (len(ref), good, bad, len(hits & ref)) == tuple(
                stats[p] for p in ("hits", "wins", "losses", "together")
            )
            if good + bad <= 25:
                from math import comb

                n = good + bad
                assert (
                    stats["tail"] == sum(comb(n, i) for i in range(good, n + 1)) / 2**n
                )


def request_check():
    totals = read("asking-scores.json")
    meta = read("asking-sources.json")
    assert meta["sizes"] == dict(BB=651, BH=4214, testing=7281, forecast_works=2932)
    data = list(opened("asking"))
    assert len(data) == 18456
    assert not {r["id"] for r in data}.intersection(meta["excluded"])
    prior = set()
    parts = defaultdict(list)
    for r in data:
        label = r["test"]
        prior.update((r["id"], p) for p in r["at"].split())
        if label == "initial":
            assert r["guess"] == ("ت" if r["frame"] == "direct" else "ي")
            assert r["guess"] == r["ordinary"]
        if r["change"]:
            if label == "step":
                sign = {"direct": "400", "indirect": "10", "bare": "-400"}[r["frame"]]
                assert sign == r["change"]
                if sign == "10":
                    label = "ten"
            else:
                assert r["change"] in ("390", "-390")
                assert r["guess"][1:] == r["donor"][1:]
        if r["tail"] == "بمفتاح":
            parts["key_" + label + "_" + r["source"]].append(r)
        if label in ("word", "initial", "three"):
            if int(r["distance"]) == 1 + (r["frame"] == "indirect"):
                parts[label + "_adjacent_" + r["frame"]].append(r)
        else:
            label += "_" + r["source"] + r["width"]
        for test in ["full", "unmarked", "strict"]:
            if test == "full" or r[test] == "1":
                parts[label + "_" + test].append(r)
                parts[label + "_" + test + "_" + r["frame"]].append(r)
    assert parts.keys() == totals.keys()
    for key, rows in parts.items():
        verify_scores(rows, totals[key])
    for key, n, hit, control in [
        ("initial_strict", 22, 19, 19),
        ("initial_full", 2941, 2685, 2685),
        ("word_full", 2941, 1, 568),
        ("three_full", 2941, 0, 106),
        ("word_strict", 22, 0, 5),
        ("step_BB2_full", 78, 1, 45),
        ("step_BH1_unmarked", 30, 0, 8),
        ("change_BH2_strict", 3, 0, 3),
    ]:
        t = totals[key]["all"]
        assert (t["n"], t["exact"], t["control"]["ordinary"]["hits"]) == (
            n,
            hit,
            control,
        )
    assert all(r["unmarked"] == "0" for r in parts["step_BB2_full"])
    assert [
        (r["id"], r["at"], r["donor"], r["actual"])
        for r in parts["step_BB2_full"]
        if r["actual"] == r["guess"]
    ] == [("BH00623", "10.135", "تسمع", "سمع")]
    wrong = [
        r
        for r in parts["word_full"]
        if r["actual"][0] != ("ت" if r["frame"] == "direct" else "ي")
    ]
    assert len(wrong) == 256 and sum(r["actual"] == "لا" for r in wrong) == 250
    return prior, {
        (r["id"], r["at"], r["actual"]) for r in wrong if r["actual"] != "لا"
    }


def pair_check(prior):
    totals = read("pair-scores.json")
    meta = read("pair-sources.json")
    assert meta["sizes"] == dict(BB=651, BH=4214, LOO=7237)
    rows = list(opened("pair"))
    assert len(rows) == 49029
    assert not {q["id"] for q in rows}.intersection(meta["later"])
    parts = defaultdict(list)
    for q in rows:
        assert q["id"] != q["example"].split(".")[0]
        if q["unmarked"] == "1":
            assert (q["id"], q["at"]) not in prior
        if q["test"] in ("qad", "specific"):
            assert q["left"] == "قد"
        assert (
            len(q["short"]) == 3
            and q["long"] == q["short"] + "ت"
            and q["front"] == "ت" + q["short"]
        )
        add = q["side"] == "ك"
        assert q["side"] == q["tail"][-1] and q["side"] in ("ه", "ك")
        assert q["change"] == ("400" if add else "-400")
        assert q["guess"] == q["long" if add else "short"]
        assert q["donor"] == q["short" if add else "long"]
        for t in ["full", "unmarked", "strict"]:
            if t == "full" or q[t] == "1":
                name = "_".join([q["test"], q["source"], t])
                parts[name].append(q)
                parts[name + "_" + q["change"]].append(q)
    assert parts.keys() == totals["words"].keys()
    for key, r in parts.items():
        verify_scores(r, totals["words"][key])
    assert (len(parts["qad_BB_full"]), len(parts["qad_BB_full_400"])) == (14, 10)
    assert all(
        q["actual"] != q["guess"] and q["unmarked"] == "0" for q in parts["qad_BB_full"]
    )
    assert not any(q["actual"] == q["guess"] for q in parts["same_BB_strict"])
    assert {
        (q["id"], q["actual"])
        for q in parts["any_BB_strict"]
        if q["actual"] == q["guess"]
    } == {
        ("BH02587", "كانت"),
        ("BH07700", "كانت"),
        ("BH09941", "نزل"),
        ("BH07309", "نزل"),
    }
    joined = {
        (q["id"], q["actual"], q["example"].split(".")[0])
        for q in parts["qad_LOO_full"]
        if q["actual"] == q["guess"]
    }
    assert joined == {("BH00487", "خلق", "BH08635"), ("BH08635", "خلقت", "BH00487")}
    assert len(parts["any_BB_strict"]) == 101 and len(parts["same_BB_strict"]) == 3
    key = list(opened("key"))
    assert len(key) == 52
    for group, s in totals["key"].items():
        t, c, *restrict = group.split("_")
        r = [
            p
            for p in key
            if p["test"] == t
            and p["category"] == c
            and (not restrict or p["unmarked"] == "1")
        ]
        for pick, x in (("all", r), ("first", unique(r, "id"))):
            a = {i for i, p in enumerate(x) if p["actual"] == p["guess"]}
            b = {i for i, p in enumerate(x) if p["actual_name"] == p["name"]}
            e = {i for i, p in enumerate(x) if p["actual_end"] == p["end"]}
            assert s[pick] == dict(
                n=len(x),
                works=len({q["id"] for q in x}),
                verb=len(a),
                name=len(b) if t == "context" else None,
                end=len(e),
                joint=len(a & b & e),
            )


def controls_check(errors):
    d = read("controls.json")
    assert errors == {(p["id"], p["at"], p["first"]) for p in d["exceptions"]}
    for group, sets in d["counts"].items():
        a = sets["all"]
        assert Counter(a) == Counter(sets["direct"]) + Counter(sets["indirect"])
        assert a["literal"] + a["correct_after_negation"] == a["corrected"] <= a["n"]
        assert a["correct_after_negation"] + a["la_ilaha"] <= a["negated"]
        assert a["la_ilaha_illa"] <= a["la_ilaha"]
    assert d["counts"]["BB"]["all"]["la_ilaha_illa"] == 24
    assert d["counts"]["request_trial"]["all"]["corrected"] == 2935
    assert len(d["gaps"]["BB"]) == 11 and not d["gaps"]["BH"]
    assert [
        (p["tokens"], p["without_short"])
        for p in d["gaps"]["BB"]
        if p["paragraphs"] == 50
    ] == [(1484, 46), (3380, 40)]
    assert sum(s["tokens"] for s in d["sizes"].values()) > 31000000


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    prior, exceptions = request_check()
    pair_check(prior)
    controls_check(exceptions)
    print(
        "Request and pronoun audits passed. 11 files, 135,074 table rows, including both sides of 67,537 forecasts."
    )
