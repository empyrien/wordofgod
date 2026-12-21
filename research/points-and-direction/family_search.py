"""Measure recurrence in the full multiplier search under decimal-band relabeling."""

from collections import defaultdict
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np

from connector import FAMILY
from ladder import ABC, HIGH, LOW, weight
from nine import stem
from sources import HERE, save, table, works

DRAWS = 999
SEED = 20261220
FIELDS = "distinct starts shared family opposite exclusive opposite_family exclusive_family updown updown_repeat".split()


def alphabet(draws):
    # Values, including hamza=one, all free within decimal bands.
    rng = np.random.default_rng(SEED)
    original = np.array(list(ABC.values()), dtype=int)
    choices = np.tile(original, (draws, 1))
    for n in range(1, 5):
        g = [i for i, b in enumerate(original) if len(str(b)) == n]
        choices[:, g] = rng.permuted(choices[:, g], axis=1)
    return np.vstack([original, choices])


def inputs(collection, path, draws):
    vocab = {"": 0}
    char = {t: i for i, t in enumerate(ABC)}
    fam = {}
    keys = []
    with (path / "text").open("w") as buf:
        for x in works(collection):
            if x.author != "BH":
                continue
            keys.append(x.key)
            group = FAMILY.get(x.key, x.key)
            buf.write(f"{fam.setdefault(group, len(fam))} {len(x.w)}\n")
            for t in x.w:
                v = vocab.setdefault(t, len(vocab)) if weight(t) else 0
                buf.write(f"{v} {int(bool(HIGH.search(t)))} {int(bool(LOW.search(t)))}\n")
    with (path / "inputs").open("wb") as out:
        out.write(f"{len(vocab)} {len(keys)} {len(ABC)} {1 + draws}\n".encode())
        for t in vocab:
            src = stem(t)
            out.write((str(len(src)) + " " + " ".join(str(char[c]) for c in src) + "\n").encode())
        out.write((path / "text").read_bytes())
        for row in alphabet(draws):
            out.write((" ".join(str(c) for c in row) + "\n").encode())
    return keys, list(vocab)


def compile_run(collection, path, draws):
    exe = path / "compare"
    subprocess.run(
        ["c++", "-O3", "-std=c++17", str(HERE / "return_search.cpp"), "-o", str(exe)], check=True
    )
    keys, types = inputs(collection, path, draws)
    with (path / "inputs").open("rb") as source:
        results = subprocess.run([str(exe)], stdin=source, text=True, capture_output=True, check=True)
    counts = defaultdict(list)
    observations = defaultdict(list)
    for line in results.stdout.splitlines():
        tag, *r = line.split()
        values = list(map(int, r))
        if tag == "N":
            frames = values[0]
        elif tag == "S":
            sample, g, *s = values
            assert len(s) == len(FIELDS) and sample == len(counts[g])
            counts[g].append(s)
        elif tag == "H":
            g, d, a, b, c, i, j, h, later, last, u, v = values
            observations[keys[d]].append((g, types[a], types[b], types[c], i, j, h, later, last, u, v))
        else:
            raise ValueError(tag)
    assert len(counts[1]) == len(counts[0]) == draws + 1
    return frames, counts, observations


def summarize(counts):
    out = {}
    for g, label in ((0, "all"), (1, "first")):
        trials = counts[g][1:]
        data = []
        for j, col in enumerate(FIELDS):
            true = counts[g][0][j]
            ctrl = [r[j] for r in trials]
            data.append(
                [
                    label,
                    col,
                    true,
                    len(ctrl),
                    sum(k >= true for k in ctrl),
                    sum(ctrl) / len(ctrl),
                    min(ctrl),
                    float(np.median(ctrl)),
                    max(ctrl),
                ]
            )
        out[label] = data
    return out


def records(collection, observed):
    # Verify again by direct Python extraction, including the full greedy
    # detector from nine.py. Its counts have to agree on the true alphabet.
    rows = []
    for x in works(collection):
        if x.key not in observed:
            continue
        w = x.w
        for g, a, b, c, i, j, h, later, last, up, down in observed[x.key]:
            ps = (i, j, h, later, last)
            assert i < j < h < later < last and last - i < 250
            assert [w[t] for t in ps] == [a, b, c, b, a]
            k = weight(b) // weight(a)
            assert weight(a) * k == weight(b) and weight(b) * k == weight(c) and 2 <= k <= 19
            assert bool(up) == (
                any(HIGH.search(t) for t in w[i + 1 : h])
                and any(LOW.search(t) for t in w[h + 1 : last])
            )
            assert bool(down) == (
                any(LOW.search(t) for t in w[i + 1 : h])
                and any(HIGH.search(t) for t in w[h + 1 : last])
            )
            if g:
                assert not any(weight(t) == weight(b) for t in w[i + 1 : j])
                assert not any(weight(t) == weight(c) for t in w[j + 1 : h])
                assert b not in w[h + 1 : later] and a not in w[later + 1 : last]
            rows.append(
                [
                    "first" if g else "all",
                    x.key,
                    FAMILY.get(x.key, x.key),
                    k,
                    weight(a),
                    x.refs(ps),
                    a,
                    b,
                    c,
                    last - i + 1,
                    up,
                    down,
                ]
            )
    return rows


def main(collection):
    with tempfile.TemporaryDirectory(prefix="term-recurrence-") as d:
        frames, counts, hits = compile_run(collection, Path(d), DRAWS)
        rows = records(collection, hits)
    same = defaultdict(set)
    forms = defaultdict(set)
    for rule, source, fam, k, b, loc, a, t, c, dist, up, down in rows:
        same[rule, a, t, c].add(source)
        forms[rule, a, t, c].add(fam)
    table(
        "return-words.csv",
        "rule source family factor base positions first second middle span updown downup records families",
        [r + [len(same[r[0], *r[6:9]]), len(forms[r[0], *r[6:9]])] for r in rows],
    )
    summary = summarize(counts)
    table(
        "return-summary.csv",
        "mode statistic observed draws at_least mean minimum median maximum",
        summary["all"] + summary["first"],
    )
    table(
        "return-draws.csv",
        "rule sample " + " ".join(FIELDS),
        [
            [label, i, *score]
            for g, label in ((0, "all"), (1, "first"))
            for i, score in enumerate(counts[g])
        ],
    )
    save(
        "return-search.json",
        dict(
            seed=SEED,
            frames=frames,
            draws=DRAWS,
            original=ABC,
            choices="within decimal bands including both one-valued letters",
            definitions=FIELDS,
        ),
    )
    print(frames, len(rows))


if __name__ == "__main__":
    main(*sys.argv[1:])
