"""Inspect the exposed pair, the mountain, and the order of two worship verbs.
python3 -B opening_pair.py RAW OUTPUT
"""

import sys
from bisect import bisect_right
from collections import Counter
from itertools import combinations
from pathlib import Path

from numeral_advice import alphabet, records, write
from stream import representatives

TRANSLATE = str.maketrans("آأإٱىیکةؤئ", "ااااايكهوي", "ءـٰ" + "".join(map(chr, range(0x64B, 0x656))))


def plain(w):
    return w.translate(TRANSLATE)


def initial(w, heads):
    if w in heads:
        return w
    if w[:1] in ("و", "ف") and w[1:] in heads:
        return w[1:]
    return ""


def split(w):
    x = []
    pos = []
    for j, a in enumerate(w):
        if a and a != "و":
            x.append(a)
            pos.append(j + 1)
    return x, pos


def app(s):
    return s.startswith("ال") and len(s) >= 4


def heading(x):
    return tuple(x[1:3]) if len(x) >= 3 and x[0] == "هو" and all(map(app, x[1:3])) else ()


ONE = ("العزيز", "المحبوب")
TWO = ("العزيز", "الحكيم")
SAME = {ONE: "beloved", TWO: "wise"}
HEADS = {"لو", "حرف", "لرايته", "له", "يسبح", "بسجد", "يسجد", "العزيز", "البيان"}
VERBS = {"يسبح": "praise", "يسجد": "bow", "بسجد": "typo"}
ATTR = {
    plain("الاسماء الحسني"): "names",
    plain("الأسماء الحسنى"): "names",
    "الامثال العليا": "likenesses",
}


def scan(x):
    out = []
    stems = {}
    verbs = []
    pairs = []
    by = []
    for i, x0 in enumerate(x):
        h = initial(x0, HEADS)
        if not h:
            continue
        if h == "لو" and i + 1 < len(x) and x[i + 1] in {"انزلنا", "نزلنا", "نزل"}:
            for j in range(i + 2, min(i + 5, len(x))):
                if x[j] == "البيان":
                    out.append(("a", i, j))
        if h == "حرف" and x[i + 1 : i + 3] == ["من", "البيان"]:
            out.append(("b", i, i + 2))
        if h == "لرايته" and x[i + 1 : i + 2] == ["خاشعا"]:
            out.append(("c", i, i + 1))
        if h == "البيان":
            by.append(i)
        if h == "العزيز" and i + 1 < len(x) and (h, x[i + 1]) in SAME:
            pairs.append((i, SAME[h, x[i + 1]]))
        if h == "له":
            feat = ATTR.get(" ".join(x[i + 1 : i + 3]))
            if feat:
                stems[i] = feat
        if h in VERBS and x[i + 1 : i + 2] == ["له"]:
            markers = [(stems[j], j) for j in range(max(0, i - 15), i - 2) if j in stems]
            for kind, j in markers:
                name = {
                    ("praise", "names"): "d",
                    ("bow", "names"): "e-names",
                    ("bow", "likenesses"): "e-likenesses",
                    ("typo", "names"): "variant-e-names",
                    ("typo", "likenesses"): "variant-e-likenesses",
                }.get((VERBS[h], kind))
                if name:
                    out.append((name, j, i + 1))
            k = i + 2 + int(x[i + 2 : i + 3] == ["كل"])
            if (
                k + 2 < len(x)
                and x[k] in {"من", "ما"}
                and x[k + 1] == "في"
                and x[k + 2] in {"السموات", "السماوات"}
            ):
                verbs.append((VERBS[h], i, markers))
    return sorted(out, key=lambda a: a[1:]), stems, verbs, pairs, by


def closure(x):
    a = False
    b = False
    full = False
    for i, v in enumerate(x):
        if v.startswith(("سبحان", "وسبحان", "فسبحان")):
            for j in range(i + 1, min(len(x), i + 4)):
                if x[j] == "عما" and any(s.endswith("ون") for s in x[j + 1 : j + 3]):
                    a = True
        if initial(v, {"هو", "لهو"}) and i + 2 < len(x) and x[i + 1] == "العزيز":
            b = True
            full |= x[i + 2] == "المحبوب"
    return ("both" if a and b else "praise" if a else "names" if b else "neither"), int(full)


def joins(x, pos):
    text = "".join(x)
    ends = []
    z = 0
    for v in x:
        z += len(v)
        ends.append(z)
    for name, frag in (
        ("b", "حرفمنالبيان"),
        ("c", "لرايتهخاشعا"),
        ("praise", "يسبحله"),
        ("bow", "يسجدله"),
        ("names", plain("لهالاسماءالحسني")),
        ("names", plain("لهالأسماءالحسنى")),
        ("likenesses", "لهالامثالالعليا"),
    ):
        k = text.find(frag)
        while k >= 0:
            yield [name, pos[bisect_right(ends, k)], pos[bisect_right(ends, k + len(frag) - 1)]]
            k = text.find(frag, k + 1)


def prayers(x, pos, verbs):
    for variant in (0, 1):
        zz = [r for r in verbs if variant or r[0] != "typo"]
        for (a, i, st), (b, j, en) in zip(zz, zz[1:]):
            if j - i > 100:
                continue
            early = closure(x[i + 1 : min(j, i + 26)])
            late = closure(x[j + 1 : j + 26])
            order = a == "praise" and b in ("bow", "typo")
            d1 = {n for n, v in st}
            d2 = {n for n, v in en}
            yield [
                variant,
                pos[i],
                pos[j],
                j - i,
                a,
                b,
                " ".join(sorted(d1)),
                " ".join(sorted(d2)),
                int(order and "names" in d1 and bool(d2)),
                *early,
                *late,
                int(order and early[0] == "praise" and late[0] == "names"),
            ]


def test():
    for source in ("و", ""):
        line = (
            "قل "
            + source
            + "لو نزل حرف من البيان علي كل جبل لرايته خاشعا له الاسما الحسني "
            + "زيد " * 12
            + "يسبح له كل من في السموات والارض سبحانه عما تشيرون له الامثال العليا يسجد له من في السماوات و الارض وانه لهو العزيز المحبوب"
        )
        x, p = split(line.split())
        features, _, verbs, *_ = scan(x)
        assert [r[0] for r in features] == ["a", "b", "c", "d", "e-likenesses"]
        a = list(prayers(x, p, verbs))
        assert a[0][-1] and a[0][8] and a[0][-2]
        v = line.replace("يسجد", "بسجد")
        x, p = split(v.split())
        tests = list(prayers(x, p, scan(x)[2]))
        assert len(tests) == 1 and tests[0][0] == 1 and tests[0][-1]
        assert not any(n == "d" for n, _, _ in scan(line.replace("يسبح", "زيد يسبح").split())[0])
    assert (
        plain("وَهُوَ") == "وهو"
        and plain("الأسماء الحسنى") == "الاسما الحسنا"
        and plain("الأسماء الحسنی") == "الاسما الحسني"
    )


def run(r, o):
    test()
    o.mkdir(exist_ok=True, parents=True)
    reps = representatives(r)
    _, v = alphabet(r)
    v = [plain(q) for q in v]
    f = []
    z = []
    pairs = []
    h = []
    near = []
    acts = []
    joined = []
    for p, g, l, stops, u in records(r, ("BB", "BH")):
        x, pos = split([v[y] for y in u])
        active = int(p in reps)
        meta = [p, g, active]
        feat, st, verbs, names, bayan = scan(x)
        for a, i, k in feat:
            f.append([*meta, a, pos[i], pos[k], bisect_right(stops, pos[i] - 1) + 1])
        for (a, i, k), (b, j, t) in combinations(feat, 2):
            if a != b and max(k, t) - i + 1 <= 150:
                near.append([*meta, a, b, pos[i], pos[j], max(k, t) - i + 1])
        for a, i, m in verbs:
            acts.append([*meta, a, pos[i], " ".join(s for s, _ in m)])
        z.extend([*meta, *s] for s in prayers(x, pos, verbs))
        joined.extend([*meta, *m] for m in joins(x, pos))
        pairs.extend([*meta, s, pos[i], bisect_right(stops, pos[i] - 1) + 1] for i, s in names)
        if p.startswith("BH"):
            head = heading(x)
            which = SAME.get(head, "")
            inner = [i for i, s in names if i >= 3 and s == "wise"]
            features = {a for a, i, k in feat if any(i >= 3 and k < j for j in inner)}
            h.append(
                [
                    *meta,
                    l,
                    len(x),
                    int(bool(head)),
                    which,
                    sum(s == "beloved" for _, s in names),
                    sum(s == "wise" for _, s in names),
                    len(inner),
                    int(any(3 <= k < j for j in inner for k in bayan)),
                    " ".join(sorted(features)),
                ]
            )
    for file, fields, rows in [
        ("markers", "feature first last paragraph", f),
        ("cooccur", "one two pos_one pos_two length", near),
        ("pairs", "name position paragraph", pairs),
        (
            "works",
            "language length two_definites heading beloved wise wise_after3 bayan_before_wise markers_before_wise",
            h,
        ),
        ("acts", "verb position titles", acts),
        (
            "orders",
            "variant first last apart one two title_first title_last paired_titles close_one full_one close_two full_two both_closures",
            z,
        ),
        ("joined", "form first last", joined),
    ]:
        write(o, "opening-" + file, "pin family representative " + fields, rows)
    for prefix in ("BB", "BH"):
        print(prefix, Counter(a[3] for a in f if a[0].startswith(prefix)))
        print("orders", Counter((a[7], a[8]) for a in z if a[0].startswith(prefix) and not a[3]))
    for active in (False, True):
        hh = [a for a in h if (not active or a[2])]
        print("BH", len(hh), sum(q[5] for q in hh), Counter(q[6] for q in hh))
        print(
            "heading then wise",
            Counter((int(bool(q[9])), q[10], q[11]) for q in hh if q[6] == "beloved"),
        )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
