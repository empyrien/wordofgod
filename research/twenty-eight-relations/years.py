"""Hand labels refer to nouns in the gate-candidates screen. Recount by distinct gate.
Exact unit-stratified permutation law via rook numbers. No independence of editions assumed.
"""

import csv
from collections import Counter, defaultdict
from math import factorial, comb
from names import HERE, write, dump
from addresses import KEYS

# Coordinates in the year-candidate list. Value to the left. Limit an age to its full
# number, never the last word of a longer number. 289 'two hundred and two thousand'
# and 1197 '... and two hundred' are uncertain but certainly out of range.
LABELS = {
    "BB00001": """
1270 33.22 103.26 202.128 204.34 205.25 221.5 315.66 515.71 753.143 766.11 791.5 1000.69 1050.13 1078.24 1126.11 1137.90 1138.7 1141.112 1461.71 1466.133 1515.52 1536.110
1260 202.126
12210 535.21
12000 1008.71
1000 256.4
2001 348.66
202 1198.24
>30 289.79 1197.9
40 1106.36
29 1487.26
25 1106.49
24 107.25
23 160.78 477.12 1143.50 1396.95 1534.51 1584.37
19 831.54
14 538.54 539.6 554.60
12 537.62 538.64 539.20 539.26
9 639.60 1022.82
7 316.2 619.51 639.56 727.64 740.76 792.60 1022.78 1131.27 1323.22 1464.82
5 884.29 886.39 1102.16 1103.30 1172.85 1474.100 1501.27
3 1075.54
2 1172.56
1 937.42 952.37 1112.12 1113.52 1474.92
""",
    "BB00020": """
5 116.18 121.62
9 120.23
2 121.55
29 159.53
11 162.22 165.21
42 165.39
19 185.14 207.21 230.59
""",
    "BB00035": """
11 7.31 18.53 157.59
662 18.46
5 112.13 117.71
9 116.29
2 117.66 118.18
66 122.17
202 122.25
29 154.23
""",
}
# The two examples of 'a year' (as against complete numerals) in legal parallels and
# Abad/Vahid are alternatives. No independent year count read into an unmodified singular.
SUPPLEMENT = {
    "BB00035": {"24.24": 7, "40.57": 1, "44.30": 19, "44.38": 19},
    "BB00020": {"100.69": 1, "117.14": 1, "163.26": 1},
    "BB00001": {"951.38": 1, "1553.38": 42},
}
# Seven years of nonrecognition, or two versions seven/nine. Remove the recurrent trope in all
# forms together, while retaining e.g. 316's seventh year of reckoning.
TROPE = {619, 639, 727, 740, 792, 1022, 1131, 1323, 1464, 1501}
RULES = {
    "gate_minus_unit": lambda u, g: g - u,
    "gate": lambda u, g: g,
    "unit": lambda u, g: u,
    "reflected": lambda u, g: 20 - g,
    "sum": lambda u, g: g + u,
    "unit_minus_gate": lambda u, g: u - g,
    "absolute": lambda u, g: abs(g - u),
}


def records(file):
    with (HERE / file).open() as f:
        yield from csv.DictReader(f)


def sheet():
    obs = []
    allnum = {}
    for k, blob in LABELS.items():
        for t in blob.strip().splitlines():
            value, *places = t.split()
            for ref in places:
                assert (k, ref) not in allnum
                allnum[k, ref] = (value, "primary")
    for k, rows in SUPPLEMENT.items():
        for ref, v in rows.items():
            assert (k, ref) not in allnum
            allnum[k, ref] = (str(v), "expanded")
    for a in records("gate-candidates.csv"):
        key = a["work"]
        ref = a["p"] + "." + a["token"]
        if a["type"] != "year" or (key, ref) not in allnum:
            continue
        num, mode = allnum.pop((key, ref))
        u, g, r = map(int, (a["unit"], a["slot"], a["label"]))
        obs.append(
            (
                key,
                u,
                g,
                r,
                ref,
                a["form"],
                num,
                mode,
                int((u, g) == (6, 15)),
                int(key == KEYS[0] and int(a["p"]) in TROPE),
            )
        )
    assert not allnum, allnum
    write("gate-years.csv", "work unit gate written ref form years set seed repeated_theme", obs)
    return obs


def multiply(p, q):
    c = Counter()
    for i, a in p.items():
        for j, b in q.items():
            c[i + j] += a * b
    return c


def permute(rows, sites, fn, u):
    # k nonattacking hits in designated cells determine k assignments. Unassigned
    # columns/rows are interchangeable. Binomial inversion gives exact hits.
    n = len(sites)
    targets = {s: [j for j, d in enumerate(sites) if fn(u, d) in vals] for s, vals in rows.items()}
    rook = Counter({0: 1})
    for choices in targets.values():
        b = rook.copy()
        for mask, a in rook.items():
            for j in choices:
                if not (mask >> j) & 1:
                    b[mask | (1 << j)] += a
        rook = b
    totals = Counter()
    for mask, a in rook.items():
        k = mask.bit_count()
        totals[k] += a * factorial(n - k)
    p = {j: sum((-1) ** (k - j) * comb(k, j) * a for k, a in totals.items() if k >= j) for j in totals}
    assert sum(p.values()) == factorial(n) and min(p.values()) >= 0
    return Counter(p)


def rotate(rows, sites, fn, u):
    return Counter(
        sum(fn(u, sites[(sites.index(g) + i) % len(sites)]) in a for g, a in rows.items())
        for i in range(len(sites))
    )


def experiment(obs, scope, mode, rule, base, fixed, part):
    fn = RULES[rule]
    group = defaultdict(lambda: defaultdict(set))
    seen = set()
    for key, u, g, r, ref, w, y, panel, seed, theme in obs:
        if seed or key not in scope:
            continue
        if panel != "primary" and mode != "expanded":
            continue
        if mode == "unrepeated" and theme:
            continue
        if mode == "literal" and g != r:
            continue
        if mode == "first" and (key, u, g) in seen:
            continue
        seen.add((key, u, g))
        v = int(y) if y.isdecimal() else 94  # any number greater than 30 is impossible
        group[u][g].add(v)
    if part == "short":
        group = {u: {g: v for g, v in z.items() if any(t <= 18 for t in v)} for u, z in group.items()}
    matches = []
    pop = 0
    dist = Counter({0: 1})
    for u, sub in sorted(group.items()):
        if not sub:
            continue
        allowed = sorted(g for g in base[u] if (u, g) != (6, 15))
        if part != "all":
            allowed = sorted(sub)
        assert sub.keys() <= set(allowed)
        matches.extend((u, g, fn(u, g)) for g, vals in sorted(sub.items()) if fn(u, g) in vals)
        pop += len(sub)
        dist = multiply(dist, (permute if fixed == "permute" else rotate)(sub, allowed, fn, u))
    den = sum(dist.values())
    return (
        pop,
        len(matches),
        " ".join(f"{u}.{g}={a}" for u, g, a in matches),
        round(sum(k * c for k, c in dist.items()) / den, 8),
        round(sum(c for k, c in dist.items() if k >= len(matches)) / den, 10),
    )


def main():
    obs = sheet()
    result = []
    groups = {
        "union": KEYS,
        "bayans": KEYS[:2],
        "arabic": KEYS[1:],
        "persian": KEYS[:1],
        "arabic_bayan": [KEYS[1]],
        "haykal": [KEYS[2]],
    }
    dump(
        "years.json",
        {
            k: {
                "year_nouns": len([row for row in obs if row[0] == k and row[7] == "primary"]),
                "year_gate_count": len(
                    {row[1:3] for row in obs if row[0] == k and row[7] == "primary"}
                ),
                "differences": sum(
                    r["work"] == k and r["type"] == "difference"
                    for r in records("gate-candidates.csv")
                ),
            }
            for k in KEYS
        },
    )
    for name, scope in groups.items():
        base = defaultdict(set)
        for r in records("gate-addresses.csv"):
            if r["work"] in scope:
                base[int(r["unit"])].add(int(r["slot"]))
        for mode in ("main", "first", "unrepeated", "literal", "expanded"):
            for rule in RULES:
                for fixed in ("permute", "rotate"):
                    for part in ("all", "dated", "short"):
                        result.append(
                            (
                                name,
                                mode,
                                rule,
                                fixed,
                                part,
                                *experiment(obs, scope, mode, rule, base, fixed, part),
                            )
                        )
    write("year-controls.csv", "scope dates rule null slots tested hits matches mean tail", result)


if __name__ == "__main__":
    main()
