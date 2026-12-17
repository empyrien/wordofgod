"""A descriptive common-factor calculation and a fixed new-pair check."""

from collections import Counter, defaultdict
from itertools import combinations
from math import gcd
import json
import gzip
import sys
from pathlib import Path
import numpy as np
from refrain import works, ab, alpha, val, family, write, save
from refrain_double import PAIR
from refrain_exact import vector


def keys(n, seed, restricted):
    rng = np.random.default_rng(seed)
    a = np.array([ab[c] for c in alpha], dtype=np.int32)
    if not restricted:
        return np.stack([a] + [rng.permutation(a) for _ in range(n)])
    z = np.tile(a, (n + 1, 1))
    for start in (0, 9, 18):
        block = [i for i in range(start, start + 9) if alpha[i] not in "ال"]
        z[1:, block] = rng.permuted(z[1:, block], axis=1)
    assert np.all(z[:, [0, 11, 27]] == a[[0, 11, 27]])
    return z


def enumerate_pairs(corpus, blocked):
    result = defaultdict(list)
    for k, w in corpus.items():
        prior = defaultdict(dict)
        found = set()
        for i in range(2, len(w) - 2):
            x = w[i]
            if (
                not x.startswith("ال")
                or len(x) < 4
                or any(val(c) < 0 for c in w[i - 2 : i + 3])
            ):
                continue
            pool = prior[w[i - 2], w[i + 2]]
            for y, j in pool.items():
                if i - j < 5 or y == x:
                    continue
                pair = tuple(sorted((y, x)))
                if pair not in blocked and pair not in found:
                    result[pair].append([k, j + 1, i + 1])
                    found.add(pair)
            pool.setdefault(x, i)
    return result


def hits(pairs, assignments):
    words = {}
    i = np.array([words.setdefault(a, len(words)) for a, b in pairs])
    j = np.array([words.setdefault(b, len(words)) for a, b in pairs])
    counts = np.stack([vector(w) for w in words])
    for offset in range(0, len(assignments), 128):
        weight = assignments[offset : offset + 128] @ counts.T
        x, y = weight[:, i], weight[:, j]
        good = (x == 2 * y) | (y == 2 * x)
        for r in range(len(good)):
            ii = np.flatnonzero(good[r])
            yield ii, np.minimum(x[r, ii], y[r, ii]).tolist()


def describe(v):
    count = len(v)
    if count < 3:
        return [count, 0, 0, 0, 0]
    values = set(v)
    link = any(2 * a in values for a in v)
    common = large = joined = False
    for a, b, c in combinations(v, 3):
        d = gcd(gcd(a, b), c)
        common |= d > 1
        if d >= 17:
            large = True
            if any(x * 2 in (a, b, c) for x in (a, b, c)):
                joined = True
                break
    return [count, int(common), int(link), int(large), int(joined)]


def evaluate(original, folder):
    w = {
        k: s
        for k, s in works(original)
        if k.startswith("BH") and k != family("BH00154")
    }
    orig = json.loads(
        gzip.decompress((folder / "refrain-double-ledger.json.gz").read_bytes())
    )["BH3"]
    old = defaultdict(list)
    for k, i, j in orig:
        old[tuple(sorted((w[k][i - 1], w[k][j - 1])))].append([k, i, j])
    rows = list(old)
    result = dict(
        old=len(old),
        labels=[
            "doublings",
            "triple with divisor >1",
            "link among three or more",
            "triple with divisor >=17",
            "such triple with link",
        ],
    )
    trials = {}
    for mode in ["free", "restricted"]:
        stats = []
        z = keys(49999, 170051, mode == "restricted")
        for i, (ids, v) in enumerate(hits(rows, z)):
            if i == 0:
                assert sorted(v) == [51, 68, 136]
                result["examples"] = [[rows[j], old[rows[j]]] for j in ids]
                continue
            stats.append(describe(v))
        trials[mode] = stats
        m = np.array(stats)
        result[mode] = {}
        for name, subset in [
            ("three", m[:, 0] == 3),
            ("at_least_three", m[:, 0] >= 3),
            ("all", m[:, 0] >= 0),
        ]:
            result[mode][name] = [int(subset.sum())] + m[subset, 1:].sum(
                axis=0
            ).tolist()
        print(mode, result[mode], flush=True)
    fresh = enumerate_pairs(w, set(old) | {PAIR})
    assert not old.keys() & fresh.keys()
    save(list(fresh.values()), folder / "refrain-factor-new.json.gz")
    pairs = list(fresh)
    tally = []
    for i, (ids, v) in enumerate(hits(pairs, keys(9999, 170052, True))):
        if i == 0:
            result["transfer"] = dict(
                records=sum(map(len, fresh.values())),
                pairs=len(pairs),
                doublings=[
                    dict(
                        pair=pairs[j],
                        locations=fresh[pairs[j]],
                        lower=a,
                        passes=a % 17 == 0,
                        chain=bool({a, 2 * a} & {68, 136, 272}),
                    )
                    for j, a in zip(ids, v)
                ],
            )
        tally.append(sum(a % 17 == 0 for a in v))
    trials["new"] = tally[1:]
    result["transfer"].update(
        observed=tally[0],
        p=sum(x >= tally[0] for x in tally) / len(tally),
        frequency=Counter(tally[1:]),
    )
    print(
        "new pairs",
        len(pairs),
        len(result["transfer"]["doublings"]),
        tally[0],
        result["transfer"]["p"],
    )
    save(trials, folder / "refrain-factor-trials.json.gz")
    write(result, folder / "refrain-factor.json")


if __name__ == "__main__":
    evaluate(sys.argv[1], Path(sys.argv[2]))
