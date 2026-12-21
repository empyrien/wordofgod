"""Stress tests for the 187 / 1274 observation. Arithmetic and verbal controls."""

import sys
from collections import Counter, defaultdict
import numpy as np
from circle_text import joined, conjunctions, quran, BASMALA
from partners import alpha, idx
from positions import val
from paired import C1, C2, COMP
from measure import phrase_frames
from number_lookup import write
from two_totals import prefix
from boundaries import works, source, find, bare
from functools import lru_cache

TRIALS = 99999
SEED = 1274187
A = COMP.split()
B = (C1 + " " + C2).split()


def fixed_sources(cache, extra, simple, book):
    q = quran(simple, "simple")
    qref = source(q)
    by_key = defaultdict(list)
    for r, t in q.items():
        if r.split(".")[0] != "1" and r.endswith(".1") and t[:4] == BASMALA.split():
            t = t[4:]
        a, b = map(int, r.split("."))
        for i in range(len(t) - 2):
            by_key[bare(tuple(t[i : i + 3]))].append((a, b, tuple(t[i:])))

    @lru_cache(None)
    def ends(x):
        return {(a, b) for a, b, z in by_key[bare(x[:3])] if bare(z) == bare(x)}

    @lru_cache(None)
    def starts(x):
        # Verify verse start using full source, allowing chapter-initial basmalas.
        return {
            (a, b)
            for a, b, z in by_key[bare(x[:3])]
            if bare(z[: len(x)]) == bare(x)
            and (
                len(z) == len(q[f"{a}.{b}"])
                or (
                    b == 1
                    and len(z) + 4 == len(q[f"{a}.{b}"])
                    and q[f"{a}.{b}"][:4] == BASMALA.split()
                )
            )
        }

    seen = defaultdict(lambda: defaultdict(list))
    frames = defaultdict(lambda: defaultdict(list))
    near = []
    window = []
    for k, i, t in works(cache, extra, book):
        w = conjunctions(t).split()
        if k == "BH02611" and i == 4:
            j = w.index("بميزان")
            assert w[j : j + 7] == A
            for n in range(-3, 4):
                for m in range(-3, 4):
                    near.append(w[j + n : j + 7 + m])
            window = [w[j : j + 7] for j in range(len(w) - 6)]
        if "را" in w:
            for j, s in phrase_frames(w):
                if s - j >= 3:
                    part = " ".join(w[j:s])
                    if val(joined(part)) > 0:
                        frames[k[:2]][part].append((k, i, j + 1))
        seq = find(w, qref)
        d = {j: x for j, x, _, _ in seq}
        for j, x in d.items():
            y = d.get(j + len(x))
            if not y or any(not 16 <= len("".join(s)) <= 22 for s in [x, y]):
                continue
            consecutive = any((a, b + 1) in starts(y) for a, b in ends(x))
            if not consecutive:
                seen[k[:2]][" ".join(x + y)].append(
                    (k, i, j + 1, len("".join(x)), len("".join(y)))
                )
    assert len(near) == 49 and near[24] == A
    return seen, frames, near, window


def score_frames(seen, frames, proof):
    ar = defaultdict(list)
    for a, ls in seen.items():
        for s, refs in ls.items():
            ar[val(joined(s))].append((a, s, refs[0]))
    counts = defaultdict(Counter)
    both = []
    for a, ls in sorted(frames.items()):
        for z, loc in ls.items():
            for b, w, ref in ar[val(joined(z))]:
                flag = ref[-2:] == (19, 19)
                for cat in [a + "_" + b] + ([a + "_" + b + "_19"] if flag else []):
                    counts[cat]["total"] += 1
                    if prefix(z) == prefix(w):
                        counts[cat]["both"] += 1
                        if abs(prefix(z, 1) - prefix(w, 1)) == 11:
                            counts[cat]["shift"] += 1
                if prefix(z) == prefix(w):
                    both.append([loc[0], ref, prefix(w), val(joined(w))])
                    if proof:
                        print(z, loc[0], w, ref, file=proof)
    return dict(
        texts={a: len(v) for a, v in sorted(frames.items())},
        pairs={a: len(v) for a, v in sorted(seen.items())},
        matched=counts,
        both=both,
    )


def vector(s):
    x = np.zeros(28, dtype=np.int32)
    for ch in s:
        x[idx[ch]] += 1
    return x


def matrix(groups):
    # Per-phrase vectors for the aggregate and all word-prefix cuts. Zero denotes no prefix.
    sums = []
    cuts = []
    n = max(map(len, groups))
    for w in groups:
        v = np.cumsum(np.stack([vector(x) for x in w]), axis=0, dtype=np.int32)
        sums.append(v[-1])
        cuts.append(np.pad(v[:-1], ((0, n - len(w)), (0, 0))))
    return np.stack(sums), np.stack(cuts)


def compare_batch(weight, side1, side2):
    # Return draws reaching each event anywhere in the family.
    left = weight @ side1[0].T
    right = weight @ side2[0].T
    draws, ix, iy = np.nonzero(left[:, :, None] == right[:, None, :])
    x = np.einsum("ijk,ik->ij", side1[1][ix], weight[draws])
    y = np.einsum("ijk,ik->ij", side2[1][iy], weight[draws])
    match = (x[:, :, None] == y[:, None, :]) & (x[:, :, None] != 0)
    n = min(x.shape[1], y.shape[1])
    fixed = (x[:, 1] == y[:, 1]) & (x[:, 1] != 0)
    v = dict(
        total=draws,
        any_cut=draws[match.any(axis=(1, 2))],
        same_index=draws[match.diagonal(axis1=1, axis2=2).any(axis=1)],
        two_words=draws[fixed],
        two_shift11=draws[fixed & (np.abs(x[:, 0] - y[:, 0]) == 11)],
    )
    assert n >= 2
    return {k: int(len(np.unique(t))) for k, t in v.items()}


def randomize(near, window, pairs):
    w = np.array([val(x) for x in alpha], dtype=np.int32)
    rng = np.random.default_rng(SEED)
    # Include each phrase only once per family. The initial pair appears in both BB and BH.
    references = sorted({s for a, ls in pairs.items() for s in ls})
    assert " ".join(B) in references
    x = matrix([A])
    y = matrix([B])
    shifted = matrix(near)
    others = matrix([s.split() for s in references])
    families = [
        ("fixed", x, y),
        ("move_ends", shifted, y),
        ("other_pairs", x, others),
        ("both_changes", shifted, others),
        ("paragraph", matrix(window), y),
    ]
    W = np.tile(w, (TRIALS, 1))
    rng.permuted(W, axis=1, out=W)
    counts = {}
    for label, f, g in families:
        c = Counter()
        for off in range(0, len(W), 1000):
            c.update(compare_batch(W[off : off + 1000], f, g))
        counts[label] = dict(
            left=len(f[0]),
            right=len(g[0]),
            successes=c,
            fraction_plus_one={k: (u + 1) / (TRIALS + 1) for k, u in c.items()},
        )
    xcuts = np.cumsum([val(t) for t in A])[:-1].tolist()
    ycuts = np.cumsum([val(t) for t in B])[:-1].tolist()
    return dict(
        seed=SEED,
        draws=TRIALS,
        zero_upper95=1 - 0.05 ** (1 / TRIALS),
        counts=counts,
        initial_cuts=[xcuts, ycuts],
        first_word_diff=prefix(" ".join(B), 1) - prefix(COMP, 1),
    )


if __name__ == "__main__":
    pairs, frames, near, window = fixed_sources(*sys.argv[1:5])
    proof = open(sys.argv[6], "w", encoding="utf8") if len(sys.argv) > 6 else None
    r = score_frames(pairs, frames, proof)
    r["calibration"] = randomize(near, window, pairs)
    if proof:
        proof.close()
    write(r, sys.argv[5])
