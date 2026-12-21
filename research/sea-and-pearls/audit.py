"""Check the published tables without source downloads or project imports."""

from collections import Counter, defaultdict
import csv
from fractions import Fraction
import json
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parent
A, T = "البيان", "التبيان"
B, U = {"بيان", A}, {"تبيان", T}


def read(table):
    with (ROOT / (table + ".csv")).open(encoding="utf8") as f:
        return list(csv.DictReader(f, strict=True))


def matched(rows):
    # Reassign the right-hand endings inside each cell. Count all arrangements
    # as integers and normalize only once, after combining the cells.
    groups = defaultdict(list)
    for r in rows:
        assert r["left"].endswith("ان") and r["right"].endswith("ان")
        assert int(r["before"]) + int(r["after"]) <= 10
        assert int(r["art_left"]) == r["left"].startswith("ال")
        assert int(r["art_right"]) == r["right"].startswith("ال")
        groups[
            r["before"], r["after"], r["art_left"], r["art_right"], r["join"]
        ].append(r)
    dist = Counter({0: 1})
    arrangements = 1
    for g in groups.values():
        n = len(g)
        a = sum(r["left"] in B for r in g)
        b = sum(r["right"] in U for r in g)
        arrangements *= comb(n, b)
        mix = Counter()
        for k in range(min(a, b) + 1):
            ways = comb(a, k) * comb(n - a, b - k)
            for h, t in dist.items():
                mix[h + k] += ways * t
        dist = mix
    assert sum(dist.values()) == arrangements
    return (
        Fraction(sum(h * t for h, t in dist.items()), arrangements),
        Fraction(sum(t for h, t in dist.items() if h >= 7), arrangements),
    )


def run():
    js = {p.stem: json.loads(p.read_text(encoding="utf8")) for p in ROOT.glob("*.json")}
    for f in ROOT.glob("*.csv"):
        with f.open(encoding="utf8") as stream:
            rows = csv.reader(stream, strict=True)
            head = next(rows)
            assert len(set(head)) == len(head) and all(head), f
            assert all(len(r) == len(head) for r in rows), f

    def bh(name):
        return [r for r in read(name) if r["panel"] == "BH"]

    # Deliberately explicit second transcription of the values needed here.
    values = {
        "ا": 1,
        "ب": 2,
        "ي": 10,
        "ن": 50,
        "ل": 30,
        "ش": 300,
        "م": 40,
        "س": 60,
        "ت": 400,
    }

    def amount(s):
        return sum(values[c] for c in s)

    assert [amount(x) for x in (A, T, "بيان", "تبيان", "شمس", "ت")] == [
        94,
        494,
        63,
        463,
        400,
        400,
    ]
    assert amount(T) - amount(A) == amount("شمس") == amount("ت")
    assert any(
        r["id"] == "BB00047" and r["paragraph"] == "14" and r["kind"] == "letter"
        for r in read("references")
    )

    types = [r for r in bh("sun-types") if r["spacing"] == "separate"]
    five = [r for r in types if r["length"] == "5"]
    assert len(five) == 1581
    countable = [r for r in five if all(r[x] for x in ("av", "bv", "mv"))]
    assert len(countable) == 981 and sum(r["mirror"] == "1" for r in five) == 2
    hits = [r for r in countable if abs(int(r["av"]) - int(r["bv"])) == int(r["mv"])]
    assert len(hits) == 2 and {r["x"] for r in hits} == {"الحكمة", "الذكر"}
    assert all((r["a"], r["m"], r["b"]) == (A, "شمس", T) for r in hits)
    (mirror,) = [r for r in types if r["length"] == "7" and r["mirror"] == "1"]
    assert (mirror["earlier"], mirror["first"], mirror["last"]) == (
        "عن افق",
        "BH09507:2.66",
        "BH00948:17.34",
    )
    assert js["sun"]["surveys"]["BH_separate_7"]["types"] == 1857

    w = [r for r in bh("wisdom") if r["selected"] == "1"]
    assert len(w) == len({r["id"] for r in w}) == 538
    assert all(r["forecast"] == (T if r["earlier"] == A else A) for r in w)
    c = [r for r in w if r["earlier"] == A]
    assert len(c) == len({r["context"] for r in c}) == 10
    assert len({r["frame"] for r in c}) == 7
    assert [r["id"] for r in c if r["value"] != T] == ["BH00585"]
    assert Counter(r["value"] for r in c) == {T: 9, "العرفان": 1}
    assert sum(r["value"] == r["forecast"] for r in w) == 396
    assert sum(r["value"] == A for r in w) == 387

    rh = [r for r in bh("rhyme-sites") if r["marker"] == "شمس" and r["first"] == "1"]
    assert len(rh) == len({r["id"] for r in rh}) == 77
    assert sum(r["left"] in B and r["right"] in U for r in rh) == 7
    assert matched(rh) == (Fraction(157, 24), Fraction(593, 1152))
    assert js["rhyme"]["BH_شمس_add"]["first"]["exact_tail"] == "593/1152"

    sites = bh("address")
    assert len(sites) == len(bh("echo-pairs")) == 152
    for solar, total, calls, wins in [(1, 8, 1, 0), (0, 134, 8, 2)]:
        group = {}
        for r in sites:
            if r["id"] not in {"BH09507", "BH00948"} and (not solar or r["sun"] == "1"):
                group.setdefault(r["id"], r)
        picked = [r for r in group.values() if r["short_call"]]
        assert (
            len(group),
            len(picked),
            sum(r["mode"] == r["short_call"] for r in picked),
        ) == (total, calls, wins)
        assert all(r["mode"] == "add" for r in picked)

    dates = {
        (r["left"], r["right"]): (r["first_month"], r["second_month"])
        for r in read("other-pairs")
    }
    same = [a == b for a, b in dates.values() if a and b and a[:4] == b[:4]]
    assert (len(dates), len(same), sum(same)) == (12843, 235, 34)
    stars = Counter((r["x"], r["y"]) for r in bh("stars") if r["focal"] == "1")
    names = [A, "العرفان", "البرهان"]
    assert [[stars[x, y] for y in names] for x in names] == [
        [0, 3, 1],
        [2, 0, 2],
        [1, 1, 0],
    ]
    assert not js["editions"]["focus_changes"] and not js["editions"]["dates_changed"]
    print(
        "Verified the sun pair, wisdom predictions, exact rhyme distribution, address, dates, stars and revisions."
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    run()
