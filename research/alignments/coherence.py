"""Intact sentences as adjacent units. See coherence-plan.md."""

from collections import Counter, defaultdict
from pathlib import Path
from math import log, sqrt
from itertools import groupby
import sys
import numpy as np
from sentences import panels, save
from reading import train, lookup
from structures import reference, N
from materials import holm

SCORES = ("content", "phrase", "continuation", "ascending", "descending")
SCOPES = ("within", "across")
BASE = 10**9


def tri(sentence):
    w = sentence.words
    return set(zip(w, w[1:], w[2:]))


def similarity(rows, models):
    """Vocabularies are computed on the retained units of the same panel."""
    n = len(rows)
    inv = [defaultdict(list), defaultdict(list)]
    for i, u in enumerate(rows):
        for M, words in zip(inv, (set(u.words), tri(u))):
            for w in words:
                M[w].append(i)
    d = np.zeros((n, n))
    g = np.zeros((n, n), dtype=bool)
    for token, v in sorted(inv[0].items()):
        if 10 * len(v) <= n:
            d[np.ix_(v, v)] += log(n / len(v)) ** 2
    for v in inv[1].values():
        if 2 <= len(v) and 10 * len(v) <= n:
            g[np.ix_(v, v)] = True
    norm = np.sqrt(d.diagonal().copy())
    norm[norm == 0] = 1
    d = np.rint(d / norm[:, None] / norm[None, :] * BASE).astype(np.int64)
    words = [u.words[-1] for u in rows] + [u.words[0] for u in rows]
    joins = []
    for tag in ("ar", "fa"):
        w, t = lookup(models[tag], words)
        joins.append(t[w[:n, None], w[None, n:]])
    return d, g, np.maximum(*joins)


def order(v, work, scope):
    if scope == "across":
        o = np.argsort(v, axis=1, kind="stable")
    else:
        assert np.max(v) < 10**9 and np.min(v) >= 0
        o = np.argsort(
            v.astype(np.int64) + 10**9 * work[None, :], axis=1, kind="stable"
        )
    i = o[:, :-1]
    j = o[:, 1:]
    yes = work[i] != work[j]
    return i, j, yes if scope == "across" else ~yes


def edge_scores(i, j, mask, m):
    d, g, c = m
    count = mask.sum(1)
    assert np.all(count > 0)

    def mean(a, scale=1):
        # int64 sums make ties invariant to order and platform-specific reductions.
        return (a * mask).sum(1, dtype=np.int64) / (count * scale)

    a = mean(c[i, j], 10**6)
    b = mean(c[j, i], 10**6)
    return np.array(
        [mean(d[i, j], BASE), mean(g[i, j]), np.maximum(a, b), a, b, count]
    ).T


def evaluate(values, work, mat):
    return np.array([edge_scores(*order(values, work, s), mat) for s in SCOPES])


def compare(v):
    out = {}
    for i, name in enumerate(SCORES):
        x = v[:, i]
        out[name] = {
            "observed": float(x[0]),
            "mean": float(x[1:].mean()),
            "q025_50_975": np.quantile(x[1:], [0.025, 0.5, 0.975]).tolist(),
            "more": int(np.sum(x[1:] > x[0])),
            "ties": int(np.sum(x[1:] == x[0])),
            "n": len(x) - 1,
            "p": float(np.mean(x >= x[0])),
        }
    out["edges"] = int(v[0, -1])
    return out


def local_orders(totals, length, work, seed, n, calibration=False):
    rng = np.random.default_rng(seed)
    v = np.arange(len(work)) if calibration else totals
    out = np.broadcast_to(v, (n + 1, len(v))).copy()
    rest = []
    for k, ii in groupby(range(len(v)), lambda i: work[i]):
        group = list(ii)
        if calibration:
            parts = [group]
        else:
            ids = sorted(group, key=lambda i: (length[i], i))
            parts = [
                [ids[i] for i in part]
                for _, part in groupby(range(len(ids)), lambda i: 10 * i // len(ids))
            ]
        for part in parts:
            if len(part) > 1:
                out[1:, part] = rng.permuted(
                    np.broadcast_to(v[part], (n, len(part))), axis=1
                )
            else:
                rest.extend(part)
    assert np.array_equal(out[0], v)
    return out, rest


def example(rows, totals, work, scope, m):
    a, b, mask = order(totals[None, :], work, scope)
    i = a[mask]
    j = b[mask]
    d, g, c = m
    out = {}
    for name, v in (
        ("content", d[i, j]),
        ("phrase", g[i, j]),
        ("ascending", c[i, j]),
        ("descending", c[j, i]),
    ):
        top = np.argsort(-v.astype(np.int64), kind="stable")[:5]
        display = []
        for t in top:
            x = int(i[t])
            y = int(j[t])
            if name == "descending":
                x, y = y, x
            u = rows[x]
            w = rows[y]
            display.append(
                dict(
                    pair=[u.label, w.label],
                    totals=[int(totals[x]), int(totals[y])],
                    anchors=[u.anchor, w.anchor],
                    numerator=int(v[t]),
                    shared_words=len(set(u.words) & set(w.words)),
                    shared_trigrams=len(tri(u) & tri(w)),
                    join=[u.words[-1], w.words[0]],
                )
            )
        out[name] = display
    return out


def direct(rows, models, values, scope):
    words = [set(u.words) for u in rows]
    phrases = [tri(u) for u in rows]
    n = len(rows)
    wt = Counter(w for x in words for w in x)
    frequency = Counter(w for x in phrases for w in x)
    vect = [{w: log(n / wt[w]) for w in t if 10 * wt[w] <= n} for t in words]
    norm = [sqrt(sum(z * z for z in v.values())) or 1 for v in vect]

    def join(i, j):
        return max(
            m.weight(rows[i].words[-1], rows[j].words[0]) for m in models.values()
        )

    def key(i):
        return (rows[i].work if scope == "within" else "", values[i], i)

    ids = sorted(range(n), key=key)
    a = b = c = d = count = 0
    for i, j in zip(ids, ids[1:]):
        if (rows[i].work == rows[j].work) != (scope == "within"):
            continue
        a += (
            sum(vect[i][w] * vect[j][w] for w in vect[i].keys() & vect[j].keys())
            / norm[i]
            / norm[j]
        )
        b += int(any(10 * frequency[t] <= n for t in phrases[i] & phrases[j]))
        c += join(i, j)
        d += join(j, i)
        count += 1
    v = [a, b, max(c, d) / 1e6, c / 1e6, d / 1e6]
    return [x / count for x in v] + [count]


def plot(rows, m, work, values, block=160):
    assert values.shape[1] == len(rows)
    return np.concatenate(
        [
            evaluate(values[i : i + block], work, m)
            for i in range(0, len(values), block)
        ],
        axis=1,
    )


def calibration(rows, m, work, totals, length, seed, n):
    o, _ = local_orders(totals, length, work, seed, n, True)
    mask = np.array([r.follow for r in rows[1:]])
    assert not np.any((work[1:] != work[:-1]) & mask)
    vals = []
    for i in range(0, len(o), 160):
        z = o[i : i + 160]
        assert np.array_equal(work[z], np.broadcast_to(work, z.shape))
        vals.append(
            edge_scores(
                z[:, :-1], z[:, 1:], np.broadcast_to(mask, (len(z), len(mask))), m
            )
        )
    return compare(np.vstack(vals))


def assess(rows, models, seed, n=N):
    work = np.unique([u.work for u in rows], return_inverse=True)[1].reshape(-1)
    assert np.all(np.diff(work) >= 0)
    m = similarity(rows, models)
    vec = np.array([u.counts for u in rows], dtype=np.int64)
    length = vec.sum(1)
    totals = np.array([u.total for u in rows])
    ref = evaluate(np.stack((totals, length, np.arange(len(rows)))), work, m)
    out = {
        "units": len(rows),
        "calibration": calibration(rows, m, work, totals, length, seed + 2, n),
    }
    for j, scope in enumerate(SCOPES):
        out[scope] = {
            "length": ref[j, 1].tolist(),
            "source": ref[j, 2].tolist(),
            "examples": example(rows, totals, work, scope, m),
        }
    for key, keys in reference(n):
        values = keys @ vec.T
        result = plot(rows, m, work, values)
        assert np.array_equal(result[:, 0], ref[:, 0])
        for j, scope in enumerate(SCOPES):
            for t in (0, 1):
                want = direct(rows, models, values[t], scope)
                assert np.allclose(want, result[j, t], atol=5.1e-10, rtol=0), (
                    want,
                    result[j, t],
                )
            out[scope][key] = compare(result[j])
    v, rest = local_orders(totals, length, work, seed, n)
    out["fixed_local_singletons"] = len(rest)
    result = plot(rows, m, work, v)
    assert np.array_equal(result[:, 0], ref[:, 0])
    for j, scope in enumerate(SCOPES):
        out[scope]["local"] = compare(result[j])
    return out


def planted():
    # In source order just one edge is a designed continuation, in value order all are.
    totals = np.array([30, 10, 20, 40])
    m = np.zeros((4, 4), dtype=int)
    m[[1, 2, 0], [2, 0, 3]] = 10**6
    work = np.array([0, 0, 0, 0])
    x = edge_scores(
        *order(np.stack((totals, np.arange(4))), work, "within"), (m, m > 0, m)
    )
    assert x[:, 2].tolist() == [1.0, 1 / 3] and x[:, 4].tolist() == [0.0, 0.0]


def run(folder, path, ab, n=N):
    planted()
    models, meta = train(path, ab)
    data, _ = panels(folder)
    results = {
        k: assess([u for u in panel if not u.earlier], models, 184711 + i, n)
        for i, (k, panel) in enumerate(data.items())
    }
    adjusted = {}
    for method in ["matched", "local", "unrestricted"]:
        adjusted[method] = holm(
            {
                k + "." + s + "." + name: ex[s][method][name]["p"]
                for k, ex in results.items()
                for s in SCOPES
                for name in SCORES[:3]
            }
        )
    return dict(
        training=meta, columns=list(SCORES) + ["edges"], panels=results, holm=adjusted
    )


if __name__ == "__main__":
    folder, path, ab, out = map(Path, sys.argv[1:])
    save(out / "coherence.json", run(folder, path, ab))
