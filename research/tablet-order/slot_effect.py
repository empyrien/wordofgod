"""Disentangle abundance of numerical aliases from selective placement."""

from collections import defaultdict, Counter
from itertools import combinations
from math import comb
import numpy as np
from materials import LEX, load, save, holm
from refrain_factor import keys
from refrain_exact import vector
from volume_test import metric


def past(code):
    g = load("nineteen-frames.json.gz")[code]
    return [(k, p, tuple(f.split())) for f, ids in g.items() for k, p in ids]


def roster(forms, kind):
    def keep(t):
        if kind == "191":
            return t in LEX
        if kind == "full":
            return True
        return len(t) > 2 and t.startswith("ال")

    frames = defaultdict(set)
    for k, p, w in forms:
        if kind == "long" and len(w) < 3:
            continue
        for j, x in enumerate(w):
            if keep(x):
                frames[w[:j] + ("…",) + w[j + 1 :]].add(x)
    tokens = defaultdict(set)
    for f in frames:
        for x in frames[f]:
            tokens[x].add(f)
    vocab = sorted(tokens)
    pos = {x: i for i, x in enumerate(vocab)}
    pairs = Counter()
    for f, group in sorted(frames.items()):
        for a, b in combinations(sorted(group), 2):
            if sorted(a) != sorted(b):
                pairs[pos[a], pos[b]] += 1
    cover = np.zeros((len(vocab), len(vocab)), dtype=np.int32)
    for (i, j), n in pairs.items():
        cover[i, j] = cover[j, i] = n
    return tokens, vocab, pairs, cover


def dist(labels, data):
    return {k: metric(q) for k, q in zip(labels, data)}


def all_keys(vocab, edges, alphabet, collapse=False):
    buckets = {}
    lookup = []
    for w in vocab:
        sig = "".join(sorted(w)) if collapse else w
        if sig not in buckets:
            buckets[sig] = len(buckets)
        lookup.append(buckets[sig])
    vocab = list(buckets)
    arcs = Counter()
    for (i, j), n in edges.items():
        a, b = sorted((lookup[i], lookup[j]))
        if a != b:
            arcs[a, b] += n
    base = np.array([vector(w) for w in vocab], dtype=np.int32)
    # A label may occur in more than one qualifying written pair.
    stats = []
    for begin in range(0, len(alphabet), 1000):
        ab = alphabet[begin : begin + 1000]
        scores = ab @ base.T
        i, j = np.array(list(arcs), dtype=int).T
        match = scores[:, i] == scores[:, j]
        pair_count = match.sum(1)
        # Count unique matching values per key and rank of the equality constraints.
        values = np.zeros(len(ab), dtype=int)
        rank = np.zeros(len(ab), dtype=int)
        total = np.zeros(len(ab), dtype=int)
        order = np.sort(scores, axis=1)
        # Count all pairs in each equal-valued class via the squares of the run lengths.
        row, col = np.where(
            np.column_stack((np.ones(len(ab), bool), np.diff(order, axis=1) != 0))
        )
        sizes = np.diff(np.r_[row * order.shape[1] + col, order.size])
        total[:] = np.bincount(row, weights=sizes * (sizes - 1) // 2, minlength=len(ab))
        by_row = defaultdict(list)
        for u, t in zip(*np.where(match)):
            by_row[u].append(t)
        for u, which in by_row.items():
            values[u] = len(set(scores[u, i[which]]))
            labels = {}
            for t in which:
                x, y = i[t], j[t]

                def root(v):
                    while v in labels:
                        v = labels[v]
                    return v

                a, b = root(x), root(y)
                if a != b:
                    rank[u] += 1
                    labels[b] = a
        stats.append(np.array([pair_count, values, rank, total], dtype=np.int32))
    data = np.column_stack(stats)
    return data, dict(
        types=len(vocab), compared=len(arcs), all_pairs=comb(len(vocab), 2)
    )


def places(token_frames, vocab, cover, permutation, constrained):
    hits = []
    pairs = []
    bags = np.array([vector(w) for w in vocab])
    n = len(vocab)
    classes = defaultdict(list)
    for i, w in enumerate(vocab):
        classes[
            (len(w), len(token_frames[w]).bit_length()) if constrained else ()
        ].append(i)
    for i, j in combinations(range(n), 2):
        if np.array_equal(bags[i], bags[j]):
            continue
        if int(permutation[0] @ bags[i]) == int(permutation[0] @ bags[j]):
            pairs.append((i, j))
            if cover[i, j]:
                hits.append([vocab[i], vocab[j], int(cover[i, j])])
    ix, iy = np.array(pairs).T
    trials = []
    rng = np.random.default_rng(176470)
    for begin in range(0, len(permutation), 1000):
        chunk = min(1000, len(permutation) - begin)
        m = np.tile(np.arange(n, dtype=np.int32), (chunk, 1))
        off = int(begin == 0)
        for group in classes.values():
            if len(group) > 1:
                m[off:, group] = rng.permuted(m[off:, group], axis=1)
        t = cover[m[:, ix], m[:, iy]]
        trials.append(np.array([(t > 0).sum(axis=1), t.sum(axis=1)], np.int32))
    return np.column_stack(trials), dict(
        groups=len(classes),
        movable=sum(len(g) for g in classes.values() if len(g) > 1),
        eligible=len(pairs),
        hits=hits,
    )


def main():
    forms = past("BH.ar")
    assert len(forms) == 6494
    a = keys(99999, 176469, True)
    results = {}
    store = {}
    p = {}
    for name, kind in [
        ("definite", "definite"),
        ("long", "long"),
        ("191", "191"),
        ("unique", "definite"),
        ("full", "full"),
    ]:
        g, w, e, c = roster(forms, kind)
        v, stats = all_keys(w, e, a, name == "unique")
        tests = dist(["pairs", "values", "rank", "vocabulary"], v)
        results[name] = dict(stats=stats, key=tests)
        store[name + "/keys"] = v.tolist()
        print(
            name,
            stats,
            [(t["observed"], round(t["null"], 3), t["p"]) for t in tests.values()],
            flush=True,
        )
        if name in {"full", "unique"}:
            continue
        for fix in [True, False]:
            v, meta = places(g, w, c, a, fix)
            tag = "conditional" if fix else "free"
            scores = dist(["pairs", "frames"], v)
            results[name][tag] = dict(test=scores, details=meta)
            store[name + "/" + tag] = v.tolist()
            if fix:
                p.update({name + "/" + k: d["p"] for k, d in scores.items()})
            print(
                tag,
                [(t["observed"], round(t["null"], 3), t["p"]) for t in scores.values()],
                flush=True,
            )
    assert results["full"]["key"]["pairs"]["observed"] == 15
    results["holm"] = holm(p)
    save("slots.json", results)
    save("slots-trials.json.gz", store)


if __name__ == "__main__":
    main()
