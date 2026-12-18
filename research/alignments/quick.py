"""Audit the main counts without downloading texts or installing packages."""

from collections import defaultdict, Counter
from itertools import combinations
from math import comb
from pathlib import Path
import csv
import json

import blinds

ROOT = Path(__file__).resolve().parent / "results"
ABJAD = {
    c: (i % 9 + 1) * 10 ** (i // 9)
    for i, c in enumerate("ابجدهوزحطيكلمنسعفصقرشتثخذضظغ")
}


def read(name):
    return json.loads((ROOT / name).read_bytes())


def rows(name):
    with (ROOT / name).open(encoding="utf8") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def marks():
    g = blinds.score()
    assert json.loads(json.dumps(g)) == read("marks.json")
    # Exhaust the fixed-point distribution on a tiny example.
    from itertools import permutations

    for n in range(1, 8):
        same = Counter(
            sum(i == j for i, j in enumerate(p)) for p in permutations(range(n))
        )
        for j in range(n + 1):
            assert blinds.tail(j, n) * sum(same.values()) == sum(
                v for k, v in same.items() if k >= j
            )
    data = read("placements.json")
    assert [s["sector"] for s in data["sectors"]] == list(range(1, 20))
    tracks = {}
    for key in ("cambridge", "transcription"):
        tracks[key] = [
            "".join(s) for s in zip(*(r[key] for r in data["sectors"])) if all(s)
        ]
    assert tracks["cambridge"] == [
        s.replace(" ", "")
        for s in ["بسم الله الرحمن الرحيم", "فرد حي قيوم حكم عدل قدوس"]
    ]
    assert tracks["transcription"] == [
        s.replace(" ", "")
        for s in [
            "بسم الله الاقدس الاعلي",
            "واحد احد فرد وتر صمد علي",
            "اهدنا الصراط المستقيم",
        ]
    ]
    names = [s[1] for s in tracks.values()]
    assert all(a != b for a, b in zip(*names))
    assert "فرد" in names[0] and "فرد" in names[1]
    for which, source in zip(["seven", "eight"], tracks.values()):
        sums = [ABJAD[a] + ABJAD[b] for a, b in zip(*source[:2])]
        assert read("addresses.json")["tracks"][which] == sums
        print(which, "bands,", len(set(sums)), "distinct sums")
    for key, reader in g.items():
        assert reader["correct"] == sum(a == b for a, b in reader["recovered"])
        order = dict(reader["recovered"])
        assert set(order) == set(order.values()) == set(blinds.SECTORS)
        for i, t in enumerate(tracks["transcription"], 6):
            restored = "".join(t[order.get(j, j) - 1] for j in range(1, 20))
            assert restored == data["restoration"]["by_reader"][key][str(i)]["sequence"]
        print(key, reader["correct"], "/ 15 positions")
    x, y = [
        s.replace(" ", "") for s in ("اهدنا الصراط المستقيم", "اكرمكم عند الله اتقاكم")
    ]
    assert [j + 1 for j, (a, b) in enumerate(zip(x, y)) if a == b] == [1, 10, 19]
    assert [sum(ABJAD[c] for c in w) for w in (x, y, "دعايحفظ")] == [1073] * 3


def sentences():
    data = rows("units.tsv")
    assert len(data) == 1703
    for group in "AB":
        sample = [u for u in data if u["panel"] == group and u["panel_rank"]]
        rank = list(map(int, (u["panel_rank"] for u in sample)))
        assert rank == list(range(1, len(sample) + 1))
        text = {tuple(u["reference"].split(".")): int(u["value"]) for u in sample}
        n = Counter(k[0] for k in text)
        opp = comb(len(sample), 2) - sum(map(lambda v: comb(v, 2), n.values()))
        buckets = defaultdict(list)
        for (name, _, _), x in text.items():
            buckets[x].append(name)
        count = [
            sum(len(set(q)) == m for b in buckets.values() for q in combinations(b, m))
            for m in (2, 3)
        ]
        expected = read("structures.json")["written"][group]
        assert opp == expected["opportunities"]["equal"]
        assert count == [expected["ordinary"][k] for k in ("equal", "triple")]
        print(
            group,
            len(sample),
            "sentences,",
            opp,
            "pairs,",
            *count,
            "equal pairs and triples",
        )
    votes = read("judgments.json")["items"]
    hits = Counter()
    for v in votes.values():
        a, b = v["judgments"]
        n = min(a[2], b[2]) - max(a[1], b[1]) + 1 if a[1] and b[1] else 0
        hits[v["role"]] += int(n >= 6)
    assert len(votes) == 72 and +hits == Counter(intact=12, alternate=1)
    print("Common spans of six or more", dict(hits))


def overlaps():
    intervals = rows("parallels.tsv")
    actual = defaultdict(set)
    for row in intervals:
        for which in ("BB", "BH"):
            for n in range(int(row[which + "_p1"]), 1 + int(row[which + "_p2"])):
                actual[row[which], n].add(row["run"])
    observed = {
        (r["record"], int(r["paragraph"])): set(r["runs"].split(","))
        for r in rows("overlap.tsv")
    }
    assert actual == observed
    print(len(actual), "flagged paragraphs in", len(intervals), "alignment entries")


def title_checks(val, packed):
    """Verify the grid and numerical claims without the text cache."""
    from itertools import permutations

    orders = packed("six-orders")
    assert [r[4] for r in orders["BB"]["plain"]["triples"]] == ["213", "213"]
    assert [r[4] for r in orders["BH"]["plain"]["triples"]] == 7 * ["123"]
    assert (
        packed("nineteen-titles")["tables"]["BB"]["runs"]["stops"]["lengths"]["19"] == 3
    )
    long = "الاعلي الامنع الارفع الابدع الاظهر الاقدر الاعز الاجل الاجمل الابهي الاعلي".split()
    original = read("greatest.json")
    seven = original["titles"]["7"]
    six = original["titles"]["quoted"]
    assert seven[:1] + seven[2:] == six
    assert [val(w[2:]) for w in seven] == original["values"]["7"]
    assert sum(map(val, seven)) == 1044 and sum(map(val, six)) == 852 == 6 * val(
        six[-2]
    )
    chart = json.loads((ROOT.parents[1] / "last-gate/key.json").read_bytes())["chart"]
    counts = Counter(w for _, _, _, w, *_ in chart)
    lookup = {"ال" + w: (a, b) for a, b, n, w, *_ in chart if counts[w] == 1}
    assert len(lookup) == 349 and len(chart) == 361
    names = {v: k for k, v in lookup.items()}
    assert long[0] == long[-1] == six[-2]

    def touches(a, b):
        return sum(abs(q - p) for q, p in zip(lookup[a], lookup[b])) == 1

    def connected(seq):
        past = {seq[0]}
        while True:
            new = {v for v in seq if v not in past and any(touches(u, v) for u in past)}
            if not new:
                return len(past) == len(seq)
            past.update(new)

    def balanced(t):
        return sum(map(val, t)) in [len(t) * val(v) for v in t]

    tests = [seven[:i] + seven[i + 1 :] for i in range(7)]
    assert [t for t in tests if connected(t)] == [six]
    assert [t for t in tests if balanced(t)] == [six]
    # Independently enumerate every subset of the ten distinct names.
    options = [
        z
        for n in range(3, 11)
        for z in combinations(sorted(set(long)), n)
        if connected(z)
    ]
    assert [set(t) for t in options if balanced(t)] == [set(six)]
    assert max(map(len, options)) == 6
    ordered = [w for w in long[1:-1] if w in six]
    assert ordered == six[:4] + six[-1:]
    assert ordered[:-1] + [long[0]] + ordered[-1:] == six
    order_data = Counter(
        sum(touches(u, v) for u, v in zip(t, t[1:])) for t in permutations(six)
    )
    assert {str(k): v for k, v in order_data.items()} == packed("chart")["six"][
        "permutations"
    ]
    # Grow from the named anchor, using coordinates directly.
    cells = {frozenset([lookup[long[0]]])}
    for _ in range(5):
        cells = {
            z | {(a + dx, b + dy)}
            for z in cells
            for a, b in z
            for dx, dy in [(0, 1), (1, 0), (-1, 0), (0, -1)]
            if (a + dx, b + dy) in names and (a + dx, b + dy) not in z
        }
    found = [
        {names[u] for u in z}
        for z in cells
        if sum(val(names[u]) for u in z) == 6 * val(long[0])
    ]
    assert len(cells) == 658 and found == [set(six)]
    data = packed("repeat-titles")
    assert data["baselines"]["unique"]["anchor"]["total"] == len(cells)
    assert not any(t["counts"].get("anchors_pred", 0) for t in data["data"].values())
    seq = packed("title-order")
    assert seq["cover"]["any"]["choices"]["penult"]["sets"] == len(found)
    assert seq["cover"]["any"]["choices"]["penult"]["orders"] == 120
    assert seq["mean"]["old"]["BB BH"]["other"]["real"] == 4
    assert not any(
        row["counts"].get("prediction", 0)
        for author in packed("anchored-end")["transfers"].values()
        for key, row in author.items()
        if key.endswith("-test")
    )
    assert packed("omissions")["tests"]["bb_bh"]["unambiguous"]["n"] == 1225
    assert packed("title-place")["stop"]["interior"]["unambiguous"]["n"] == 1017
    assert packed("two-means")["collapsed"]["n"]["penult"] == 252
    assert len(packed("mean")["inventories"]["chart"]["modes"]["exact"]["hidden"]) == 6
    print(
        "Unique omission",
        seven[1],
        "and connected groups containing",
        long[0],
        len(cells),
        "with the required average",
        len(found),
    )


def later_checks():
    """Recompute small, transparent checks without the source corpora."""
    import gzip
    from tiles import order

    abc = {
        **ABJAD,
        "ة": 5,
        "ء": 1,
        "پ": 2,
        "چ": 3,
        "ژ": 7,
        "گ": 20,
        "ؤ": 6,
        "ئ": 10,
        "ٴ": 1,
    }

    def val(w):
        return sum(abc[ch] for ch in w if ch != " ")

    def packed(n):
        return json.loads(gzip.decompress((ROOT / (n + ".json.gz")).read_bytes()))

    # Recount the new tests from the archived positions and primitive calls.
    anywhere = packed("anywhere")
    assert sum(anywhere["eligible"].values()) == 2 * 6996 and not anywhere["cases"]
    group = packed("consistency")
    assert len(group["locations"]) == 2794 and not group["extensions"]["hits"]
    assert len(group["events"]) == 85 and not any(d["words"] for d in group["events"])
    common = packed("triples")
    tests = [
        v for k, v in common["experiments"].items() if k.startswith(("ar_", "fa_"))
    ]
    assert len(tests) == 8 and common["n"] == 11974
    assert sum(t["unrestricted"]["p"] < 0.05 for t in tests) == 7
    assert all(t["matched"]["p"] > 0.42 for t in tests)
    panel = read("divisions.json")["results"]
    assert sum(p["accepted"] for p in panel.values()) == 5
    assert all(p["group"] == "ordinary" for p in panel.values() if p["accepted"])
    assert len(panel) == len(packed("unseen")["packet"]) == 24

    def frame(x, y):
        lhs, rhs = x + "ا" + y + "اولله", "هوال" + x + "ال" + y
        assert Counter(lhs) == Counter(rhs)
        assert val(lhs) == val(rhs) == val(x + y) + 73
        return val(lhs)

    assert frame("جواد", "كريم") == 357
    pattern = packed("patterns")["directions"]["BB-BH"]["B"]["new"]
    assert len(pattern["found"]) == 15 and len(pattern["reverse"]) == 2
    for x, y in pattern["found"]:
        frame(x, y)
    usage = packed("usage")
    oriented = usage["pairs"]
    assert sum(q["same"] for q in oriented) == 14 and len(oriented) == 15
    # Recompute the full ordinary-usage tail by polynomial multiplication.
    probabilities = [1.0]
    for row in oriented:
        p, q = usage["exact"]["BB"]["counts"][" ".join(row["words"])]
        assert p > q
        chance = (p if row["same"] else q) / (p + q)
        probabilities = [
            a * (1 - chance) + b * chance
            for a, b in zip(probabilities + [0.0], [0.0] + probabilities)
        ]
    assert abs(sum(probabilities[14:]) - 0.8310041581772678) < 1e-10
    paths = packed("paths")["tests"]["new"]
    (chain,) = paths["paths"]
    assert len(chain) == len(set(chain)) == 6
    assert set(zip(chain, chain[1:])) == {tuple(r["pair"]) for r in paths["common"]}
    assert sum(r["unique"] for r in paths["withheld"].values()) == 4
    print(
        "Same 15 letters",
        group["count"],
        "cross-author pairs. Blind calls",
        5,
        len(panel),
    )

    triples = packed("alif")["sources"]["BH"]["test"]["short_hu"]["matches"]
    assert list(sorted(triples)) == ["بهي", "علي"]
    assert len(triples["بهي"]) == 1 and triples["بهي"][0][3] == "الابهي"
    join = packed("joined")
    events = join["sets"]["articles"]["tables"]
    src = events["BB"]["events"]["pair"]
    assert (len(src), sum(map(len, src.values()))) == (18, 93)
    close = [e for e in events["BB"]["connections"] if e[8] == 1]
    assert len(close) == 1 and close[0][:6] == ["BB00052", 11, 7, 10, "علي", "بهي"]
    filled = events["BH"]["events"]["slot1"]
    assert set(filled) == {"علي", "بهي"}
    for base, n in (("علي", 110), ("بهي", 17)):
        mid = base[0] + "ا" + base[1:]
        final = "ا" + base
        assert Counter(mid) == Counter(final) and val(base) == n and val(final) == n + 1
        assert all(v[3] == "ال" + mid for v in filled[base])
    plain = events["BH"]["events"]["pair"]
    assert (
        sum(len(plain[k]) for k in filled) == 733
        and sum(map(len, plain.values())) == 740
    )
    assert list(map(val, join["years"]["labels"])) == list(range(1, 20))

    def offsets(grps):
        diffs = [
            a - b
            for g in grps
            for block in g["blocks"]
            for a, b in zip(block["value"]["first"], block["value"]["second"])
        ]
        return diffs.count(93), len(diffs)

    assert offsets(join["continuation"]["comparisons"]) == (2, 380)
    assert offsets(packed("alternatives")["editions"]["scores"]) == (0, 228)
    print(
        "Short forms",
        len(src),
        "and completed forms",
        {k: len(v) for k, v in filled.items()},
    )
    title_checks(val, packed)

    v = packed("name-band")["versions"]
    assert (
        "".join(s[0] for s in v["names"])
        == "".join(s.removeprefix("ال")[0] for s in v["terms"])
        == v["all"]
    )
    assert val(v["all"]) == 800 and val(v["short"]) == 732 and val("حكم") == 68
    assert val("عظيم") == val("شيخ علي") == 1020
    assert val("شخعلي") == val("عظم") == 1010
    assert val("وتر") - val("د") == 602 and val("الوتر") - val("الدال") == 571
    assert val("هو") - val("و") == val("ه") == 5
    assert val("محمد") + 40 + 3 == val("فاطمة") == val("فطامه") == 135
    assert val("فاطم") == val("فطام") == 13 * 10
    r = packed("remainder")
    assert [w["word"] for w in r["seven"] if val(w["word"][:-1]) == 130] == ["فاطمة"]
    for group, n in zip(("BB", "BH", "AB"), (46, 27, 27)):
        w = r["lexicons"][group]["candidates"]
        assert set(w["h_last"]) == {
            item
            for item in w["sum"]
            if val(item[:-1]) == 130 and item.endswith(("ه", "ة"))
        }
        assert len(w["h_last"]) == n
    q = read("fifteen.json")["source"]
    assert Counter(q["question"].replace(" ", "")) == Counter(
        q["answer"].replace(" ", "")
    )
    assert (
        val(q["question"]) == val(q["answer"]) == 1154
        and val(q["answer"].split(" ", 1)[1]) == 698
    )
    print("Names, letter positions, word collisions and 15-letter inventory checked")

    def magic(a):
        lines = (
            [sum(a[4 * i : 4 * i + 4]) for i in range(4)]
            + [sum(a[i::4]) for i in range(4)]
            + [sum(a[::5]), sum(a[3:13:3])]
        )
        assert len(set(lines)) == 1 and len(set(a)) == 16
        return lines[0]

    inv = read("inverse.json")
    assert sum(inv["sets"].values()) == 18752 and len(inv["enlarged"]["sums"]) == 64
    scores = inv["enlarged"]["criteria"]
    grid = scores["entries"]["matrices"][0]
    assert all(b["matrices"] == [grid] for b in scores.values())
    assert magic(grid) == 2370 and sorted(grid) == list(range(585, 601))
    assert (
        val("بسم الله الرحمن الرحيم") + val(v["all"]) + val("اومن كان ميتا فاحييناه")
        == magic(grid)
        == val("الي ثمره اذا اثمر وينعه")
    )
    a = b = c = 0
    for name, record in json.loads(
        (ROOT.parent / "ankara-digits.json").read_text()
    ).items():
        for i, call in zip(order(name), record["primary"]):
            if i == 0:
                assert call == "600"
                continue
            expected = str(grid[i])
            a += expected == call
            b += expected[-2:] == call[-2:]
            c += sum(j == k for j, k in zip(expected[-2:], call[-2:]))
    assert (
        (a, b, c)
        == (9, 22, 64)
        == tuple(scores[mode]["best"] for mode in ("entries", "suffix", "digits"))
    )
    manual = read("transfer.json")["cases"]["manual"]
    differences = [magic(p["entries"]) - val(p["phrase"]) for p in manual]
    assert differences == [10, 0, 520, 0, 0, -54, 0]
    print("Ankara scores", a, b, c, "and seven manual differences", differences)


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Enable Python assertions")
    marks()
    sentences()
    overlaps()
    later_checks()
