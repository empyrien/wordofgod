"""Permute all marked words by book and prefix, including slots outside triples."""

from collections import defaultdict, Counter
from itertools import product
from pathlib import Path
from hashlib import sha256
import sys
import numpy as np
from read_streams import family
from intact_spans import library, save, payload
from read_screen import load
from three_ends import shapes, ROOTS, BOOK, LETTER, LABELS, ORDERS, relation
from number_lookup import write

HERE = Path(__file__).resolve().parent
SEED = 4471563
N = 999
PAIRS = [a + "-" + b for a in LABELS for b in LABELS if LABELS.index(a) <= LABELS.index(b)]
SUBSETS = PAIRS + ["both", "all"]
METHODS = ("plain", "waw")


def prepare(paths):
    vocab = {}
    books = []
    roots = []
    strata = []
    slots = []
    groups = []
    removed = {family(BOOK), family(LETTER)}
    tagged = Counter()
    for pin, w, _, _ in library(paths):
        group = family(pin)
        if group in removed:
            continue
        m = shapes(w)
        # Any arithmetic progression of three slots, even when all forms are identical.
        links = [
            (i, i + d, i + 2 * d, d)
            for i in m
            for d in range(1, 21)
            if i + d in m and i + 2 * d in m
        ]
        tagged[pin[:2] + "_all_positions"] += len(m)
        if not links:
            continue
        # Books without any such positions contribute zero under every reordering.
        bid = len(books)
        books.append((pin, group))
        parts = defaultdict(list)
        index = {}
        for i, (r, flag) in m.items():
            parts[flag].append((i, vocab.setdefault(r, len(vocab))))
        for flag, p in sorted(parts.items()):
            start = len(roots)
            for i, t in p:
                index[i] = len(roots)
                roots.append(t)
            strata.append((start, len(roots)))
        for a, b, c, d in links:
            narrow = all(m[v][1] in "ab" for v in (a, b, c))
            slots.append((index[a], index[b], index[c]))
            groups.append((pin[:2], group, d, narrow, bid))
        tagged[pin[:2] + "_possible"] += len(links)
    data = dict(
        coverage=tagged,
        slots=len(roots),
        books=len(books),
        strata=len(strata),
        forms=len(vocab),
        target_roots=[vocab[k] for k in ROOTS],
    )
    return np.asarray(roots, dtype=np.int32), strata, np.asarray(slots), groups, data


def count(arr, labels):
    # Preserve every order whose occurrence in two books of different families
    # has exactly twice the spacing. One vote per distinct unordered set.
    buckets = defaultdict(list)
    counts = Counter()
    for values, (group, fam, d, plain, bid) in zip(arr, labels):
        x, y, z = values
        if x == y or y == z or x == z:
            continue
        triple = tuple(sorted(values))
        buckets[triple, d].append((tuple(values), group, fam, plain))
        counts["waw", group] += 1
        if plain:
            counts["plain", group] += 1
    seen = defaultdict(lambda: defaultdict(set))
    for (tri, d), rows in buckets.items():
        longer = buckets.get((tri, d * 2))
        if not longer:
            continue
        for (x, source, u, a), (y, target, v, b) in product(rows, longer):
            if u == v:
                continue
            order = relation(x, y)
            pair = "-".join(sorted((source, target), key=LABELS.index))
            for mode in METHODS if a and b else ("waw",):
                seen[mode, pair][tri].add(order)
                if source in ("BB", "BH") and target in ("BB", "BH"):
                    seen[mode, "both"][tri].add(order)
                seen[mode, "all"][tri].add(order)
    out = {}
    for tag in METHODS:
        for group in SUBSETS:
            scores = [0] * 6
            keys = seen[tag, group]
            for s in keys.values():
                # lcm(1,...,6) = 60, so exact integer arithmetic is available.
                for item in s:
                    scores[ORDERS.index(item)] += 60 // len(s)
            assert sum(scores) == len(keys) * 60
            out[tag + "/" + group] = [len(keys), sum("321" in h for h in keys.values()), *scores]
    return out, counts


def check(observed, qty):
    old = load(HERE / "three-ends.json")["comparisons"]
    for k in METHODS:
        t = old["inventory_" + k + "_held"]
        for c in LABELS:
            assert qty[k, c] == t["triples"][c]
        for g in PAIRS + ["all"]:
            info = t["table"].get(g + ":double", dict(distinct=0, vote=[0] * 6))
            row = observed[k + "/" + g]
            assert row[0] == info["distinct"]
            assert row[2:] == [round(x * 60) for x in info["vote"]]


def assess(obs, world, col):
    data = [r[col] for r in world]
    ge = sum(z >= obs[col] for z in data)
    return dict(
        observed=obs[col],
        minimum=min(data),
        maximum=max(data),
        mean=round(sum(data) / len(data), 6),
        ge=ge,
        tail=(ge + 1) / (len(data) + 1),
    )


def run(paths, details):
    roots, ranges, slots, groups, meta = prepare(paths)
    observed, qty = count(roots[slots].tolist(), groups)
    check(observed, qty)
    rng = np.random.default_rng(SEED)
    draws = defaultdict(list)
    for i in range(0, N, 27):
        n = min(27, N - i)
        y = np.tile(roots, (n, 1))
        for a, b in ranges:
            if b - a > 1:
                view = y[:, a:b]
                rng.permuted(view, axis=1, out=view)
                assert sorted(view[0]) == sorted(roots[a:b])
        for arr in y[:, slots]:
            z, _ = count(arr.tolist(), groups)
            for k, x in z.items():
                draws[k].append(x)
    assert all(len(t) == N for t in draws.values())
    result = {}
    for k, t in observed.items():
        result[k] = dict(
            row=t,
            any_double=assess(t, draws[k], 0),
            reversed=assess(t, draws[k], 1),
            reverse_vote_60=assess(t, draws[k], 7),
        )
    save(draws, details)
    return dict(
        seed=SEED,
        reps=N,
        order=ORDERS,
        info=meta,
        sha256=sha256(payload(draws)).hexdigest(),
        results=result,
    )


if __name__ == "__main__":
    write(run(sys.argv[1:4], sys.argv[4]), sys.argv[5])
