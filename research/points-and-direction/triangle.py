"""Compare labelled positions, 170 and 510, and the distinct 90+170 comparison.

No prefix stripping other than the convention in nine.stem for the sums.
The lexical scan independently allows an initial conjunction.
"""

from collections import Counter, defaultdict
from itertools import chain
from bisect import bisect_left, bisect_right
import re
import sys

from nine import author, weight, stem
from ladder import HIGH, LOW
from copies import reference
from school import samples
from voice import all_works
from forecast import brl
from sources import save, table
from staff import flags


def index(names, prefixes=("", "و", "ف"), articles=("", "ال")):
    return {p + a + n: n for p in prefixes for a in articles for n in names.split()}


PAIRS = index("ملك قدوس مكر بهي مستغفر يقين عصي نقي تقي موسي موسا")
TRIPLE = index("قدوس عصي يقين نقي تقي موسي موسا")
RANK = {
    p + a + t: k
    for k, group in enumerate(
        [
            "اول ابتدا ابتداي بدء بدايه بداية نخست نخستين آغاز اغاز",
            "وسط اوسط ميان ميانه وسطاي منتصف اثنا اثناء",
            "اخر خاتمه نهاية نهايه انجام پايان واپسين سرانجام اخير",
        ],
        1,
    )
    for t in group.split()
    for p in ("", "و", "ف")
    for a in ("", "ال")
}
PREP = set("في وفي ففي در ودر فدر".split())
DIRECT = index("اول وسط اخر")
MATCH = re.compile(
    r"اعداد|عدد|مساو|مطابق|عدة|عده|ابجد|هندس|حساب|نقط|جمع|يساوي|تقابل|مقابل|مدار|فلك|دائر|رقم|ارقام|دلال[هة]|يعادل|برابر"
)
ROOT = re.compile(r"مكر(?![مه])|ماكر|مكرو|يمكر|مكرت|مكرنا")
NUM = {90, 160, 170, 260, 510}
ONLY = re.compile(
    r"^(?:و|ف)?(?:ال)?(?:اسم|تثليث|ثلاث|ثلث|ثلثه|ثلثة|ثلاثه|ثلاثة|مثلث|تضعيف|ضرب|اسماء|ثلاثا|كلمة|كلمه)$"
)


def within(a, i, n):
    return a[bisect_left(a, i - n) : bisect_right(a, i + n)]


def terms(x, places):
    return " ".join(x.w[p] for p in places)


def orders(x, places, seq, mode, rows):
    w = x.w
    for i, p in enumerate(places):
        for j in range(i + 1, len(places) - 1):
            q = places[j]
            if q - p > 250:
                break
            if seq[i] == seq[j]:
                continue
            for k in range(j + 1, len(places)):
                r = places[k]
                if r - p > 250:
                    break
                if seq[k] in [seq[i], seq[j]]:
                    continue
                tri = (p, q, r)
                which = "".join(seq[z] for z in [i, j, k])
                if mode == "direct" and k > i + 2:
                    continue
                left = [w[u - 1] if u > 0 else "-" for u in tri]
                obj = [w[u + 1] if u + 1 < len(w) else "-" for u in tri]
                common = obj[0] if len(set(obj)) == 1 else ""
                name = [
                    w[t - 2] if t >= 2 and w[t - 1] in PREP else left[jj] for jj, t in enumerate(tri)
                ]
                before = w[max(0, p - 50) : p]
                up, down = (" ".join(t for t in before if test.search(t)) for test in (HIGH, LOW))
                rows["ranks"].append(
                    [
                        x.key,
                        mode,
                        which,
                        x.refs(tri),
                        terms(x, tri),
                        r - p,
                        " ".join(left),
                        " ".join(obj),
                        common,
                        " ".join(name),
                        up,
                        down,
                        int(
                            0
                            if up and down or not up and not down
                            else (which == ("321" if up else "123"))
                        ),
                    ]
                )


def ranks(x, positions, rows):
    w = x.w
    for mode in ("ar", "both", "direct"):
        f = [
            p
            for p in positions
            if mode == "direct"
            or (
                p
                and w[p - 1] in PREP
                and (mode == "both" or (w[p] in DIRECT and w[p - 1].endswith("في")))
            )
        ]
        orders(x, f, [str(RANK[w[p]]) for p in f], mode, rows)


def labels(x, ev, all_events, rows):
    # Named three-slot runs and the independent Quddus/yaqin pair.
    w = x.w
    for j, p in enumerate(ev):
        if PAIRS[w[p]] in {"قدوس", "يقين", "نقي"}:
            for q in ev[j + 1 : j + 102]:
                if q - p > 100:
                    break
                if {PAIRS[w[p]], PAIRS[w[q]]} not in (
                    {"قدوس", "يقين"},
                    {"قدوس", "نقي"},
                    {"نقي", "يقين"},
                ):
                    continue
                rows["labels"].append(
                    [x.key, "pair", x.refs([p, q]), terms(x, [p, q]), q - p, *flags(w, p, q, 40)]
                )
        for n in (3, 4):
            v = ev[j : j + n]
            if len(v) != n or v[-1] - p > 100:
                continue
            if len({PAIRS[w[t]] for t in v}) < 2:
                continue
            rows["labels"].append(
                [x.key, str(n), x.refs(v), terms(x, v), v[-1] - p, *flags(w, p, v[-1], 40)]
            )
    for j, p in enumerate(all_events):
        v = all_events[j : j + 3]
        if len(v) < 3 or v[-1] - p > 250:
            continue
        bare = [PAIRS[w[t]] for t in v]
        if not {"بهي", "مستغفر"}.issubset(bare):
            continue
        if any(u in bare for u in TRIPLE.values()):
            rows["path"].append([x.key, x.refs(v), terms(x, v), v[-1] - p, *flags(w, p, v[-1], 40)])


def sums(x, panel, values, events, roots, pairs, totals, rows, stats):
    w = x.w
    data = stats[panel]
    tight = [i for i in roots if PAIRS.get(w[i]) == "مكر"]
    be = [i for i in events if PAIRS[w[i]] == "بهي"]
    for i in pairs:
        ab = PAIRS[w[i]] == "ملك"
        direction = "KQ" if ab else "QK"
        data[direction] += 1
        data["sequence " + w[i] + " " + w[i + 1]] += 1
        for key, places in (("strict", tight), ("broad", roots), ("sum", totals), ("B", be)):
            hits = within(places, i, 250)
            if i + 251 in within(places, i + 1, 250):
                hits.append(i + 251)
            hits = [j for j in hits if j not in (i, i + 1)]
            if not hits and key != "strict":
                continue
            for j in hits or [None]:
                lo, hi = (min(i, j), max(i + 1, j)) if j is not None else (i, i + 1)
                indicators = [y for y in range(lo + 1, hi) if MATCH.search(w[y])]
                adjacent = [
                    y for y in range(max(0, lo - 20), min(len(w), hi + 21)) if MATCH.search(w[y])
                ]
                rows["pair"].append(
                    [
                        x.key,
                        direction,
                        x.loc(i),
                        w[i],
                        w[i + 1],
                        values[i] + values[i + 1],
                        key,
                        "" if j is None else x.loc(j),
                        "" if j is None else w[j],
                        "" if j is None else min(abs(j - i), abs(j - i - 1)),
                        terms(x, indicators),
                        terms(x, adjacent),
                    ]
                )
    for z in roots:
        for mode in ("root", "word") if z in tight else ("root",):
            data[mode] += 1
            seen = set()
            for j in range(max(0, z - 20), min(z + 20, len(w) - 1)):
                if z in (j, j + 1) or min(values[j], values[j + 1]) < 1:
                    continue
                a, b = values[j], values[j + 1]
                if not 250 <= a + b <= 270:
                    continue
                data[f"{mode}_{a + b}_pairs"] += 1
                seen.add(a + b)
                if a + b != 260:
                    continue
                lo, hi = min(j, z), max(z, j + 1)
                mark = [y for y in range(lo + 1, hi) if MATCH.search(w[y])]
                rows["totals"].append(
                    [
                        x.key,
                        mode,
                        x.loc(z),
                        w[z],
                        x.loc(j),
                        j - z,
                        w[j],
                        w[j + 1],
                        a,
                        b,
                        terms(x, mark),
                    ]
                )
            for n in seen:
                data[f"{mode}_{n}_loci"] += 1


def scan(x, stats, rows, forms, groups):
    panel = "typed" if x.key.startswith("V") and x.key[1:].isdigit() else author(x)
    w = x.w
    values = [weight(t) for t in w]
    ev = []
    tags = []
    roots = []
    pairs = []
    pos = []
    totals = []
    ones = []
    threes = []
    for i, t in enumerate(w):
        score = values[i]
        if score in NUM:
            forms[panel, score][stem(t)] += 1
            if score == 260:
                totals.append(i)
            if score == 170:
                ones.append(i)
            if score == 510:
                threes.append(i)
            if i and (score, values[i - 1]) in ((90, 170), (170, 90)):
                groups[panel][(stem(w[i - 1]), stem(w[i]))] += 1
                rows["amounts"].append(
                    [
                        x.key,
                        x.loc(i - 1),
                        w[i - 1],
                        t,
                        values[i - 1],
                        score,
                        w[i - 2] if i > 1 else "",
                        w[i + 1] if i + 1 < len(w) else "",
                    ]
                )
        if t in RANK:
            pos.append(i)
        if t in PAIRS:
            if t in TRIPLE:
                tags.append(i)
            ev.append(i)
            if i and (
                (PAIRS[t] == "قدوس" and PAIRS.get(w[i - 1]) == "ملك")
                or (PAIRS[t] == "ملك" and PAIRS.get(w[i - 1]) == "قدوس")
            ):
                pairs.append(i - 1)
        if ("مكر" in t or "ماكر" in t) and ROOT.search(t):
            roots.append(i)
    for p in ones:
        for z in within(threes, p, 100):
            lo, hi = sorted([p, z])
            m = [t for t in w[max(0, lo - 40) : hi + 41] if MATCH.search(t) or ONLY.search(t)]
            rows["three"].append([x.key, x.loc(p), w[p], x.loc(z), w[z], z - p, " ".join(m)])
    ranks(x, pos, rows)
    labels(x, tags, ev, rows)
    sums(x, panel, values, ev, roots, pairs, totals, rows, stats)


def main(path, extra, simple, early, schoolpath, volumes, typed):
    stats = defaultdict(Counter)
    rows = defaultdict(list)
    forms = defaultdict(Counter)
    groups = defaultdict(Counter)
    for x in chain(
        all_works(path, extra, simple, early), samples(schoolpath), brl(volumes), reference(typed)
    ):
        scan(x, stats, rows, forms, groups)
    for (panel, n), totals in forms.items():
        rows["figures"].extend((panel, n, t, v) for t, v in totals.items())
        stats[panel][f"types_{n}"] = len(totals)
        stats[panel][f"tokens_{n}"] = sum(totals.values())
    for panel, c in groups.items():
        stats[panel]["unord_observed"] = len({tuple(sorted(k)) for k in c})
        stats[panel]["unord_possible"] = len(forms[panel, 90]) * len(forms[panel, 170])
        stats[panel]["both_directions"] = sum((b, a) in c for a, b in c) // 2
    for k, h in {
        "ranks": "source model order at labels gap before after common subjects up down predicted",
        "labels": "source length where terms gap signs moves prophet number",
        "path": "source where terms gap signs moves prophet number",
        "pair": "source order at first second sum search where target distance intervening local",
        "totals": "source mode target word pair offset first second a b indicators",
        "amounts": "source at first second a b left right",
        "three": "source small a large b gap signs",
        "figures": "panel total type count",
    }.items():
        table("triangle-" + k + ".csv", h, rows[k])
    save("triangle.json", stats)
    print({k: len(v) for k, v in rows.items()})


if __name__ == "__main__":
    main(*sys.argv[1:])
