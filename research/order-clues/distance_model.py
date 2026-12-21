"""Learn adjacent order from AB only. The model never generates a word.
See distance-score-plan.md. Indices are local to a run. No token strings leave it.
"""

from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from functools import lru_cache
from itertools import groupby
import sys
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from read_streams import family
from stride_model import kind
from stride_controls import key
from stage import read
from circle_text import conjunctions
from number_lookup import write

SCALE = 10000
HERE = Path(__file__).resolve().parent
ROLES = ("word", "class", "prefix", "suffix", "edges", "shape", "first", "last")
CHANNELS = tuple((j, j) for j in range(len(ROLES))) + (
    (2, 3),
    (3, 2),
    (1, 2),
    (2, 1),
    (1, 3),
    (3, 1),
    (7, 6),
)
LIMIT = 1024
BASE = 1 << 32
ALPHA = 0.0001


def distinct(paths):
    excluded = {family(k) for k, _ in groupby(read(paths[0]), key=lambda t: t[0])}
    seen = set()
    for k, _, s in read(paths[1]):
        group = family(k)
        if group in excluded:
            continue
        assert k.startswith("AB")
        w = tuple(map(sys.intern, conjunctions(s).split()))
        if len(w) < 12:
            continue
        h = sha256(" ".join(w).encode()).digest()
        if h in seen:
            continue
        seen.add(h)
        r = int(key("distance-AB", group), 16) % 10
        g = 0 if r < 7 else 1 if r < 9 else 2
        shift = 1 + int.from_bytes(h, "big") % min(18, len(w) - 2)
        yield g, group, w, shift


def view(t, common):
    initial = t.startswith("و")
    art = t[int(initial) :].startswith("ال")
    shape = (min(len(t), 9), initial, art)
    return t, kind(t, common), t[:2], t[-2:], t[0] + t[-1], shape, t[0], t[-1]


def ordered(count, n=None):
    return sorted(count, key=lambda t: (-count[t], t))[:n]


class Codes:
    def __init__(self, tokens):
        self.common = set(ordered(tokens, 256))
        hist = [Counter() for _ in ROLES]
        for t, n in tokens.items():
            for h, v in zip(hist, view(t, self.common)):
                h[v] += n
        self.names = [
            {u: j + 1 for j, u in enumerate(ordered(h, LIMIT if i in (2, 3, 4) else None))}
            for i, h in enumerate(hist)
        ]
        self.sizes = [1 + len(n) for n in self.names]

    @lru_cache(maxsize=None)
    def encode(self, t):
        return tuple(z.get(q, 0) for z, q in zip(self.names, view(t, self.common)))

    def matrix(self, words):
        q = np.asarray(list(map(self.encode, words)), dtype=np.int32)
        return q.reshape((-1, len(ROLES)))


def pairs(codes, part):
    word = []
    right = []
    for p, j in part:
        n = len(word)
        word.extend(p)
        right.extend(range(n + 1, n + len(p)))
        right.append(-1)
    idx = codes.matrix(word)
    y = np.asarray(right, dtype=np.int32)
    x = np.flatnonzero(y >= 0).astype(np.int32)
    bad = np.empty_like(x)
    pos = 0
    for p, j in part:
        m = len(p) - 1
        a = y[x[pos]]  # first true successor
        bad[pos : pos + m - j] = np.arange(a + j, a + m)
        bad[pos + m - j : pos + m] = np.arange(a, a + j)
        pos += m
    good = y[x]
    assert pos == len(x) and np.array_equal(x + 1, good)
    assert np.all(good != bad) and np.array_equal(np.sort(bad), good)
    return idx, x, good, bad


def ratio(a, b):
    return np.clip(np.log2((a + 2.0) / (b + 2.0)), -4, 4)


class Predictor:
    def __init__(self, codes, train):
        self.codes = codes
        self.shape = []
        a, x, y, z = train
        for i, j in CHANNELS:
            base = codes.sizes[j] if i else BASE
            lhs = a[x, i].astype(np.int64) * base
            yes = lhs + a[y, j]
            no = lhs + a[z, j]
            if i:
                n = base * codes.sizes[i]
                self.shape.append(
                    ratio(np.bincount(yes, minlength=n), np.bincount(no, minlength=n))
                )
            else:
                union, ix = np.unique(np.concatenate([yes, no]), return_inverse=True)
                v = ratio(
                    np.bincount(ix[: len(x)], minlength=len(union)),
                    np.bincount(ix[len(x) :], minlength=len(union)),
                )
                # An unattested exact-word pair, including a new word, adds zero.
                self.u = union[v != 0]
                self.v = v[v != 0]
                self.shape.append(None)

    def features(self, a, x, y):
        q = np.empty((len(x), len(CHANNELS)), dtype=np.float64, order="F")
        for k, (i, j) in enumerate(CHANNELS):
            base = self.codes.sizes[j] if i else BASE
            where = a[x, i].astype(np.int64) * base + a[y, j]
            if i:
                q[:, k] = self.shape[k][where]
            else:
                idx = np.minimum(np.searchsorted(self.u, where), len(self.u) - 1)
                q[:, k] = np.where(where == self.u[idx], self.v[idx], 0.0)
        return q

    def calibrate(self, learn):
        a, x, y, z = learn
        X = self.features(a, np.tile(x, 2), np.concatenate([y, z]))
        target = np.repeat([1.0, 0.0], len(x))

        def cost(w):
            score = np.einsum("ij,j->i", X, w[1:]) + w[0]
            g = expit(score) - target
            loss = np.mean(np.logaddexp(0, score) - target * score) + ALPHA * 0.5 * np.dot(
                w[1:], w[1:]
            )
            grad = np.einsum("ij,i->j", X, g) / len(score) + ALPHA * w[1:]
            return loss, np.r_[g.mean(), grad]

        opt = minimize(
            cost,
            np.zeros(X.shape[1] + 1),
            jac=True,
            method="L-BFGS-B",
            options=dict(maxiter=150, gtol=1.0e-10, ftol=1.0e-13),
        )
        assert opt.success, opt.message
        self.w = np.round(opt.x, 6)
        return {
            k: float(x)
            for k, x in zip(
                ["intercept"] + [ROLES[i] + "-" + ROLES[j] for i, j in CHANNELS], self.w
            )
        }

    def values(self, a, x, y):
        f = self.features(a, x, y)
        r = np.full(len(x), self.w[0], dtype=float)
        for j in range(f.shape[1]):
            r += f[:, j] * self.w[j + 1]
        return np.rint(SCALE * r).astype(np.int32)

    def assess(self, data):
        a, x, y, z = data
        real = self.values(a, x, y)
        foil = self.values(a, x, z)
        return dict(
            n=len(x),
            true_positive=int((real > 0).sum()),
            false_positive=int((foil > 0).sum()),
            zero_real=int((real == 0).sum()),
            zero_foil=int((foil == 0).sum()),
            greater=int((real > foil).sum()),
            tie=int((real == foil).sum()),
            means=[round(float(v.mean()) / SCALE, 7) for v in (real, foil)],
            medians=[float(np.median(v)) / SCALE for v in (real, foil)],
        )

    def write_binary(self, path):
        # Local only, with dense class matrices and a sorted sparse exact-word channel.
        with Path(path).open("wb") as f:
            np.array([len(ROLES), len(CHANNELS), len(self.u), SCALE], np.int32).tofile(f)
            np.asarray(self.codes.sizes, np.int32).tofile(f)
            np.asarray(CHANNELS, np.int32).tofile(f)
            self.w.tofile(f)
            self.u.tofile(f)
            self.v.tofile(f)
            for p in self.shape[1:]:
                p.tofile(f)

    def score(self, w):
        a = self.codes.matrix(w)
        return self.values(a, np.arange(len(w) - 1), np.arange(1, len(w)))


def training(paths):
    buckets = defaultdict(list)
    groups = defaultdict(set)
    for g, k, w, j in distinct(paths):
        buckets[g].append((w, j))
        groups[g].add(k)
    assert not any(groups[i] & groups[j] for i in range(3) for j in range(i))
    vocab = Counter(t for w, _ in buckets[0] for t in w)
    codes = Codes(vocab)
    model = Predictor(codes, pairs(codes, buckets[0]))
    weights = model.calibrate(pairs(codes, buckets[1]))
    test = model.assess(pairs(codes, buckets[2]))
    return model, dict(
        groups=[len(groups[i]) for i in range(3)],
        paragraphs=[len(buckets[i]) for i in range(3)],
        tokens=[sum(len(w) for w, _ in buckets[i]) for i in range(3)],
        codes=codes.sizes,
        weights=weights,
        held_out=test,
    )


def prior(model, cache):
    from stride_controls import plans

    checks = defaultdict(dict)
    for row, w, u in plans(cache, HERE / "stride-authored.tsv"):
        if row["change"] not in ("intact", "shuffled"):
            continue
        checks[row["id"]][row["change"]] = int(model.score(u).sum())
    assert len(checks) == 48
    return dict(
        cases=len(checks),
        greater=sum(d["intact"] > d["shuffled"] for d in checks.values()),
        equal=sum(d["intact"] == d["shuffled"] for d in checks.values()),
        pairs=checks,
    )


def run(paths, root):
    out = Path(root)
    out.mkdir(exist_ok=True, parents=True)
    model, stats = training(paths)
    stats["previous"] = prior(model, paths[0])
    path = out / "joined.model"
    model.write_binary(path)
    return stats


if __name__ == "__main__":
    write(run(sys.argv[1:3], sys.argv[3]), sys.argv[4])
