"""Before and after the two offices. Run --mask first for forecasts without the paired names."""

from collections import Counter, defaultdict
import sys
from names import inputs, panel, write, dump
from dal import WORDS, forms
from directions import cue

OFF = {k: ("M" if v == 2 else "A") for k, v in WORDS.items() if v in (2, 3)}
SHAPE = {w: v for v, t in (("A", "مثلث مثلثه مثلثة"), ("M", "مربع مربعه مربعة")) for w in forms(t)}
PERSON = {
    p + t + q: v
    for v, t in (("A", "علي"), ("M", "محمد"))
    for p in ("", "و", "ف", "ل", "ب", "وب", "ول")
    for q in ("", "ا")
}
PLAIN = {t + q: v for v, t in (("A", "علي"), ("M", "محمد")) for q in ("", "ا")}
SEEDS = {"BB00096", "BH00020"}


def paired(w, lookup):
    prev = None
    for i, s in enumerate(w):
        if s not in lookup:
            continue
        if prev is not None and i - prev <= 40 and lookup[w[prev]] != lookup[s]:
            yield prev, i, lookup[w[prev]] + lookup[s]
        prev = i


def names(w):
    for i, t in enumerate(w[:-1]):
        if t not in PERSON:
            continue
        x = PERSON[t]
        second = w[i + 1]
        if second in PLAIN and PLAIN[second] != x:
            yield i, i + 1, x + PLAIN[second], "adjacent"
        if second.startswith("و") and second[1:] in PLAIN and PLAIN[second[1:]] != x:
            yield i, i + 1, x + PLAIN[second[1:]], "and"
        if i + 2 >= len(w) or second not in ("و", "قبل", "بعد"):
            continue
        if w[i + 2] in PLAIN and (y := PLAIN[w[i + 2]]) != x:
            yield (
                i,
                i + 2,
                y + x if second == "بعد" else x + y,
                {"و": "and", "قبل": "before", "بعد": "after"}[second],
            )


def apart(a, b):
    if a[1] < b[0]:
        return b[0] - a[1]
    if b[1] < a[0]:
        return a[0] - b[1]
    return 0


def geometry(shapes, ref):
    return [s for s in shapes if apart(s, ref) <= 150]


def compare(it, mask):
    rows, arcs, near, links, plain = [], [], [], [], []
    base = defaultdict(Counter)
    for x in it:
        p = panel(x)
        w = x.w
        oo = list(paired(w, OFF))
        ss = list(paired(w, SHAPE))
        named = [] if mask else list(names(w))

        def loc(t):
            return x.refs(t[:2])

        def phrase(n):
            return " ".join(w[n[0] : n[1] + 1])

        def shape(ref, kind):
            key = []
            for s in geometry(ss, ref):
                near.append(
                    (
                        p,
                        x.key,
                        kind,
                        loc(ref),
                        ref[2],
                        loc(s),
                        s[2],
                        apart(s, ref),
                        int(ref[2] == s[2]),
                        w[s[0]],
                        w[s[1]],
                    )
                )
                key.append(s[2])
            return " ".join(key)

        for o in oo:
            i, k, z = o
            r = (p, x.key, loc(o), w[i], w[k], z, k - i, shape(o, "office"))
            rows.append(r)
            for t in range(i - 1, max(-1, i - 151), -1):
                y = cue(w[t]).replace("R", "")
                if y:
                    guess = {"D": "MA", "A": "AM"}.get(y, "")
                    arcs.append(
                        (*r, x.loc(t), w[t], i - t, y, guess, int(guess == z) if guess else "")
                    )
                    break
        if mask:
            continue
        base[p]["works"] += 1
        base[p]["offices"] += len(oo)
        for n in named:
            h, k, z, rel = n
            base[p][rel + "_" + z] += 1
            shape(n, "name_" + rel)
            if rel == "adjacent":
                for o in oo:
                    if apart(o, n) <= 150:
                        plain.append((p, x.key, loc(o), o[2], loc(n), phrase(n), z, apart(o, n)))
                continue
            for mode in ("next", "either"):
                # First assign an office its next/nearest name. If two point
                # to the same name, keep the closest office and score once.
                candidates = []
                for o in oo:
                    if apart(o, n) > 150 or (mode == "next" and h < o[1]):
                        continue
                    pool = [
                        m for m in named if m[3] != "adjacent" and (mode == "either" or m[0] > o[1])
                    ]
                    if min(pool, key=lambda t: (apart(o, t), t[0])) == n:
                        candidates.append(o)
                if not candidates:
                    continue
                o = min(candidates, key=lambda a: (apart(a, n), a[0]))
                gap = apart(o, n)
                links.append(
                    (
                        p,
                        x.key,
                        mode,
                        int(x.key in SEEDS),
                        loc(o),
                        w[o[0]],
                        w[o[1]],
                        o[2],
                        loc(n),
                        phrase(n),
                        rel,
                        z,
                        int(o[2] == z),
                        gap,
                        int(gap <= 40),
                        int(h > o[1]),
                    )
                )
    off = "panel id at word1 word2 forecast span nearby_shapes"
    write("office-orders.csv", off, rows)
    write("office-arcs.csv", off + " cue_at token distance direction prediction right", arcs)
    if mask:
        return
    write("office-shapes.csv", "panel id kind at actual shape_at shape gap right first last", near)
    write("office-adjacent.csv", "panel id office_at forecast name_at adjacent written gap", plain)
    write(
        "office-names.csv",
        "panel id mode example office_at first second forecast name_at names relation actual right gap close later",
        links,
    )
    summary = {}
    for p in base:
        spec = {}
        for mode in ("next", "either"):
            for limit in (40, 150):
                cases = [
                    r for r in links if r[0] == p and r[2] == mode and not r[3] and r[13] <= limit
                ]
                totals = Counter(r[11] for r in cases)
                by = Counter((r[1], r[11]) for r in cases)

                def loo(r):
                    d = {k: totals[k] - by[r[1], k] for k in ("MA", "AM")}
                    return int(max(d, key=d.get) == r[11]) if sum(d.values()) else 0

                spec[mode + str(limit)] = dict(
                    n=len(cases),
                    works=len({r[1] for r in cases}),
                    baseline=totals,
                    office=Counter(r[7] for r in cases),
                    hits=sum(r[12] for r in cases),
                    loo=sum(loo(r) for r in cases) if len({r[1] for r in cases}) > 1 else None,
                )
        summary[p] = dict(counts=base[p], scores=spec)
    dump("offices.json", summary)


if __name__ == "__main__":
    masked = sys.argv[1] == "--mask"
    compare(inputs(sys.argv[1 + int(masked) :]), masked)
