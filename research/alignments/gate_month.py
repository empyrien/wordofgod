"""Directed relations in two readings of the Báb's index. See gate-month-plan.md."""

from collections import defaultdict, Counter
from functools import lru_cache
from itertools import permutations
from math import comb
from pathlib import Path
import sys

from chart import SOURCE, BY_WORD, UNIQUE, TARGET, FIRST, NBR, point
from title_order import IGNORE, ROW
from materials import cache, family, holm, save, load

EXCLUDE = IGNORE | {
    family(k)
    for k in "BB00001 BB00003 BB00004 BB00005 BB00020 BB00032 BB00047 BB00213 BB00299 BB00352".split()
}
SEVEN = set(FIRST)
LONG = tuple(BY_WORD[w] for w in ROW[-11:])
OUT = Path(__file__).parent / "results/gate-month.json.gz"
MODES = ("month", "column", "sum", "address")


def mapping(data):
    months = {
        data[46 + 20 * i].split()[-1].removeprefix("ال"): i + 1 for i in range(19)
    }
    assert len(months) == 19
    m, d, records = {}, {}, []
    for u, g, n, title, noun, tail in SOURCE["chart"]:
        i = 19 * (u - 1) + g
        assert data[n].endswith(tail) and "قل الله " + title + " فوق" in data[n]
        if i not in UNIQUE:
            continue
        w = tail.split()[0]
        v = months.get(w, months.get(w.removesuffix("ا")))
        if v:
            m[i] = v
        if noun in months:
            d[i] = months[noun]
        if v or i in SEVEN or i in d:
            records.append((i, n, title, w, v, noun, d.get(i)))
    return months, m, d, records


def edges(m, d):
    def links(x):
        return {(a, b) for a in x for b in x if (x[b] - x[a]) % 19 == 1}

    mon = links(m)
    col = {(a, a + 19) for a in UNIQUE if a + 19 in UNIQUE}
    other = links({a: 25 - v if v in (12, 13) else v for a, v in m.items()})
    return dict(
        month=mon,
        column=col,
        linear={(a, b) for a, b in mon if m[a] != 19},
        reverse={(b, a) for a, b in mon},
        noun=links(d),
        standard=other,
        wide={(a, b) for a in UNIQUE for b in UNIQUE if b > a and (b - a) % 19 == 0},
        row={(a, a + 1) for a in UNIQUE if point(a)[1] < 19 and a + 1 in UNIQUE},
    )


def score(seq, ed, name):
    if name == "address":
        return sum(a < b for a, b in zip(seq, seq[1:]))
    if name == "sum":
        return score(seq, ed, "month") + score(seq, ed, "column")
    return sum((a, b) in ed[name] for a, b in zip(seq, seq[1:]))


def inserts(seq, k):
    rest = seq[:k] + seq[k + 1 :]
    return [rest[:j] + (seq[k],) + rest[j:] for j in range(len(seq))]


def winners(orders, ed, name):
    scores = [score(s, ed, name) for s in orders]
    best = max(scores)
    return best, [s for s, k in zip(orders, scores) if k == best]


def inspect(orders, ed, answer, modes):
    facts = {}
    for name in modes:
        best, ok = winners(orders, ed, name)
        facts[name] = dict(max=best, optimal=len(ok), hit=answer in ok, examples=ok[:6])
    return facts


def maincase(m, ed):
    tips = {i for i in TARGET if len(NBR[i].intersection(TARGET)) == 1}
    skeleton = tuple(i for i in LONG if i in TARGET and i != LONG[0])
    start, finish = (i for i in skeleton if i in tips)
    assert LONG[0] == LONG[-1] and skeleton == tuple(i for i in TARGET if i != LONG[0])
    order = list(permutations(TARGET))
    ends = [p for p in order if {p[0], p[-1]} == tips]
    directed = [p for p in ends if p[0] == start]
    insertion = inserts(TARGET, TARGET.index(LONG[0]))
    assert {p[:j] + p[j + 1 :] for j, p in enumerate(insertion)} == {skeleton}
    report = {}
    for k, o in dict(
        all=order,
        tips=ends,
        directed=directed,
        insert=insertion,
        seven=list(permutations(FIRST)),
    ).items():
        report[k] = dict(
            n=len(o),
            results=inspect(
                o, ed, FIRST if k == "seven" else TARGET, (*ed, "sum", "address")
            ),
        )
    report["pairs"] = {
        k: sorted((i, j) for i, j in v if {i, j} <= SEVEN) for k, v in ed.items()
    }
    report["insertion"] = [
        (s, {k: score(s, ed, k) for k in (*ed, "sum")}) for s in insertion
    ]
    report["cuts"] = {
        b: inspect(
            insertion,
            {"month": {(i, j) for i, j in ed["month"] if m[i] != b}},
            TARGET,
            ("month",),
        )
        for b in range(1, 20)
    }
    report["omissions"] = {
        a: {k: score(tuple(i for i in FIRST if i != a), ed, k) for k in (*ed, "sum")}
        for a in FIRST
    }
    report["long"] = {k: score(LONG, ed, k) for k in (*ed, "sum")}
    report["seven_scores"] = {k: score(FIRST, ed, k) for k in (*ed, "sum")}
    report["walks"] = [p for p in order if all(a in NBR[b] for a, b in zip(p, p[1:]))]
    top = tuple(i for i in TARGET if point(i)[0] == 1)
    row = tuple(sorted(top))
    cyclic = [p[j:] + p[:j] for p in (row, row[::-1]) for j in range(4)]
    report["sweep"] = dict(
        observed=top, linear=[row, row[::-1]], cyclic=cyclic, hit=top in cyclic
    )
    return report


def collect(path):
    data = {}
    pools = [defaultdict(list), defaultdict(list)]
    for k, n, t in cache(path):
        if k == "BB00016":
            data[n] = t
        if family(k) in EXCLUDE or "ال" not in t:
            continue
        w = t.split()
        for opt, pool in enumerate(pools):
            row, idx = [], []
            for j, s in enumerate([*w, ""]):
                if opt and s == "و":
                    continue
                if opt and s.startswith("وال"):
                    s = s[1:]
                if s in BY_WORD:
                    row.append(BY_WORD[s])
                    idx.append(j + 1)
                elif row:
                    if len(row) >= 3 - opt and len(row) == len(set(row)):
                        pool[tuple(row)].append((k, n, idx))
                    row, idx = [], []
    return data, pools


def vote(pairs):
    f, r, t = (
        sum((a, b) == p for a, b in pairs)
        for p in ((True, False), (False, True), (True, True))
    )
    n = f + r
    return dict(
        forward=f,
        reverse=r,
        ties=t,
        tail=sum(comb(n, i) for i in range(f, n + 1)) / 2**n,
    )


def full(seq, ed, mode):
    # Optimize over all permutations by final vertex, and count exact ties.
    @lru_cache(None)
    def best(head, rest):
        if not rest:
            return 0, 1
        scores = []
        for j in rest:
            after, n = best(j, rest - {j})
            scores.append((after + (score((head, j), ed, mode) if head else 0), n))
        optimum = max(v for v, _ in scores)
        return optimum, sum(n for v, n in scores if v == optimum)

    pts, n = best(None, frozenset(seq))
    return ("unique" if n == 1 else "tied") + (
        "-hit" if score(seq, ed, mode) == pts else "-miss"
    )


def apply(pool, ed, mask):
    pairs = {(i, j) for s in pool for i, j in zip(s, s[1:])}
    stats = {}
    for name, relation in ed.items():
        found = sorted(
            (a, b) for a, b in relation if (a, b) in pairs or (b, a) in pairs
        )
        stats[name] = dict(
            vote([(p in pairs, p[::-1] in pairs) for p in found]), pairs=found
        )
    stats["adjusted"] = holm({k: stats[k]["tail"] for k in MODES[:2]})
    detail = []
    for s in sorted(pool):
        if len(s) > 9 or not any((a, b) in mask for a in s for b in s):
            continue
        info = {}
        for mode in MODES:
            answers = []
            for j in range(len(s)):
                best, ties = winners(inserts(s, j), ed, mode)
                answers.append(ties[0].index(s[j]) + 1 if len(ties) == 1 else 0)
            info[mode] = answers
        detail.append((s, info))
    n = sum(len(s) for s in pool if len(s) <= 9)
    counts = {}
    for name in MODES:
        good, bad = 0, 0
        for s in pool:
            if len(s) > 9:
                continue
            for j in range(len(s)):
                best, ties = winners(inserts(s, j), ed, name)
                if len(ties) == 1:
                    good += int(ties[0] == s)
                    bad += int(ties[0] != s)
        counts[name] = [good, bad, n - good - bad]
    return dict(
        lists=len(pool),
        sites=sum(map(len, pool.values())),
        pairs=len(pairs),
        directions=stats,
        slots=n,
        insertions=counts,
        full={m: Counter(full(s, ed, m) for s in pool if len(s) <= 9) for m in MODES},
        detail=detail,
    )


def study(pool, ed):
    result = {}
    for mode in ("clean", "all", "no_pair"):
        use = {
            s: ls
            for s, ls in pool.items()
            if mode != "clean" or not SEVEN.intersection(s)
        }
        rel = {
            name: {p for p in a if mode != "no_pair" or not set(p) <= SEVEN}
            for name, a in ed.items()
        }
        mask = rel["month"] | rel["column"]
        rows = {}
        for author in ("BB", "BH", "both"):
            subsets = {
                s: [
                    e
                    for e in sites
                    if e[0].startswith(author if author != "both" else "B")
                ]
                for s, sites in use.items()
            }
            rows[author] = apply({s: ls for s, ls in subsets.items() if ls}, rel, mask)
        result[mode] = rows
    result["readings"] = [(s, pool[s]) for s in sorted(pool)]
    return result


def run(path):
    data, pools = collect(path)
    months, m, d, records = mapping(data)
    ed = edges(m, d)
    known = maincase(m, ed)
    assert winners(inserts((29, 28, 6), 1), ed, "month") == (1, [(29, 28, 6)])
    assert score((29, 6, 28), ed, "month") == 0
    return dict(
        exclude=sorted(EXCLUDE),
        months=months,
        records=records,
        known=known,
        strict=study(pools[0], ed),
        relaxed=study(pools[1], ed),
    )


if __name__ == "__main__":
    result = run(sys.argv[1])
    if "--save" in sys.argv:
        save(OUT, result)
    import json

    assert json.loads(json.dumps(result)) == load(OUT)
    print("Confirmed", OUT.name)
