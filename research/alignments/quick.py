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
    assert len(votes) == 72 and hits == Counter(intact=12, alternate=1)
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


if __name__ == "__main__":
    if not __debug__:
        raise ValueError("Enable Python assertions")
    marks()
    sentences()
    overlaps()
