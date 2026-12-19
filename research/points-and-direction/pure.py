"""Written stems versus a doubled third consonant. No Arabic morphology assumed."""

from collections import Counter, defaultdict
from bisect import bisect_right, bisect_left
from pathlib import Path
from itertools import chain
import sys
import re

from sources import inv, pack, table, save
from triangle import index, MATCH
from nine import stem, raw_weight
from copies import reference
from hidden import digits

DOUBLING = re.compile("تشديد|مشدد|تضعيف|مضاعف|مكرر|دوبار")
CHANGE = re.compile(
    "الاول|الاخر|ابجد|حروف|حرف|مرتبه|مرتبة|تبديل|تغيير|بدل|تشديد|تقدي[م]|تاخير|قبل|بعد|قلب|عكس|اعكس|برعكس|تكرار|مشدد|نقط"
)
NAMES = index("نقي يقين عصي قدوس")
PERSON = index("نقي يقين")
HN = index("مائة مائه مئة مئه مايه صد")
TEN = index("ستون ستين سبعون سبعين شصت هفتاد")
LITERAL = {k: n for n, words in [(170, "صدوهفتاد"), (160, "صدوشصت")] for k in index(words)}
SPECIAL = {"نقي", "يقين"}


def options(t):
    a, b, c = t
    s = t + c
    return {"ends": c + b + c + a, "reverse": s[::-1], "left": s[1:] + a, "right": c + t}


def numbers(w):
    for i, t in enumerate(w):
        if t in LITERAL:
            yield i, LITERAL[t]
        if t in TEN:
            for j in [i - 2, i - 1, i + 1, i + 2]:
                if 0 <= j < len(w) and w[j] in HN and (abs(i - j) == 1 or w[min(i, j) + 1] == "و"):
                    yield i, 160 if TEN[t] in ["ستون", "ستين", "شصت"] else 170


def records(folder):
    for pin, _, raw in inv.records(Path(folder)):
        nums = []
        ps = []
        j = 0
        for i, p in enumerate(inv.paragraphs(raw), 1):
            ps.append((i, inv.normalize(p)))
            for t in digits(p):
                if isinstance(t, int):
                    if t in (160, 170):
                        nums.append((j, t))
                else:
                    j += 1
        x = pack(pin, ps)
        assert j == len(x.w)
        yield x, nums


def test(x, num, stats, rows, counts, observed):
    w = x.w
    panel = "typed" if x.key.startswith("V") else x.author
    y = [stem(t) for t in w]
    sites = defaultdict(list)
    ev = []
    ns = list(numbers(w)) + num
    for i, t in enumerate(y):
        if len(t) == 4:
            sites[t].append(i)
        if len(t) in (3, 4):
            counts[panel][t] += 1
        if w[i] in NAMES:
            ev.append(i)
        if DOUBLING.search(t) and panel in ("BB", "BH"):
            a = w[max(i - 50, 0) : i + 51]
            markers = " ".join(u for u in a if CHANGE.search(u) or MATCH.search(u))
            if markers or "مشدد" in t or "تشديد" in t:
                rows["count"].append([x.key, x.loc(i), w[i], markers])
    for i in ev:
        if w[i] not in PERSON:
            continue
        linked = [
            j
            for j in ev[bisect_left(ev, i - 100) : bisect_right(ev, i + 100)]
            if NAMES[w[i]] != NAMES[w[j]]
        ]
        nearby = [(j, n) for j, n in ns if abs(j - i) <= 100]
        marks = [t for t in w[max(i - 40, 0) : i + 41] if MATCH.search(t) or CHANGE.search(t)]
        if linked or nearby or NAMES[w[i]] == "نقي":
            rows["pair"].append(
                [
                    x.key,
                    x.loc(i),
                    w[i],
                    x.refs(linked),
                    " ".join(w[j] for j in linked),
                    " ".join(str(j + 1) + "/" + str(n) for j, n in nearby),
                    " ".join(marks),
                ]
            )
    for i, t in enumerate(y):
        if len(t) != 3 or not raw_weight(t):
            continue
        for m, v in options(t).items():
            if v not in sites:
                continue
            li = sites[v]
            for j in li[bisect_left(li, i - 40) : bisect_right(li, i + 40)]:
                if i == j:
                    continue
                observed[panel, m, t] += 1
                if raw_weight(v) == 170 or t == "نقي":
                    a, b = sorted([i, j])
                    marks = [
                        u for u in w[max(a - 10, 0) : b + 11] if MATCH.search(u) or CHANGE.search(u)
                    ]
                    rows["near"].append(
                        [
                            x.key,
                            m,
                            x.loc(i),
                            w[i],
                            x.loc(j),
                            w[j],
                            j - i,
                            raw_weight(v),
                            " ".join(marks),
                        ]
                    )


def main(path, typed):
    stats = defaultdict(Counter)
    rows = defaultdict(list)
    counts = defaultdict(Counter)
    observed = Counter()
    for x, n in chain(records(path), ((x, []) for x in reference(typed))):
        test(x, n, stats, rows, counts, observed)
    for panel, s in counts.items():
        for t, k in sorted(s.items()):
            if len(t) != 3 or not raw_weight(t):
                continue
            for m, v in options(t).items():
                if raw_weight(v) == 170 or t == "نقي":
                    rows["candidate"].append(
                        [
                            panel,
                            m,
                            t,
                            k,
                            v,
                            s[v],
                            counts["BB"][v],
                            raw_weight(v),
                            observed[panel, m, t],
                        ]
                    )
                for filt in ("all", str(raw_weight(v)) if raw_weight(v) == 170 else ""):
                    if not filt:
                        continue
                    a = stats[panel + "/" + m + "/" + filt]
                    a["trios"] += 1
                    a["present"] += int(v in s)
                    a["BB"] += int(v in counts["BB"])
                    a["near_types"] += int(observed[panel, m, t] > 0)
                    a["near_tokens"] += observed[panel, m, t]
    for k, h in {
        "candidate": "panel method triple count target same BB value nearby",
        "near": "source method at earlier where later gap value markers",
        "pair": "source at term positions partners numbers signals",
        "count": "source at term indicators",
    }.items():
        table("pure-" + k + ".csv", h, rows[k])
    save("pure.json", stats)
    print({k: len(v) for k, v in rows.items()})


if __name__ == "__main__":
    main(*sys.argv[1:])
