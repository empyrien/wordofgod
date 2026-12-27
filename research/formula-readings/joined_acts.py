"""Locate the paired prayers even where the transcription omits spaces.
python3 -B joined_acts.py RAW OUTPUT PRIVATE
"""

import re
import sys
from bisect import bisect_right
from collections import Counter
from pathlib import Path

from numeral_advice import alphabet, records, write
from opening_pair import VERBS, plain, split
from stream import representatives

ACT = re.compile(r"(يسبح|يسجد|بسجد)له(?:كل)?(?:من|ما)فيالسما?وات")
NAME = re.compile(r"له(الاسماالحسن[يا]|الامثالالعليا)")
SECOND = re.compile(r"ل?هوالعزيز")


def ends(x):
    total = 0
    t = []
    for w in x:
        total += len(w)
        t.append(total)
    return t


def examine(tokens, coordinates):
    x = "".join(tokens)
    if "يسبحله" not in x and "يسجدله" not in x and "بسجدله" not in x:
        return [], []
    stop = ends(tokens)
    ix = lambda k: bisect_right(stop, k)
    names = list(NAME.finditer(x))

    def marker(a, i):
        return sorted(
            set(
                ("likenesses" if u[1].startswith("الامث") else "names")
                for u in names
                if u.end() <= a and i - ix(u.end() - 1) - 1 <= 12
            )
        )

    def close(act, end):
        j = ix(act.start())
        b = min(end, stop[min(len(stop) - 1, j + 25)])
        a = act.start() + 4
        text = x[:b]
        typ = False
        for match in re.compile("سبحان").finditer(text, a):
            for m in re.compile("عما").finditer(text, match.end()):
                if ix(m.start()) > ix(match.end() - 1) + 3:
                    break
                # The plural may be fused to the next title, as in تشيرونالله.
                tail = min(b, stop[min(len(stop) - 1, ix(m.end() - 1) + 2)])
                if text.find("ون", m.end(), tail) != -1:
                    typ = True
        named = False
        full = False
        for h in SECOND.finditer(text, a):
            if h.end() < b:
                named = True
                full |= text.startswith("المحبوب", h.end())
        return (
            "both" if typ and named else "praise" if typ else "names" if named else "neither",
            int(full),
        )

    acts = []
    for m in ACT.finditer(x):
        j = ix(m.start())
        k = ix(m.end() - 1)
        acts.append((VERBS[m[1]], m, j, k, marker(m.start(), j)))
    single = [[a, coordinates[j], coordinates[k], " ".join(z)] for a, m, j, k, z in acts]
    pairs = []
    for variant in (0, 1):
        allacts = [v for v in acts if variant or v[0] != "typo"]
        for (a, m, i, k, p), (b, n, j, l, q) in zip(allacts, allacts[1:]):
            if j - i > 100:
                continue
            c1 = close(m, n.start())
            c2 = close(n, len(x))
            order = a == "praise" and b in {"bow", "typo"}
            pairs.append(
                [
                    variant,
                    coordinates[i],
                    coordinates[j],
                    j - i,
                    a,
                    b,
                    " ".join(p),
                    " ".join(q),
                    int(order and "names" in p and bool(q)),
                    *c1,
                    *c2,
                    int(order and c1[0] == "praise" and c2[0] == "names"),
                ]
            )
    return single, pairs


def test():
    t = (
        "له الاسما الحسني يسبحله منفي السماوات و الارض قل سبحان الله عما انتم تشيرونالله الذي له الامثال العليابسجد له كل من في السموات وانه لهو العزيز المحبوب"
    ).split()
    assert examine(*split(t))[1] == [
        [1, 4, 18, 13, "praise", "typo", "names", "likenesses", 1, "praise", 0, "names", 1, 1]
    ]
    t = [s.replace("بسجد", "يسجد") for s in t]
    assert len(examine(*split(t))[1]) == 2
    assert not examine(*split(t[:10] + ["كلمه"] * 110 + t[10:]))[1]


def run(r, o, d):
    test()
    o.mkdir(exist_ok=True, parents=True)
    d.mkdir(exist_ok=True, parents=True)
    reps = representatives(r)
    _, v = alphabet(r)
    v = [plain(w) for w in v]
    acts = []
    orders = []
    detail = []
    for p, f, l, b, h in records(r, ("BB", "BH")):
        w = [v[z] for z in h]
        single, pairs = examine(*split(w))
        base = [p, f, int(p in reps)]
        for t in single:
            acts.append([*base, *t])
        for t in pairs:
            orders.append([*base, *t])
            if t[0]:
                detail.append([p, t[1], t[2], " ".join(w[max(0, t[1] - 19) : t[2] + 28])])
    write(o, "acts-joined", "pin family representative verb position end titles", acts)
    write(
        o,
        "acts-orders",
        "pin family representative variant first last apart one two title_first title_last paired_titles close_one full_one close_two full_two both_closures",
        orders,
    )
    write(d, "joined-inspection", "pin first last text", detail)
    print(Counter((z[0][:2], z[7], z[8]) for z in orders if z[3]))
    for z in orders:
        if z[11] or z[-1]:
            print(z)
    for p in ("BB00001", "BB00020"):
        assert any(z[0] == p and z[3] and z[11] and z[-1] for z in orders), p


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
