"""Nineteen-letter predictions. See nineteen-openings-plan.md.
Tabulate placements within paragraphs. For distances find the first
following conventional pair in the work, including across paragraphs.
"""

from collections import defaultdict, Counter
from itertools import groupby
import random, sys
import numpy as np
from verbs import rows
from number_lookup import write
from measure_random import SEED, TRIALS

B = ("بسم", "الله")
TAIL = ("الرحمن", "الرحيم")
NAMES = ("الامنع", "الاقدس")
COMMON = {TAIL, NAMES, NAMES[::-1]}
SEEN = {"BH03070", "BH07506", "BH03395", "BH07515"}
CUES = {
    "bism": B,
    "huwa": ("هو",),
    "huwa_allah": ("هو", "الله"),
    "innaka": ("انك", "انت"),
    "innahu": ("انه", "هو"),
}
CENTERS = [19, 38, 46, 57, 76, 95, 100, 114]
SAMPLE = ["BH", "BB", "AB", "IT"]


def extract(paths):
    out = defaultdict(list)
    leads = defaultdict(Counter)
    offsets = defaultdict(list)
    for k, group in groupby(rows(*paths), key=lambda r: r[1]):
        first = True
        prefix = 0
        pending = []
        g = k[:2]
        last = ""
        for _, _, n, w in group:
            if not w:
                continue
            if first:
                leads[g]["works"] += 1
            for i, t in enumerate(w):
                if pending and t == TAIL[0] and w[i : i + 2] == TAIL:
                    for row in pending:
                        row["to_start"] = prefix - row["base"]
                        row["to_end"] = row["to_start"] + 12
                        row["end_paragraph"] = n
                    pending = []
                if t in ("بسم", "هو", "انك", "انه"):
                    for name, cue in CUES.items():
                        if w[i : i + len(cue)] != cue:
                            continue
                        j = i + len(cue)
                        layer = "first" if first and i == 0 else "later" if i == 0 else "inside"
                        if name == "bism":
                            leads[g][layer] += 1
                            if w[j : j + 2] != TAIL:
                                z = dict(
                                    loc=[k, n, i + 1],
                                    base=prefix,
                                    position=layer,
                                    head=w[j : j + 2],
                                )
                                pending.append(z)
                                offsets[g].append(z)
                            else:
                                leads[g][layer + "_usual"] += 1
                        a = w[j : j + 2]
                        if len(a) < 2 or not all(
                            v.startswith("ال") and 4 <= len(v) <= 13 for v in a
                        ):
                            continue
                        clear = j + 2 == len(w) or not w[j + 2].startswith("ال")
                        out[g, name].append(
                            (
                                k,
                                n,
                                i + 1,
                                layer,
                                clear,
                                i == 0 and j + 2 == len(w),
                                a,
                                last if i == 0 else w[i - 1],
                            )
                        )
                prefix += len(t)
                last = t
            first = False
    return out, leads, offsets


def primary(cases, filtering=True, mode="first", clean=True):
    return [
        r
        for r in cases
        if (
            mode == "all"
            or r[3] == mode
            or mode == "alone"
            and r[5]
            or mode == "other"
            and r[3] != "first"
        )
        and (r[4] or not clean)
        and (not filtering or r[0] not in SEEN and r[6] not in COMMON)
    ]


def shape(pairs):
    return dict(
        n=len(pairs),
        first=len({a for a, b in pairs}),
        second=len({b for a, b in pairs}),
        first_lengths=Counter(len(a) for a, b in pairs),
        second_lengths=Counter(len(b) for a, b in pairs),
        totals=Counter(len(a) + len(b) for a, b in pairs),
        equal=sum(len(a) == len(b) for a, b in pairs),
        same_word=sum(a == b for a, b in pairs),
        last=sum(a[-1] == b[-1] for a, b in pairs),
        close=sum(near(a, b) for a, b in pairs),
        non6=sum(len(a) != 6 for a, b in pairs),
        non6hit=sum(len(a) != 6 and len(a) + len(b) == 12 for a, b in pairs),
    )


def near(a, b):
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(u != v for u, v in zip(a, b)) <= 1
    if len(a) > len(b):
        a, b = b, a
    return any(a == b[:i] + b[i + 1 :] for i in range(len(b)))


def describe(r):
    p = [x[6] for x in r]
    return dict(works=len({x[0] for x in r}), all=shape(p), unique=shape(sorted(set(p))))


def frequency(r):
    q = defaultdict(list)
    for k, n, i, layer, _, alone, a, _ in r:
        q[a].append([k, n, i, alone])
    return [
        dict(words=a, n=len(b), first=b[0], examples=b[1:4])
        for a, b in sorted(q.items(), key=lambda v: (-len(v[1]), v[0]))
    ]


def nullentry(n, mu, h, used):
    return dict(
        n=int(n),
        mean=round(float(mu), 7),
        at_least=int(h),
        draws=int(used),
        upper=(int(h) + 1) / (int(used) + 1),
    )


def null(pairs, budget=TRIALS):
    if not pairs:
        return {}
    # Under this null every second-slot label is equally available at every
    # position. Distinct observed pairs weight each listed pair once.
    n = len(pairs)
    a = np.array([len(x) for x, _ in pairs], dtype=np.int16)
    b = np.array([len(y) for _, y in pairs], dtype=np.int16)
    rng = np.random.default_rng(SEED)
    high = Counter()
    targets = [(v, f) for v in range(10, 15) for f in (False, True)]
    obs = {(v, f): int(np.sum((a + b == v) & ((a != 6) if f else True))) for v, f in targets}
    # Exact expected values from the margins
    mx = Counter(map(int, b))
    e = {(v, f): sum(mx[v - int(t)] for t in a if not f or t != 6) / n for v, f in targets}
    for i in range(0, budget, max(1, min(8192, 1000000 // n))):
        size = min(budget - i, max(1, min(8192, 1000000 // n)))
        y = rng.permuted(np.broadcast_to(b, (size, n)), axis=1)
        s = a + y
        for v, f in targets:
            z = s == v
            if f:
                z &= a != 6
            high[v, f] += int((z.sum(1) >= obs[v, f]).sum())
    return {
        str(v) + (".non6" if f else ""): nullentry(obs[v, f], e[v, f], high[v, f], budget)
        for v, f in targets
    }


def without_replacement(pairs, steps=20000):
    # Reversible switch chain on ordered pairs. Self-loops retained.
    if len(pairs) < 2:
        return {}
    rng = random.Random(SEED)
    m = len(pairs)
    live = list(pairs)
    used = set(live)

    def cost(x):
        return int(len(x[0]) + len(x[1]) == 12), int(
            len(x[0]) != 6 and len(x[0]) + len(x[1]) == 12
        )

    assert len(used) == m
    val = [sum(cost(p)[i] for p in pairs) for i in range(2)]
    observed = list(val)
    accepted = 0
    hist = [Counter(), Counter()]
    burn = max(1000, 50 * m)
    gap = max(2, min(m, 32))
    for tick in range(burn + steps * gap):
        i = rng.randrange(m)
        j = rng.randrange(m)
        a, b = live[i]
        c, d = live[j]
        if a != c and b != d and (a, d) not in used and (c, b) not in used:
            for s, x, y in [(-1, a, b), (-1, c, d), (1, a, d), (1, c, b)]:
                if s < 0:
                    used.remove((x, y))
                else:
                    used.add((x, y))
                v = cost((x, y))
                for f in (0, 1):
                    val[f] += s * v[f]
            live[i] = (a, d)
            live[j] = (c, b)
            accepted += 1
        if tick >= burn and (tick - burn) % gap == 0:
            for f in (0, 1):
                hist[f][val[f]] += 1
    assert len(used) == m and set(live) == used
    return dict(starts=observed, accepted=accepted, iterations=burn + steps * gap, hist=hist)


def same_first(x, y):
    # One fixed comparison per first-slot spelling. Average the probability
    # of a 12 across first-slot-identical candidates from the other frame.
    by = defaultdict(set)
    for a, b in y:
        by[a].add(b)
    share = [(a, b) for a, b in x if a in by]
    return dict(
        matched=len(share),
        actual=sum(len(a) + len(b) == 12 for a, b in share),
        expected=round(
            sum(sum(len(a) + len(u) == 12 for u in by[a]) / len(by[a]) for a, b in share), 6
        ),
        non6=sum(len(a) != 6 for a, b in share),
        non6hit=sum(len(a) != 6 and len(a) + len(b) == 12 for a, b in share),
    )


def choose(a, local, pool, n):
    for source in (local, pool):
        options = [b for b, v in source.items() if v and (n is None or len(b) == n)]
        if options:
            return min(options, key=lambda b: (-source[b], b))
    return None


def accuracy(cases, omit_pair=False, detailed=False):
    rel = defaultdict(Counter)
    pool = Counter()
    # Only one record per first paragraph and work.
    assert len(cases) == len(set(r[0] for r in cases))
    for r in cases:
        a, b = r[6]
        rel[a][b] += 1
        pool[b] += 1
    stats = defaultdict(Counter)
    differences = []
    for r in cases:
        a, b = r[6]
        drop = rel[a][b] if omit_pair else 1
        rel[a][b] -= drop
        pool[b] -= drop
        c = {
            h: choose(a, rel[a], pool, w)
            for h, w in [("word", None), ("total", 12 - len(a)), ("equal", len(a))]
        }
        rel[a][b] += drop
        pool[b] += drop
        groups = ["all"]
        if len(a) != 6:
            groups.append("non6")
        if all(c.values()):
            groups.append("common")
        if c["total"] != c["word"] and c["total"] and c["word"]:
            groups.append("disagree_word")
        if c["total"] != c["equal"] and c["total"] and c["equal"]:
            groups.append("disagree_equal")
        for group in groups:
            cnt = stats[group]
            cnt["n"] += 1
            for h, y in c.items():
                cnt[h + ".called"] += int(y is not None)
                cnt[h + ".correct"] += int(y == b)
        if detailed and len(set(c.values())) > 1:
            differences.append(dict(loc=r[:3], observed=[a, b], calls=c))
    return dict(scores=stats, disagreements=differences)


def distances(data):
    def hist(rows, term):
        h = Counter(r[term] for r in rows if term in r)
        return dict(
            n=len(rows),
            found=sum(h.values()),
            windows={c: [h[t] for t in range(c - 5, c + 6)] for c in CENTERS},
        )

    out = {}
    for mode in ("first", "later", "inside", "all"):
        r = [row for row in data if row["position"] == mode or mode == "all"]
        out[mode] = {t: hist(r, t) for t in ("to_start", "to_end")}
    out["references"] = [
        {k: v for k, v in row.items() if k != "base"}
        for row in data
        if row.get("to_start", 1000) <= 119
    ]
    return out


def run(paths):
    all_rows, leads, offsets = extract(paths)
    out = {}
    for g in SAMPLE:
        cases = all_rows[g, "bism"]
        main = primary(cases)
        unfiltered = primary(cases, False)
        distinct = sorted(set(r[6] for r in main))
        other = {}
        for cue in CUES:
            if cue == "bism":
                continue
            for mode in ("first", "other"):
                c = primary(all_rows[g, cue], True, mode)
                p = sorted(set(r[6] for r in c))
                other[cue + "." + mode] = dict(
                    basic=describe(c),
                    same_initial=same_first(distinct, p),
                    tests=null(p, 9999) if len(p) <= 3000 else null(p, 999),
                )
        out[g] = dict(
            beginnings=leads[g],
            distribution={
                mode: dict(
                    clean=describe(primary(cases, True, mode)),
                    usual_kept=describe(primary(cases, False, mode)),
                    all=describe(primary(cases, False, mode, False)),
                )
                for mode in ("first", "later", "inside", "alone", "all")
            },
            main=frequency(main),
            all_pairs=frequency(unfiltered),
            near_starts=frequency(
                [
                    r
                    for r in cases
                    if r[3] == "later"
                    and r[1] <= 3
                    and r[4]
                    and r[6] not in COMMON
                    and r[0] not in SEEN
                ]
            ),
            sensitivity={
                mode: null(sorted(set(r[6] for r in primary(cases, True, mode))), 9999)
                for mode in ("later", "alone", "inside")
            },
            pairs=null(distinct),
            no_repeat_switch=without_replacement(distinct) if g in ("BH", "BB") else {},
            cross_validation={
                h + (".no_pair" if b else ""): accuracy(c, b, g in ("BB", "BH") and h == "main")
                for h, c in [("main", main), ("usual_kept", unfiltered)]
                for b in [False, True]
            },
            controls=other,
            first_pair=distances(offsets[g]),
        )
        print(
            g, len(main), len(distinct), out[g]["pairs"].get("12"), out[g]["pairs"].get("12.non6")
        )
    return out


if __name__ == "__main__":
    write(run(sys.argv[1:4]), sys.argv[4])
