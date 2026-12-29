"""Exhaustive crossing after the Persian concession screen. No text selection by scores."""

import csv
import sys
from collections import defaultdict
from itertools import groupby, permutations
from pathlib import Path

from across import source_map, tag, vocab, write
from motion import clauses, extend, pair


def read(out, stem):
    with (out / (stem + ".csv")).open() as f:
        return list(csv.DictReader(f))


def index(seq):
    return " ".join(str(i + 1) for i in seq)


def main(raw, out, priv):
    selected = [
        x
        for x in read(out, "carryLong-key")
        if x["kind"] == "rule" and x["group"].startswith("although-")
    ]
    docs = sorted(x["work"] for x in selected)
    assert len(docs) == 5
    src = source_map(raw, set(docs))
    chunks = {}
    rows = []
    decks = defaultdict(list)

    def card(packet, group, kind, p, a, q="", b=()):
        t = " ".join([src[p][2][k] for k in a] + [src[q][2][k] for k in b])
        label = tag(f"exchange/{group}/{kind}")[:8]
        rows.append([label, packet, group, kind, p, index(a), q, index(b), tag(t)])
        decks[packet].append((label, t))
        return t

    for row in selected:
        p = row["work"]
        v = [int(t) - 1 for t in row["positions"].split()]
        parts = [list(q for i, q in g) for _, g in groupby(enumerate(v), lambda z: z[0] - z[1])]
        assert len(parts) == 2
        chunks[p] = parts
    # One diagonal entry per packet. No opening or ending repeats within the grid.
    for i, p in enumerate(docs):
        for j, q in enumerate(docs):
            deck = (j - 2 * i) % 5 + 1
            t = card(deck, p, q, p, chunks[p][0], q, chunks[q][1])
            if p == q:
                assert tag(t) == next(row["sha256"] for row in selected if row["work"] == p)
        whole = sum(chunks[p], [])
        scrambled = sorted(whole, key=lambda f: tag(f"all/{p}/{f}"))
        # Each continuous and scrambled control has its own packet, away from
        # every grid cell containing either half.
        card(6 + i % 4, p, "prose", p, list(range(whole[0], whole[0] + len(whole))))
        card(6 + (i + 1) % 4, p, "random", p, scrambled)

    p = "BB00001"
    b, w, _ = src[p]
    forms, _ = vocab(raw)
    cs = clauses(b, w, forms)
    n = 0
    for i, ok, ctrl, x in pair(cs, "although"):
        if not x:
            continue
        first, a, c, j, k = x
        s, t = extend(cs, j), extend(cs, k)
        if not s or not t or first == chunks[p][0]:
            continue
        key = "within-" + str(first[0] + 1)
        for inc, kind, indices in [
            (0, "rule", first + a + s),
            (1, "match", first + c + t),
            (2, "prose", list(range(first[0], first[0] + len(first + a + s)))),
        ]:
            card(6 + (n + inc) % 4, key, kind, p, indices)
        n += 1
    assert n == 8 and len(rows) == len(set(z[0] for z in rows)) == 59
    write(
        out, "exchange-key", "id packet group kind work positions other next sha256", sorted(rows)
    )
    write(priv, "exchange-all", "id text", sorted(sum(decks.values(), [])))
    for d, ss in sorted(decks.items()):
        for r in (1, 2):
            order = sorted(ss, key=lambda x: tag(f"mixed/{r}/{x[0]}"))
            (priv / f"exchange-{d}-{r}.txt").write_text("".join(f"{x} {t}\n" for x, t in order))
    print(len(rows), [len(q) for q in decks.values()])


def report(out):
    grades = defaultdict(list)
    for row in read(out, "exchange-grades"):
        grades[row["id"]].append(int(row["grade"]))
    keys = read(out, "exchange-key")
    assert all(len(grades[r["id"]]) == 2 for r in keys)
    grid = {}
    entries = []
    for row in keys:
        cell = tuple(sorted(grades[row["id"]]))
        p, q = row["group"], row["kind"]
        if row["other"]:
            grid[p, q] = int(cell[0] == 3)
        entries.append((p, q, row["id"], *cell, int(cell[0] == 3)))
    docs = sorted({x for x, y in grid})
    assert len(grid) == 25 and len(docs) == 5
    ranks = []
    for c in permutations(docs):
        ranks.append([" ".join(c), int(list(c) == docs), sum(grid[p, q] for p, q in zip(docs, c))])
    write(out, "exchange-ranks", "endings original joint", ranks)
    write(out, "exchange-reads", "start finish id lower upper joint", sorted(entries))
    print("own", ranks[0][-1], "at least as high", sum(q[-1] >= ranks[0][-1] for q in ranks))


if __name__ == "__main__":
    if len(sys.argv) == 2:
        report(Path(sys.argv[1]))
    else:
        main(*map(Path, sys.argv[1:]))
