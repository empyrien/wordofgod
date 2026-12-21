"""Arrange unordered figures by repeated names, given the line values."""

from inverse import pairs, cp, Collect, Path, json
from collections import defaultdict
from itertools import product


def bases():
    return [28, 58] + [
        sum(
            sum(map(int, str(d * int(format(n, "b")))))
            for n in range(1, 16)
            if d * int(format(n, "b")) <= 2041
        )
        for d in range(1, 10)
    ]


def fit(src, start, whole):
    b = bases()
    m = cp.CpModel()
    rows = [m.new_int_var(1, 19, str(i)) for i in range(19)]
    m.add_all_different(rows)
    flags = {}
    original = set()

    def number(r, c):
        return b[c - 1] * r + (
            -4
            if start and c == 5 and r >= start
            else 20
            if start and c == 7 and r >= 7
            else 0
        )

    for i, (name, (a, c), (z, d)) in enumerate(pairs(src)):
        key = name if whole else i
        if key not in flags:
            flags[key] = m.new_bool_var(f"hit{key}")
        if number(a, c) != number(z, d):
            original.add(key)
        eq = [
            (x, y)
            for x, y in product(range(1, 20), repeat=2)
            if x != y and number(x, c) == number(y, d)
        ]
        if eq:
            m.add_allowed_assignments([rows[a - 1], rows[z - 1]], eq).only_enforce_if(
                flags[key]
            )
        else:
            m.add(flags[key] == 0)
    hits = sum(flags.values())
    m.maximize(hits)
    solver = cp.CpSolver()
    solver.parameters.num_search_workers = 6
    assert solver.solve(m) == cp.OPTIMAL
    best = solver.value(hits)
    m.add(hits == best)
    m.clear_objective()
    solver.parameters.num_search_workers = 1
    solver.parameters.enumerate_all_solutions = True
    record = Collect(rows)
    assert solver.solve(m, record) == cp.OPTIMAL
    for v in record.rows:
        wrong = set()
        assert sorted(v) == list(range(1, 20))
        for i, (name, (a, c), (z, d)) in enumerate(pairs(src)):
            if number(v[a - 1], c) != number(v[z - 1], d):
                wrong.add(name if whole else i)
        assert len(flags) - len(wrong) == best
    return len(flags), len(flags) - len(original), best, record.rows


def summary(orders):
    opts = [sorted(set(v)) for v in zip(*orders)]
    return dict(
        count=len(orders),
        fixed=[i for i, q in enumerate(opts, 1) if q == [i]],
        displaced=[i for i, q in enumerate(opts, 1) if i not in q],
        options=opts,
    )


def run():
    results = defaultdict(dict)
    for src, whole in product(("ocean", "pi"), (False, True)):
        key = src + ("_name" if whole else "_pair")
        groups = defaultdict(set)
        for start in [0, *range(2, 10)]:
            n, score, best, orders = fit(src, start, whole)
            print(key, start, n, score, best, len(orders), flush=True)
            if start:
                groups[best].update(orders)
            results[key][start] = dict(
                units=n, historical=score, best=best, **summary(orders)
            )
        results[key]["pooled"] = dict(best=max(groups), **summary(groups[max(groups)]))
    return results


if __name__ == "__main__":
    Path("inverse-order.json").write_text(json.dumps(run(), indent=1) + "\n")
