"""Exact maximum weight open path for small nonnegative integer graphs.

A positive partial permutation without circuits can be concatenated at zero
or positive cost. A circuit of positive arcs must lose an arc in any path.
The assignment uses a free dummy as the break. The recursion branches on
which arc to relax and prunes only by the upper bound or a feasible path.
"""

from itertools import permutations
from ortools.graph.python import linear_sum_assignment as assignment
from functools import lru_cache
import numpy as np


def cycles(edges):
    seen = set()
    for a in edges:
        if a in seen:
            continue
        loc = {}
        u = a
        while u in edges and u not in seen:
            loc[u] = len(loc)
            seen.add(u)
            u = edges[u]
        if u in loc:
            yield list(loc)[loc[u] :]


def unroll(edges, n):
    src = set(range(n)) - set(edges.values())
    order = []
    for a in sorted(src):
        order.append(a)
        while a in edges:
            a = edges[a]
            order.append(a)
    assert len(order) == n and len(set(order)) == n
    return order


@lru_cache(maxsize=None)
def mesh(n):
    return np.repeat(np.arange(n, dtype=np.int32), n), np.tile(
        np.arange(n, dtype=np.int32), n
    )


def forest(w):
    # Undirected maximum spanning forest. The positive part of any path is a forest.
    n = len(w)
    group = list(range(n))

    def root(i):
        while group[i] != i:
            i = group[i]
        return i

    cap = 0
    for v, i, j in sorted(
        ((int(w[i, j]), int(i), int(j)) for i, j in zip(*np.nonzero(w))), reverse=True
    ):
        a, b = root(i), root(j)
        if a != b:
            group[b] = a
            cap += v
    return cap


def best(w):
    n = len(w)
    assert w.shape == (n, n) and n and w.min() >= 0 and not np.any(w.diagonal())
    work = np.pad(w.astype(np.int32), ((0, 1), (0, 1)))
    x, y = mesh(n + 1)
    incumbent = -1
    path = None
    tested = set()

    def visit(excluded):
        nonlocal incumbent, path
        if excluded in tested:
            return
        tested.add(excluded)
        g = assignment.SimpleLinearSumAssignment()
        # No self-loop on the dummy. It has to break at least one arc.
        g.add_arcs_with_cost(x[:-1], y[:-1], -work.ravel()[:-1])
        status = g.solve()
        if status != g.OPTIMAL:
            raise ArithmeticError(status)
        limit = -g.optimal_cost()
        if limit <= incumbent:
            return
        links = {i: j for i in range(n) if work[i, j := g.right_mate(i)]}
        loops = sorted(cycles(links), key=len)
        partial = links.copy()
        for loop in loops:
            del partial[min(loop, key=lambda i: work[i, links[i]])]
        order = unroll(partial, n)
        val = int(w[order[:-1], order[1:]].sum())
        if val > incumbent:
            incumbent = val
            path = order
        if limit <= incumbent:
            return
        assert loops
        limit = min(limit, forest(work))
        if limit <= incumbent:
            return
        for i in loops[0]:
            j = links[i]
            v = work[i, j]
            work[i, j] = 0
            visit(excluded | {(i, j)})
            work[i, j] = v
            if limit <= incumbent:
                return

    visit(frozenset())
    assert path and path == list(dict.fromkeys(path))
    return incumbent, path


def mandatory(w):
    v, path = best(w)
    checks = {}
    for i, j in zip(path, path[1:]):
        if w[i, j] > 0:
            g = w.copy()
            g[i, j] = 0
            # A positive arc losing its weight lowers the optimum iff every
            # original optimum has it. Avoid interpreting the drop as an
            # exact constrained objective if the modified optimum still uses it.
            checks[i, j] = best(g)[0]
    return v, path, {e for e, b in checks.items() if b < v}


def test():
    rng = np.random.default_rng(301916)
    total = 0
    for n in range(2, 9):
        orders = np.array(list(permutations(range(n))))
        for s in range(48 if n < 7 else 12):
            a = rng.integers(0, 3, size=(n, n))
            if s % 3 == 0:
                a[a != 2] = 0
            if s % 7 == 0:
                a[:] = 1
            if s == 1:
                a[:] = 0
            np.fill_diagonal(a, 0)
            scores = a[orders[:, :-1], orders[:, 1:]].sum(axis=-1)
            top, example, common = mandatory(a)
            assert top == max(scores) and top == a[example[:-1], example[1:]].sum()
            wins = orders[scores == top]
            edges = {(i, j) for i, j in zip(wins[0], wins[0, 1:]) if a[i, j]}
            for q in wins[1:]:
                if not edges:
                    break
                edges.intersection_update(zip(q, q[1:]))
            assert edges == common
            total += 1
    print(
        "Exact path optimum and all required joins verified by enumeration on",
        total,
        "graphs.",
    )


if __name__ == "__main__":
    test()
