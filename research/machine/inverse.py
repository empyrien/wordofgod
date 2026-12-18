"""Recover the eleven steps from anonymous coincidences. See inverse-total-plan.md.
Run from research/machine with OR-Tools 9.15.6755.
"""

from collections import defaultdict
from itertools import combinations
import json
from pathlib import Path
from ortools.sat.python import cp_model as cp


def words(src):
    if src == "ocean":
        return {
            (r, c): s
            for c, x in enumerate(
                json.loads(Path("between.json").read_text())["lines"], 1
            )
            for r, s in enumerate(x["words"], 1)
        }
    assert src == "pi"
    return {
        (x["figure"], c): s
        for x in json.loads(Path("fifth.json").read_text())["pi"]
        for c, s in enumerate(x["names"], 1)
    }


def pairs(src, omit=0, drop=()):
    groups = defaultdict(list)
    for (r, c), s in sorted(words(src).items()):
        if r != omit and s not in drop:
            groups[s].append((r, c))
    return [
        (i, p, q)
        for i, pts in enumerate(groups.values())
        for p, q in combinations(pts, 2)
    ]


def model(edges, anchor=None, order=True, changes="free", whole=False):
    m = cp.CpModel()
    b = {j: m.new_int_var(1, 1000, f"b{j}") for j in range(1, 12)}
    if anchor:
        j, v = anchor
        m.add(b[j] == v)
    else:
        m.add(sum(b.values()) == 662)
        if order:
            for j in range(1, 11):
                m.add(b[j] <= b[11])
    pts = sorted({p for _, a, z in edges for p in (a, z)})
    seen = {j: sorted(r for r, c in pts if c == j) for j in b}
    free = []
    if anchor:
        for j in b:
            if not seen[j] and j != anchor[0]:
                m.add(b[j] == 1)  # represent the full free range once
                free.append(j)
    cells = {}
    changed = []
    args = list(b.values())
    spans = {}
    for j in b:
        rows = seen[j]
        switch = changes == "free" or (changes == "fixed" and j in (5, 7))
        start = {5: 6, 7: 7}.get(j)
        eligible = (
            [
                r
                for r in rows
                if r > 1 and (changes == "free" or (switch and r >= start))
            ]
            if switch
            else []
        )
        if not eligible:
            for r in rows:
                cells[r, j] = r * b[j]
            continue
        if changes == "fixed":
            eligible = eligible[:1]
            if j == 5:
                assert all(r < 2 or r >= 9 for r in rows)
        d = m.new_int_var(-999, 999, f"d{j}")
        m.add(d < b[j])
        m.add(d > -b[j])
        on = m.new_bool_var(f"on{j}")
        m.add(d == 0).only_enforce_if(on.Not())
        m.add(d != 0).only_enforce_if(on)
        t = m.new_int_var_from_domain(
            cp.Domain.from_values([*eligible, 20]), f"start{j}"
        )
        m.add(t == 20).only_enforce_if(on.Not())
        m.add(t != 20).only_enforce_if(on)
        args.extend([d, t])
        if changes == "free":
            changed.append(on)
        spans[j] = {
            r: [max([1] + [k for k in rows if k < r]) + 1, r]
            if changes == "free"
            else ([6, 9] if j == 5 else [7, 7])
            for r in eligible
        }
        for r in rows:
            if r < eligible[0]:
                cells[r, j] = r * b[j]
                continue
            active = m.new_bool_var(f"a{r}_{j}")
            m.add(t <= r).only_enforce_if(active)
            m.add(t > r).only_enforce_if(active.Not())
            x = m.new_int_var(1, 20000, f"x{r}_{j}")
            m.add(x == r * b[j] + d).only_enforce_if(active)
            m.add(x == r * b[j]).only_enforce_if(active.Not())
            cells[r, j] = x
    m.add(sum(changed) <= 2)
    flags = {}
    for i, (label, p, q) in enumerate(edges):
        key = label if whole else i
        if key not in flags:
            flags[key] = m.new_bool_var(f"miss{key}")
        m.add(cells[p] == cells[q]).only_enforce_if(flags[key].Not())
    cost = 3 * sum(flags.values()) + sum(changed)
    m.minimize(cost)
    return m, args, cost, spans, free, len(flags)


class Collect(cp.CpSolverSolutionCallback):
    def __init__(self, args):
        super().__init__()
        self.args = args
        self.rows = set()

    def on_solution_callback(self):
        self.rows.add(tuple(self.value(x) for x in self.args))


def solve(edges, **opts):
    m, args, cost, spans, free, n = model(edges, **opts)
    solver = cp.CpSolver()
    solver.parameters.num_search_workers = 6
    status = solver.solve(m)
    assert status == cp.OPTIMAL
    optimum = solver.value(cost)
    m.add(cost == optimum)
    m.clear_objective()
    solver.parameters.num_search_workers = 1
    solver.parameters.enumerate_all_solutions = True
    record = Collect(args)
    status = solver.solve(m, record)
    assert status == cp.OPTIMAL and record.rows
    groups = defaultdict(list)
    for v in sorted(record.rows):
        b = list(v[:11])
        for j in free:
            b[j - 1] = None
        steps = tuple(
            (j, *spans[j][t], d) for j, d, t in zip(spans, v[11::2], v[12::2]) if d != 0
        )

        def value(p):
            r, j = p
            return r * b[j - 1] + sum(d for c, lo, hi, d in steps if j == c and r >= hi)

        misses = [(label, p, q) for label, p, q in edges if value(p) != value(q)]
        assert (
            len(set(x[0] for x in misses)) if opts.get("whole") else len(misses)
        ) == optimum // 3
        assert all(0 < abs(d) < b[c - 1] for c, lo, hi, d in steps)
        if opts.get("changes", "free") == "free":
            assert len(steps) == optimum % 3
        if not opts.get("anchor"):
            assert sum(b) == 662 and (not opts.get("order", True) or max(b) == b[10])
        # Compress the (2,5) split when both lines have no constraining match.
        groups[tuple(b), steps, tuple((p, q) for _, p, q in misses)].append(v)
    result = dict(
        units=n,
        misses=optimum // 3,
        free=free,
        parameter_vectors=len(record.rows),
        solutions=[],
    )
    compressed = defaultdict(list)
    for b, steps, failed in groups:
        rest = list(b)
        rest[1] = rest[4] = None
        compressed[tuple(rest), steps, failed].append((b[1], b[4]))
    for (b, steps, failed), splits in compressed.items():
        b = list(b)
        b[1], b[4] = splits[0]
        x = dict(b=b, steps=steps, failed_pairs=failed)
        if len(splits) > 1:
            if free == [2]:
                assert splits == [(None, k) for k in range(1, 1001)]
                x.update(free5=[1, 1000])
                b[4] = None
            else:
                total = sum(splits[0])
                assert splits == [
                    (k, total - k) for k in range(splits[0][0], splits[-1][0] + 1)
                ]
                x.update(sum25=total, line2=[splits[0][0], splits[-1][0]])
                b[1] = b[4] = None
        result["solutions"].append(x)
    return result


def run(src):
    result = {}

    def test(name, omit=0, drop=(), **opts):
        print(src, name, flush=True)
        result[name] = solve(pairs(src, omit, drop), **opts)

    for name, opt in [
        ("ordered", {}),
        ("sum", dict(order=False)),
        ("by_label", dict(whole=True)),
    ]:
        test(name, **opt)
    test("without_five", omit=5)
    test("without_six_labels", drop="مكشف متين قيدور ثني ترف رتح".split())
    for j, v in ((1, 28), (11, 108)):
        for change in ("fixed", "none"):
            test(f"{change}_{v}", anchor=(j, v), changes=change)
    for r in range(1, 20):
        test(f"omit_{r}", omit=r, anchor=(1, 28), changes="fixed")
    return result


if __name__ == "__main__":
    for source in ("ocean", "pi"):
        out = run(source)
        Path("inverse-" + source + ".json").write_text(
            json.dumps(out, ensure_ascii=False, indent=1) + "\n"
        )
