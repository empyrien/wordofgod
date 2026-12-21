"""Exact noun pairs, and a random-key check on the general equality hypothesis."""

import csv
import json
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

import numpy as np

from corpus import ROOT

alpha = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
ab = {c: (i % 9 + 1) * 10 ** (i // 9) for i, c in enumerate(alpha)}
ab.update({"ء": 1, "ة": 5, "پ": 2, "چ": 3, "ژ": 7, "گ": 20, "ؤ": 6, "ئ": 10})
idx = {c: alpha.index(ch) for c, v in ab.items() for ch in alpha if ab[ch] == v}


@lru_cache(None)
def val(w):
    return sum(ab[c] for c in w) if all(c in ab for c in w) else -1


def coordinations(t):
    w = t.split()
    for i, b in enumerate(w):
        if i == 0 or b[0] != "و":
            continue
        free = b == "و"
        if free and i + 1 == len(w):
            continue
        a = w[i - 1]
        b = w[i + 1] if free else b[1:]
        if len(a) < 2 or not b or val(a) < 0 or val(b) < 0:
            continue
        yield i, a, b, free


def dictionary():
    d = defaultdict(list)
    with open(ROOT / "two-names" / "names.csv", encoding="utf8") as f:
        for row in csv.DictReader(f):
            d[val(row["noun"])].append(row["noun"])
    pairs = {v[0]: v[1] for n, v in d.items() if n != 10 and len(v) == 2 and v[0] != v[1]}
    assert len(pairs) == 49
    return pairs


def parse(cache):
    pairs = dictionary()
    forward = {p + a: p + b for a, b in pairs.items() for p in ["", "ال"]}
    reverse = {b: a for a, b in forward.items()}
    lookup = set(forward) | set(reverse)
    a = defaultdict(list)
    samples = defaultdict(dict)
    for line in open(cache, encoding="utf8"):
        pin, n, part, t = line.rstrip().split("\t")
        key = pin[:2] + "-" + part
        for i, u, v, free in coordinations(t):
            if u in lookup:
                a[key].append((u, v, pin, int(n), i))
            article = u.startswith("ال")
            if article != v.startswith("ال"):
                continue
            if article:
                u, v = u[2:], v[2:]
            if min(len(u), len(v)) < 2 or u == v:
                continue
            pair = tuple(sorted((u, v)))
            if pair == ("حب", "ود"):
                continue
            row = samples[key].setdefault(pair, [0, 0, 0, pin, int(n), i])
            row[0] += 1
            row[1] += article
            row[2] += free
    stats = {}
    for author in ("BB", "BH"):
        train = defaultdict(Counter)
        for u, v, *_ in a[author + "-train"]:
            train[u][v] += 1
        mode = {u: min(z, key=lambda k: (-z[k], k)) for u, z in train.items()}
        for part in ("train", "reserve"):
            key = author + "-" + part
            stats[key] = {}
            for name, matcher in [("forward", forward), ("reverse", reverse)]:
                rows = [z for z in a[key] if z[0] in matcher]
                hits = [z for z in rows if z[1] == matcher[z[0]]]
                stats[key][name] = dict(
                    opportunities=len(rows),
                    exact=len(hits),
                    types=len({u.removeprefix("ال") for u, *_ in hits}),
                    mode_hits=sum(mode.get(u) == v for u, v, *_ in rows),
                    locations=hits,
                )
    return pairs, stats, samples


def keys():
    rng = np.random.default_rng(3611511)
    true = np.array([ab[c] for c in alpha], dtype="f")
    k = np.tile(true, (10000, 1))
    for i in range(1, len(k)):
        for start in [0, 9, 18]:
            k[i, start : start + 9] = rng.permutation(true[start : start + 9])
    return k.T.copy()


def compare(keys, rows):
    scores = np.zeros((3, keys.shape[1]), dtype="int64")
    hits = []
    counts = np.zeros(3, dtype=int)
    auto = 0
    vectors = []
    properties = []
    for (a, b), r in sorted(rows.items()):
        v = [0] * len(alpha)
        for c in a:
            v[idx[c]] += 1
        for c in b:
            v[idx[c]] -= 1
        if not any(v):
            auto += 1
            continue
        vectors.append(v)
        properties.append((1, r[1] > 0, r[2] > 0))
        if val(a) == val(b):
            hits.append([a, b, val(a), *r])
    # Exact small integer dot products in single precision.
    for start in range(0, len(vectors), 720):
        w = np.asarray(vectors[start : start + 720], dtype="f")
        assert np.abs(w).sum(1).max() < 16000
        flags = np.asarray(properties[start : start + 720], dtype=bool)
        match = (w @ keys) == 0
        for j in range(3):
            counts[j] += flags[:, j].sum()
            scores[j] += match[flags[:, j]].sum(axis=0)
    assert scores[0, 0] == len(hits)
    out = {"unconditional_equalities_removed": auto}
    for label, n, s in zip(["all", "article", "separate"], counts, scores):
        out[label] = {
            "types": int(n),
            "real": int(s[0]),
            "median": float(np.median(s[1:])),
            "q99": float(np.quantile(s[1:], 0.99)),
            "p": float((s >= s[0]).mean()),
        }
    return out, hits


if __name__ == "__main__":
    pairs, stats, samples = parse(sys.argv[1])
    out = Path(sys.argv[2])
    out.mkdir(exist_ok=True)
    training = set(samples["BB-train"]) | set(samples["BH-train"])
    k = keys()
    result = {"dictionary": pairs, "prediction": dict(stats), "test": {}}
    with open(out / "equal.csv", "w", encoding="utf8") as file:
        wr = csv.writer(file, lineterminator="\n")
        wr.writerow(
            "sample a b abjad count both_articles free_waw first_pin paragraph word".split()
        )
        for key, rows in samples.items():
            if key.endswith("reserve"):
                rows = {p: r for p, r in rows.items() if p not in training}
            summaries, examples = compare(k, rows)
            print(key, summaries, flush=True)
            result["test"][key] = summaries
            for hit in examples:
                wr.writerow([key] + hit)
            print(
                {
                    k: {a: b for a, b in z.items() if a != "locations"}
                    for k, z in stats[key].items()
                }
            )
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
