"""Family-wide sensitivity of nontrivial endpoint arrangements to the letter values."""

from pathlib import Path
from collections import defaultdict, Counter
from itertools import combinations
import subprocess
import tempfile
import sys
import json
import numpy as np

from ladder import ABC
from balance260 import joinstem, permutation
from nine import raw_weight, stem
from sources import HERE, save, table, works, pack

REGIMES = ("bands", "free", "fix_makr", "fix_equation")
MODES = ("raw", "article", "prefix")
ORDERS = ("132", "213", "231", "312", "321")
SEED = 212526
DRAWS = 19999


def alternative(regime, n=DRAWS):
    rng = np.random.default_rng(SEED + REGIMES.index(regime))
    fixed = {"bands": "", "free": "", "fix_makr": "مكر", "fix_equation": "مكرلقدوس"}[regime] + "ء"
    m = np.tile(np.array(list(ABC.values()), dtype=np.int32), (n, 1))
    for g in range(4):
        mask = [
            i
            for i, (t, v) in enumerate(ABC.items())
            if t not in fixed and (regime == "free" or len(str(v)) == g + 1)
        ]
        if not mask:
            continue
        m[:, mask] = rng.permuted(m[:, mask], axis=1)
        if regime == "free":
            break
    return m


def frames(x):
    w = x.w
    good = [i for i, (a, b) in enumerate(zip(w, w[1:])) if a != b and raw_weight(a) and raw_weight(b)]
    masks = Counter()
    for m, t in enumerate((w, [stem(v) for v in w], [joinstem(v) for v in w])):
        prev = defaultdict(list)
        for j, v in enumerate(t):
            if len(v) != 3 or not raw_weight(v) or len(set(v)) != 3:
                continue
            loc = prev["".join(sorted(v))]
            for i in reversed(loc):
                if j - i > 39:
                    break
                if j - i >= 5 and v != t[i]:
                    masks[i, j, t[i], v] |= 1 << m
            loc.append(j)
    from bisect import bisect_right, bisect_left

    for (i, j, a, b), mask in sorted(masks.items()):
        r = good[bisect_right(good, i) : bisect_left(good, j - 1)]
        legal = [
            (u, v)
            for u, v in combinations(r, 2)
            if v - u >= 2 and len({w[u], w[u + 1], w[v], w[v + 1]}) == 4
        ]
        if not legal:
            continue
        last = min(v + 1 - i for u, v in legal)
        yield (
            (x.key, x.loc(i), x.loc(j), a, b, mask, permutation(a, b), last),
            [(u - i, w[u], w[u + 1]) for u in r],
        )


def baseline(x):
    return [
        (
            f,
            int(
                min(
                    q + 1
                    for p, u, v in r
                    for q, y, z in r
                    if q >= p + 2
                    and len({u, v, y, z}) == 4
                    and raw_weight(u) + raw_weight(v)
                    == raw_weight(y) + raw_weight(z)
                    == raw_weight(f[3])
                )
                <= 20
            ),
        )
        for f, r in frames(x)
        if any(
            q >= p + 2
            and len({u, v, y, z}) == 4
            and raw_weight(u) + raw_weight(v) == raw_weight(y) + raw_weight(z) == raw_weight(f[3])
            for p, u, v in r
            for q, y, z in r
        )
    ]


def data(path):
    result = {}
    for x in works(path):
        if x.author == "BH":
            result.update(frames(x))
    # Independent enumeration uses a separate detector over every interior combination.
    check = json.loads((HERE / "balance260.json").read_bytes())["ends"]
    for i, model in enumerate(MODES):
        sizes = Counter(f[6] for f in result if f[5] & (1 << i))
        assert all(sizes[o] == check["BH/" + model].get(o + "_eligible", 0) for o in ORDERS)
    return result


def prepared(d, rows, n):
    vocab = {}

    def number(t):
        return vocab.setdefault(t, len(vocab))

    with (d / "forms").open("w") as f:
        for key, slots in rows.items():
            _, _, _, a, b, mask, s, _ = key
            print(mask, ORDERS.index(s), number(a), len(slots), file=f)
            for p, t, v in slots:
                print(p, number(t), number(v), file=f)
    with (d / "input").open("w") as f:
        print(len(vocab), len(rows), len(ABC), 1 + n * len(REGIMES), file=f)
        abc = list(ABC)
        for v in vocab:
            print(len(v), *(abc.index(t) for t in v), file=f)
        f.write((d / "forms").read_text())
        print(*ABC.values(), file=f)
        for regime in REGIMES:
            np.savetxt(f, alternative(regime, n), fmt="%d")


def check(rows, m):
    samples = m[0:2]
    # Repeat a complete draw without the compiled code for an alternative alphabet.
    for idx, regime in enumerate(("original", "bands")):
        weights = ABC if not idx else dict(zip(ABC, map(int, alternative(regime)[0])))
        cache = {}

        def value(s):
            if s not in cache:
                cache[s] = sum(weights[c] for c in s)
            return cache[s]

        result = [0, 0, 0, 0]
        for f, slots in rows.items():
            hits = [r for r in slots if value(r[1]) + value(r[2]) == value(f[3])]
            final = [
                q + 1
                for (p, a, b), (q, c, d) in combinations(hits, 2)
                if q >= p + 2 and len({a, b, c, d}) == 4
            ]
            if not final:
                continue
            mask = sum(1 << (5 * j + ORDERS.index(f[6])) for j in range(3) if f[5] & (1 << j))
            result[1] |= mask
            result[3] += 1
            if min(final) <= 20:
                result[0] |= mask
                result[2] += 1
        assert result == samples[idx].tolist()


def main(path):
    # Plants use two sums with 120+140 and 118+142.
    planted = pack("BHtest", [(1, "مكر دموع عيني و حنين قلبي كرم")])
    assert [(f[6], z) for f, z in baseline(planted)] == [("231", 1)]
    assert not baseline(pack("bad", [(1, "مكر دموع عيني و دموع عيني كرم")]))
    rows = data(path)
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        subprocess.run(
            ["c++", "-O3", "-std=c++17", str(HERE / "compare260.cpp"), "-o", str(d / "test")],
            check=True,
        )
        prepared(d, rows, DRAWS)
        with (d / "input").open("r") as f:
            out = subprocess.run(
                [str(d / "test")], stdin=f, text=True, capture_output=True, check=True
            )
    observed = []
    matrix = []
    for line in out.stdout.splitlines():
        tag, *rest = line.split()
        if tag == "OBS":
            observed.append([*list(rows)[int(rest[0])], int(rest[1])])
            continue
        assert int(tag) == len(matrix)
        matrix.append(list(map(int, rest)))
    a = np.array(matrix)
    assert len(a) == 1 + DRAWS * len(REGIMES)
    check(rows, a)
    result = []
    for j, mode in enumerate((*MODES, "any")):
        for order in (*ORDERS, "any"):

            def include(f):
                return (j == 3 or f[5] & (1 << j)) and (f[6] == order or order == "any")

            mask = sum(
                1 << (5 * h + i)
                for h in range(3)
                for i in range(5)
                if (j == 3 or h == j) and (order == "any" or order == ORDERS[i])
            )
            for col, bound in enumerate((20, 38)):
                trials = sum(include(f) and f[-1] <= bound for f in rows)
                hits = (a[:, col] & mask) > 0
                for regime, g in zip(REGIMES, hits[1:].reshape(4, -1)):
                    result.append(
                        [
                            mode,
                            order,
                            bound,
                            trials,
                            regime,
                            int(hits[0]),
                            len(g),
                            int(sum(g)),
                            round(float(g.mean()), 7),
                        ]
                    )
    table(
        "scramble.csv",
        "rule arrangement latest_pair eligible regime observed draws any_hit fraction",
        result,
    )
    table("scramble-targets.csv", "source at to start finish masks order min_span tight", observed)
    save(
        "scramble.json",
        dict(
            seed=SEED,
            frames=len(rows),
            observed=observed,
            draws=DRAWS,
            distribution={
                k: {
                    b: dict(sorted(Counter(r[:, col].tolist()).items()))
                    for col, b in [(2, "tight"), (3, "whole")]
                }
                for k, r in zip(REGIMES, a[1:].reshape(4, -1, 4))
            },
        ),
    )
    print(len(rows), observed)


if __name__ == "__main__":
    main(*sys.argv[1:])
