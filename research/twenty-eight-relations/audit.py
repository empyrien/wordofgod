"""Check committed results using standard Python, without source texts or internet."""

from collections import Counter
import csv
from decimal import Decimal
import gzip
from itertools import combinations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ABC = dict(
    zip(
        "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ",
        [i * b for b in (1, 10, 100) for i in range(1, 10)] + [1000],
        strict=True,
    )
)


def total(s):
    return sum(ABC[c] for c in s)


def obj(k):
    return json.loads((ROOT / (k + ".json")).read_bytes())


def rows(k):
    with (gzip.open if k.endswith(".gz") else open)(ROOT / k, "rt", encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f)


def structure():
    tallies = Counter()
    for path in ROOT.iterdir():
        if path.suffix == ".json":
            json.loads(path.read_bytes())
            tallies["json"] += 1
        elif path.suffix in {".gz", ".csv"}:
            with (gzip.open if path.suffix == ".gz" else open)(
                path, "rt", encoding="utf8", newline=""
            ) as f:
                data = csv.reader(f)
                header = next(data)
                assert len(header) == len(set(header)), (path, header)
                for n, row in enumerate(data, 2):
                    assert len(row) == len(header), (path, n, len(row), len(header))
                    tallies["rows"] += 1
                tallies["tables"] += 1
    return tallies


def numbers():
    assert [total(w) for w in ("يد", "وجه", "جواد", "وهاب")] == [14] * 4
    assert total("يد") + total("ه") == 19
    assert total("علي") == 110 and total("محمد") == 92
    assert total("محمدعلي") == total("عليمحمد") == 202
    assert total("الاول") == 4 * total("بهي") == 68
    assert total("الاول") + total("الاخر") == 900
    assert 4 * total("قدوس") == 680 and total("مستغفر") == 1780
    assert list(map(total, "معزي")) == [40, 70, 7, 10]
    pen = []
    for r in rows("pen-operations.csv"):
        assert int(r["input"]) * int(r["place"]) == int(r["value"]) == total(r["actual"])
        assert r["guess"] == r["actual"]
        pen.append(r["actual"])
    assert len(pen) == 22 and "".join(pen) == obj("pen")["actual"]
    for r in rows("runs.csv"):
        ranks = list(map(int, r["ranks"].split()))
        diff = 1 if r["direction"] == "D" else -1
        assert all(b - a == diff for a, b in zip(ranks, ranks[1:]))
        assert len(ranks) == len(r["positions"].split()) == int(r["length"])
        if r["source"].startswith("BH"):
            assert len(ranks) < 4
    assert Counter(r["fits"] for r in rows("gate-heads.csv")) == {"1": 139, "0": 8}


def exchanges():
    for r in rows("two-exchanges.csv"):
        s = r["order"]
        assert len(s) == len(r["positions"].split()) == 8
        assert s[:4] == s[3::-1] and s[4:] == s[:3:-1]
        assert set(s) == set("1234")
        mates = dict(zip(s[::2], s[1::2]))
        assert "".join(mates[v] for v in "1234") == r["operation"]
    follow = obj("last-actions")["counts"]
    for p in ["BB", "BH"]:
        for a in ["agent", "verb"]:
            cases = [
                r
                for r in rows("last-actions.csv.gz")
                if r["panel"] == p
                and r["actions"] == a
                and r["titles"] == "strict"
                and r["limit"] == "150"
                and r["method"] == "first"
                and r["closest"] == "1"
                and r["full"] == "1"
            ]
            data = follow[f"{p}_strict_{a}_150_first"]
            assert len(cases) == data["full"]
            assert sum(r["predict"] == r["actual"] for r in cases) == data["hit"]
            assert sum(r["actual"] == "1234" for r in cases) == data["base"]
    opp = [r for r in rows("opponent-terms.csv") if r["panel"] == "BH" and r["negative_links"] == "2"]
    assert {r["id"]: r["order"] for r in opp} == {"BH00283": "OIH", "BH00459": "HIO"}
    for test, d in obj("opponent-slots").items():
        cases = [r for r in rows("opponent-forecasts.csv") if r["test"] == test]
        assert len(cases) == d["attempted"]
        assert sum(r["expected"] == r["observed"] for r in cases) == d["correct"]
    for p in ("BB", "BH"):
        cases = [
            r
            for r in rows("office-names.csv")
            if r["panel"] == p and r["mode"] == "next" and r["example"] == "0"
        ]
        stat = obj("offices")[p]["scores"]["next150"]
        assert len(cases) == stat["n"]
        assert sum(r["forecast"] == r["actual"] for r in cases) == stat["hits"]
        assert Counter(r["actual"] for r in cases) == stat["baseline"]


def names():
    traditional = "MAFHSAMJUAMAHM"
    first = [i for i, t in enumerate(traditional) if traditional.index(t) == i]
    later = [i for i in range(14) if i not in first]
    order = {"FR": first + later, "RF": later + first}
    full = "".join(traditional[i] for i in order["FR"])
    assert full == "MAFHSJUAMAMAHM" == obj("people")["targets"]["split"]
    (short,) = [
        r
        for r in rows("seven-hits.csv")
        if r["target"] == "split" and r["id"] == "BB00014" and r["kind"] == "missing"
    ]
    assert [i + 1 for i in range(len(full)) if full[:i] + full[i + 1 :] == short["order"]] == [12]
    assert full[11] == "A" and short["edit"] == "12A" and later[4] == 11
    seen = set()
    for r in rows("seen-orders.csv"):
        if r["order"] in order and r["mode"] in ("main", "join_only_affected_works"):
            assert r["seq"] == "".join(traditional[i] for i in order[r["order"]])
            seen.add((r["id"], r["order"]))
    assert seen == {("BB00047", "FR"), ("BB00657", "RF")}
    for r in rows("seams-exact.csv"):
        terms = r["tokens"].split()
        assert [terms.index(t) for t in terms] == [traditional.index(t) for t in traditional]
    assert not any(rows("stable-cross.csv.gz"))
    return order


def language(order):
    first = {}
    for r in rows("stable-text.csv.gz"):
        if r["rule"] != "fixed":
            continue
        w = r["original"].split()
        assert len(w) == 14
        assert [w[i] for i in order[r["direction"]]] == r["result"].split()
        if r["panel"] == "BH" and r["mode"] == "main":
            first.setdefault((r["id"], r["direction"]), r)
    stats = obj("stable")["results"]["BH_main_fixed"]
    assert len(first) == stats["first"]["n"] == 105
    for k in ("raw", "opposite", "reverse", "null_mean"):
        item = "beat_" + ("shuffle_mean" if k == "null_mean" else k)
        assert sum(float(r["predicted"]) > float(r[k]) for r in first.values()) == stats["first"][item]
    # Exact one-sided permutation test on recorded scores. At fixed group
    # sizes a larger difference of means is equivalent to a smaller RF sum.
    units = {
        k: int(Decimal(r["score_FR_less_RF"]) * 10**9)
        for k, r in first.items()
        if (k[0], k[1][::-1]) not in first
    }
    rf = [val for (_, tag), val in units.items() if tag == "RF"]
    assert [len(units) - len(rf), len(rf)] == stats["test_n"] == [94, 3]
    obs = sum(rf)
    good = n = 0
    for take in combinations(units.values(), len(rf)):
        n += 1
        good += sum(take) <= obs
    assert n == 147440
    print(f"Exact direction tail on stored scores = {good}/{n} = {good / n:.7f}")
    by_record = {}
    support = []
    used = set()
    for r in rows("seams.csv.gz"):
        orig = r["original"].split()
        new = r["moved"].split()
        a, b = r["before"].split(), r["after"].split()
        assert [orig[i] for i in order[r["direction"]]] == new

        def pairs(mid):
            line = a + mid + b
            return Counter(zip(line, line[1:]))

        edits = pairs(new) - pairs(orig)
        assert sum(edits.values()) == int(r["edits"])
        assert Counter("~".join(p) for p in edits.elements()) == Counter(
            e.split("=")[0] for e in r["changed"].split()
        )
        assert sum(q.endswith("=0") for q in r["changed"].split()) == int(r["unsupported"])
        key = r["id"], r["direction"]
        if r["panel"] == "BH" and r["mode"] == "main":
            by_record.setdefault(key, r)
        for s in ("any", "tight"):
            if s == "tight" and r["tight"] != "1":
                continue
            k = (*key, r["mode"], s)
            if k in used:
                continue
            used.add(k)
            if (
                edits
                and float(r["gain"]) > 0
                and float(r["over_other"]) > 0
                and r["unsupported"] == "0"
            ):
                support.append((s, r["id"], r["mode"], r["first"], r["moved"]))
    assert Counter(support) == Counter(
        [
            (r["selection"], r["id"], r["mode"], r["first"], r["moved"])
            for r in rows("seams-supported.csv")
        ]
    )
    assert by_record.keys() == first.keys()
    assert all(r["moved"] == first[k]["result"] for k, r in by_record.items())
    d = obj("seams")["BH_main_any"]
    assert sum(float(r["planted"]) > 0 for r in by_record.values()) == d["planted"] == 80
    assert sum(float(r["gain"]) > 0 for r in by_record.values()) == d["gain"] == 11
    assert (
        sum(float(r["gain"]) > 0 and r["following"] == "7" for r in by_record.values())
        == d["gain7"]
        == 9
    )


def date_orders():
    strict = obj("return-dates")
    assert all(len(hit) == 1 for hit in strict["parallels"].values()) and len(strict["parallels"]) == 7
    assert {x["paragraph"] for x in strict["cases"]} == {7, 2337, 6491}
    for x in strict["cases"]:
        values = [n for i, n, w in x["number_positions"]]
        assert sorted(values) == [9, 60, 80]
        assert values == x["tests"]["any"][0]["actual"]
        assert (len(x["year_positions"]) == 3) == bool(x["tests"]["year"])
    (other,) = [r for r in strict["cases"] if not r["previous"]]
    assert other["paragraph"] == 2337 and not other["tests"]["any"][0]["correct"]
    boundary = obj("date-boundaries")
    assert len(boundary["windows"]) == 8 and len(boundary["pairs"]) == 27
    same = [r for r in boundary["matches"] if r[3] == "BH02033"]
    assert sum(r[-1] for r in same) == 417
    assert all(r[2] - r[1] + 1 == r[-1] for r in same)
    assert len({n for r in same for n in range(r[1], r[2] + 1)}) == 417
    assert {r["key"] for r in boundary["windows"]} == {
        "BB00047",
        "BH00097",
        "BH00227",
        "BH02033",
        "AB00324",
        "additional-tablets-bahaullah",
    }
    assert total("سطر") - total("سر") == 9 and total("ستر") - total("سر") == 400


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use ordinary Python without -O.")
    print(dict(structure()))
    numbers()
    exchanges()
    date_orders()
    language(names())
    print("Passed numerical, order, context and forecast checks.")
