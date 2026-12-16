"""Half-difference within the Arabic prayer, plus the two cross-text constraints.
Simultaneous choices across all document classes use one key per draw.
"""

import sys
from collections import Counter, defaultdict
import numpy as np
from number_lookup import write
from measure_random import TRIALS, SEED, fixed_sources, vector, matrix
from measure_sweep import prepare
from partners import alpha
from positions import val
from paired import C1, C2, COMP


def split(s, width):
    w = s.split()
    for j in range(1, len(w)):
        if len("".join(w[:j])) == width:
            return w[:j], w[j:]
    raise ValueError(s)


def arrays(seen, frames):
    references = defaultdict(list)
    for a, book in sorted(seen.items()):
        for t, rr in book.items():
            for k, i, j, n, m in rr:
                references[t, n, m].append([k, i, j])
    keys = sorted(references)
    assert len(keys) == 114
    rows = [split(t, n) for t, n, m in keys]
    for (u, v), (s, n, m) in zip(rows, keys):
        assert len(u) >= 3 and len(v) >= 3 and len("".join(v)) == m
    ix = keys.index((C1 + " " + C2, 19, 19))
    left, cuts = matrix([x for x, y in rows])
    right = np.stack([vector("".join(y)) for x, y in rows])
    paired = prepare([t for t, n, m in keys])[0]
    pool = sorted(set().union(*frames.values()))
    assert len(pool) == 5499 and COMP in pool
    comp = prepare(pool)[0]
    groups = dict(
        original=[ix],
        n19=[i for i, (_, n, m) in enumerate(keys) if n == m == 19],
        all=list(range(len(keys))),
    )
    return keys, references, groups, rows, right - left, cuts, paired, comp


def proof(keys, refs, rows):
    out = []
    for k, (x, y) in zip(keys, rows):
        a, b = val("".join(x)), val("".join(y))
        p = [val("".join(x[:j])) for j in range(1, len(x))]
        dif = b - a
        fits = [[i, f] for i, v in enumerate(p, 1) for f in [-3, -2, -1, 1, 2, 3] if v * f == dif]
        out.append(
            dict(
                where=refs[k][0],
                occurrences=len(refs[k]),
                lengths=k[1:],
                left=a,
                right=b,
                difference=dif,
                opening=p,
                exact=dif == 2 * p[1],
                other=fits,
            )
        )
    return out


def test_batch(w, groups, diff, cuts, paired, comp):
    x = w @ diff.T
    out = Counter()
    c = w @ cuts.reshape(-1, 28).T
    c = c.reshape((len(w), len(diff), -1))
    m = c > 0
    exact = x == 2 * c[:, :, 1]
    key = x[:, :, None]
    # Include only the interior positions of the first half.
    eligible = m & (
        (key == c)
        | (key == 2 * c)
        | (key == 3 * c)
        | (key == -c)
        | (key == -2 * c)
        | (key == -3 * c)
    )
    broad = np.any(eligible, axis=2)
    for name, indices in groups.items():
        for kind, flag in (
            ("opening", exact),
            ("any_cut_plus2", np.any(m & (key == 2 * c), axis=2)),
            ("any_cut_factor", broad),
        ):
            tag = name + "_" + kind
            out[tag] = int(np.any(flag[:, indices], axis=1).sum())
    for label, sel in (("opening", exact), ("any_cut_factor", broad)):
        row, col = np.nonzero(sel)
        # Only rows where the balance already holds can meet the simultaneous test.
        need = np.einsum("ij,ji->i", w[row].astype(np.int64), paired[:, col])
        hit = np.any((w[row].astype(np.int64) @ comp) == need[:, None], axis=1)
        out["with_both_sums_" + label] = int(len(np.unique(row[hit])))
    return out


def draw(kind):
    rng = np.random.default_rng(SEED)
    w = np.array([val(x) for x in alpha], dtype=np.int32)
    out = np.tile(w, (TRIALS, 1))
    if kind == "all":
        rng.permuted(out, axis=1, out=out)
    elif kind == "within_magnitude":
        for start in range(0, 27, 9):
            out[:, start : start + 9] = rng.permuted(out[:, start : start + 9], axis=1)
    elif kind == "common_held":
        movable = [j for j, x in enumerate(alpha) if x not in "الهوي"]
        out[:, movable] = rng.permuted(out[:, movable], axis=1)
    else:
        raise ValueError(kind)
    return out


def run(*paths):
    seen, frames, *_ = fixed_sources(*paths)
    keys, refs, groups, rows, *data = arrays(seen, frames)
    original = np.array([[val(x) for x in alpha]], dtype=np.int32)
    obs = test_batch(original, groups, *data)
    demo = proof(keys, refs, rows)
    assert obs["original_opening"] == obs["with_both_sums_opening"] == 1
    nulls = {}
    for kind in ["all", "within_magnitude", "common_held"]:
        weights = draw(kind)
        c = Counter()
        for off in range(0, TRIALS, 512):
            c.update(test_batch(weights[off : off + 512], groups, *data))
        nulls[kind] = c
    return dict(
        draws_per_family=TRIALS,
        seed=SEED,
        groups={k: len(v) for k, v in groups.items()},
        standard=obs,
        runs=nulls,
        records=demo,
    )


if __name__ == "__main__":
    write(run(*sys.argv[1:5]), sys.argv[5])
