"""Compare agreement while keeping the manuscripts' changes together."""

from collections import Counter
from math import factorial, prod
from itertools import islice
from pathlib import Path
import sys
import numpy as np
from agreement import runs
from copies import COLS
from materials import load, save


def unique(counts, pref=()):
    if len(pref) == sum(counts.values()) == 0:  # the empty input
        yield pref
        return
    if not any(counts.values()):
        yield pref
        return
    for k, n in list(counts.items()):
        if n:
            counts[k] -= 1
            yield from unique(counts, pref + (k,))
            counts[k] += 1


def sample(w, exhaustive, n, seed):
    if exhaustive:
        it = unique(Counter(w))
        while v := list(islice(it, 8192)):
            yield np.array(v, np.uint8)
    else:
        rng = np.random.default_rng(seed)
        for a in range(0, n, 8192):
            yield rng.permuted(np.broadcast_to(w, (min(8192, n - a), len(w))), axis=1)


def question(rows, only_nonempty, uncertain=False, n=199999):
    a = np.array(
        [["-AB".index(s["aligned"][i]) for i in COLS] for s in rows.values()],
        dtype=np.int8,
    )
    visible = a > 0
    active = visible.copy()
    if uncertain:
        for k, pos in (("INBA81", "18"), ("INBA36", "33")):
            if k in rows:
                active[list(rows).index(k), COLS.index(pos)] = False
    # A missing entry carries the previous state, but never contributes a vote.
    assert visible[:, 0].all()
    b = a.copy()
    for i in range(1, b.shape[1]):
        bad = ~visible[:, i]
        b[bad, i] = b[bad, i - 1]
    bit = 2 ** np.arange(len(rows))
    full = int(bit.sum())
    states = (bit @ (b == 2)).astype(np.uint8)
    transitions = states.copy()
    transitions[1:] ^= states[:-1]
    assert np.array_equal(np.bitwise_xor.accumulate(transitions), states)
    keep = active.all(0)
    eligible = keep & np.r_[False, keep[:-1]]
    if only_nonempty:
        eligible &= transitions != full
    w = transitions[eligible]
    choices = factorial(len(w)) // prod(factorial(t) for t in Counter(w).values())
    exact = bool(only_nonempty and choices <= 10**6)

    def measure(tr):
        s = np.bitwise_xor.accumulate(tr, axis=1)
        assert np.all(s[:, -1] == states[-1])
        same = ((s == 0) | (s == full)) & keep
        ok = np.ones(len(s), bool)
        for j, bitmask in enumerate(bit):
            x = ((s & int(bitmask)) != 0) & visible[j]
            ok &= x.sum(1) == (a[j] == 2).sum()
        return np.column_stack((runs(same), same.sum(1), ok))

    obs = measure(transitions[None, :])[0]
    truth = (a == a[0]).all(0) & keep
    assert obs.tolist() == [runs(truth[None, :])[0], truth.sum(), 1]
    seed = 184721 + int(only_nonempty)
    res = []
    for x in sample(w, exact, n, seed):
        tr = np.broadcast_to(transitions, (len(x), len(COLS))).copy()
        tr[:, eligible] = x
        res.append(measure(tr))
    d = np.vstack(res)
    assert len(d) == (choices if exact else n)

    def evaluate(x):
        out = {}
        for j, tag in enumerate(("run", "places")):
            v = x[:, j]
            out[tag] = dict(
                observed=int(obs[j]),
                mean=float(v.mean()),
                more=int(sum(v > obs[j])),
                ties=int(sum(v == obs[j])),
                tail=float(
                    (np.sum(v >= obs[j]) + int(not exact)) / (len(v) + int(not exact))
                ),
            )
        return out

    c = d[d[:, 2] == 1]
    return dict(
        seed=seed if not exact else None,
        n=len(d),
        exact=exact,
        possible=choices,
        steps=[COLS[i] for i in np.flatnonzero(eligible)],
        changed_together=[
            [
                COLS[i],
                [
                    k
                    for j, k in enumerate(rows)
                    if not int(transitions[i]) & int(bit[j])
                ],
            ]
            for i in np.flatnonzero(eligible)
            if transitions[i] != full
        ],
        all=evaluate(d),
        count_matches=len(c),
        conditioned=evaluate(c) if len(c) >= 1000 or (exact and len(c)) else None,
    )


def run(f):
    rows = load(f / "copies.json")["rows"]
    result = {}
    for variant, drop, uncertain in [
        ("all", [], False),
        ("omit_print", ["GSH"], False),
        ("uncertain", [], True),
        ("omit_print_uncertain", ["GSH"], True),
    ]:
        keep = {
            k: r for k, r in rows.items() if k not in drop + ["BRL", "INBA26", "INBA32"]
        }
        result[variant] = {
            k: question(keep, flag, uncertain)
            for k, flag in (("move", False), ("fixed", True))
        }
    return result


if __name__ == "__main__":
    dest = Path(sys.argv[1])
    save(dest / "dependency.json", run(dest))
