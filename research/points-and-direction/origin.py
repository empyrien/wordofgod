"""Test whether an independently defined Point/start/end or domain order
coincides with a rearrangement. No change to inventory normalization."""

import csv
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
import sys
from directions import ALIASES, DOT, formulas, frames
from sources import article, HERE, save, table, works

ORDER = ["".join(p) for p in permutations("1234")]
MOTION = ("يلج", "يخرج", "ينزل", "يعرج")
ROOTS = ("لج ولج دخل", "خرج", "نزل", "عرج صعد")
FIXED = {a + s: str(i) for i, s in enumerate(MOTION, 1) for a in ("", "و", "ف")}
# Include the irregular ولج explicitly and allow its imperfect. These
# overinclusive conjugation grids produce accidental matches, e.g. حجج
# unrelated to a goal of motion are never read as an instruction.
BROAD = {
    a + b + r + t: str(i)
    for i, roots in enumerate(ROOTS, 1)
    for r in roots.split()
    for b in ("ي", "ت", "ا", "ن", "")
    for t in ("", "ن", "وا", "ان", "ون", "نا", "تم", "ت", "ا", "ني", "ها", "ه")
    for a in ("", "و", "ف")
}
DOMAIN = {
    a + p + f: k
    for k, forms in (("S", "سماء سماوات سموات اسمان"), ("E", "ارض ارضين زمين"))
    for f in forms.split()
    for a in ("", "و", "ف")
    for p in ("", "ال", "ب", "بال", "لل")
}
START = "بدء بدا بدءا بدو ابتدء ابتدا ابتداء اول اوّل آغاز اغاز".split()
FINISH = "ختم خاتمه خاتمة انتها انتهاء اخر پايان پايانش".split()
EDGES = {
    a + p + f + s: k
    for k, forms in (("B", START), ("E", FINISH))
    for f in forms
    for a in ("", "و", "ف")
    for p in ("", "ال", "ب", "بال", "لل")
    for s in ("", "ه", "ها", "ا", "ي")
}
EXACT = [("نقطة", "البدء", "سر", "الختم"), ("نقطه", "البدء", "سر", "الختم")]


def point_trios(w):
    edges = [(i, EDGES[t]) for i, t in enumerate(w) if t in EDGES]
    if len(edges) < 2:
        return
    for m, t in enumerate(w):
        if not ("نقط" in t or "نقاط" in t) or not DOT.fullmatch(t):
            continue
        p = [i for i, k in edges if abs(m - i) <= 12 and k == "B"]
        z = [i for i, k in edges if abs(m - i) <= 12 and k == "E"]
        for i, j in product(p, z):
            direct = tuple([article(t), *w[m + 1 : m + 4]]) in EXACT and i == m + 1 and j == m + 3
            idxs, labels = zip(*sorted([(m, "P"), (i, "B"), (j, "E")]))
            yield m, idxs, "".join(labels), int(direct)


def domain(w, i, size):
    prev = [(p, DOMAIN[w[p]]) for p in range(max(i - size, 0), i) if w[p] in DOMAIN]
    if not prev:
        return ""
    prev = prev[::-1]
    other = next((k for p, k in prev if k != prev[0][1]), None)
    return (other or "") + prev[0][1]


def bouts(items, n=4):
    for i, (first, k) in enumerate(items):
        j = i + 1
        while j < len(items) and items[j][0] < first + 45:
            j += 1
        for rest in combinations(range(i + 1, j), n - 1):
            seq = [items[p] for p in (i, *rest)]
            order = "".join(k for p, k in seq)
            if len(set(order)) != n or (n == 3 and "4" in order):
                continue
            yield [p for p, k in seq], order, int(rest[-1] == i + n - 1)


def candidates(x):
    for kind, vocab in ALIASES.items():
        group = [(i, vocab[t]) for i, t in enumerate(x.w) if t in vocab]
        for order, ps in frames(group, 4, 40 if kind == "titles" else 80):
            if len(set(order)) == 4:
                yield kind, ps[0], ps[-1], order
    for order, ps in frames(list(formulas(x.w)), 4, 80):
        if len(set(order)) == 4:
            yield "formulas", ps[0], ps[-1], order


def main(collection, extra):
    all_uses, points, signs, comparisons, marked = [], [], [], [], []
    matches = defaultdict(list)
    with (HERE / "quotations.csv").open(encoding="utf8") as f:
        for row in csv.DictReader(f):
            matches[row["id"]].append(row)
    totals = defaultdict(Counter)
    for x in works(collection, extra):
        w = x.w
        tri = list(point_trios(w))
        near = []
        if tri:
            near.extend(candidates(x))
        for typ, lookup in (("bare", FIXED), ("broad", BROAD)):
            events = [(i, lookup[t]) for i, t in enumerate(w) if t in lookup]
            if len(events) < 3:
                continue
            for n in (4, 3):
                for ps, order, adj in bouts(events, n):
                    a, b = ps[0], ps[-1]
                    cue = [m for m, p, labels, d in tri if 0 < a - m <= 200]
                    prior = [domain(w, a, k) for k in (40, 100, 200)]
                    dots = [j for j in range(max(0, a - 100), a) if DOT.fullmatch(w[j])]
                    knowledge = [j for j in range(max(0, a - 100), a) if "عليم" in w[j]]
                    all_uses.append(
                        [
                            x.key,
                            typ,
                            order,
                            adj,
                            x.refs(ps),
                            " ".join(w[i] for i in ps),
                            *prior,
                            x.refs(dots),
                            x.refs(knowledge),
                            " ".join(str(a - p) for p in cue),
                        ]
                    )
                    tag = x.author + "/" + typ + "/" + str(n)
                    totals[tag + "/all"][order] += 1
                    if adj:
                        totals[tag + "/adjacent"][order] += 1
                        if tri:
                            near.append((typ, a, b, order))
        if not tri and not matches[x.key]:
            continue
        pi = {x.loc(i): i for i in range(len(w))}
        for m in matches[x.key]:
            locs = m["starts"].split()
            a, b = pi[locs[0]], pi[locs[-1]] + int(m["width"]) - 1
            if m["order"] != "123" or x.key == "BH00952":
                comparisons.append(
                    [
                        x.key,
                        m["kind"],
                        m["order"],
                        locs[0],
                        domain(w, a, 100),
                        x.refs([p for p in range(max(a - 100, 0), a) if DOT.fullmatch(w[p])]),
                        " ".join(str(a - i) for i, idx, k, d in tri if 0 < a - i <= 200),
                    ]
                )
            if tri:
                near.append((m["kind"], a, b, m["order"]))
        for i, ps, order, d in tri:
            points.append([x.key, x.loc(i), x.refs(ps), order, d, " ".join(w[p] for p in ps)])
            for tag, a, b, seq in near:
                if (a > i and b - i <= 200) or (b < i and i - a <= 100):
                    signs.append(
                        [x.key, x.loc(i), x.refs(ps), d, tag, seq, x.loc(a), x.loc(b), a - i, b - i]
                    )
                if a > i and a - i <= 100 and b - i > 100:
                    marked.append(
                        [x.key, x.loc(i), x.refs(ps), d, tag, seq, x.loc(a), x.loc(b), a - i, b - i]
                    )
    table(
        "motions-four.csv",
        "id type order consecutive positions verbs prior40 prior100 prior200 points100 knowing100 point_distance",
        all_uses,
    )
    table("origins.csv", "id point positions order exact terms", points)
    head = "id point positions exact type order start end start_distance end_distance"
    table("after.csv", head, signs)
    table("boundary.csv", head, marked)
    table("near-quote.csv", "id type order start prior100 dot100 point_distance", comparisons)
    grid = {}
    for a, mode, n, adj in product(
        ["BB", "BH", "AB", "IT"], ["bare", "broad"], [3, 4], ["all", "adjacent"]
    ):
        k = "/".join((a, mode, str(n), adj))
        grid[k] = {
            o: totals[k][o] for o in (ORDER if n == 4 else ["".join(t) for t in permutations("123")])
        }
    save("origin.json", grid)
    print(len(points), len(signs), len(all_uses), len(marked))


if __name__ == "__main__":
    main(*sys.argv[1:])
