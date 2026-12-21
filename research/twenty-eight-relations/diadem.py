"""Masked inventory of the operator positions. No terms, values or lexical results are returned."""

from collections import defaultdict, Counter
from itertools import combinations
from names import inputs, panel, write, dump
from amounts import VALUES, QUANT, LABELS
import sys

INV = {v: k for k, v in VALUES.items()}
ORD = {
    1: "اول اولى اولي نخست نخستين يكم يكمين",
    2: "ثاني ثانية ثانيه ثان دوم",
    3: "ثالث ثالثة ثالثه سوم",
    4: "رابع رابعة رابعه چهارم",
    5: "خامس خامسة خامسه پنجم",
    6: "سادس سادسة سادسه ششم",
    7: "سابع سابعة سابعه هفتم",
    8: "ثامن ثامنة ثامنه هشتم",
    9: "تاسع تاسعة تاسعه نهم",
    10: "عاشر عاشرة عاشره دهم",
    20: "بيستم",
    30: "سيم",
    40: "چهلم",
    50: "پنجاهم",
    60: "شصتم",
    70: "هفتادم",
    80: "هشتادم",
    90: "نودم",
    100: "صدم",
    1000: "هزارم",
}
PREFIX = tuple(f + t for f in ("", "و", "ف") for t in ("", "ال", "ب", "بال", "ك", "كال", "ل", "لل"))
PREF = sorted(PREFIX, key=len, reverse=True)


def lexicon():
    d = {}
    # Prefer literal forms such as واو to a short stem plus putative conjunction.
    for p in PREF:
        for n, spellings in ORD.items():
            for t in spellings.split():
                d[p + t] = ("O", INV[n])
        for t, n in QUANT.items():
            d[p + t] = ("N", INV[n])
        for t, g in LABELS.items():
            d[p + t] = ("A" if t == "الف" else "L", g)
    return d


LOOK = lexicon()
MIDDLE = {
    **{p + "قبل": "before" for p in ("", "و", "ف")},
    **{p + "بعد": "after" for p in ("", "و", "ف")},
    "پيش": "before",
    "پس": "after",
}
HEAD = {
    p + t + s for p in PREFIX for t in ("راس", "سر") for s in ("", "ه", "ها", "ك", "ي", "هم", "نا")
}
CROWN = {
    p + t + s
    for p in PREFIX
    for t in ("اكليل", "تاج", "افسر")
    for s in ("", "ه", "ها", "ك", "ي", "هم", "نا")
}


# Earliest index, last index, first operand, second operand, operation.
def sites(x):
    w = x.w
    events = []
    for k, t in enumerate(w):
        if t in MIDDLE and k > 0 and k + 1 < len(w) and w[k - 1] in LOOK and w[k + 1] in LOOK:
            events.append((k - 1, k + 1, k - 1, k + 1, MIDDLE[t]))
        if t not in CROWN and t not in HEAD:
            continue
        if k and k + 1 < len(w) and w[k - 1] in LOOK and w[k + 1] in LOOK:
            events.append(
                (k - 1, k + 1, k - 1, k + 1, "middle_crown" if t in CROWN else "middle_head")
            )
        if t not in CROWN:
            continue
        near = [i for i in range(max(0, k - 12), min(k + 13, len(w))) if w[i] in LOOK and i != k]
        for i, j in combinations(near, 2):
            events.append((min(i, k), max(j, k), i, j, "near_crown"))
        for h in range(max(0, k - 16), min(k + 17, len(w))):
            if h == k or w[h] not in HEAD:
                continue
            a, b = sorted((h, k))
            for i in range(a + 1, min(a + 4, b)):
                if w[i] not in LOOK:
                    continue
                for j in range(b + 1, min(b + 4, a + 17, len(w))):
                    if w[j] not in LOOK:
                        continue
                    kind = "crown" if h < k else "crown_first"
                    if i != a + 1 or j != b + 1:
                        kind += "_loose"
                    events.append((a, j, i, j, kind))
    return sorted(set(events))


def combos(ev):
    available = [
        r
        for r in ev
        if r[4] in ("before", "after", "crown", "crown_first", "crown_loose", "crown_first_loose")
    ]
    for a, r in enumerate(available):
        for t in available[a + 1 :]:
            if t[0] > r[1] + 12:
                break
            if t[0] >= r[1]:
                yield r, t


def locs(x, e):
    return x.refs(e[2:4])


def kind(x, e):
    return "".join(LOOK[x.w[p]][0] for p in e[2:4])


def main(*args):
    rows = []
    series = []
    counts = defaultdict(Counter)
    for x in inputs(args):
        z = sites(x)
        g = panel(x)
        for e in z:
            rows.append(
                (
                    g,
                    x.key,
                    x.loc(e[0]),
                    x.loc(e[1]),
                    locs(x, e),
                    e[4],
                    kind(x, e),
                    int(x.at[e[0]][0] == x.at[e[1]][0]),
                )
            )
            counts[g][e[4]] += 1
        for r, t in combos(z):
            series.append(
                (
                    g,
                    x.key,
                    r[4],
                    t[4],
                    locs(x, r),
                    locs(x, t),
                    kind(x, r),
                    kind(x, t),
                    t[0] - r[1],
                    int(x.at[r[0]][0] == x.at[t[1]][0]),
                )
            )
            counts[g]["combinations"] += 1
    write("crown-positions.csv", "panel work start end operands rule types same_p", rows)
    write(
        "crown-combinations.csv", "panel work rule1 rule2 first second kind1 kind2 gap same_p", series
    )
    dump("crown-masked.json", counts)


if __name__ == "__main__":
    main(*sys.argv[1:])
