"""Test the preregistered two phrases on the numerical image features."""

from pathlib import Path
from sys import argv
from math import isclose
import numpy as np
from sentences import HERE, save
from materials import load, holm
from letters import bank, T, U
from rows import num
from circle_text import A, B

N = 99999
SEED = 23706122


def statistic(x, s, t=None, perm=None):
    y = np.array(list(s))
    if t is None:
        r, c = np.where(np.triu(y[:, None] == y[None, :], k=1))
        allsum = int(x[np.triu_indices(len(y), 1)].sum())
        n = len(y) * (len(y) - 1) // 2
    else:
        r, c = np.where(y[:, None] == np.array(list(t))[None, :])
        allsum = int(x.sum())
        n = x.size
    if not len(r):
        return None
    total = int(x[r, c].sum())

    def contrast(tot):
        return (tot / len(r) - (allsum - tot) / (n - len(r))) / 1e6

    result = dict(
        same=len(r),
        all=n,
        mean_same=total / len(r) / 1e6,
        mean_other=(allsum - total) / (n - len(r)) / 1e6,
        score=contrast(total),
    )
    if perm is not None:
        out = x[perm[:, r], perm[:, c] if t is None else c].sum(1)
        hits = int((out >= total).sum())
        result.update(hits=hits, p=(1 + hits) / (1 + N))
    return result


def run(qpath, out):
    grams = load(out / "ink.json.gz")
    rng = np.random.default_rng(SEED)
    perms = rng.permuted(np.broadcast_to(np.arange(19), (N, 19)), axis=1)
    rotations = np.array(
        [
            [(j * step + k) % 19 for j in range(19)]
            for step in (1, -1)
            for k in range(19)
        ]
    )
    alts = [s for s in bank(qpath) if num(s) in (784, 2370)]
    groups = {}
    for name, raw in grams.items():
        x = np.array(raw, dtype=np.int64)
        assert x.shape == (57, 57) and np.array_equal(x, x.T)
        groups[name + "_calibration"] = statistic(x[19:38, 38:], B, A, perms)
        for k, s in (("122", T), ("99", U)):
            for ltype, y, t in (
                ("inside", x[:19, :19], None),
                ("across", x[:19, 19:], B + A),
            ):
                d = statistic(y, s, t, perms)
                d["orientations"] = [
                    statistic(y, "".join(s[j] for j in p), t)["score"]
                    for p in rotations
                ]
                assert isclose(d["score"], d["orientations"][0])
                d["bank"] = sorted(
                    [(statistic(y, q, t)["score"], q) for q in alts], reverse=True
                )
                groups[name + "_" + k + "_" + ltype] = d
    assert len(groups) == 15
    for k, v in holm({k: d["p"] for k, d in groups.items()}).items():
        groups[k]["holm"] = v
    save(out / "hand.json", dict(test=groups, seed=SEED, draws=N))


if __name__ == "__main__":
    out = Path(argv[2])
    src = HERE / "results" / "ink.json.gz"
    if not (out / "ink.json.gz").exists():
        (out / "ink.json.gz").write_bytes(src.read_bytes())
    run(Path(argv[1]), out)
