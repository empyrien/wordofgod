"""Test the order of the formulas in the explicitly exposed 222 windows.
Separately record seven-letter palindromes across two or three whole words.
"""

from collections import Counter, defaultdict
from itertools import chain
import sys
import re
from bisect import bisect_right
from sources import table, save
from forecast import brl
from school import samples
from voice import all_works
from nine import author
from ladder import ABC
from triangle import MATCH
from staff import DIR

ANCHOR = {"ربك": "R", "كبر": "K"}
FORMS = {"لهو العليم": "A", "هو السميع": "B", "محمد عليك": "M", "نبيل عليك": "N", "من قبل": "P"}
LONG = {"العليم": "A", "السميع": "B"}
KNOWN = {"ربكفكبر": "Q74.3", "كلفيفلك": "Q21.33/36.40"}
ORDER = re.compile(
    r"اول|اخر|عود|اعاد|رجع|رجوع|بداي[هة]|نهاي|بد[ءا]|تقديم|تاخير|ختم|عكس|باطن|ظاهر|ابتدا|انتها"
)
WRITING = re.compile(r"عدد|رقم|الالف|نقط|الكتابة|حروف|مكتوب|حرف|منقو[طش]|خطوط|هندس|ابجد|نقش|اسماء")
PRE = {"و", "ف"}


def word(t):
    return t[1:] if len(t) > 1 and t[:1] in PRE else t


def checks(w, p, q, n=80):
    segment = w[max(p - n, 0) : q + n + 1]
    return [" ".join(t for t in segment if a.search(t)) for a in (ORDER, WRITING, MATCH, DIR)]


def pal(x, stats, rows):
    k = author(x)
    s = stats[k + "/mirror"]
    w = x.w
    for i, t in enumerate(w):
        if len(t) > 7:
            continue
        u = t
        for n in (2, 3):
            j = i + n - 1
            if j >= len(w) or x.at[i][0] != x.at[j][0]:
                break
            u += w[j]
            if len(u) < 7:
                continue
            if len(u) > 8:
                break
            v = u[1:] if len(u) == 8 and u[0] == "و" and len(t) > 1 else u
            if len(v) != 7:
                continue
            s["possible"] += 1
            if v[0] != v[-1] or v != v[::-1]:
                continue
            lengths = [len(t) - (len(u) - len(v))] + [len(t) for t in w[i + 1 : j + 1]]
            if not all(c in ABC for c in v):
                continue
            typ = "".join(map(str, lengths))
            s["any"] += 1
            s["lengths_" + typ] += 1
            three = int(len(set(v[:3])) == 3)
            s["distinct"] += three
            if v in KNOWN:
                s[KNOWN[v]] += 1
            if three:
                s["three_" + typ] += 1
            if v in KNOWN or k in ("BB", "BH") or typ == "313" and three:
                rows["mirrors"].append(
                    [
                        x.key,
                        x.loc(i),
                        n,
                        typ,
                        three,
                        " ".join(w[i : j + 1]),
                        v,
                        v[3],
                        sum(ABC[z] for z in v),
                        KNOWN.get(v, ""),
                        *checks(w, i, j),
                    ]
                )


def ordered(x, panel, mode, anchors, ev, stats, rows):
    w = x.w
    s = stats[panel + "/" + mode]
    positions = [p for p, f in ev]
    by_role = {c: [i for i, f in ev if c == f] for c in "AB"}
    for r, (i, a) in enumerate(anchors):
        for o in range(r + 1, len(anchors)):
            j, b = anchors[o]
            if a == b:
                continue
            direct = o == r + 1
            d = a + b
            if j - i > 250 and (panel != "BH" or mode != "exact"):
                break
            end = j - (1 if mode == "titles" else 2)
            # Broad title search only needs one word. Strict pairs need two.
            ab = []
            for f in "AB":
                v = by_role[f]
                z = bisect_right(v, i)
                if z < len(v) and v[z] <= end:
                    ab.append((v[z], f))
            code = "".join(k for _, k in sorted(ab))
            s[d + "_all"] += 1
            if j - i > 250 and len(code) < 2:
                continue
            if j - i <= 250:
                s[d + "_250"] += 1
                if j - i <= 100:
                    s[d + "_100"] += 1
                if direct:
                    s[d + "_consecutive"] += 1
            if len(code) == 2:
                s[d + "_" + code] += 1
            lo = bisect_right(positions, i)
            hi = bisect_right(positions, end)
            if hi - lo < 2:
                continue
            if panel not in ("BH", "BB") and len(code) != 2:
                continue
            scope = ev[lo:hi]
            if len({f for p, f in scope}) < 2:
                continue
            ext = [
                f + "=" + (w[p + 2] if p + 2 < len(w) else "")
                for p, f in scope
                if f in "AB" and mode != "titles"
            ]
            rows["frames"].append(
                [
                    x.key,
                    mode,
                    x.loc(i),
                    x.loc(j),
                    j - i,
                    d,
                    int(direct),
                    code,
                    int(code == ("AB" if a == "R" else "BA")),
                    "".join(f for p, f in scope),
                    x.refs([p for p, f in scope]),
                    " ".join(ext),
                    int(x.key in ("BH00147", "BH00398")),
                ]
            )


def testing(x, stats, rows):
    w = x.w
    k = author(x)
    terms = []
    forms = []
    expanded = []
    broad = []
    joined = []
    s = stats[k + "/totals"]
    for i, t in enumerate(w):
        if t in ANCHOR:
            terms.append((i, ANCHOR[t]))
        if t.endswith(("ربك", "كبر")) and word(t) in ANCHOR:
            broad.append((i, ANCHOR[word(t)]))
        if t in LONG:
            expanded.append((i, LONG[t]))
        if (
            i + 1 >= len(w)
            or x.at[i][0] != x.at[i + 1][0]
            or t
            not in (
                "هو",
                "لهو",
                "من",
                "نبيل",
                "محمد",
                "وهو",
                "فهو",
                "ولهو",
                "فلهو",
                "ومحمد",
                "فمحمد",
                "ونبيل",
                "فنبيل",
                "ومن",
                "فمن",
                "انه",
                "وانه",
                "فانه",
                "ان",
                "وان",
                "فان",
            )
        ):
            continue
        u = w[i + 1]
        if word(t) in ("هو", "لهو", "ان", "انه") and u in LONG:
            s[t + " " + u] += 1
        f = FORMS.get(t + " " + u)
        if f:
            forms.append((i, f))
        j = FORMS.get(word(t) + " " + u)
        if j:
            joined.append((i, j))
    if len(terms) >= 2:
        ordered(x, k, "exact", terms, forms, stats, rows)
        ordered(x, k, "titles", terms, expanded, stats, rows)
    if len(broad) >= 2:
        ordered(x, k, "attached", broad, joined, stats, rows)
    for a, b in zip(broad, broad[1:]):
        if a[1] == b[1] or b[0] - a[0] > 2:
            continue
        rows["close"].append(
            [
                x.key,
                x.loc(a[0]),
                x.loc(b[0]),
                a[1] + b[1],
                " ".join(w[a[0] : b[0] + 1]),
                *checks(w, a[0], b[0]),
            ]
        )
    pal(x, stats, rows)


def main(path, extra, simple, early, schoolpath, volumes):
    rows = defaultdict(list)
    stats = defaultdict(Counter)
    for x in chain(all_works(path, extra, simple, early), samples(schoolpath), brl(volumes)):
        testing(x, stats, rows)
    for k, h in {
        "mirrors": "source at n lengths three words whole pivot sum citation order letters signs motion",
        "frames": "source rule at to gap direction direct first fits sequence positions continuation exposed",
        "close": "source at to order words marker letters signs motion",
    }.items():
        table("mirror222-" + k + ".csv", h, rows[k])
    save("mirror222.json", stats)
    print({k: len(v) for k, v in rows.items()})


if __name__ == "__main__":
    main(*sys.argv[1:])
