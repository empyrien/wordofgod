"""Independent standard-library checks on all supplementary tables and main counts."""

from collections import Counter, defaultdict
import csv
import gzip
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ABJAD = dict(
    zip(
        "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ",
        [*range(1, 10), *range(10, 100, 10), *range(100, 1001, 100)],
        strict=True,
    )
)
TYPES = {
    "ان": 1,
    "قد": 2,
    "الذي": 0,
    "بان": 1,
    "وان": 1,
    "فقد": 2,
    "وقد": 2,
    "والذي": 0,
    "فالذي": 0,
}
PLAIN = {"ان", "قد", "الذي"}


def val(w):
    if w and all(s in ABJAD for s in w):
        return sum(ABJAD[s] for s in w)
    return None


def forms(w):
    return (w, "ت" + w, w + "ت")


def table(name):
    with (gzip.open if name.endswith(".gz") else open)(
        HERE / name, "rt", encoding="utf-8", newline=""
    ) as stream:
        q = list(csv.DictReader(stream))
    assert all(None not in row and None not in row.values() for row in q)
    return q


def first(rows):
    kept = {}
    for r in rows:
        kept.setdefault(r["id"], r)
    return list(kept.values())


def forecasts(data, js):
    rows = []
    sizes = js["joined-sources"]["sizes"]
    excluded = set(js["joined-sources"]["exclude"])
    for a, b in zip(
        data["joined-guesses.csv.gz"], data["joined-answers.csv.gz"], strict=True
    ):
        assert all(a[k] == b[k] for k in ("id", "at", "source", "gap"))
        r = a | b
        assert not {"observed", "actual"}.intersection(a)
        assert r["id"] not in excluded and r["group"] == "unlisted"
        assert r["cue"] not in PLAIN
        assert len(r["following"].split()) == int(r["gap"])
        r["front"], r["end"] = forms(r["base"])[1:]
        assert r["guess"] == forms(r["base"])[TYPES[r["cue"]]]
        assert r["guess"] != r["donor"] and r["donor"] in forms(r["base"])
        assert int(r["expected"]) == val(r["guess"])
        assert int(r["change"]) == val(r["guess"]) - val(r["donor"]) in (-400, 0, 400)
        assert str(val(r["actual"]) or "") == r["observed"]
        if r["strict"] == "1":
            assert r["unmarked"] == "1" and r["library"] == "clear"
            assert not r["earlier"] and all(
                r[k] == "0" for k in ("para", "work", "prior_start", "lookback")
            )
        rows.append(r)
    assert len(rows) == 4037 and len(first(rows)) == sizes["forecast_works"] == 1534
    assert len({(r["id"], r["at"], r["source"], r["gap"]) for r in rows}) == len(rows)
    for key in ["BB2", "BB1", "BH2", "BH1"]:
        cells = [r for r in rows if r["source"] + r["gap"] == key]
        for label in ("full", "strict", "unmarked"):
            subset = [r for r in cells if label == "full" or r[label] == "1"]
            for sign in ("", "400", "-400", "0"):
                g = [r for r in subset if not sign or r["change"] == sign]
                idx = label + ("_sign" + sign if sign else "")
                if not g:
                    assert idx not in js["joined-results"][key]
                    continue
                for sample, grp in (("all", g), ("first", first(g))):
                    v = js["joined-results"][key][idx][sample]
                    assert (v["n"], v["works"], v["unique_masks"]) == (
                        len(grp),
                        len(first(grp)),
                        len({r["mask"] for r in grp}),
                    )
                    hits = sum(r["actual"] == r["guess"] for r in grp)
                    assert hits == v["exact"]
                    assert v["price"] == sum(
                        val(r["actual"]) == val(r["guess"]) for r in grp
                    )
                    assert v["unpriced"] == sum(val(r["actual"]) is None for r in grp)
                    for k, c in v["control"].items():
                        assert c["hits"] == sum(r[k] == r["actual"] for r in grp)
                        assert c["together"] == sum(
                            r[k] == r["actual"] == r["guess"] for r in grp
                        )
                        assert (
                            c["wins"] == hits - c["together"]
                            and c["losses"] == c["hits"] - c["together"]
                        )
    same = defaultdict(list)
    for r in rows:
        if r["gap"] == "2":
            same[r["id"], r["at"]].append(r)
    pairs = [
        a[0] for a in same.values() if len(a) == 2 and a[0]["guess"] == a[1]["guess"]
    ]
    assert len(pairs) == 7 and len(first(pairs)) == 6
    assert [(r["id"], r["at"]) for r in pairs if r["actual"] == r["guess"]] == [
        ("BH09853", "2.50")
    ]
    for gap, n, hits in (("1", 446, 6), ("2", 13, 2)):
        chosen = [r for r in rows if r["expected"] == "888" and r["gap"] == gap]
        assert len(chosen) == n and all(r["source"] == "BH" for r in chosen)
        assert sum(r["actual"] == r["guess"] for r in chosen) == hits
    strict = [r for r in rows if r["strict"] == "1"]
    assert not any(
        r["actual"] == r["guess"] or r["expected"] == r["observed"] for r in strict
    )
    q = [r for r in strict if r["expected"] == "888"]
    assert len(q) == 15 and sum(bool(r["observed"]) for r in q) == 12
    assert Counter((r["cue"], r["following"]) for r in q) == {
        ("بان", "علي"): 14,
        ("وقد", "باسم"): 1,
    }
    assert {
        r["actual"] for r in strict if r["id"] == "BH04070" and r["at"] == "4.45"
    } == {"يقدر"}
    assert {
        r["id"]
        for r in rows
        if r["expected"] == "888" and r["unmarked"] == "1" and r["actual"] == r["guess"]
    } == {"BH09754"}


def prices(data, js):
    occ = data["occurrences.csv.gz"]
    costs = data["same-price.csv.gz"]
    bases = data["base-totals.csv"]
    assert len(occ) == 3574 and len(costs) == 56877 and len(bases) == 1980
    domain = {r["base"] for r in bases}
    count = Counter(map(val, domain))
    assert len(domain) == 55 and len(count) == 53
    assert sorted(v + 400 for v, n in count.items() if n > 1) == [413, 750]
    by = defaultdict(list)
    for r in costs:
        c = r["cue"]
        scope = "separate" if c in PLAIN else "joined"
        if not TYPES[c]:
            scope += "_base"
        p = int(r["total"])
        assert p == val(r["word"]) and (p - 400 if TYPES[c] else p) in count
        by[r["panel"], scope, p].append(r)

    def index(r):
        return (r["panel"], r["id"], r["at"], r["cue"], r["word"])

    assert all(val(r["word"]) == 888 for r in occ)
    assert Counter(index(r) for r in occ if TYPES.get(r["cue"])) == Counter(
        index(r) for r in costs if r["total"] == "888" and TYPES[r["cue"]]
    )
    getb = set()
    for a in bases:
        k, typ, w = a["panel"], a["test"], a["base"]
        v = val(w) + (0 if typ.endswith("_base") else 400)
        assert int(a["total"]) == v and int(a["bases"]) == count[val(w)]
        getb.add((k, typ, w))
        choices = forms(w)
        g = by[k, typ, v]
        counts = Counter(TYPES[r["cue"]] for r in g)
        assert tuple(counts[i] for i in range(3)) == tuple(
            int(a[key]) for key in ("bare", "front", "end")
        )
        options = choices[:1] if typ.endswith("_base") else choices[1:]
        assert sum(r["word"] in options for r in g) == int(a["eligible"])
        assert len({r["word"] for r in g}) == int(a["distinct"])
        for rows, n, x in ((g, "n", "exact"), (first(g), "first", "first_exact")):
            assert len(rows) == int(a[n])
            assert sum(choices[TYPES[r["cue"]]] == r["word"] for r in rows) == int(a[x])
    assert len(getb) == len(bases)
    for k, u in js["values"].items():
        rows = [a for a in occ if a["panel"] == k]
        assert (len(rows), len({r["word"] for r in rows})) == (
            u["value"]["n"],
            u["value"]["distinct"],
        )
        for c, record in u["after"].items():
            assert record["n"] == sum(r["cue"] == c for r in rows)
    bh = [
        r
        for r in bases
        if r["panel"] == "BH"
        and r["test"] == "separate"
        and int(r["n"]) >= 10
        and int(r["front"])
        and int(r["end"])
    ]
    assert len(bh) == 45 and {r["base"] for r in bh if r["n"] == r["exact"]} == {
        "فتح",
        "حفظ",
    }
    assert [r["word"] for r in by["BH", "joined", 888] if r["word"] != "تفتح"] == [
        "زخارف"
    ]
    assert Counter(a["word"] for a in by["BH", "separate", 888]) == {
        "تفتح": 54,
        "فتحت": 16,
    }
    assert val("زخارف") == val("تفتح") == val("فتحت") == 888
    assert val("فتح") == 488 and val("حفظ") == 988


def numbers(data, js):
    [hit] = data["number-hits.csv"]
    assert [hit[k] for k in ("id", "paragraph", "number", "kind", "opening")] == [
        "BB00005",
        "1435",
        "888",
        "digits",
        "0",
    ]
    alln = js["numbers"]
    assert alln["BB_paragraphs"] + alln["BH_paragraphs"] == 107163
    assert sum(n for k, n in alln.items() if "_400_" in k) == 13
    assert sum(n for k, n in alln.items() if "_888_" in k) == 1
    assert not any("_488_" in k for k in alln)
    # Table in reading order, verified against printed p. 410.
    d = (4, 40, 44, 400, 404, 440, 444)
    h = (8, 80, 88, 800, 808, 880, 888)
    assert all(b == 2 * a for a, b in zip(d, h, strict=True))
    assert [d[i + 4] - d[i] for i in range(3)] == [400] * 3
    assert [h[i + 4] - h[i] for i in range(3)] == [800] * 3
    assert h[2] + 400 == val("فتح") and val("فتح") not in d + h


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O")
    js = {
        f.stem: json.loads(f.read_text(encoding="utf-8")) for f in HERE.glob("*.json")
    }
    data = {
        f.name: table(f.name) for f in HERE.iterdir() if f.suffix in {".csv", ".gz"}
    }
    assert len(data) == 6 and len(js) == 4
    forecasts(data, js)
    prices(data, js)
    numbers(data, js)
    print(
        sum(len(t) for t in data.values()),
        "data rows across 6 tables and 4 JSON files verified",
    )
