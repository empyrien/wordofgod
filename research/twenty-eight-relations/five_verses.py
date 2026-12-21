"""Test the five anchors against their 119 alternatives, the five realms, and two outside clauses."""

from collections import Counter, defaultdict
from itertools import chain, permutations
from pathlib import Path
import csv
import sys
from names import write, dump, HERE, panel
from sources import works, inv, pack
from forecast import brl
from school import samples

sys.path.insert(0, str(HERE.parent / "names-modes-rhyme"))
from measure import segment  # noqa:E402

FIVE = "12345"
ORDERS = ["".join(p) for p in permutations(FIVE)]
REQUESTED = (FIVE, "45312", "54321")
STARTS = "سبحان الحمد شهد تبارك تعالي".split()
KINGS = "الملكوت الجبروت اللاهوت الياقوت الناسوت".split()
NEG = "يموت يزول يجور يحول يفوت".split()
WINDOWS = (180, 300, 400)
EXPOSED = {86, 199, 241, 339, 423}
BASE = {p + t: k for k, t in enumerate(STARTS, 1) for p in ("", "و", "ف")}
REALMS = {p + t: k for k, t in enumerate(KINGS, 1) for p in ("", "و", "ف")}
NEGATIVE = {p + t: k for k, t in enumerate(NEG, 1) for p in ("", "و", "ف")}
for p in ("", "و", "ف"):
    BASE[p + "تعالى"] = 5
    NEGATIVE[p + "يجول"] = 4


def events(w):
    anchors = []
    realms = []
    neg = []
    for i, t in enumerate(w):
        if t in BASE:
            k = BASE[t]
            if k != 3 or (i + 1 < len(w) and w[i + 1] == "الله"):
                anchors.append((i, str(k)))
        if t in REALMS:
            realms.append((i, str(REALMS[t])))
        if t in NEGATIVE and i and w[i - 1] in ("لا", "ولا", "لن", "ولن"):
            neg.append((i, str(NEGATIVE[t])))
    return {"praise": anchors, "realms": realms, "negated": neg}


def serial(events):
    return "".join(k for i, k in events)


def choose(events, order):
    found = []
    for i, k in events:
        if k == order[len(found)]:
            found.append(i)
            if len(found) == len(order):
                return found
    return []


def contiguous(ev):
    for n in range(len(ev) - 4):
        group = ev[n : n + 5]
        s = serial(group)
        if len(set(s)) == 5:
            yield s, [i for i, k in group]


def balanced(x, places, mode, kind):
    # Equal-width prefixes avoid choosing how the fifth verse should end.
    w = x.w
    z = [
        [t for t in w[i + 1 : min(i + 11, places[j + 1] if j < 4 else len(w))] if t not in ("و", "ف")]
        for j, i in enumerate(places)
    ]

    def jac(a, b):
        return len(set(a) & set(b)) / max(1, len(set(a) | set(b)))

    scores = [jac(z[i], z[j]) for i, j in ((0, 1), (3, 4), (0, 3), (0, 4), (1, 3), (1, 4))]

    def rel(a):
        return next((t for t in a[:3] if t in ("الذي", "التي", "الذى")), "")

    relatives = [rel(a) for a in z]

    def same(a, b):
        return int(bool(relatives[a]) and relatives[a] == relatives[b])

    predicates = []
    for i, j in zip(places[:2], places[1:3]):
        s = " ".join(w[i:j])
        predicates.append(int("قل كل له " in s or "قل كل لله " in s))
    gaps = [b - a for a, b in zip(places, places[1:])]
    return (
        panel(x),
        x.key,
        mode,
        kind,
        x.refs(places),
        *gaps,
        int(gaps[2] > max(gaps[:2] + gaps[3:])),
        same(0, 1),
        same(3, 4),
        *predicates,
        *[round(q, 5) for q in scores],
        round(sum(scores[:2]) / 2 - sum(scores[2:]) / 4, 5),
    )


def firsts(path, rows):
    raw = next(r for k, m, r in inv.records(path, "BB00003") if k == "BB00003")
    groups = segment(inv.paragraphs(raw))
    recorded = list(
        csv.DictReader((HERE.parent / "names-modes-rhyme" / "sections.csv").open(encoding="utf-8"))
    )
    actual = [(u, s) for u in groups if u["eligible"] for s in u["sections"]]
    assert len(recorded) == len(actual)
    counts = Counter()
    for row, (u, s) in zip(recorded, actual):
        x = pack("BB00003", [(n, inv.normalize(t)) for n, t in s["paras"]])
        pos = s["position"]
        unit = u["marker"]
        assert (
            unit == int(row["unit"]) and pos == int(row["position"]) and len(x.w) == int(row["words"])
        )
        opened = bool(EXPOSED & {n for n, t in s["paras"]})
        status = "used" if opened else "other"
        for kind, ev in events(x.w[:400]).items():
            for n in WINDOWS:
                seq = [(i, k) for i, k in ev if i < n and (k != "3" or kind != "praise" or i + 1 < n)]
                sig = serial(seq)
                match = choose(seq, FIVE)
                h = sig[:5]
                perm = len(set(h)) == 5
                rows["section"].append(
                    (
                        unit,
                        pos,
                        row["first"],
                        status,
                        len(x.w),
                        kind,
                        n,
                        sig,
                        x.refs([i for i, k in seq]),
                        int(perm),
                        int(h == FIVE),
                        int(bool(match)),
                        x.refs(match),
                    )
                )
                if n == 300 and kind == "praise" and match:
                    rows["pairs"].append(
                        balanced(x, match, pos, "first" if h == FIVE else "subsequence")
                    )
                for order in ORDERS:
                    if not perm and not match and len(set(sig)) < 5:
                        break
                    for s0 in (status, "all"):
                        counts[s0, pos, kind, n, order, "first"] += int(h == order)
                        counts[s0, pos, kind, n, order, "sub"] += int(bool(choose(seq, order)))
    for status in ["all", "other"]:
        for pos in range(1, 5):
            for kind in ("praise", "realms", "negated"):
                for n in WINDOWS:
                    for order in ORDERS:
                        at = (status, pos, kind, n, order)
                        rows["order"].append((*at, counts[at + ("first",)], counts[at + ("sub",)]))


def outside(x, rows):
    if x.key == "BB00003":
        return
    for kind, ev in events(x.w).items():
        if len(ev) < 5:
            continue
        for order, p in contiguous(ev):
            if p[-1] - p[0] < 300:
                rows["windows"].append(
                    (
                        panel(x),
                        x.key,
                        kind,
                        "consecutive",
                        order,
                        x.refs(p),
                        p[-1] - p[0] + 1,
                        int(x.at[p[0]][0] == x.at[p[-1]][0]),
                    )
                )
        # The shortest span ending at each event is sufficient to count per-work presence.
        by = defaultdict(dict)
        for i, k in ev:
            for order in REQUESTED:
                d = order.index(k)
                if d == 0:
                    by[order][0] = [i]
                elif d - 1 in by[order]:
                    p = by[order][d - 1] + [i]
                    by[order][d] = p
                    if d == 4 and p[-1] - p[0] < 300:
                        rows["windows"].append(
                            (
                                panel(x),
                                x.key,
                                kind,
                                "gaps",
                                order,
                                x.refs(p),
                                p[-1] - p[0] + 1,
                                int(x.at[p[0]][0] == x.at[p[-1]][0]),
                            )
                        )
                        if kind == "praise" and order == FIVE:
                            rows["pairs"].append(balanced(x, p, "", "gaps"))


def main(path, school, official):
    rows = defaultdict(list)
    firsts(Path(path), rows)
    for x in chain(works(Path(path)), samples(Path(school)), brl(Path(official))):
        outside(x, rows)
    for k, file, fields in (
        (
            "section",
            "opening-five.csv",
            "unit mode start status words family limit anchors locations all5 first any refs",
        ),
        ("order", "five-orders.csv.gz", "status mode family limit order first any"),
        ("windows", "five-elsewhere.csv", "panel work family type order refs span same_p"),
        (
            "pairs",
            "outer-pairs.csv",
            "panel work mode kind refs gap1 gap2 gap3 gap4 centre_largest rel12 rel45 pred1 pred2 sim12 sim45 sim14 sim15 sim24 sim25 difference",
        ),
    ):
        write(file, fields, rows[k])
    res = {}
    for kind in ("praise", "realms", "negated"):
        counts = []
        for pos in range(1, 5):
            subset = [r for r in rows["section"] if r[1] == pos and r[5] == kind and r[6] == 300]
            totals = Counter(r[7][:5] for r in subset if r[9])
            counts.append(
                dict(
                    mode=pos,
                    n=len(subset),
                    all5=sum(totals.values()),
                    first=totals[FIVE],
                    other_first=sum(r[10] for r in subset if r[3] == "other"),
                    sub=sum(r[11] for r in subset),
                    sub_other=sum(r[11] for r in subset if r[3] == "other"),
                    next=sorted(totals.items(), key=lambda t: (-t[1], t[0]))[:6],
                )
            )
        ext = {}
        for author in ("BB", "BH", "SA", "SK", "BRL"):
            ext[author] = {}
            for ty in ("gaps", "consecutive"):
                obs = {
                    (r[1], r[4])
                    for r in rows["windows"]
                    if r[0] == author and r[2] == kind and r[3] == ty
                }
                ext[author][ty] = dict(Counter(o for k, o in obs))
        res[kind] = dict(openings=counts, elsewhere=ext)
    dump("opening-five.json", res)


if __name__ == "__main__":
    main(*sys.argv[1:])
