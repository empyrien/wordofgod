"""Among actual adjacent four-word lines with the same third word, count arithmetic matches under common keys."""

from collections import Counter
import sys
import numpy as np
from measure_random import vector, SEED, TRIALS
from balance_random import draw
from partners import alpha
from positions import val
from number_lookup import write
from other_balance_calls import rows, HALVES


def sets(cls, paths):
    found = {}
    for k, n, w in rows(cls, *paths):
        for j in range(len(w) - 7):
            if w[j + 2] != w[j + 6]:
                continue
            x, y = w[j : j + 4], w[j + 4 : j + 8]
            if x in HALVES or y in HALVES or x == y:
                continue
            if val("".join(x)) < 0 or val("".join(y)) < 0:
                continue
            found.setdefault((x, y), [k, n, j + 1])
    return found


def delta(x, y, cut=2, factor=2):
    return vector("".join(y)) - vector("".join(x)) - factor * vector("".join(x[:cut]))


def make(found):
    tags = []
    vectors = []
    for x, y in found:
        a, b = len("".join(x)), len("".join(y))
        ids = {"free"}
        if 16 <= a <= 22 and 16 <= b <= 22:
            ids.add("range")
            if a == b:
                ids.add("same")
                if a in (17, 19):
                    ids.add(str(a))
        tags.append(ids)
        vectors.append(delta(x, y))
    n = len(tags)
    for (x, y), t in zip(found, tags[:n]):
        if "17" in t:
            tags.append({"alternative_17"})
            vectors.append(delta(x, y, 3, 3))
    # Group identical linear forms so that large families do not require repeated dot products.
    mat = np.stack(vectors)
    unique, inds = np.unique(mat, axis=0, return_inverse=True)
    inds = inds.reshape(-1)
    counts = {
        key: np.bincount(inds, weights=[key in ts for ts in tags], minlength=len(unique)).astype(
            np.int32
        )
        for key in ["19", "17", "alternative_17", "same", "range", "free"]
    }
    assert max(np.sum(np.abs(unique), axis=1)) * 1000 < 2**24
    return unique.T.copy(), counts


def stats(w, vectors, counts, observed):
    fast = vectors.astype(np.float32)
    data = {g: Counter() for g in counts}
    # Common key for all sites. Max intermediate value is much smaller than 2^24.
    for off in range(0, len(w), 256):
        sub = w[off : off + 256]
        hit = (sub.astype(np.float32) @ fast) == 0
        if off == 0:
            assert np.array_equal(hit[:8], sub[:8] @ vectors == 0)
        r, c = np.nonzero(hit)
        for group, weights in counts.items():
            z = np.bincount(r, weights=weights[c], minlength=len(sub)).astype(np.int32)
            data[group].update(map(int, z))
    result = {}
    for group, h in data.items():
        n = sum(h.values())
        assert n == TRIALS
        result[group] = dict(
            mean=sum(a * m for a, m in h.items()) / n,
            tail=sum(m for a, m in h.items() if a >= observed[group]),
            distribution=dict(sorted(h.items())),
        )
    return result


def compare(cls, paths):
    a = sets(cls, paths)
    mat, c = make(a)
    standard = np.array([val(x) for x in alpha])
    s = standard @ mat == 0
    obs = {key: int(g[s].sum()) for key, g in c.items()}
    return dict(
        distinct=len(a),
        different_tests=mat.shape[1],
        counts={k: int(np.sum(x)) for k, x in c.items()},
        obs=obs,
        nulls={
            policy: stats(draw(policy), mat, c, obs) for policy in ["all", "within_magnitude"]
        },
    )


if __name__ == "__main__":
    result = dict(key=SEED, n=TRIALS, classes={})
    for cls in ("BH", "BB", "AB", "IT"):
        result["classes"][cls] = compare(cls, sys.argv[1:4])
        print(cls, result["classes"][cls]["obs"], flush=True)
    write(result, sys.argv[4])
