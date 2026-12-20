"""Test the two survivors in context, with spelling and conditioning controls."""

from collections import Counter, defaultdict
from bisect import bisect_left
from pathlib import Path
from math import prod
import re
import sys
import csv
from names import write, dump, HERE
from sources import works
from directions import cue
from rectangle import ABC

BA = "بهاء"
HA = "هباء"
BRIEF = {"ب", "ه"}
SOUNDS = {"باء": "ب", "هاء": "ه", "با": "ب", "ها": "ه"}
PRESS = "تقديم|تاخير|تقد[مّ]|قدمت|قدموا|مقد[مّ]|يقدم|موخر|مؤخر|قبل|بعد|تاخر|تبد[يل]|بدل|مبدل|قلب|منقلب|عكس|معكوس|رجع|تغ[يي]ر|تغيير|قدّم|اول|اخر|انقلاب|تحويل|عود|تدوير|عروج|صعود|اتقدم|ردوا|گردان|واژگون|برعكس|بازگشت|بدل|تبدل|مقلوب"
EXTRA = re.compile(PRESS)
EXPLICIT = re.compile(
    "تقديم|تاخير|تقدم|مقدم|موخر|مؤخر|تاخر|نقدم|تبديل|بدل|انعكاس|معكوس|عكس|انقلاب|مقلوب|تدوير|برعكس|گردان|اخرنا|قدمنا|يقدم|قدموا|نبدل"
)
SIGNS = re.compile("^([وف]?)(?:ال|[بلك]ال|لل)?(باء|هاء|با|ها|ب|ه)$")
WIDE = re.compile("^[وف]?(?:ب|ل|ك)?(?:ال|ل)?(بهاء|هباء)(?:ا|ه|هم|ها|نا|كم|ك|ي|ات)?$")
SHORT = re.compile("^[وف]?(?:ب|ل|ك)?(?:ال|ل)?هبا$")
XY = re.compile("^([" + ABC + "])([" + ABC + "])اء$")
TARGETS = [12, 40, 150]


def plain(t):
    return t.removeprefix("ال")


def marks(x, i, j):
    a, b = sorted((i, j))
    prv = x.w[max(a - 40, 0) : a]
    between = x.w[a : b + 1]
    ext = x.w[max(0, a - 40) : b + 41]

    def few(z):
        return " ".join(t for t in z if EXTRA.search(t) or cue(t))

    return (few(prv), few(between), " ".join(t for t in ext if EXPLICIT.search(t)))


def nearest(z, i):
    if not z:
        return None
    j = bisect_left(z, i)
    return min(z[max(j - 1, 0) : j + 1], key=lambda t: abs(t - i))


def loc(x, i):
    return x.loc(i) if i is not None else ""


def multiply(p, q):
    out = Counter()
    for i, a in p.items():
        for j, b in q.items():
            out[i + j] += a * b
    return out


def cond(x, z, i):
    # Distances to a second word are measured to the next possible centre, not itself.
    pos = [k for k in range(len(x.w)) if x.w[k] not in (BA, "ال" + BA)]
    para = x.at[i][0]
    masks = [pos, [k for k in pos if x.at[k][0] == para], [k for k in pos if x.w[k].endswith("ء")]]
    for mask in masks:
        dis = [abs(k - nearest(z, k)) if z else 10**9 for k in mask]
        yield Counter(int(d <= 40) for d in dis)


def shifted(x, z, dust):
    if not z:
        return Counter({0: len(x.w)})
    # One common circular move of all the dust words inside each record.
    # Do not wrap the tested *distance*. A landing on a glory slot cannot count.
    free = bytearray(len(x.w))
    for j in z:
        a, b = max(0, j - 40), min(j + 41, len(x.w))
        free[a:b] = b"\1" * (b - a)
    for j in z:
        free[j] = 0
    return Counter(sum(free[(i + step) % len(free)] for i in dust) for step in range(len(free)))


def signs(x, letters, instant):
    named = []
    for i, t in enumerate(x.w):
        if m := SIGNS.fullmatch(t):
            token = m.group(2)
            c = SOUNDS.get(token, token)
            if token in BRIEF:
                kind = "glyph"
            elif token.endswith("ء"):
                kind = "letter"
            elif t.endswith("ال" + token) or i and x.w[i - 1].endswith("حرف"):
                kind = "short"
            else:
                continue
            named.append((i, c, kind))
    for a, (i, f, u) in enumerate(named):
        for j, t, v in named[a + 1 :]:
            if j - i > 40:
                break
            if t == f:
                continue
            names = sorted((u, v))
            ext = x.w[max(0, i - 40) : j + 41]
            letters.append(
                (
                    x.key,
                    x.loc(i),
                    x.loc(j),
                    f + t,
                    "-".join(names),
                    j - i,
                    int(x.at[i][0] == x.at[j][0]),
                    int(any(BA in w for w in ext)),
                    int(any(HA in w for w in ext)),
                    *marks(x, i, j),
                )
            )
    for i, t in enumerate(x.w):
        if HA in t or SHORT.match(t):
            ext = x.w[max(i - 40, 0) : i + 41]
            instant.append(
                (
                    x.key,
                    x.loc(i),
                    t,
                    int(HA in t),
                    int(any(BA in w for w in ext)),
                    int(any(SIGNS.fullmatch(w) for w in ext)),
                    " ".join(w for w in ext if EXPLICIT.search(w)),
                )
            )


def test(folder, extract=False):
    with (HERE / "paired-hamza.csv").open() as f:
        others = {
            r["stem"] for r in csv.DictReader(f) if r["terms"] == "article" and r["fits_both"] == "1"
        } - {BA}
    windows = []
    allpairs = []
    controls = []
    other = []
    letters = []
    instant = []
    tests = defaultdict(list)
    stat = defaultdict(Counter)
    baselines = defaultdict(Counter)
    for x in works(Path(folder)):
        if x.author not in ("BB", "BH"):
            continue
        a = x.author
        signs(x, letters, instant)
        occ = defaultdict(list)
        wide = defaultdict(list)
        for i, t in enumerate(x.w):
            k = plain(t)
            if k in others or XY.fullmatch(k):
                occ[k].append(i)
            if m := WIDE.fullmatch(t):
                wide[m.group(1)].append(i)
        for k, z in list(occ.items()):
            if not XY.fullmatch(k) or k[0] == k[1]:
                continue
            q = k[1] + k[0] + "اء"
            f = baselines[a, k, q]
            f["n"] += len(z)
            for i in z:
                if (j := nearest(occ.get(q, []), i)) is None:
                    continue
                d = abs(j - i)
                f["same_work"] += 1
                for cut in TARGETS:
                    f[cut] += int(d <= cut)
                if d <= 40:
                    controls.append((x.key, x.loc(i), x.loc(j), k, q, d))
        main = occ.get(BA, [])
        for k in sorted(others):
            for i in occ.get(k, []):
                j = nearest(main, i)
                other.append((x.key, x.loc(i), k, loc(x, j), abs(i - j) if j is not None else ""))
        for mode, d in (("strict", occ), ("broader", wide)):
            primary = d.get(BA, [])
            dust = d.get(HA, [])
            if not dust:
                continue
            f = stat[a, mode]
            f["works"] += 1
            if mode == "strict":
                tests[a, "rotate"].append(shifted(x, primary, dust))
            for i in dust:
                if mode == "strict":
                    for method, p in zip(("work", "paragraph", "final_hamza"), cond(x, primary, i)):
                        tests[a, method].append(p)
                j = nearest(primary, i)
                distance = abs(i - j) if j is not None else None
                same = [k for k in primary if x.at[k][0] == x.at[i][0]]
                f["tokens"] += 1
                f["same_p"] += bool(same)
                f["same_work"] += j is not None
                for cut in TARGETS:
                    f[str(cut)] += int(distance is not None and distance <= cut)
                nextword = x.w[i + 1] if i + 1 < len(x.w) else ""
                phrase = nextword if re.match("منثور|منبث|منتشر", nextword) else ""
                f["quran_like"] += bool(phrase)
                windows.append(
                    (
                        x.key,
                        x.loc(i),
                        mode,
                        x.w[i],
                        phrase,
                        loc(x, j),
                        distance if distance is not None else "",
                        len(same),
                        len(primary),
                    )
                )
                if extract:
                    print(mode, x.key, x.loc(i), distance, " ".join(x.w[max(i - 7, 0) : i + 8]))
                for k in primary:
                    if abs(i - k) <= 150 or k in same:
                        allpairs.append(
                            (
                                x.key,
                                x.loc(i),
                                mode,
                                x.loc(k),
                                abs(i - k),
                                int(k in same),
                                "dust" if i < k else "glory",
                                *marks(x, i, k),
                            )
                        )
    result = {}
    for (a, kind), dist in tests.items():
        num = stat[a, "strict"]["40"]
        total = Counter({0: 1})
        for p in dist:
            total = multiply(total, p)
        denom = prod(sum(p.values()) for p in dist)
        assert sum(total.values()) == denom and denom
        result[a + "_" + kind] = {
            "observed": num,
            "expected": sum(i * c for i, c in total.items()) / denom,
            "tail": sum(c for i, c in total.items() if i >= num) / denom,
        }
    words = [
        (a, k, q, r["n"], baselines[a, q, k]["n"], r["same_work"], *(r[c] for c in TARGETS))
        for (a, k, q), r in sorted(baselines.items())
        if (a, q, k) in baselines
    ]
    write(
        "dust.csv",
        "work dust scope form following_formula nearest_glory gap same_p all_glory",
        windows,
    )
    write("dust-pairs.csv", "work dust scope glory gap same_p first prior inside switches", allpairs)
    write("dust-all.csv", "work where form with_hamza glory letter switches", instant)
    write(
        "dust-letters.csv",
        "work start end order forms gap same_p glory dust prior inside switches",
        letters,
    )
    write("dust-alternatives.csv", "work where word glory gap", other)
    write("initial-swaps.csv", "panel word reverse n other same_work near12 near40 near150", words)
    write("close-swaps.csv", "work at paired form reverse gap", controls)
    dump("dust.json", {"summary": {a + "_" + m: v for (a, m), v in stat.items()}, "controls": result})


if __name__ == "__main__":
    test(*sys.argv[1:])
