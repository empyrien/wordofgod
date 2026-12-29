"""Post hoc diagnostics only. Rebuild whole-document order in every draw."""

import random
import sys
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

from across import source_map, tag, vocab, write
from exchange import read
from links import ARMS, TYPES, readpart, units


def extend(ch, slot, pool, delta, n):
    seq = list(ch)
    for i in range(1, n):
        x = seq[-1]
        k = slot[i % len(slot)]
        nxt = next(
            (
                ss[k]
                for _, ss in pool
                if ss[k][0] > x[0] and (delta is None or (ss[k][3] - x[4]) % 19 == delta)
            ),
            None,
        )
        if nxt is None:
            break
        seq.append(nxt)
    return seq


def more(out, priv, pool, src):
    def text(ch):
        return " | ".join(" ".join(src[p][2][j - 1] for p, j in readpart(u)) for u in ch)

    detail = []
    full = []
    items = []
    groups = defaultdict(list)
    for row in read(out, "available"):
        groups[row["group"], row["kind"]].append(row)
    for (g, kind), x in sorted(groups.items()):
        n = g.split("-")[0]
        ps = pool[n, x[0]["work"][:2]]
        slot = TYPES[n]
        m = len(slot)
        start = ps[int(x[0]["unit"]) - 1][1][0]
        ch = extend([start], slot, ps, ARMS[kind], 2 * m)
        assert [
            tuple([r["work"]] + [int(r[k]) for k in ("start", "end", "entry", "exit")]) for r in x
        ] == ch[:m]
        for i, part in enumerate(ch):
            detail.append([g, kind, i + 1, *part])
        full.append([g, kind, m, len(ch), len(ch) - m, int(len(ch) == 2 * m), tag(text(ch))])
        items.append([g, kind, text(ch[:m]), text(ch[m:])])
    write(out, "next-cycle", "group kind initial reached extra complete hash", full)
    write(out, "next-positions", "group kind step work start end entry exit", detail)
    write(priv, "cycles", "group kind original next", items)
    print(Counter((q[0].split("-")[0], q[1], q[4]) for q in full))


def language(src, unit):
    p, a, b = unit[:3]
    return src[p][1][a - 1 : b]


def echo(src, seq):
    return language(src, seq[0])[-1] == language(src, seq[2])[-1] and language(
        src, seq[1]
    ) == language(src, seq[3])


def rebuild(docs, groups, src, d):
    # Scanning in reverse, look up the first eligible part in a later work.
    jump = {}
    hit = [{}, {}]
    complete = same = 0
    for p in reversed(docs):
        for units_ in groups[p]:
            for pos, t in enumerate(units_):
                jump[t, pos] = hit[1 - pos].get((t[-1] + d) % 19)
            x = units_[0]
            y = jump[x, 0]
            if not y:
                continue
            z = jump[y, 1]
            if not z:
                continue
            last = jump[z, 0]
            if not last:
                continue
            complete += 1
            same += int(echo(src, [x, y, z, last]))
        for u in reversed(groups[p]):
            for k, t in enumerate(u):
                hit[k][t[3] % 19] = t
    return complete, same


def run(raw, out, priv):
    forms, nums = vocab(raw)
    pool, _ = units(raw, forms, nums)
    src = source_map(raw, {u[0][0] for q in pool.values() for j, u in q})
    more(out, priv, pool, src)
    counts = []
    hist = defaultdict(Counter)
    possibilities = []
    for author in ("BB", "BH"):
        opts = pool["consequence", author]
        g = defaultdict(list)
        for _, u in opts:
            g[u[0][0]].append(u)
        docs = sorted(g)
        for d in range(19):
            n, v = rebuild(docs, g, src, d)
            ref = [extend([u[0]], [0, 1, 0, 1], opts, d, 4) for j, u in opts]
            assert n == sum(len(q) == 4 for q in ref)
            assert v == sum(echo(src, q) for q in ref if len(q) == 4)
            counts.append([author, d, n, v])
        rand = random.Random("condition-order/" + author)
        for r in range(9999):
            order = docs.copy()
            rand.shuffle(order)
            n, v = rebuild(order, g, src, 0)
            hist[author][n, v] += 1
            hist["joint"][r] += v
        # Enumerate all work-combinations (including non-greedy paths)
        # from the exposed start satisfying residues 7,16,7 on both edges.
        if author == "BB":
            a = next(u[0] for j, u in opts if u[0][:2] == ("BB00012", 3348))
            assert a[-1] % 19 == 7
            for y, z, t in product(
                [u[1] for j, u in opts if u[1][3] % 19 == 7 and u[1][4] % 19 == 16],
                [u[0] for j, u in opts if u[0][3] % 19 == 16 and u[0][4] % 19 == 7],
                [u[1] for j, u in opts if u[1][3] % 19 == 7],
            ):
                if a[0] < y[0] < z[0] < t[0]:
                    chain = [a, y, z, t]
                    result = lambda u: tag(" ".join(map(str, language(src, u))))
                    possibilities.append(
                        [
                            *(s for item in chain for s in item[:2]),
                            result(y),
                            result(t),
                            int(echo(src, chain)),
                        ]
                    )
    write(out, "offsets", "author offset complete echoes", counts)
    write(
        out,
        "shuffled-books",
        "author complete echoes frequency",
        [[p, s, k, v] for p in ("BB", "BH") for (s, k), v in sorted(hist[p].items())]
        + [["both", "", k, v] for k, v in sorted(Counter(hist["joint"].values()).items())],
    )
    write(
        out, "possible-echo", "one at1 two at2 three at3 four at4 reply2 reply4 echo", possibilities
    )
    print(
        "Actual",
        counts[0],
        counts[19],
        "all offsets",
        sum(q[3] for q in counts),
        "full options",
        len(possibilities),
        "permuted echo",
        Counter(hist["joint"].values()),
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
