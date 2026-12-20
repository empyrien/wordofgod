"""Keep the terms of the three observed pairs fixed. See stars-plan.md.

No simulation in this module adjusts for selection of the example.
"""

import csv
from collections import Counter, defaultdict
from itertools import combinations
from math import comb
from pathlib import Path
from random import Random

TERMS = ("البيان", "العرفان", "البرهان")
EDGES = {(x, y) for x in TERMS for y in TERMS if x != y}


def exact(items):
    cells = Counter(items)
    assert set(cells) == EDGES and len(items) == 10
    xs, ys = zip(*items)
    left = Counter(xs)
    right = Counter(ys)
    a, b, c = TERMS
    assert sum(left.values()) == sum(right.values()) == 10
    answer = Counter()
    agreements = Counter()
    for ia in combinations(range(10), right[a]):
        for ib in combinations([i for i in range(10) if i not in ia], right[b]):
            z = [a if i in ia else b if i in ib else c for i in range(10)]
            tab = set(zip(xs, z))
            answer["total"] += 1
            answer["all_six"] += int(EDGES <= tab)
            if all(i != j for i, j in zip(xs, z)):
                answer["no_self"] += 1
                agreements[sum(x != y for x, y in tab)] += 1
                answer["six_no_self"] += int(EDGES <= tab)
    assert answer["total"] == 4200
    # Ten independent draws from the six equally likely directed pairs.
    good = sum((-1) ** i * comb(6, i) * (6 - i) ** 10 for i in range(7))
    return dict(
        table=[[cells[x, y] for y in TERMS] for x in TERMS],
        rows=[left[x] for x in TERMS],
        columns=[right[y] for y in TERMS],
        frequencies=answer,
        distinct_when_no_self=agreements,
        equal_option_count=good,
        equal_option_total=6**10,
    )


def find_all(edges):
    neighbors = defaultdict(set)
    for x, y in edges:
        if x != y and (y, x) in edges:
            neighbors[x].add(y)
    return sorted(
        (a, b, c)
        for a in sorted(neighbors)
        for b in sorted(neighbors[a])
        if a < b
        for c in sorted(neighbors[a] & neighbors[b])
        if b < c
    )


def permutations(items, rhyme):
    # Every directed triangle requires two appearances of each vertex in each slot.
    xs, ys = zip(*items)
    left, right = Counter(xs), Counter(ys)
    candidates = sorted(t for t in left if left[t] >= 2 and right[t] >= 2)
    need = [
        {(a, b) for a in domain for b in domain if a != b}
        for domain in combinations(candidates, 3)
    ]
    index = defaultdict(list)
    for i, v in enumerate(ys):
        index[rhyme and v.endswith("ان")].append(i)
    actual = len(find_all(set(items)))
    observed = sum(x == y for x, y in items)
    assert actual > 0
    rnd = Random(20261222)
    # Shuffle independent groups of positions with their values still attached.
    groups = [
        ([xs[i] for i in idx], [ys[i] for i in idx]) for k, idx in sorted(index.items())
    ]
    stats = Counter()
    for _ in range(99999):
        edges = set()
        diag = 0
        for x, y in groups:
            rnd.shuffle(y)
            edges.update(zip(x, y))
            diag += sum(a == b for a, b in zip(x, y))
        score = sum(n <= edges for n in need)
        if score >= actual:
            stats["high"] += 1
        if diag == observed:
            stats["same_diagonals"] += 1
            if score >= actual:
                stats["high_conditional"] += 1
    return dict(
        candidates=candidates,
        groups=[len(a) for a, b in groups],
        actual=actual,
        diagonal=observed,
        high=stats["high"],
        draws=99999,
        high_conditional=stats["high_conditional"],
        same_diagonals=stats["same_diagonals"],
    )


def triangles(data, directory: Path):
    with (directory / "reciprocals.csv").open(encoding="utf8") as f:
        groups = defaultdict(set)
        for r in csv.DictReader(f):
            groups[r["panel"], r["a"], r["b"]].update(
                [(r["x"], r["y"]), (r["y"], r["x"])]
            )
    complete = []
    for (panel, a, b), links in sorted(groups.items()):
        for triangle in find_all(links):
            complete.append([panel, a, b, *triangle])
    bh = [r for r in data if r["panel"] == "BH" and r["kind"] == "main"]
    observed = [(r["x"], r["y"]) for r in bh]
    unique = {}
    for r in bh:
        unique.setdefault(r["id"], (r["x"], r["y"]))
    assert len(observed) == 42
    out = {
        "ten": exact([e for e in observed if e[0] in TERMS and e[1] in TERMS]),
        "completed": complete,
        "works": len(unique),
        "positions": len(observed),
    }
    for label, sample in (("all", observed), ("per_work", list(unique.values()))):
        out[label] = dict(triples=find_all(set(sample)))
        for k in (False, True):
            out[label]["rhyme" if k else "free"] = (
                permutations(sample, k) if find_all(set(sample)) else None
            )
    return out
