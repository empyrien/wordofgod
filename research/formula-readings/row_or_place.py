"""Claude's row and place proposal. All starts, all widths. Consecutive words only.
python3 -B row_or_place.py RAW OUT PRIVATE
"""

import random
import sys
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
from pathlib import Path

import numpy as np
from numeral_advice import alphabet, records, write
from stage_pairs import BASE

TARGETS = ["BH00001", "BH00047", "BH00386", "BH00113"]
GROUPS = ["BH", "BB", "AB"]
K = {x: i for i, x in enumerate(BASE)}
ALL = set(BASE)
N = 10000


def shift(x):
    return x % 1000 * 10 + x // 1000


NEXT = {"row": list(BASE[1:]) + [-1], "place": [shift(x) if shift(x) in ALL else -1 for x in BASE]}
assert not any(a == b for a, b in zip(*NEXT.values()))


def networks():
    # -1 is the terminal. Every relabelling carries the method's original graph.
    rand = random.Random(1185)
    for ty in ["free", "successors", "conjugate"]:
        if ty == "free":
            draws = np.array([[rand.randrange(14) for _ in BASE] for i in range(N)], dtype=np.int16)
            for k in NEXT:
                yield k, ty, draws
        else:
            for k, seq in NEXT.items():
                base = [K.get(x, -1) for x in seq]
                d = []
                for i in range(N):
                    key = list(range(14))
                    rand.shuffle(key)
                    if ty == "successors":
                        d.append([base[j] for j in key])
                        continue
                    row = [-1] * 14
                    for ix, ix2 in enumerate(base):
                        row[key[ix]] = key[ix2] if ix2 >= 0 else -1
                    d.append(row)
                yield k, ty, np.array(d, dtype=np.int16)


def counts(triples, networks):
    out = np.zeros(len(networks), dtype=np.int64)
    for entry, n in Counter(triples).items():
        choose = np.zeros(len(networks), dtype=bool)
        for a, b, c in entry:
            choose |= (networks[:, a] == b) & (networks[:, b] == c)
        out += choose.astype(np.int64) * n
    return out


def eligible(values, start, end):
    idx = defaultdict(list)
    for j in range(start, end):
        x = values[j]
        if x < 0:
            continue
        if x in ALL:
            idx[j].append((K[x], 1))
        if j + 1 < end and values[j + 1] >= 0:
            t = x + values[j + 1]
            if t in ALL:
                idx[j].append((K[t], 2))
    return idx


def extend(idx, j, k, vals, widths):
    addons = [(v, a) for v, a in idx.get(j, []) if BASE[v] == NEXT[k][vals[-1]]]
    if not addons:
        yield vals, widths
    else:
        for v, a in addons:
            yield from extend(idx, j + a, k, vals + [v], widths + [a])


def starts(idx):
    for i, terms in idx.items():
        triples = [
            ((x, y, z), (a, b, c))
            for x, a in terms
            for y, b in idx.get(i + a, ())
            for z, c in idx.get(i + a + b, ())
        ]
        if triples:
            yield i, triples


def brute_test():
    assert BASE[0] == 10 and NEXT["row"][0] == 11 and shift(11) == 110 and shift(1100) == 1001
    # Compare every width choice to a direct loop.
    rand = random.Random(381)
    for _ in range(80):
        words = [rand.choice(list(BASE) + [1, 9, 4, 5, -1]) for i in range(12)]
        idx = eligible(words, 0, len(words))
        triples = dict(starts(idx))
        for j in range(len(words)):
            valid = []
            for sizes in product((1, 2), repeat=3):
                e = j + sum(sizes)
                if e > len(words) or min(words[j:e]) < 0:
                    continue
                vals = []
                h = j
                for width in sizes:
                    vals.append(sum(words[h : h + width]))
                    h += width
                if set(vals) <= ALL:
                    valid.append((tuple(K[x] for x in vals), sizes))
            assert triples.get(j, []) == valid


def run(raw, o, d):
    brute_test()
    o.mkdir(exist_ok=True, parents=True)
    d.mkdir(exist_ok=True, parents=True)
    v, t = alphabet(raw)
    bare = [(x - 31 if x >= 31 and len(s) >= 3 and s.startswith("ال") else x) for s, x in zip(t, v)]
    info = []
    matches = []
    loc = []
    check = []
    base = Counter()
    record = Counter()
    works = defaultdict(set)
    families = defaultdict(set)
    ct = Counter()
    mx = Counter()
    reg = defaultdict(list)
    uniq = defaultdict(set)
    for p, f, l, b, w in records(raw, tuple(GROUPS)):
        labels = [p[:2]] + ([p] if p in TARGETS else [])
        for label in labels:
            record[label] += 1
        for norm, arr in [("no-article", bare), ("literal", v)]:
            x = [arr[z] for z in w]
            start = 0
            for h, end in enumerate(b, 1):
                idx = eligible(x, start, end)
                for j, triples in starts(idx):
                    opts = tuple(
                        sorted({s for s, widths in triples if s[0] != s[1] or s[1] == s[2]})
                    )
                    hit = set()
                    for label in labels:
                        base[label, norm, "triples"] += 1
                        if opts:
                            base[label, norm, "possible"] += 1
                    if p in TARGETS:
                        reg[p, norm].append(opts)
                        info.append(
                            [
                                p,
                                norm,
                                h,
                                j + 1,
                                " ".join(
                                    ".".join(str(BASE[n]) for n in vals)
                                    + ":"
                                    + "".join(map(str, widths))
                                    for vals, widths in triples
                                ),
                            ]
                        )
                    for (a, b1, c), widths in triples:
                        for k, row in NEXT.items():
                            if row[a] != BASE[b1] or row[b1] != BASE[c]:
                                continue
                            for assigns, sizes in extend(
                                idx, j + sum(widths), k, [a, b1, c], list(widths)
                            ):
                                z = j + sum(sizes)
                                text = " ".join(t[i] for i in w[j:z])
                                matches.append(
                                    [
                                        p,
                                        f,
                                        l,
                                        norm,
                                        k,
                                        h,
                                        j + 1,
                                        z,
                                        len(sizes),
                                        "".join(map(str, sizes)),
                                        " ".join(str(BASE[i]) for i in assigns),
                                        sha256(text.encode()).hexdigest(),
                                    ]
                                )
                                loc.append([p, h, j + 1, norm, k, text])
                                hit.add(k)
                                for label in labels:
                                    works[label, norm, k].add(p)
                                    families[label, norm, k].add(f)
                                    uniq[label, norm, k].add(text)
                                    mx[label, norm, k, "arity"] = max(
                                        len(sizes), mx[label, norm, k, "arity"]
                                    )
                                    mx[label, norm, k, "tokens"] = max(
                                        z - j, mx[label, norm, k, "tokens"]
                                    )
                    for k in hit:
                        for label in labels:
                            ct[label, norm, k] += 1
                start = end
    for g in TARGETS + GROUPS:
        for norm in ("no-article", "literal"):
            for k in NEXT:
                key = g, norm, k
                check.append(
                    [
                        g,
                        norm,
                        k,
                        record[g],
                        base[g, norm, "triples"],
                        base[g, norm, "possible"],
                        ct[key],
                        len(works[key]),
                        len(families[key]),
                        len(uniq[key]),
                        mx[*key, "arity"],
                        mx[*key, "tokens"],
                    ]
                )
    sim = []
    for k, kind, z in networks():
        for p in TARGETS:
            for norm in ("no-article", "literal"):
                target = np.array([[K.get(u, -1) for u in NEXT[k]]], dtype=np.int16)
                score = ct[p, norm, k]
                assert counts(reg[p, norm], target)[0] == score
                s = counts(reg[p, norm], z)
                n = int((s >= score).sum())
                sim.append(
                    [
                        p,
                        norm,
                        k,
                        kind,
                        score,
                        N,
                        int(s.min()),
                        float(s.mean()),
                        int(s.max()),
                        n,
                        f"{(n + 1) / (N + 1):.7f}",
                    ]
                )
    write(o, "row-possible", "work spelling paragraph start triples", info)
    write(
        o,
        "row-chains",
        "work family lang spelling rule paragraph start end groups widths values sha256",
        matches,
    )
    write(
        o,
        "row-totals",
        "panel spelling rule records eligible_starts possible_starts hits works families different max_groups max_words",
        check,
    )
    write(o, "row-controls", "work spelling rule control score draws min mean max ge upper", sim)
    write(d, "row-reading", "work paragraph start spelling rule words", loc)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
