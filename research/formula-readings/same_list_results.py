"""Exact label permutations over the same verse alternatives for every window."""

import csv
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from math import factorial, lcm, prod
from pathlib import Path

from numeral_advice import write
from same_list import groupwords, sets, units
from unquoted import norm

HERE = Path(__file__).resolve().parent


def dist(m, ii):
    # Number of assignments with each trace. Integers only.
    ways = {0: Counter({0: 1})}
    for i in ii:
        out = defaultdict(Counter)
        for mask, sub in ways.items():
            for k, j in enumerate(ii):
                if mask & (1 << k):
                    continue
                dest = out[mask | (1 << k)]
                delta = m[i][j]
                for s, n in sub.items():
                    dest[s + delta] += n
        ways = out
    return ways[(1 << len(ii)) - 1]


def exact(m, pins, blocked):
    den = lcm(*(Fraction(y).denominator for row in m for y in row))
    scaled = [[int(y * den) for y in row] for row in m]
    blocks = defaultdict(list)
    for i, p in enumerate(pins):
        blocks[p if blocked else "*"].append(i)
    hist = {0: 1}
    for cols in blocks.values():
        part = dist(scaled, cols)
        tot = Counter()
        for a, n in hist.items():
            for b, k in part.items():
                tot[a + b] += n * k
        hist = tot
    total = sum(hist.values())
    assert total == prod(factorial(len(i)) for i in blocks.values())
    obs = sum(row[i] for i, row in enumerate(scaled))
    hits = sum(n for v, n in hist.items() if v >= obs)
    exp = sum(v * n for v, n in hist.items()) / (total * den)
    return obs / den, exp, hits, total, hits / total


def features(w, typ):
    ww = [x for x in norm(w) if x != "□"]
    return set(ww) if typ == "words" else {s[k : k + 3] for s in ww for k in range(len(s) - 2)}


def lexical(xs, ys, typ):
    data = []
    for w in xs:
        x = features(w, typ)
        scores = []
        for t in ys:
            y = features(t, typ)
            scores.append(Fraction(len(x & y) ** 2, len(x) * len(y)) if x and y else Fraction())
        p = max(scores)
        cnt = scores.count(p)
        data.append([Fraction(int(z == p), cnt) for z in scores])
    return data


def minus(a, b):
    return [[x - y for x, y in zip(r, t)] for r, t in zip(a, b)]


def load(o):
    decks = {(r["packet"], r["item"]): r for r in csv.DictReader((o / "common-decks.csv").open())}
    yes = defaultdict(dict)
    readers = {
        r["packet"]: r["review"] for r in csv.DictReader((HERE / "data/common-readers.csv").open())
    }
    for a in csv.DictReader((HERE / "data/common-readings.csv").open()):
        p = a["packet"]
        r = decks.pop((p, a["item"]))
        ans = a["choice"]
        g = r["group"]
        assert a["review"] == readers[p]
        e = int(r["event"])
        i = int(r["reader"])
        assert i not in yes[g, e]
        if ans == "-":
            val = 0
        elif g != "free":
            val = int(r["options"].split()[ord(ans) - 65])
        else:
            x, y = map(int, ans.replace(":", ".").split("."))
            val = x * 1000 + y
        yes[g, e][i] = val, a["assessment"]
    assert not decks
    return yes


def test():
    from itertools import permutations

    m = [[1, 0, 0, 0], [0, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]]
    for blocked in (False, True):
        z = exact(m, "aabb", blocked)
        sums = [
            sum(m[i][j] for i, j in enumerate(seq))
            for seq in permutations(range(4))
            if not blocked or all(j // 2 == i // 2 for i, j in enumerate(seq))
        ]
        assert z[2:4] == (sum(s >= 2 for s in sums), len(sums)) and z[1] == sum(sums) / len(sums)


def run(r, j, t, screen, o):
    test()
    data, q = units(r, j, t, screen)
    votes = load(o)
    decisions = []
    stats = []
    recall = []
    for label, order in sets(data).items():
        words = groupwords(label, order, data, q)
        matrix = defaultdict(list)
        vlist = [data[i][1] for i in order]
        pins = [data[i][0] for i in order]
        for num, i in enumerate(order):
            v = vlist[num]
            a = [votes[label, i][n] for n in (1, 2, 3)]
            for rule in ("match", "strong"):
                cnt = Counter(k for k, tag in a if k and (rule == "match" or tag == "strong"))
                matrix[rule].append([int(cnt[k] >= 2) for k in vlist])
            decisions.append(
                [
                    label,
                    i,
                    pins[num],
                    v,
                    *[f"{x} {tag}" for x, tag in a],
                    matrix["match"][-1][num],
                    matrix["strong"][-1][num],
                ]
            )
        for typ in ("words", "trigrams"):
            matrix[typ] = lexical([words[i] for i in order], [q[k] for k in vlist], typ)
            matrix["match-minus-" + typ] = minus(matrix["match"], matrix[typ])
        for mode, m in matrix.items():
            for block in (False, True):
                stats.append(
                    [label, len(order), mode, "within" if block else "all", *exact(m, pins, block)]
                )
            if mode == "match":
                print(label, len(order), stats[-2][-5:], stats[-1][-5:])
        if label.startswith("ch"):
            keep = [i for i, p in enumerate(pins) if p == "BB00002"]
            # Drop rows and their labels. An answer now outside the set is still a miss.
            for mode in ("match", "strong"):
                mm = [[matrix[mode][i][j] for j in keep] for i in keep]
                stats.append(
                    [label, len(keep), mode, "BB00002", *exact(mm, ["b"] * len(keep), False)]
                )
    single = defaultdict(Counter)
    for i, (pin, v, status, w) in data.items():
        a = [votes["free", i][n] for n in (1, 2)]
        exact_n = sum(x == v for x, tag in a)
        chapter = sum(x // 1000 == v // 1000 for x, tag in a)
        abstain = sum(x == 0 for x, tag in a)
        recall.append(
            [status, i, pin, v, *[f"{x} {tag}" for x, tag in a], exact_n, chapter, abstain]
        )
        single[status].update(
            dict(n=1, exact=exact_n, chapter=chapter, neither=abstain, both_exact=int(exact_n == 2))
        )
    print("free", dict(single))
    write(o, "common-calls", "group event pin target r1 r2 r3 two_match two_strong", decisions)
    write(
        o,
        "common-permutations",
        "group n rule labels observed expected at_least permutations upper_tail",
        stats,
    )
    write(o, "common-recall", "status event pin target r1 r2 exact chapter abstain", recall)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
