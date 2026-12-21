"""Calendar order, the words attached to it, and the six titles in a second list."""

from collections import Counter, defaultdict
from itertools import permutations, product
import sys
import json
from pathlib import Path

from cycle_four import parse, groups
from gate_month import mapping, edges, inspect, LONG
from chart import WORD, TARGET, NBR, VALUE, BY_WORD, components
from materials import save, load, cache, family
from repeat_titles import all_connected, match

OUT = Path(__file__).parent / "results/month-stride.json.gz"
EXPECTED = tuple(
    "الابهي الاجل الاجمل الاعظم الانور الارحم الاقرب الاكمل الاكبر الامن الامنع الاعلم الاقدر الارضي الاحبب الاشرف الاملك الادوم الاعلي".split()
)
SIX = tuple("ال" + WORD[i] for i in TARGET)
MONTHS = "بهاء جلال جمال عظمة نور رحمة كلمات كمال اسماء عزة مشيئة علم قدرة قول مسائل شرف سلطان ملك علاء".split()
NOUN = {v: j for j, t in enumerate(MONTHS + ["منن"], 1) for v in (t, "ال" + t, t + "ك")}
SUFFIX = {t[:-1] + "ئك": i for i, t in enumerate(MONTHS, 1) if t.endswith("اء")}
JOIN = {t[:-1] + "تك": i for i, t in enumerate(MONTHS, 1) if t.endswith("ة")}
EXT = {**NOUN, **SUFFIX, **JOIN}
VIA = {p + t: j for p in ("", "ب") for t, j in EXT.items()}
TITLE = {t: i for i, t in enumerate(EXPECTED, 1)}
KEEP = {20: 29, 10: 8, 2: 7, 3: 9, 19: 28, 1: 6}
C4 = (1, 2, 3, 19)
INDEX = {s: w for w, s in BY_WORD.items()}


def spans(places, amount):
    # Every equal-spacing fit of the four names to slots 1, 2, 3, 19.
    ref = [places[j] for j in C4]
    if any(not a for a in ref):
        return
    for p in product(*ref):
        a, b, c, d = sorted(p)
        step = b - a
        if step == c - b and d == a + 18 * step:
            assert len(set(p)) == 4 and d < amount
            yield a, step, tuple(sorted(C4, key=lambda i: p[C4.index(i)]))


def stretch(loc):
    for a, b in product(loc[SIX[0]], loc[SIX[1]]):
        if b > a and all(a + j * (b - a) in loc[w] for j, w in enumerate(SIX)):
            yield a + 1, b - a


def six_order(w):
    loc = {s: [] for s in SIX}
    for i, t in enumerate(w):
        if t in loc:
            loc[t].append(i)
    if not all(loc.values()):
        return
    first = sorted(loc, key=lambda x: loc[x][0])
    last = {}
    best = len(w)
    for i, t in enumerate(w):
        if t in loc:
            last[t] = i
        if len(last) == 6:
            best = min(best, i - min(last.values()) + 1)
    return dict(
        shortest=best,
        first=[BY_WORD[v] for v in first],
        positions={v: [i + 1 for i in arr] for v, arr in loc.items()},
        steps=list(stretch(loc)),
    )


def response(w):
    loc = defaultdict(list)
    for i, t in enumerate(w):
        k = VIA.get(t)
        if k:
            loc[k].append(i)
    out = []
    for j, z in KEEP.items():
        p = loc[j]
        out.append(
            [
                j,
                [i + 1 for i in p],
                [w[i + 1] if i + 1 < len(w) else "" for i in p],
                any(i + 1 < len(w) and w[i + 1] == INDEX[z] for i in p),
            ]
        )
    return out


def readout(w):
    row = [w[i - 1] for i in range(12, 121, 6)]

    def total(a, b):
        return sum(x == y for x, y in zip(a, b))

    compare = {
        f"{i}": dict(
            literal=[NOUN.get(t) for t in w[11 - i : 120 - i : 6]],
            suffix=[EXT.get(t) for t in w[11 - i : 120 - i : 6]],
        )
        for i in range(1, 6)
    }
    return dict(
        row=row,
        match=[i + 1 for i, (t, x) in enumerate(zip(row, EXPECTED)) if t == x],
        interior=total(row[3:18], EXPECTED[3:18]),
        nouns=compare,
        pairs=[(i + 1, w[10 + i * 6], w[11 + i * 6]) for i in range(23)],
    )


def selection(w):
    seq = tuple(BY_WORD[t] for t in w if t in BY_WORD)
    solutions = []
    sizes = Counter()
    for s in all_connected(seq):
        sizes[len(s)] += 1
        z = match(s, VALUE)
        if z:
            solutions.append((s, z))
    overlaps = {}
    for alt in ("الاقدر", "الانور", "الاطهر"):
        t = tuple(BY_WORD[alt] if j == 16 else j for j in LONG)
        new = sorted(set(seq) & set(t))
        overlaps[alt] = [new, components(new)]
    return dict(
        seq=seq,
        groups=components(seq),
        enumerated=sizes,
        solutions=solutions,
        overlaps=overlaps,
    )


def route(data, src):
    months, m, d, rows = mapping(data)
    fixed = edges(m, d)
    assert set(m).intersection(TARGET) == {6, 7, 9, 28}
    slots = {BY_WORD[t]: j + 1 for j, t in enumerate(src[11:126:6]) if t in SIX}
    assert slots == {z: j for j, z in KEEP.items()}
    ordered = tuple(sorted(slots, key=slots.get))
    cycle = {i: j for i, j in slots.items() if j < 20}
    models = {"ending": fixed, "explicit": edges(cycle, d)}
    models["extension"] = {
        **models["explicit"],
        "month": {(a, b) for a in slots for b in slots if slots[b] == slots[a] + 1},
    }
    tips = {j for j in TARGET if len(NBR[j] & set(TARGET)) == 1}
    assert tips == {ordered[0], ordered[-1]}
    orders = list(permutations(TARGET))
    either = [s for s in orders if {s[0], s[-1]} == tips]
    first = [s for s in either if s[0] == ordered[0]]
    last = [s for s in either if s[0] == ordered[-1]]
    return dict(
        positions=slots,
        forward=ordered,
        backward=ordered[::-1],
        trials={
            name: {
                mode: inspect(p, e, TARGET, ("column", "month", "sum"))
                for mode, p in dict(
                    all=orders, tips=either, ascending=first, descending=last
                ).items()
            }
            for name, e in models.items()
        },
    )


def step_runs(w, m):
    for i, s in enumerate(m):
        if not s or s > 19:
            continue
        if i >= 6 and m[i - 6] == (s - 2) % 19 + 1:
            continue
        j = i + 6
        while j < len(w) and m[j] == 1 + m[j - 6] % 19:
            j += 6
        if j - i >= 18 or (s == 19 and j - i == 12) or (j - i == 12 and m[i + 6] == 1):
            yield i + 1, m[i:j:6]


def follows(w, vocabulary=VIA):
    seen = [
        (i, vocabulary[t])
        for i, t in enumerate(w)
        if t in vocabulary and vocabulary[t] <= 19
    ]
    for j, (p, z) in enumerate(seen):
        if z != 19:
            continue
        i = j
        while i > 0 and seen[i - 1][1] == seen[i][1] - 1:
            i -= 1
        if j - i < 2:
            continue
        run = seen[i : j + 1]
        near = w[p + 1 : p + 7]
        direct = []
        prefixed = []
        for q, r in run:
            if r not in KEEP or q + 1 == len(w):
                continue
            if w[q + 1] == INDEX[KEEP[r]]:
                direct.append(r)
            if w[q + 1].removeprefix("ب") == INDEX[KEEP[r]]:
                prefixed.append(r)
        yield dict(
            start=run[0][1],
            positions=[r + 1 for r, s in run],
            after=near[:2],
            gifts=[j + 1 for j, t in enumerate(near) if vocabulary.get(t) == 20],
            raised=[j + 1 for j, t in enumerate(near) if t == "الارفع"],
            direct=direct,
            prefixed=prefixed,
        )


def run(path):
    data = {}
    skip = set(load(OUT.with_name("cycle-four.json.gz"))["excluded"])
    out = defaultdict(list)
    from cycle_four import K

    nouns = K | {s: i for s, i in SUFFIX.items() if i in C4}
    for k, n, t in cache(path):
        if k == "BB00016":
            data[n] = t
        line = list(parse(n, t))
        w = [z[0] or "و" for z in line]
        if k == "BB00011" and n == 302:
            src = w
        if k == "BB00411" and n == 7:
            assert tuple(w[2:21]) == EXPECTED
        if k == "BB00096" and n == 12:
            other = response(w)
        if all(s in t for s in SIX):
            check = six_order(w)
            if check:
                out["six"].append([k, n, check])
        if "جلال" in t or "بهاء" in t or "بهائ" in t or "جمال" in t:
            for r in groups(line, nouns):
                out["paired"].append([k, n, family(k) in skip, *r])
        for r in follows(w):
            out["reaches"].append([k, n, r])
        for name, tbl in (("title", TITLE), ("noun", EXT)):
            v = [tbl.get(t) for t in w]
            if not any(v):
                continue
            loc = defaultdict(list)
            for i, z in enumerate(v):
                if z and z <= 19:
                    loc[z].append(i)
            for a, step, order in spans(loc, len(w)):
                row = v[a : a + 19 * step : step]
                obs = w[a : a + 19 * step : step]
                out[name + "-spacing"].append(
                    (
                        k,
                        n,
                        a + 1,
                        step,
                        order,
                        row,
                        sum(x == j for j, x in enumerate(row, 1) if 4 <= j <= 18),
                        [
                            i + 1
                            for i, (q, p) in enumerate(zip(obs, EXPECTED))
                            if p == q
                        ],
                    )
                )
            for r in step_runs(w, v):
                out[name + "-runs"].append((k, n, *r))
    out["forecast"] = readout(src)
    out["second"] = other
    out["routes"] = route(data, src)
    out["selection"] = {
        str(size): selection(src[11 : 6 + 6 * size : 6]) for size in (19, 20, 23)
    }
    out["selection"]["whole"] = selection(src)
    assert out["routes"]["positions"][29] == 20
    assert any(
        k == "BB00011" and n == 302 and a == 11 and h == 6
        for k, n, a, h, *rest in out["noun-spacing"]
    )
    return out


if __name__ == "__main__":
    data = run(sys.argv[1])
    if "--save" in sys.argv:
        save(OUT, data)
    assert json.loads(json.dumps(data)) == load(OUT)
    print("Confirmed", OUT.name)
