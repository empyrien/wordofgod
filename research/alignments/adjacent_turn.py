"""The two overlapping turns, and transfer to remaining chart runs."""

from itertools import permutations, product
from collections import Counter, defaultdict
from pathlib import Path
import json
import sys

from gate_month import edges, study, winners, SEVEN
from chart import VALUE, UNIQUE, NBR, BY_WORD, TARGET, address, point, components
from cycle_four import parse
from materials import save, load, cache

OUT = Path(__file__).parent / "results/adjacent-turn.json.gz"
OBS = tuple(sorted(TARGET))
NEXT = (6, 7, 8, 9, 10, 29, 30)
DIR = ((0, 1), (1, 0), (-1, 0), (0, -1))
MUTATE = {7: 30, 8: 7}


def solve(s, values=VALUE):
    z = sum(values[i] for i in s)
    return [i for i in s if z == len(s) * values[i]]


def chains():
    # Count sets once. A path with a two-cell first row can also start at the other end.
    for a, (dr, dc), sign in product(sorted(UNIQUE), DIR, (-1, 1)):
        u, v = point(a)
        arm = [a]
        for j in range(1, 19):
            i = u + j * dr
            k = v + j * dc

            def valid(x, y):
                return 1 <= x <= 19 and 1 <= y <= 19 and address(x, y) in UNIQUE

            if not valid(i, k):
                break
            arm.append(address(i, k))
            r, c = i + dc * sign, k - dr * sign
            if valid(r, c) and valid(r + dr, c + dc):
                yield (
                    (a, dr, dc, sign, j),
                    tuple(arm + [address(r, c), address(r + dr, c + dc)]),
                )


def catalog():
    sets = Counter()
    seen = set()
    hits = defaultdict(list)
    trail = defaultdict(dict)
    any_turn = defaultdict(dict)
    for key, p in chains():
        group = tuple(sorted(p))
        if group not in seen:
            seen.add(group)
            sets[len(p)] += 1
            ans = solve(group)
            if ans:
                hits["any"].append((group, ans))
        if solve(p):
            any_turn[key[:-1]][key[-1]] = p
        if p[-2] in solve(p):
            trail[key[:-1]][key[-1]] = p
    matched = {tuple(sorted(p)) for path in trail.values() for p in path.values()}
    adj = set()
    for path in trail.values():
        for j, p in path.items():
            if j + 1 in path:
                adj.add((p, path[j + 1]))
    detail = {}
    for s in (OBS, NEXT):
        rows = []
        for alif, doubled in product((False, True), repeat=2):
            v = {
                i: VALUE[i]
                - (9 if alif and i in (6, 28) else 0)
                + (MUTATE.get(i, 0) if doubled else 0)
                for i in s
            }
            rows.append([alif, doubled, sum(v.values()), solve(s, v)])
        detail[str(len(s))] = rows
    return dict(
        total=sets,
        member=hits["any"],
        turn=sorted(matched),
        consecutive=sorted(adj),
        consecutive_any=[
            (p, path[j + 1])
            for path in any_turn.values()
            for j, p in path.items()
            if j + 1 in path
        ],
        variants=detail,
    )


def small(seq, limit):
    pool = set(seq)
    level = {frozenset([i]) for i in pool}
    found = []
    counts = {}
    for size in range(2, limit + 1):
        level = {
            s | {j}
            for s in level
            for j in (frozenset.union(*(NBR[i] for i in s)) & pool) - s
        }
        if not level:
            break
        if size < 3:
            continue
        counts[size] = len(level)
        found.extend(tuple(sorted(z)) for z in level if solve(z))
    return counts, sorted(found)


def choices(s, rel):
    tips = [i for i in s if len(NBR[i].intersection(s)) == 1]
    if len(tips) != 2:
        return []
    ends = []
    for a, b in permutations(tips):
        options = [(a,) + p + (b,) for p in permutations(sorted(set(s) - set(tips)))]
        val, z = winners(options, rel, "sum")
        ends.append([a, b, val, len(z), z if len(z) <= 10 else z[:2]])
    return ends


def run(path):
    pairs = load(OUT.with_name("month-stride.json.gz"))["forecast"]["pairs"]
    by = {BY_WORD[t]: i for i, _, t in pairs if i <= 19 and t in BY_WORD}
    assert len(by) == sum(t in BY_WORD for _, _, t in pairs[:19])
    rel = edges(by, {})
    strict = load(OUT.with_name("gate-month.json.gz"))["strict"]["readings"]
    overview = study({tuple(s): p for s, p in strict}, rel)
    comparisons = {
        k: {j: row["directions"]["month"] for j, row in cases.items()}
        for k, cases in overview.items()
        if k != "readings"
    }
    readings = defaultdict(list)
    caps = []
    next_cases = []
    totals = Counter()
    for k, n, t in cache(path):
        if "ال" not in t:
            continue
        w = [(i, BY_WORD[z]) for z, _, i in parse(n, t) if z in BY_WORD]
        seq = {p for j, p in w}
        if len(seq) < 3:
            continue
        totals[k[:2]] += 1
        known = seq.issuperset(OBS)
        largest = max(map(len, components(seq)))
        limit = largest if known and largest <= 16 else 7
        sizes, answers = small(seq, limit)
        if known:
            caps.append((k, n, len(seq), largest, limit, sizes, answers))
        for z in answers:
            if len(z) <= 7:
                a = [(i, p) for i, p in w if p in z]
                first = tuple(dict.fromkeys(p for _, p in a))
                readings[z].append((k, n, first, a))
                if z == NEXT:
                    slots = [
                        a[j : j + 7]
                        for j in range(len(a) - 6)
                        if a[j + 6][0] - a[j][0] == 6
                        and len(set(p for _, p in a[j : j + 7])) == 7
                    ]
                    next_cases.append([k, n, first, slots])
    sets = []
    for z in sorted(readings):
        sets.append(
            dict(
                group=z,
                avg=solve(z),
                orders=choices(z, rel),
                sites=readings[z],
                outside=not SEVEN.intersection(z),
            )
        )
    return dict(
        key=by,
        calendar=comparisons,
        shapes=catalog(),
        eligible=totals,
        scope=caps,
        sets=sets,
        next_cases=next_cases,
        next_orders=choices(NEXT, rel),
    )


if __name__ == "__main__":
    x = run(sys.argv[1])
    if "--save" in sys.argv:
        save(OUT, x)
    assert json.loads(json.dumps(x)) == load(OUT)
    print("Confirmed", OUT.name)
