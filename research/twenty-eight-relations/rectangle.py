"""Test the seven named arrangements against the geometry of a 28-letter line."""

from collections import Counter
from itertools import permutations, product
from math import gcd, lcm
from pathlib import Path
import sys

from names import write, dump
from geometry import ABC, abjad, PLACES
from sources import inv
from school import document, samples

LINE = tuple(range(len(ABC)))
AXIS = (0, 9, 18, 27)
NAME = ("ايقغ", "ابجد", "اهطم", "احست", "افسج", "ابهش", "ابتث")
STEPS = {0: 9, 1: 1, 2: 4, 3: 7}


def take(seq, indices):
    return tuple(seq[i] for i in indices)


def string(seq):
    return "".join(take(ABC, seq))


def serial(seq):
    return " ".join(str(i + 1) for i in seq)


def step(n):
    return tuple(k for pos in range(n) for k in LINE[pos::n])


def inverse(z):
    return tuple(z.index(i) for i in LINE)


def cycles(z):
    assert tuple(sorted(z)) == LINE
    free = set(z)
    groups = []
    while free:
        current = min(free)
        g = []
        while current in free:
            free.remove(current)
            g.append(current)
            current = z[current]
        assert current == g[0]
        groups.append(g)
    return groups


def order_info(z):
    orbits = cycles(z)
    period = lcm(*(len(s) for s in orbits))
    q = LINE
    for r in range(1, period + 1):
        q = take(q, z)
        assert (q == LINE) == (r == period)
    return dict(
        period=period,
        cycles=[serial(s) for s in orbits],
        letters=[string(s) for s in orbits],
        fixed=[i + 1 for i in LINE if z[i] == i],
    )


def witness(folder):
    auth = {k.key: k for k in samples(folder) if k.key in ("SA063", "SA064")}
    copies = {}
    for k, v in auth.items():
        doc = Path(folder) / ("shaykh-ahmad-al-ahsai-books-" + k[2:] + "_ar.docx")
        raw = list(document(doc))
        assert len(raw) == 130
        copies[k] = [inv.normalize(line).replace(" ", "") for line in raw[118].splitlines()]
        par = "".join(t for (n, _), t in zip(v.at, v.w) if n == 119)
        assert "".join(copies[k]) == par
    assert copies["SA063"] == copies["SA064"]
    return copies["SA064"]


def compare_orders(obs):
    assert len(obs) == len(NAME)
    records = []
    checks = {}
    for i, (head, s) in enumerate(zip(NAME, obs)):
        assert s.startswith(head) and len(s) == 28
        forecast = string(step(STEPS[i])) if i in STEPS else ""
        for j, t in enumerate(s):
            expected = forecast[j] if forecast else ""
            records.append(
                (
                    i + 1,
                    head,
                    j + 1,
                    ABC[j],
                    t,
                    expected,
                    int(t == ABC[j]),
                    int(t == expected) if expected else "",
                )
            )
        missing = "".join(c for c in ABC if c not in s)
        duplications = "".join(c for c in ABC if s.count(c) > 1)
        checks[head] = row = dict(
            printed=s,
            missing=missing,
            duplicates=duplications,
            incidence=Counter(s),
            fixed=[p + 1 for p, c in enumerate(s) if c == ABC[p]],
        )
        if forecast:
            row.update(
                rule=STEPS[i],
                expected=forecast,
                matching_after_incipit=sum(a == b for a, b in zip(s[4:], forecast[4:])),
                differences=[(k + 1, a, b) for k, (a, b) in enumerate(zip(forecast, s)) if a != b],
            )
        if not missing:
            row["as_permutation"] = order_info(tuple(ABC.index(c) for c in s))
    write("seven.csv", "order heading place ordinary observed reconstructed stable agrees", records)
    return checks


def route(rows, cols, corner, columnwise):
    a = list(range(rows))
    b = list(range(cols))
    if "B" in corner:
        a.reverse()
    if "R" in corner:
        b.reverse()
    if columnwise:
        return tuple(i * cols + j for j in b for i in a)
    return tuple(i * cols + j for i in a for j in b)


def directions():
    corners = ("TL", "TR", "BL", "BR")  # start label in logical increasing-index coordinates
    rows = []
    allz = set()
    for r in (1, 2, 4, 7, 14, 28):
        c = 28 // r
        assert r * c == 28
        for source, target in product(corners, repeat=2):
            loc = route(r, c, source, False)
            z = take(inverse(loc), route(r, c, target, True))
            allz.add(z)
            fixed = [i for i in LINE if z[i] == i]
            if source == target:
                assert z == step(c)
                assert len(fixed) == gcd(r - 1, c - 1) + 1
            rows.append(
                (
                    r,
                    c,
                    source,
                    target,
                    serial(z),
                    serial(fixed),
                    string(fixed),
                    int(tuple(fixed) == AXIS),
                    int(take(z, AXIS) == AXIS),
                    int(take(z, AXIS) == AXIS[::-1]),
                    int(z[27] == 0),
                    int(z[0] == 27),
                )
            )
    write(
        "corners.csv",
        "rows columns row_origin column_origin indices fixed letters only_axis holds reverses first_to_last last_to_first",
        rows,
    )
    return dict(
        corner_pairs=len(rows),
        distinct=len(allz),
        distinct_preserving=[string(z) for z in sorted(allz) if take(z, AXIS) == AXIS],
        distinct_reversing=[string(z) for z in sorted(allz) if take(z, AXIS) == AXIS[::-1]],
        variants={string(z): order_info(z) for z in sorted(allz)},
    )


def powers():
    assert inverse(step(7)) == step(4)
    assert string(AXIS) == "ايقغ" and tuple(abjad(i) for i in AXIS) == PLACES
    rows = []
    for k in (4, 7):
        a = step(k)
        assert tuple(i for i, j in enumerate(a) if i == j) == AXIS
        assert take(a, LINE[::-1]) == take(LINE[::-1], a)
        assert all(a[i] == k * i % 27 for i in LINE[:-1])
        assert order_info(a)["period"] == 9
        x = LINE
        for t in range(10):
            fixed = [j for j, u in enumerate(x) if j == u]
            rows.append((k, t, serial(x), string(x), len(fixed), string(fixed), int(x[0] == 27)))
            assert all(x[i] == i for i in AXIS)
            x = take(x, a)
    write(
        "turns.csv",
        "step repetitions original_indices letters n_fixed fixed_letters ends_swapped",
        rows,
    )
    coords = []
    for j in LINE:
        r, c = divmod(j, 7)
        new = 4 * c + r
        assert step(7)[new] == j
        assert (new == j) == (c == 2 * r)
        coords.append(
            (
                j + 1,
                ABC[j],
                abjad(j),
                r + 1,
                c + 1,
                new + 1,
                step(7)[j] + 1,
                int(j == new),
                28 - j,
                ABC[27 - j],
            )
        )
    write(
        "coordinates.csv",
        "position letter value row column new_position source_position_now_here fixed opposite letter_opposite",
        coords,
    )


def products():
    cases = [
        ("step-four", tuple(LINE[i::4] for i in range(4))),
        (
            "element-and-decimal",
            tuple(tuple(j for j in LINE if j % 4 == i and j // 9 == i) for i in range(4)),
        ),
        ("SK070-other-element-order", tuple(LINE[i::4] for i in (0, 2, 3, 1))),
        ("four-blocks-of-seven", tuple(LINE[7 * i : 7 * (i + 1)] for i in range(4))),
        ("decimal", tuple(LINE[i : i + 9] for i in range(0, 28, 9))),
        ("heads", tuple((i,) for i in AXIS)),
        ("any-distinct", None),
    ]
    record = {}
    hits = []
    vals = list(map(abjad, LINE))
    for name, sets in cases:
        cnt = Counter()
        options = permutations(LINE, 4) if sets is None else product(*sets)
        for z in options:
            a, b, c, d = take(vals, z)
            p = a * d
            q = c * b
            signature = (
                p == q,
                p == q == 1000,
                a == 1,
                a < b < c < d,
                all(j % 4 == i for i, j in enumerate(z)),
            )
            for label, ok in (
                ("all", True),
                ("first_one", a == 1),
                ("increasing", a < b < c < d),
                ("first_increasing", a == 1 and a < b < c < d),
            ):
                if not ok:
                    continue
                cnt[label + "_n"] += 1
                cnt[label + "_equal"] += p == q
                cnt[label + "_thousand"] += p == q == 1000
                cnt[label + "_equal_ascending_elements"] += p == q and signature[4]
            if p == q and (p == 1000 or sets is not None):
                hits.append((name, serial(z), string(z), a, b, c, d, p, int(signature[4])))
        record[name] = dict(classes=[string(g) for g in sets] if sets else [], totals=cnt)
    write("products.csv", "test positions letters a b c d equal_product fire_air_water_earth", hits)
    return record


def main(folder):
    observed = witness(folder)
    orders = compare_orders(observed)
    assert observed[2] == string(step(4)) and observed[3] == string(step(7))
    powers()
    dump("rectangle.json", dict(orders=orders, rectangles=directions(), products=products()))


if __name__ == "__main__":
    main(sys.argv[1])
