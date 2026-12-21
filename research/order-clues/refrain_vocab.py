"""Permutation of labels on the observed word graph, with letter values fixed."""

from collections import Counter, defaultdict
from pathlib import Path
import sys
import json
import gzip
import numpy as np
from refrain import works, write, val, save


def graph(entries, matched):
    degree = Counter()
    node = {}
    for k, x, y in entries:
        for term in (x, y):
            degree[k, term] += 1
            node.setdefault((k, term), len(node))
    bins = defaultdict(list)
    words = {}
    labels = []
    for (k, x), i in node.items():
        code = (k, len(x), degree[k, x].bit_length()) if matched else k
        bins[code].append(i)
        labels.append(words.setdefault(x, len(words)))
    labels = np.array(labels, dtype=np.int64)
    values = np.array([val(x) for x in words])
    u = np.array([node[k, x] for k, x, y in entries])
    v = np.array([node[k, y] for k, x, y in entries])
    counts = Counter(k for k, x, y in entries)
    omit = {k for k, n in counts.most_common(3)}
    keep = np.array([k not in omit for k, x, y in entries])
    groups = np.cumsum(list(counts.values())) - 1
    exchangeable = np.zeros(len(node), bool)
    chunks = defaultdict(list)
    for b in bins.values():
        if len(b) > 1:
            exchangeable[b] = True
            chunks[len(b)].append(b)
    blocks = [np.array(t) for t in chunks.values()]
    moved = exchangeable[u] | exchangeable[v]
    starts = np.r_[0, groups[:-1] + 1]

    def measure(z):
        a = z[u]
        b = z[v]
        p = values[a]
        q = values[b]
        same = (2 * p == q) | (2 * q == p)
        i = a[same]
        j = b[same]
        code = np.minimum(i, j) * len(words) + np.maximum(i, j)
        return [
            len(np.unique(code)),
            int(same.sum()),
            int((same & moved).sum()),
            int(np.logical_or.reduceat(2 * p == q, starts).sum()),
            len(np.unique(code[keep[same]])),
        ]

    obs = measure(labels)
    rng = np.random.default_rng(171219)
    trials = []
    for _ in range(1999):
        z = labels.copy()
        for block in blocks:
            z[block] = rng.permuted(labels[block], axis=1)
        trials.append(measure(z))
    x = np.array(trials)
    return dict(
        omit=sorted(omit),
        edges=len(u),
        exchangeable_edges=int(moved.sum()),
        observed=obs,
        mean=x.mean(axis=0).tolist(),
        p=((1 + (x >= obs).sum(axis=0)) / 2000).tolist(),
        quantiles=np.quantile(x[:, 0], [0.025, 0.5, 0.975]).tolist(),
    ), trials


def study(original, other, out):
    recorded = json.loads(
        gzip.decompress((out / "refrain-double-ledger.json.gz").read_bytes())
    )
    directory = json.loads((out / "refrain-direction.json").read_text())
    results = dict(
        labels=[
            "distinct pairs",
            "edges with a doubling",
            "doubling edges with movable endpoint",
            "forward works",
            "distinct pairs without top three",
        ]
    )
    sims = {}
    for lab in ["BB", "BH", "AB"]:
        rows = recorded[lab + "3"]
        need = {k for k, i, j in rows}
        corpus = {
            k: w
            for k, w in works(
                other if lab == "AB" else original, lab if lab == "AB" else None
            )
            if k in need
        }
        entries = [(k, corpus[k][i - 1], corpus[k][j - 1]) for k, i, j in rows]
        results[lab] = {}
        for mode in ["matched", "work"]:
            z, trials = graph(entries, mode == "matched")
            assert z["observed"][0] == directory[lab]["free"]["observed"][3]
            assert z["observed"][3] == directory[lab]["free"]["observed"][0]
            results[lab][mode] = z
            sims[lab + "-" + mode] = trials
            print(
                lab,
                mode,
                z["observed"],
                z["mean"],
                z["p"],
                z["exchangeable_edges"],
                flush=True,
            )
    save(sims, out / "refrain-vocab-trials.json.gz")
    write(results, out / "refrain-vocab.json")


if __name__ == "__main__":
    study(*sys.argv[1:3], Path(sys.argv[3]))
