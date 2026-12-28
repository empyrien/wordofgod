"""Finite check of the exposed echo over all relevant relative orders, without randomization."""

import sys
from collections import Counter, defaultdict
from itertools import permutations, product
from math import gcd
from pathlib import Path

from across import source_map, vocab, write
from echo import echo, language
from links import units


def valid(pool, src):
    # A and C have identical end tokens. B and D have identical words throughout.
    # Only these 4-tuples could ever be echoes, regardless of the order.
    front = [u[0] for j, u in pool]
    tails = [u[1] for j, u in pool]
    same = [
        (b, d)
        for b, d in product(tails, repeat=2)
        if b[0] != d[0] and language(src, b) == language(src, d)
    ]
    options = []
    for a, c in product(front, repeat=2):
        if a[0] == c[0] or language(src, a)[-1] != language(src, c)[-1]:
            continue
        for b, d in same:
            row = a, b, c, d
            if len({u[0] for u in row}) != 4:
                continue
            gaps = [y[3] - x[4] for x, y in zip(row, row[1:])]
            if not all(t % 19 == 0 for t in gaps):
                continue
            assert echo(src, row)
            options.append(row)
    return options


def evaluate(seq, op):
    if not op:
        return [], Counter({(0, 0): 1})
    used = {a[0] for a, b, c, d in op}
    target = [set(), set()]
    for a, b, c, d in op:
        target[0].add(c[3] % 19)
        target[1].update((b[3] % 19, d[3] % 19))
    choices = defaultdict(list)
    for _, s in seq:
        for i, x in enumerate(s):
            if x[3] % 19 in target[i]:
                used.add(x[0])
                choices[x[0], i, x[3] % 19].append(x)
    keys = sorted(used)
    hist = Counter()
    assert len(keys) <= 9
    for order in permutations(keys):
        ok = 0
        for row in op:
            p = order.index(row[0][0])
            for k, (x, y) in enumerate(zip(row, row[1:]), 1):
                q = next(
                    (
                        i
                        for i in range(p + 1, len(order))
                        if (order[i], k % 2, x[4] % 19) in choices
                    ),
                    None,
                )
                if q is None or choices[order[q], k % 2, x[4] % 19][0] != y:
                    break
                p = q
            else:
                ok += 1
        hist[ok, int(order == tuple(keys))] += 1
    return keys, hist


def run(raw, out):
    pool, _ = units(raw, *vocab(raw))
    src = source_map(
        raw, {pair[0][0] for (key, au), v in pool.items() if key == "consequence" for _, pair in v}
    )
    allrows = []
    counts = []
    for author in ("BB", "BH"):
        seq = pool["consequence", author]
        options = valid(seq, src)
        for units_ in options:
            diffs = [y[3] - x[4] for x, y in zip(units_, units_[1:])]
            allrows.append([author, *[z for item in units_ for z in item[:2]], *diffs, gcd(*diffs)])
        keys, hist = evaluate(seq, options)
        n = sum(hist.values())
        hits = sum(v for (k, _), v in hist.items() if k > 0)
        actual = sum(k * v for (k, q), v in hist.items() if q)
        counts.append([author, len(options), " ".join(keys), n, hits, actual])
    print(counts)
    write(out, "echo-tuples", "author a at1 b at2 c at3 d at4 gap1 gap2 gap3 gcd", allrows)
    write(out, "exact-orders", "author possible relevant orders with_echo actual", counts)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
