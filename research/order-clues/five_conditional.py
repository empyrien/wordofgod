"""Condition first on finding the original pair, then on actual word orders."""

from collections import Counter, defaultdict
from itertools import combinations, product
from fractions import Fraction
from math import prod
import sys
from intact_spans import load
from five_links import TARGET, names
from number_lookup import write


def encoded(x):
    return [x.numerator, x.denominator, round(float(x), 9)]


def allocate(short, long, strata):
    pool = short + long
    cells = defaultdict(list)
    for i, (pin, fam, word, d, seq, prefix) in enumerate(pool):
        cells[
            tuple(v for k, v in (("author", pin[:2]), ("prefix", prefix)) if k in strata)
        ].append(i)
    opts = []
    for ids in cells.values():
        n = sum(i < len(short) for i in ids)
        opts.append(list(combinations(ids, n)))
    tally = Counter()
    wins = []
    for row in product(*opts):
        left = set().union(*row)
        right = set(range(len(pool))) - left

        def found(fwd, bwd):
            return any(
                names(pool[i][4]) == fwd and names(pool[j][4]) == bwd and pool[i][1] != pool[j][1]
                for i in left
                for j in right
            )

        ok = found("CDE", "EDC")
        other = found("EDC", "CDE")
        tally["trials"] += 1
        tally["directed"] += int(ok)
        tally["either"] += int(ok or other)
        if ok:
            wins.append(sorted(left))
    return dict(
        counts=tally,
        cells=[len(s) for s in opts],
        directed=encoded(Fraction(tally["directed"], tally["trials"])),
        allocations=wins,
    )


def spaced(rows, groups):
    finder = {}
    for v in rows["events"]["extensions"]:
        finder[v["pin"], v["anchor"]] = v
    n = 0
    tests = {}
    for group in groups:
        for x in group:
            pin, _, word, d, seq, _ = x
            tag = names(seq)
            if tag not in ("ABC", "CBA", "CDE", "EDC"):
                continue
            row = finder[(pin, word)]
            start = 0 if tag in ("ABC", "EDC") else 2
            gaps = row["spaced_gaps"][start : start + 2]
            if len(gaps) != 2:
                raise ValueError(row)
            tests[pin] = [tag, d, gaps]
    # For the observed strict paths, all members are unique within a family here.
    for a, b, c, d in product(*groups):
        if not (
            names(a[4]) == "ABC"
            and names(b[4]) == "CBA"
            and names(c[4]) == "CDE"
            and names(d[4]) == "EDC"
        ):
            continue
        g, h, p, q = [tests[row[0]][-1] for row in (a, b, c, d)]
        n += int(
            g == [g[0]] * 2 and h == [2 * g[0]] * 2 and p == [p[0]] * 2 and q == [2 * p[0]] * 2
        )
    return dict(surviving=n, raw=tests)


def check(table, rows):
    links = table["links"]
    locs = table["rows"]
    passed = table["null"]["options"]
    assert {tuple(z[1]) for z in passed} == {TARGET}
    all_occ = [dict() for _ in range(4)]
    observed = []
    slots = set()
    for (i, j, q), _, _, ok, _ in passed:
        r = links[i][2:] + links[j][2:]
        slots.add(q)
        assert tuple(locs[q][4]) == TARGET
        assert len({x[1] for x in r + [locs[q]]}) == 5
        for g, x in zip(all_occ, r):
            g[tuple(x[:4])] = x
        if ok:
            observed.append([y[1] for y in r + [locs[q]]])
    assert len(slots) == 1
    groups = [list(t.values()) for t in all_occ]
    n = [len(a) for a in groups]
    assert len(passed) == prod(n)
    assert all(
        len({x[1] for x in r}) == 4 and len({x[1] for x in r + [locs[next(iter(slots))]]}) == 5
        for a in product(*groups)
        for r in [list(a)]
    )
    assert all(x[3] == d for g, d in zip(groups, [5, 10, 3, 6]) for x in g)
    probs = [1 - Fraction(5, 6) ** k for k in n]
    leave = {
        x: sum(x not in row for row in observed) for x in sorted(set().union(*map(set, observed)))
    }
    return dict(
        groups=n,
        orders=[[[x[0], x[2], names(x[4]), x[-1]] for x in g] for g in groups],
        full=encoded(prod(probs)),
        given_first=encoded(prod(probs[2:])),
        observed=observed,
        leave=leave,
        spaced=spaced(rows, groups),
        conditional={
            tags: allocate(groups[2], groups[3], tags)
            for tags in ["pooled", "author", "prefix", "author_prefix"]
        },
    )


def main():
    import json
    from pathlib import Path

    data = load("five-paths-details.json.gz")
    info = json.loads(Path(__file__).with_name("five-links.json").read_bytes())
    report = {}
    for mode, g in product(("plain", "waw"), ("BB", "both", "all")):
        key = "published/" + mode + "/" + g
        report[key] = check(data[key], info["published_" + mode])
    return report


if __name__ == "__main__":
    write(main(), sys.argv[1])
