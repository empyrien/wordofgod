"""Offline sanity check using plain sets of coordinates and a separate abjad table."""

import gzip
import json
from itertools import combinations, permutations
from pathlib import Path

HERE = Path(__file__).resolve().parent


def result(name):
    return json.loads(
        gzip.decompress((HERE / "results" / (name + ".json.gz")).read_bytes())
    )


chart = json.loads((HERE.parent / "last-gate/key.json").read_text())["chart"]
positions = {}
for unit, gate, _, name, _, tail in chart:
    positions.setdefault("ال" + name, []).append((unit, gate))
loc = {w: places[0] for w, places in positions.items() if len(places) == 1}
values = dict(
    zip(
        "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ",
        list(range(1, 10)) + list(range(10, 100, 10)) + list(range(100, 1001, 100)),
    )
)
assert len(values) == 28
num = {w: sum(values[c] for c in w[2:]) for w in loc if set(w[2:]) <= values.keys()}


def touching(a, b):
    return sum(abs(x - y) for x, y in zip(loc[a], loc[b])) == 1


def connected(s):
    reached = set(s[:1])
    while True:
        added = {
            z for z in s if z not in reached and any(touching(y, z) for y in reached)
        }
        if not added:
            return len(reached) == len(s)
        reached.update(added)


def check():
    record = result("month-stride")["forecast"]["pairs"]
    candidates = [w for j, _, w in record[:20] if w in loc]
    assert len(set(candidates)) == len(candidates) == 15
    groups = [
        s
        for r in range(3, len(candidates) + 1)
        for s in combinations(candidates, r)
        if connected(s)
    ]
    wins = [
        s for s in groups if any(sum(num[v] for v in s) == len(s) * num[y] for y in s)
    ]
    assert (len(groups), len(wins)) == (83, 1)
    group = wins[0]
    assert len(group) == 6 and sum(num[w] for w in group) == 666
    ends = {w for w in group if sum(touching(v, w) for v in group) == 1}
    anchor = "الاعلي"
    (start,) = [w for w in ends if touching(w, anchor)]
    assert start == max(group, key=num.__getitem__) and ends == {
        start,
        min(group, key=num.__getitem__),
    }
    months = {w: j for j, _, w in record[:19] if w in group}

    def score(p):
        count = 0
        for a, b in zip(p, p[1:]):
            if a in months and months.get(b) == months[a] % 19 + 1:
                count += 1
            if loc[b] == (loc[a][0] + 1, loc[a][1]):
                count += 1
        return count

    ranked = {p: score(p) for p in permutations(group)}
    best = [p for p, y in ranked.items() if y == max(ranked.values())]
    tips = [p for p in best if {p[0], p[-1]} == ends]
    selected = [p for p in tips if p[0] == start]
    assert (len(ranked), max(ranked.values()), len(best), len(tips), len(selected)) == (
        720,
        3,
        24,
        2,
        1,
    )
    assert selected[0] == tuple("الارفع الاعز الاجل الاجمل الاعلي الابهي".split())
    print(
        "Verified 83 connected groups and all 720 orders. Two directions give",
        [" ".join(p) for p in tips],
    )


if __name__ == "__main__":
    check()
