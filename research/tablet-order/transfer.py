"""Order controls and matching bounds. Source profiles contain no words outside the name runs."""

from itertools import combinations, permutations
import sys
from collections import defaultdict, Counter
from random import Random
import numpy as np
from ortools.sat.python import cp_model as cp
from materials import GROUPS, ROOT, load, save, LEX, val, scale, holm
from profiles import groups, usage, first


def matrix(bundles, start):
    n = len(bundles)
    numbers = np.array(
        [[scale(r, c, start) for c in range(1, 12)] for r in range(1, n + 1)]
    )
    assert all(len(set(v)) == n for v in numbers.T)
    table = np.zeros((n, n, n, n), np.int16)
    equal = []
    for i, j in combinations(range(n), 2):
        for c, x in enumerate(bundles[i][:11]):
            for d, y in enumerate(bundles[j][:11]):
                if x == y:
                    eq = numbers[:, c, None] == numbers[None, :, d]
                    np.fill_diagonal(eq, False)
                    table[i, j] += eq
                    equal.append([i, j, c + 1, d + 1, x, int(eq.sum())])
    return table, equal


def assign(table, order):
    # Input order has bundle IDs in position order.
    return int(
        sum(
            table[i, j, r, s]
            for r, i in enumerate(order)
            for s, j in enumerate(order)
            if i < j
        )
    )


def scores(table, orders):
    pos = orders.argsort(axis=1)
    y = np.zeros(len(orders), np.int32)
    for i, j in zip(*np.nonzero(table.any(axis=(2, 3)))):
        y += table[i, j, pos[:, i], pos[:, j]]
    return y


def possible(table):
    # Exact union of optima. Re-optimize the number of previously unseen assignments
    # under the equality for the optimum. Once this maximum is zero, all are known.
    n = len(table)
    m = cp.CpModel()
    p = [m.new_int_var(0, n - 1, f"p{i}") for i in range(n)]
    m.add_all_different(p)
    xs = []
    for i, x in enumerate(p):
        z = [m.new_bool_var(f"x{i}_{r}") for r in range(n)]
        for r, u in enumerate(z):
            m.add(x == r).only_enforce_if(u)
        m.add_exactly_one(z)
        xs.append(z)
    for q in zip(*xs):
        m.add_exactly_one(q)
    terms = []
    for i, j in zip(*np.nonzero(table.any(axis=(2, 3)))):
        M = table[i, j]
        z = m.new_int_var(0, int(M.max()), f"t{i}_{j}")
        for h in range(1, int(M.max()) + 1):
            hit = m.new_bool_var(f"h{i}_{j}_{h}")
            m.add(z < h).only_enforce_if(hit.Not())
            allowed = np.column_stack(np.nonzero(M >= h)).tolist()
            m.add_allowed_assignments([p[i], p[j]], allowed).only_enforce_if(hit)
        terms.append(z)
    objective = sum(terms)
    m.maximize(objective)
    solver = cp.CpSolver()
    solver.parameters.num_search_workers = 6
    assert solver.solve(m) == cp.OPTIMAL
    best = solver.value(objective)
    m.add(objective == best)
    sets = [set() for i in range(n)]
    while True:
        ids = [solver.value(q) for q in p]
        assert assign(table, np.argsort(ids)) == best
        for i, r in enumerate(ids):
            sets[i].add(r + 1)
        free = [
            x
            for i, slots in enumerate(xs)
            for r, x in enumerate(slots, 1)
            if r not in sets[i]
        ]
        if not free:
            break
        m.maximize(sum(free))
        assert solver.solve(m) == cp.OPTIMAL
        if solver.value(sum(free)) == 0:
            break
    return dict(
        best=best,
        places=[sorted(q) for q in sets],
        fixed=[i for i, t in enumerate(sets, 1) if len(t) == 1],
        forced_correct=[i for i, t in enumerate(sets, 1) if t == {i}],
    )


def adj(bundles, byvalue):
    n = len(bundles)
    edges = np.zeros((n, n), np.int8)
    for i, left in enumerate(bundles):
        for j, right in enumerate(bundles):
            if i == j or min(len(left), len(right)) < 2:
                continue
            edges[i, j] = sum(
                val(a) == val(b) if byvalue else a == b
                for a, b in zip(left[-2:], right[:2])
            )
    return edges


def perm(n):
    if n == 6:
        return np.array(list(permutations(range(n))))
    return np.random.default_rng(180001 + n).random((99999, n)).argsort(axis=1)


def review(score, obs, long, exact):
    h = int((score >= obs).sum())
    return dict(
        observed=int(obs),
        longest_first=int(long),
        permutations=len(score),
        at_least=h,
        p=(h + int(not exact)) / (len(score) + int(not exact)),
        mean=float(score.mean()),
        hist={str(x): int(n) for x, n in sorted(Counter(score).items())},
    )


def panel(pins, D):
    n = len(pins)
    bundles = [first(D[k]) for k in pins]
    order = perm(n)
    longest = sorted(range(n), key=lambda i: -D[pins[i]]["len"])
    hist = list(range(n))
    out = dict(pins=pins, lengths=[D[k]["len"] for k in pins], names=bundles)
    out["starts"] = {}
    for start in range(10):
        table, eq = matrix(bundles, start)
        rec = review(
            scores(table, order), assign(table, hist), assign(table, longest), n == 6
        )
        if start == 6:
            print("solving", pins[0], len(eq), flush=True)
            rec.update(possible(table))
            rec.update(
                equal=len(eq),
                off_slot=sum(c != d for _, _, c, d, _, _ in eq),
                matchable=sum(z > 0 for *_, z in eq),
            )
            rec["hits"] = [
                [pins[i], c, pins[j], d, x, scale(i + 1, c, start)]
                for i, j, c, d, x, z in eq
                if scale(i + 1, c, start) == scale(j + 1, d, start)
            ]
            assert len(rec["hits"]) == rec["observed"]
            if n == 6:
                assert rec["best"] == max(scores(table, order))
        out["starts"][str(start)] = rec
    for mode in ("value", "word"):
        q = adj(bundles, mode == "value")

        def evaluate(a):
            return q[a[:, :-1], a[:, 1:]].sum(axis=1)

        state = evaluate(np.array([hist, longest]))
        out[mode] = review(evaluate(order), *state, n == 6)
    return out


def maximum(g, skip=None):
    # Maximum bipartite matching with an optional edge removed.
    match = {}

    def attempt(k, seen):
        for row in g[k]:
            if (k, row) == skip or row in seen:
                continue
            seen.add(row)
            if row not in match or attempt(match[row], seen):
                match[row] = k
                return True
        return False

    for k in sorted(g):
        attempt(k, set())
    return match


def addresses(D, article):
    def amount(t):
        return val(t if article else t[2:])

    bank = defaultdict(list)
    for t in sorted(LEX):
        bank[amount(t)].append(t)
    words = {k: first(v)[:11] for k, v in D.items()}
    bound = {}
    matched = {}
    candidates = defaultdict(list)
    for r in range(1, 20):
        look = {c: bank[scale(r, c)] for c in range(1, 12) if scale(r, c) in bank}
        bound[r] = look
        full = Counter()
        for k, w in words.items():
            slots = [c for c, t in enumerate(w, 1) if t in look.get(c, ())]
            n = len({w[c - 1] for c in slots})
            full[n] += 1
            if n >= 2:
                candidates[k].append(r)
        matched[r] = dict(full)
    m = maximum(candidates)
    forced = {r: k for r, k in m.items() if len(maximum(candidates, (k, r))) < len(m)}
    return dict(
        vocabulary=bound,
        viable_rows=[r for r, u in bound.items() if len(u) >= 2],
        hist=matched,
        candidates=candidates,
        size=len(m),
        fixed=forced,
    )


def check_bab():
    cols = load(ROOT / "machine/between.json")["lines"]
    b = list(zip(*(z["words"] for z in cols)))
    table, eq = matrix(b, 6)
    opt = possible(table)
    assert (assign(table, list(range(19))), opt["best"], len(eq)) == (43, 43, 50)
    u = list(range(19))
    Random(181216).shuffle(u)
    other = possible(matrix([b[i] for i in u], 6)[0])
    assert (
        other["best"] == opt["best"]
        and [opt["places"][i] for i in u] == other["places"]
    )
    assert opt["fixed"] == [i for i in range(1, 20) if i not in (1, 13)]
    return opt


def main(source):
    inv, D = groups(source)
    panels = {k: panel(ls, D) for k, ls in GROUPS.items()}
    p = {k + "/equal": v["starts"]["6"]["p"] for k, v in panels.items()}
    p.update({k + "/adjacent": v["value"]["p"] for k, v in panels.items()})
    main = {k: v for k, v in D.items() if k == v["group"]}
    print("solving control", flush=True)
    return dict(
        inventory=inv,
        coverage=usage(main),
        panels=panels,
        adjusted=holm(p),
        bare=addresses(main, False),
        article=addresses(main, True),
        control=check_bab(),
    )


if __name__ == "__main__":
    save("transfer.json", main(sys.argv[1]))
