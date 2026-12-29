"""Interleave the two equal-stage columns. No target is used to fit the reader.
python3 -B stage_pairs.py RAW OUT PRIVATE
"""

import csv
import math
import random
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import permutations
from pathlib import Path

import numpy as np
from four_operations import AB
from numeral_advice import records, write

HERE = Path(__file__).resolve().parent
PANELS = ("BH", "BB", "AB")
BASE = tuple(
    sum(AB[z] for z in r["sign"]) for r in csv.DictReader((HERE / "data/fourteen-print.csv").open())
)
ORDER = tuple(z for a in zip(BASE[:7], BASE[7:], strict=True) for z in a)
assert ORDER == (10, 1001, 11, 1010, 100, 1011, 101, 1100, 110, 1101, 111, 1110, 1000, 1111)


def dig(s):
    return sha256(s.encode()).hexdigest()


def rng(key):
    return random.Random(int(dig("two stage columns 2026 " + str(key)), 16))


@lru_cache(None)
def routes(n):
    q = np.array(list(permutations(range(n))), dtype=int)
    joined = np.stack((q * 2, q * 2 + 1), 2).reshape(len(q), -1)
    fixed = joined.copy()
    fixed[:, ::2] = np.arange(0, 2 * n, 2)
    assert np.array_equal(joined[0], np.arange(n * 2)) and np.array_equal(fixed[0], joined[0])
    return joined, fixed


def scores(items, wt):
    m = len(items)
    k = np.array([[wt(x, y) for y in items] for x in items], dtype=np.int64)
    a, b = [k[z[:, :-1], z[:, 1:]].sum(1) for z in routes(m // 2)]
    assert a[0] == b[0] == sum(wt(x, y) for x, y in zip(items, items[1:]))
    return a, b


def ranks(a, b):
    return [int(a[0]), int(np.count_nonzero(a >= a[0])), int(np.count_nonzero(b >= b[0])), len(a)]


def train(raw, o):
    target = {}
    family = {}
    trainids = {}
    counts = Counter()
    for p, f, l, b, x in records(raw, PANELS):
        key = (p[:2], f)
        if len(x) >= 1111:
            family[key] = min(family.get(key, p), p)
            target[p] = (f, l, b, x)
    longfamilies = {f for _, f in family}
    for p, f, l, b, x in records(raw, PANELS):
        if f not in longfamilies and x:
            key = (p[:2], f)
            trainids[key] = min(trainids.get(key, p), p)
    assert not longfamilies.intersection({f for _, f in trainids})
    left = Counter()
    right = Counter()
    pairs = Counter()
    refs = set(trainids.values())
    for p, f, l, b, x in records(raw, PANELS):
        if p not in refs:
            continue
        prev = 0
        counts[p[:2], "sources"] += 1
        for end in b:
            w = x[prev:end]
            prev = end
            if len(w) > 1:
                pairs.update(zip(w, w[1:]))
                left.update(w[:-1])
                right.update(w[1:])
                counts[p[:2], "neighbors"] += len(w) - 1
    total = sum(pairs.values())
    assert total == sum(left.values()) == sum(right.values())

    def weight(x, y):
        exp = (left[x] * right[y]) / total
        return round(10**6 * math.log2((pairs[x, y] + 1) / (exp + 1)))

    write(
        o,
        "stage-training",
        "group sources within_pairs long_records long_families",
        [
            [
                a,
                counts[a, "sources"],
                counts[a, "neighbors"],
                sum(k.startswith(a) for k in target),
                sum(g == a for g, f in family),
            ]
            for a in PANELS
        ],
    )
    return target, family, weight, refs


def measure(o, target, family, weight):
    calls = {}
    agg = {}
    res = []
    shifts = Counter()
    sn = Counter()
    for p in sorted(target):
        f, l, b, x = target[p]
        g = p[:2]
        rep = family[g, f] == p
        for off in [0, -1, 1]:
            if off != 0 and (not rep or g != "BH" or ORDER[-1] + off > len(x)):
                continue
            indices = [k + off - 1 for k in ORDER]
            terms = [x[j] for j in indices]
            positions = " ".join(str(j + 1) for j in indices)
            coords = " ".join(str(bisect_right(b, j) + 1) for j in indices)
            a, b0 = scores(terms[:10], weight)
            first = ranks(a, b0)
            if off == 0:
                aa, bb = scores(terms, weight)
                both = ranks(aa, bb)
                if rep:
                    for m, u, v in [(10, a, b0), (14, aa, bb)]:
                        for kind in ["sum", "best"]:
                            key = g, m, kind
                            if key in agg:
                                op = np.add if kind == "sum" else np.maximum
                                agg[key] = [op(u, agg[key][0]), op(v, agg[key][1])]
                            else:
                                agg[key] = [u.copy(), v.copy()]
            else:
                both = [""] * 4
            if rep:
                calls[p, off] = max(first[1:3]), -first[0], p
            res.append([p, f, l, len(x), int(rep), off, positions, coords, *first, *both])
        if rep and len(x) >= 1115:
            for off in range(-4, 5):
                sn[g, off] += 1
                w = [x[k + off - 1] for k in ORDER]
                shifts[g, off] += sum(weight(a, b) for a, b in zip(w, w[1:]))
    report = []
    for key, (a, b) in sorted(agg.items()):
        r = ranks(a, b)
        report.append([*key, *r, f"{max(r[1:3]) / r[-1]:.8f}"])
    write(
        o,
        "stage-orders",
        "panel length test score paired_ge reassigned_ge orders larger_tail",
        report,
    )
    write(
        o,
        "stage-shifts",
        "panel displacement works score",
        [[g, s, sn[g, s], n] for (g, s), n in sorted(shifts.items())],
    )
    write(
        o,
        "stage-positions",
        "work family lang words representative shift positions paragraphs start_score start_paired_ge start_reassigned_ge start_orders score paired_ge reassigned_ge orders",
        res,
    )
    chosen = []
    for g, k, off in [("BH", 4, 0), ("BB", 2, 0), ("AB", 2, 0), ("BH", 4, -1), ("BH", 4, 1)]:
        pool = sorted(v for (p, z), v in calls.items() if p[:2] == g and z == off)
        chosen.extend((p, off, "rank") for r, sc, p in pool[:k])
    for p in ["BH00132", "BH00020"]:
        if p in target and not any((p, 0) == (q, z) for q, z, _ in chosen):
            chosen.append((p, 0, "source"))
    return chosen


def lines(written, key):
    # Keep the intended position single even in a repetitive line.
    rand = rng(key)
    w = tuple(written)
    entries = [(w, "source")]
    counts = Counter()
    used = {w}

    def gen():
        q = list(range(5))
        rand.shuffle(q)
        return q

    for arm, k in [("shuffle", 7), ("adjust", 6), ("joint", 6)]:
        for i in range(2000):
            if counts[arm] >= k:
                break
            if arm == "shuffle":
                y = list(range(10))
                rand.shuffle(y)
            else:
                q = gen()
                z = range(5) if arm == "adjust" else q
                y = [a for j, k2 in zip(z, q) for a in [2 * j, 2 * k2 + 1]]
            text = tuple(w[j] for j in y)
            if text in used:
                continue
            entries.append((text, arm))
            used.add(text)
            counts[arm] += 1
    if len(entries) < 20:
        for i in range(2000):
            if len(entries) == 20:
                break
            q = list(w)
            rand.shuffle(q)
            v = tuple(q)
            if v not in used:
                entries.append((v, "fallback-shuffle"))
                used.add(v)
    rand.shuffle(entries)
    correct = [i for i, (t, f) in enumerate(entries, 1) if f == "source"]
    assert len(correct) == 1
    return (
        "\n".join(f"{i:02} " + " ".join(t) for i, (t, f) in enumerate(entries, 1)),
        correct[0],
        " ".join(f for t, f in entries),
    )


def packets(raw, o, d, chosen, target, refs):
    rngselect = rng("prose")
    lang = {
        p: l
        for p, f, l, b, x in records(raw, PANELS)
        if p in refs and p.startswith("BH") and l in ("ar", "fa")
    }
    books = {}
    pools = defaultdict(list)
    wanted = {p for p, _, _ in chosen}
    for v in (raw / "forms.tsv").open():
        if not v.strip():
            continue
        p, n, *t = v.rstrip("\n").split("\t")
        if p in wanted:
            books.setdefault(p, []).extend(t)
        if p in lang and len(t) >= 14:
            pools[lang[p]].append((p, n, t))
    for l in ("ar", "fa"):
        rngselect.shuffle(pools[l])
    items = []
    for p, z, q in chosen:
        assert len(books[p]) == len(target[p][-1])
        a = [books[p][x - 1 + z] for x in ORDER]
        items.append((p, z, q, "-", 0, a))
    seen = set()
    for i in range((len(chosen) + 1) // 2):
        l = ("ar", "fa")[i % 2]
        while True:
            p, n, w = pools[l].pop()
            if p not in seen:
                break
        seen.add(p)
        j = rngselect.randrange(len(w) - 13)
        items.append((p, 0, l, n, j + 1, w[j : j + 14]))
    rng("mix packets").shuffle(items)
    ix = []
    review = []
    d.mkdir(exist_ok=True, parents=True)
    for i, (p, z, q, n, a, w) in enumerate(items, 1):
        code = f"S{i:02}"
        content, answer, arms = lines(w[:10], code)
        (d / f"{code}.txt").write_text(content + "\n")
        ix.append(
            [
                code,
                p,
                z,
                q,
                n,
                a,
                answer,
                len(content.splitlines()),
                dig(content),
                dig(" ".join(w[:10])),
                dig(" ".join(w[10:])),
                arms,
            ]
        )
        review.append((code, " ".join(w[:10]), " ".join(w[10:])))
    write(
        o,
        "stage-blind",
        "packet work shift source paragraph prose_start key lines packet_sha256 opening_sha256 rest_sha256 arms",
        ix,
    )
    write(d, "stage-private", "packet opening rest", review)


def run(raw, o, d):
    o.mkdir(exist_ok=True, parents=True)
    t, f, w, r = train(raw, o)
    c = measure(o, t, f, w)
    packets(raw, o, d, c, t, r)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
