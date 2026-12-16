"""Repeat the whole grammar/quotation comparison under 99,999 common alphabet permutations."""

from collections import Counter
import numpy as np
import sys
from measure_random import fixed_sources, vector, TRIALS, SEED
from paired import COMP, C1, C2
from positions import val
from partners import alpha
from number_lookup import write

# Exact encoding. Prefix * 2^24 + full value.
# Use the low-cost residue lookup only to shortlist candidates. Always verify the full integer.
BASE = 2**24
TABLE = 65521
R = " ".join([C1, C2])


def vec(s):
    w = s.split()
    assert 3 <= len(w) and len(s) * 1000 < BASE
    return vector("".join(w)).astype(np.int64) + BASE * vector(w[0] + w[1])


def prepare(f):
    x = np.stack([vec(t) for t in f], axis=1).copy()
    first = np.stack([vector(t.split()[0]) for t in f]).astype(np.int64)
    return x, first


def batch(w, frames, pairs):
    # Bound memory for all large families. Query matches even in the presence of duplicates.
    a = w @ frames[0]
    b = w @ pairs[0]
    u = np.arange(len(w))[:, None]
    present = np.zeros((len(w), TABLE), dtype="bool")
    present[u, b % TABLE] = True
    r, l = np.nonzero(present[u, a % TABLE])
    ok, h = np.nonzero(a[r, l, None] == b[r])
    row, left = r[ok], l[ok]
    shift = np.abs(np.einsum("ij,ij->i", w[row], frames[1][left] - pairs[1][h])) == 11
    return row, left, h, shift


def trial(seen, phrases, iterations=TRIALS):
    # Build nested families with the discovery contrast and quotation first.
    def uniq(seq):
        return list(dict.fromkeys(seq))

    focal = sorted(s for s, ls in seen["BB"].items() if ls[0][-2:] == (19, 19))
    frames = uniq([COMP, *sorted(phrases["BH"]), *sorted(phrases["BB"]), *sorted(phrases["AB"])])
    pairs = uniq([R, *focal, *sorted(seen["BB"]), *sorted(seen["BH"]), *sorted(seen["AB"])])
    assert len(focal) == 5 and len(phrases["BH"]) == 2991 and len(seen["BB"]) == 71
    groups = {
        "prayer": (2991, 1),
        "paired19": (2991, 5),
        "all_BB": (2991, 71),
        "all": (len(frames), len(pairs)),
    }
    w = np.asarray([val(ch) for ch in alpha], dtype=np.int64)
    v = np.tile(w, (iterations, 1))
    np.random.default_rng(SEED).permuted(v, axis=1, out=v)
    inx = prepare(frames)
    outx = prepare(pairs)

    def counts(data):
        row, i, j, shift = data
        c = Counter()
        for name, (n, m) in groups.items():
            hit = (i < n) & (j < m)
            for label, gate in [
                ("all", hit),
                ("other_edges", hit & ((i != 0) | (j != 0))),
                ("other_texts", hit & (i != 0) & (j != 0)),
            ]:
                for suffix, keep in [("", gate), ("_11", gate & shift)]:
                    k = name + "_" + label + suffix
                    c[k] = len(np.unique(row[keep]))
                    c[k + "_events"] = int(keep.sum())
        return c

    obs = batch(w[None, :], inx, outx)
    assert len(obs[0]) == 1 and all(x[0] == 0 for x in obs[:3]) and obs[3][0]
    total = Counter()
    for start in range(0, iterations, 128):
        total.update(counts(batch(v[start : start + 128], inx, outx)))
    return dict(draws=iterations, seed=SEED, shapes=groups, observed=counts(obs), shuffles=total)


if __name__ == "__main__":
    pairs, frames, *_ = fixed_sources(*sys.argv[1:5])
    write(trial(pairs, frames), sys.argv[5])
