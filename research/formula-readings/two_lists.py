"""Two earlier lists as a prospective reading rule. Use prepared PI originals only.
python3 -B two_lists.py RAW OUT PRIVATE
"""

import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

from numeral_advice import alphabet, records, write

AUTHORS = ("BH", "BB", "AB")
T = "BH00394"
ORDER = "123"
P1 = "ذات الله|معدن امر الله|مكمن حكم الله"
P2 = "الباقية الدائمة القائمة"


def verb(t):
    if len(t) == 5 and t.endswith("ا"):
        t = t[:-1]
    if len(t) == 4 and t[1] == "ا":
        return t
    return ""


def feminine(t):
    return "ال" + t + "ة"


def nouns(w):
    for j in range(1, len(w) - 6):
        if w[j + 1] != "و" or w[j + 4] != "و":
            continue
        r = [(w[i - 1], w[i]) for i in (j, j + 3, j + 6)]
        if not all(len(x) > 1 and len(y) >= 3 and y[-1] == "ك" for x, y in r):
            continue
        if len({y for x, y in r}) < 3:
            continue
        yield j + 6, tuple((x, y[:-1], "الله") for x, y in r)


def adjectives(w):
    for j in range(len(w) - 1):
        if len(w[j]) != 5 or not w[j].endswith("ا"):
            continue
        x = verb(w[j])
        if not x or len(w[j + 1]) != 5 or w[j + 1][-1] != "ا":
            continue
        y = verb(w[j + 1])
        if not y or y == x:
            continue
        for k in range(j + 2, min(j + 22, len(w))):
            z = verb(w[k])
            if z and z not in (x, y):
                yield j, k, tuple(feminine(q) for q in (x, y, z))
                break
        else:
            yield j, None, ()


def frames(w):
    hits = []
    for j in range(1, len(w) - 3):
        if w[j] != "الله" or w[j + 1] != "و" or not w[j + 2].endswith("ه"):
            continue
        if w[j + 3].startswith("ال") and w[j + 3].endswith("ة"):
            hits.append(j)
    for h, i in enumerate(hits):
        for j in hits[h + 1 :]:
            if j > i + 15:
                break
            if j < i + 5:
                continue
            for k in hits[bisect_right(hits, j + 4) :]:
                if k > j + 15:
                    break
                if len({w[l + 3] for l in (i, j, k)}) == 3:
                    yield i, j, k


def seen(w, left, right, phrases):
    # All available orders, counted just once per donor and direction.
    hits = []
    for q in phrases:
        hits.append(
            [
                i
                for i in range(left, right - len(q) + 1)
                if w[i] == q[0] and tuple(w[i : i + len(q)]) == q
            ]
        )
    letters = sum(bool(a) for a in hits)
    return letters, sorted(
        {
            "".join(str(j + 1) for j in sorted(range(3), key=v.__getitem__))
            for v in product(*hits)
            if len(set(v)) == 3
        }
    )


def rank(vals):
    return "".join(str(i + 1) for i in vals) if set(vals) == {0, 1, 2} else "-"


def test_frame(w, js, ns, ad):
    aa = rank(
        [
            next((l for l, u in enumerate(ns) if tuple(w[j + 1 - len(u) : j + 1]) == u), -1)
            for j in js
        ]
    )
    bb = rank([ad.index(w[j + 3]) if w[j + 3] in ad else -1 for j in js])
    return aa, bb


def report(q):
    return "|".join(" ".join(t) for t in q)


def pos(j):
    return j + 1 if j is not None else ""


def check(w, p, ref, g, group, look, ret, full, last, tests):
    s = group[p[:2] if p != T else "Tigris"]
    s["works"] += 1
    fs = list(frames(w))
    for js in fs:
        s["frames"] += 1
        last.append([p, g, ref(js[0]), *(j + 1 for j in js)])
        look.append([p, "frame", js[0] + 1, " ".join(w[max(0, js[0] - 4) : js[2] + 4])])

    def track(name, i, k, series):
        s[name] += 1
        for way, start, end in [
            ("before", max(0, i - 300), i),
            ("after", k + 1, min(k + 301, len(w))),
        ]:
            n, orders = seen(w, start, end, series)
            s[name + "_" + way + "_" + str(n)] += 1
            if orders:
                s[name + "_" + way + "_permuted"] += 1
            if ORDER in orders:
                s[name + "_" + way + "_kept"] += 1
            if n:
                ret.append([p, g, ref(i), i + 1, k + 1, name, way, n, " ".join(orders)])
        if p == T:
            look.append([p, name, i + 1, report(series)])

    ads = list(adjectives(w))
    for a, b, ns in ads:
        s["starts"] += 1
        if ns:
            track("adjectives", a, b, tuple((u,) for u in ns))

    for i, long in nouns(w):
        ns = (long[0][1:], *long[1:])
        track("nouns", i - 7, i, ns)
        track("all_heads", i - 7, i, long)
        a, b, ad = next((r for r in ads if i < r[0] <= i + 140), (None, None, ()))
        if a is not None:
            s["both_starts"] += 1
        if not ad:
            continue
        s["both"] += 1
        alt = ad[:2] + (feminine(w[a + 2].removesuffix("ا")),)
        tests.append([p, g, ref(i), i + 1, a + 1, b + 1, a - i, b - a - 1])
        look.append([p, "both", i + 1, report(ns) + " / " + " ".join(ad) + " / " + alt[-1]])
        for js in fs:
            if js[-1] + 3 > i + 300 or js[0] - 1 <= b:
                continue
            # Require the entire first matched noun phrase to follow the last donor.
            rn, ra = test_frame(w, js, ns, ad)
            if js[0] - 2 <= b and rn[0] in "23":
                rn = "-"
            nn, na = test_frame(w, js, long, alt)
            if js[0] - 2 <= b:
                nn = "-"
            s["both_frame"] += 1
            s["complete"] += rn == ra == ORDER
            s["other_order"] += rn != "-" and ra != "-" and (rn, ra) != (ORDER, ORDER)
            full.append(
                [
                    p,
                    g,
                    ref(i),
                    i + 1,
                    a + 1,
                    b + 1,
                    ref(js[0]),
                    *(j + 1 for j in js),
                    rn,
                    ra,
                    nn,
                    na,
                ]
            )
            if p == T and rn == ra == ORDER:
                assert report(ns) == P1 and " ".join(ad) == P2
                assert (nn, na) == ("-", "-")


def main(raw, out, priv):
    out.mkdir(parents=True, exist_ok=True)
    priv.mkdir(parents=True, exist_ok=True)
    group = defaultdict(Counter)
    look = []
    ret = []
    full = []
    last = []
    tests = []
    _, t = alphabet(raw)
    for p, g, l, b, x in records(raw, AUTHORS):
        w = [t[y] for y in x]
        check(w, p, lambda j: bisect_right(b, j) + 1, g, group, look, ret, full, last, tests)
    keys = "works starts nouns all_heads adjectives both_starts both frames both_frame complete other_order".split()
    for name, way, suffix in product(
        ("nouns", "all_heads", "adjectives"),
        ("before", "after"),
        ("0", "1", "2", "3", "permuted", "kept"),
    ):
        keys.append("_".join([name, way, suffix]))
    write(
        out,
        "lists-counts",
        "group " + " ".join(keys),
        [[k, *(group[k][s] for s in keys)] for k in ["Tigris", *AUTHORS]],
    )
    write(out, "lists-returns", "work family paragraph start end list side kinds orders", ret)
    write(out, "lists-frames", "work family paragraph one two three", last)
    write(out, "lists-forecasts", "work family paragraph nouns pair third gap1 gap2", tests)
    write(
        out,
        "lists-joint",
        "work family paragraph nouns pair third at one two three nouns_order adjectives_order longer unfiltered",
        full,
    )
    write(priv, "lists-read", "work role at text", look)
    assert group["Tigris"]["complete"] == 1


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
