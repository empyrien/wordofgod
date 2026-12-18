"""How long a run could distinct alternating responses have in common?"""

from functools import lru_cache
from itertools import combinations
from pathlib import Path
import sys
import numpy as np
from copies import COLS
from turns import predict, exceptions
from materials import load, save
from structures import stats


def draw(seq, types, rng, n):
    """Unrank uniformly by the number of feasible completions."""
    e = exceptions(seq)
    rep = "".join(seq[i - 1] for i in e)
    length = len(seq)

    def children(i, c, a, r):
        if i == length:
            return
        for k in ("A", "B"):
            if k == c and (r == len(rep) or (types and rep[r] != c)):
                continue
            yield i + 1, k, a - int(k == "A"), r + (c == k)

    @lru_cache(None)
    def size(i, c, a, r):
        if not 0 <= a <= length - i or len(rep) - r > length - i:
            return 0
        if i == length:
            return int(a == 0 and r == len(rep))
        return sum(size(*t) for t in children(i, c, a, r))

    start = (1, seq[0], seq.count("A") - int(seq[0] == "A"), 0)
    count = size(*start)
    z = np.empty((n + 1, length), dtype=np.int8)
    z[0] = [1 + (w == "B") for w in seq]
    z[:, 0] = z[0, 0]
    # At each depth, merge states with identical remaining constraints.
    indices = {start: [np.arange(1, n + 1)]}
    while indices:
        new = {}
        for u, v in indices.items():
            rows = np.concatenate(v)
            rank = rng.integers(0, size(*u), size=len(rows))
            base = 0
            for t in children(*u):
                top = base + size(*t)
                if top > base:
                    sub = rows[(rank >= base) & (rank < top)]
                    if len(sub):
                        z[sub, u[0]] = 1 + (t[1] == "B")
                        if t[0] < length:
                            new.setdefault(t, []).append(sub)
                base = top
        indices = new
    assert np.all((z == 1).sum(1) == seq.count("A"))
    same = z[:, 1:] == z[:, :-1]
    assert np.all(same.sum(1) == len(e))
    if types:
        assert np.all(
            z[:, 1:][same].reshape(n + 1, len(e)) == [1 + (c == "B") for c in rep]
        )
    return z, count


def selftest():
    rng = np.random.default_rng(1900)
    for n in (6, 9):
        for first in "AB":
            for p in [(), (4,), (2, 3), (3, 4, 6)]:
                w = "".join(predict(n, p, first))
                for types in (False, True):
                    z, count = draw(w, types, rng, 1700)
                    choices = {
                        "".join(predict(n, q, first))
                        for q in combinations(range(2, n + 1), len(p))
                    }
                    choices = {
                        t
                        for t in choices
                        if t.count("A") == w.count("A")
                        and (
                            not types
                            or [t[i - 1] for i in exceptions(t)]
                            == [w[i - 1] for i in p]
                        )
                    }
                    got = {"".join("AB"[i - 1] for i in row) for row in z}
                    assert len(choices) == count and got == choices


def runs(m):
    ref = np.zeros(len(m), dtype=int)
    best = ref.copy()
    for col in m.T:
        ref = (ref + 1) * col
        best = np.maximum(ref, best)
    return best


def measure(m, ids, compact):
    out = {}
    for name, ix in (
        ("expanded", np.arange(len(ids))),
        ("modern", np.flatnonzero([k.isdecimal() for k in ids])),
        ("common", np.flatnonzero(compact)),
    ):
        mask = m[:, ix]
        x = runs(mask)
        y = mask.sum(1)
        a = mask[0].copy()
        centers = []
        for i in np.flatnonzero(a):
            a[i] = False
            if runs(a[None, :])[0] < x[0]:
                centers.append(ids[ix[i]])
            a[i] = True
        out[name] = dict(
            longest=stats(x),
            total=stats(y),
            sites=[ids[ix[j]] for j in np.flatnonzero(a)],
            reducing_locations=centers,
        )
    return out


def one(rows, types, drop, mask, seed, n):
    rng = np.random.default_rng(seed)
    same = np.ones((n + 1, len(COLS)), dtype=bool)
    common = np.ones(len(COLS), dtype=bool)
    sizes = {}
    first = None
    for key, x in rows.items():
        if key in drop:
            continue
        use = [x["aligned"][k] != "-" for k in COLS]
        z, sizes[key] = draw(x["sequence"], types, rng, n)
        assert z.shape[1] == sum(use)
        s = np.zeros_like(same, dtype=np.int8)
        s[:, use] = z
        if mask and key in ["INBA36", "INBA81"]:
            s[:, COLS.index("33" if key == "INBA36" else "18")] = 0
        common &= np.array(use)
        if first is None:
            first = s
        same &= (s == first) & (s > 0)
    return {
        "sizes": sizes,
        "seed": seed,
        "order_conditioned": types,
        **measure(same, COLS, common),
    }


def run(path, n=99999):
    selftest()
    groups = []
    rows = {}
    for k, r in load(path / "copies.json")["rows"].items():
        if r["aligned"] not in groups:
            rows[k] = r
            groups.append(r["aligned"])
    assert list(rows) == ["PI", "INBA15", "INBA19", "INBA36", "INBA81", "GSH"]
    results = {}
    for types in [False, True]:
        for key, ignored, uncertain in (
            ("all", [], False),
            ("omit_print", ["GSH"], False),
            ("omit36", ["INBA36"], False),
            ("uncertain", [], True),
            ("omit_print_uncertain", ["GSH"], True),
        ):
            tag = key + ("_types" if types else "")
            results[tag] = one(
                rows, types, ignored, uncertain, 184707 + len(results), n
            )
    return results


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    save(folder / "agreement.json", run(folder))
