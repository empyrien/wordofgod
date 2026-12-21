"""Jointly solve for placement of anonymous bundles and two unknown changes."""

from inverse_order import bases, summary, cp, Collect, pairs, Path, json


def build(edges):
    B = bases()
    m = cp.CpModel()
    y = [m.new_int_var(1, 19, f"r{i}") for i in range(19)]
    m.add_all_different(y)
    params = []
    seen = []
    cells = {}
    switch = []
    for c, b in enumerate(B, 1):
        rows = sorted({r for _, p, q in edges for r, lid in (p, q) if lid == c})
        if not rows:
            continue
        u = m.new_bool_var(f"on{c}")
        d = m.new_int_var(1 - b, b - 1, f"d{c}")
        t = m.new_int_var(2, 20, f"t{c}")
        m.add(d == 0).only_enforce_if(u.Not())
        m.add(d != 0).only_enforce_if(u)
        m.add(t == 20).only_enforce_if(u.Not())
        m.add(t < 20).only_enforce_if(u)
        params.extend([t, d])
        switch.append(u)
        seen.append(c)
        for r in rows:
            v = m.new_int_var(1, 20 * b - 1, f"v{r}_{c}")
            x = m.new_bool_var(f"a{r}_{c}")
            m.add(x <= u)
            m.add(y[r - 1] >= t).only_enforce_if(x)
            m.add(y[r - 1] < t).only_enforce_if(x.Not())
            m.add(v == b * y[r - 1] + d).only_enforce_if(x)
            m.add(v == b * y[r - 1]).only_enforce_if(x.Not())
            cells[r, c] = v
    m.add(sum(switch) <= 2)
    misses = []
    for i, (_, p, q) in enumerate(edges):
        miss = m.new_bool_var(f"z{i}")
        misses.append(miss)
        m.add(cells[p] == cells[q]).only_enforce_if(miss.Not())
        # A hit without changes must match one of the ordinary product pairs.
        c = p[1]
        h = q[1]
        eq = [
            (r, s)
            for r in range(1, 20)
            for s in range(1, 20)
            if r != s and r * B[c - 1] == s * B[h - 1]
        ]
        cond = [miss.Not(), switch[seen.index(c)].Not(), switch[seen.index(h)].Not()]
        if eq:
            m.add_allowed_assignments([y[p[0] - 1], y[q[0] - 1]], eq).only_enforce_if(
                cond
            )
        else:
            m.add_bool_or([z.Not() for z in cond])
    cost = 3 * sum(misses) + sum(switch)
    m.minimize(cost)
    return m, cost, y + params, seen


def run(edges):
    m, cost, args, cols = build(edges)
    solver = cp.CpSolver()
    solver.parameters.num_search_workers = 8
    solver.parameters.max_time_in_seconds = 140
    status = solver.solve(m)
    print(
        solver.status_name(status),
        solver.objective_value,
        solver.best_objective_bound,
        flush=True,
    )
    if status != cp.OPTIMAL:
        return {"status": solver.status_name(status)}
    best = solver.value(cost)
    m.add(cost == best)
    m.clear_objective()
    # Forbid whole permutations first. Then enumerate their change parameters.
    orders = set()
    while True:
        x = solver.solve(m)
        if x == cp.INFEASIBLE:
            break
        if x != cp.OPTIMAL:
            return dict(best=best, status=solver.status_name(x))
        order = tuple(solver.value(v) for v in args[:19])
        orders.add(order)
        m.add_forbidden_assignments(args[:19], [order])
        print(order, flush=True)
    m, cost, args, cols = build(edges)
    m.add(cost == best)
    m.clear_objective()
    m.add_allowed_assignments(args[:19], sorted(orders))
    solver.parameters.num_search_workers = 1
    solver.parameters.enumerate_all_solutions = True
    record = Collect(args)
    assert solver.solve(m, record) == cp.OPTIMAL
    sol = []
    for row in sorted(record.rows):
        steps = [(c, t, d) for c, t, d in zip(cols, row[19::2], row[20::2]) if d]

        def actual(p):
            r, c = p
            j = row[r - 1]
            return bases()[c - 1] * j + sum(d for i, t, d in steps if i == c and j >= t)

        assert 3 * sum(actual(p) != actual(q) for _, p, q in edges) + len(steps) == best
        sol.append([row[:19], steps])
    return dict(misses=best // 3, changes=best % 3, **summary(orders), solutions=sol)


if __name__ == "__main__":
    for src in ["ocean", "pi"]:
        from random import Random
        from inverse import words

        edges = pairs(src)
        result = run(edges)
        # A separate solve with opaque bundle IDs, no label order and shuffled constraints.
        rng = Random(662)
        perm = list(range(1, 20))
        rng.shuffle(perm)
        masked = [
            (None, (perm[r - 1], c), (perm[s - 1], d)) for _, (r, c), (s, d) in edges
        ]
        rng.shuffle(masked)
        other = run(masked)
        restored = sorted(
            [(tuple(v[i - 1] for i in perm), steps) for v, steps in other["solutions"]]
        )
        assert restored == [(order, steps) for order, steps in result["solutions"]]
        first = [r for (r, c), w in words(src).items() if c == 1 and w == "وحيد"]
        assert len(first) == 1
        orders = {order for order, steps in restored if order[first[0] - 1] == 1}
        result.update(
            mask_check=perm, first_name_positions=first, with_clue=summary(orders)
        )

        print(src, str(result)[:300], flush=True)
        Path(f"inverse-joint-{src}.json").write_text(
            json.dumps(result, indent=1) + "\n"
        )
