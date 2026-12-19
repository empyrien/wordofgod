"""The two letters of huwa, their descriptions and the stated arithmetic."""

from collections import Counter, defaultdict
from itertools import chain, product
from bisect import bisect_left
import re
import sys
from school import samples
from sources import save, table, article
from voice import all_works
from forecast import brl
from directions import UP, DOWN, DOT

ABC = {}
HEADS = ("", "و", "ف")
PRE = ("", "ب", "ل", "ك", "ال", "بال", "كال", "لل")
for p, q, (v, t) in product(HEADS, PRE, (("H", "هاء"), ("W", "واو"), ("h", "ها"))):
    ABC[p + q + t] = v
NUM = {}
for j, t in enumerate(("خمس خمسة خمسه پنج پنجك", "ست ستة سته شش"), 5):
    for z, pr, post in product(t.split(), HEADS, PRE):
        NUM[pr + post + z] = str(j)
NAMEONLY = {"حرف", "اسم", "لفظ", "نفس", "عدد", "والحرف", "حروف", "كلمه", "كلمة"}
TAGS = {}
for j, stems in enumerate(("اول", "اخر", "ظاهر", "باطن", "غيب", "شهادة شهاده", "ظهور", "بطون"), 1):
    for t, p, z in product(stems.split(), HEADS, PRE):
        for end in (
            "",
            "ه",
            "ها",
            "ك",
            "ي",
            "نا",
            "كم",
            "هم",
            "هما",
            "شان",
            "تان",
            "مان",
            "ا",
            "يه",
            "ية",
        ):
            TAGS[p + z + t + end] = str(j)

GROUPS = ("12", "34", "56", "78")
ELEVEN = re.compile(r"(?:احد[اي]?|يكي|يك|احدي) ?عشر|يازده")
MULT = re.compile("ضرب|اضرب|مضروب|تضرب|يضرب|ضربت")
COUNT = re.compile("قوي|قوة|قوه|احص|عد[ةهد]|حساب|محسوب|حرف|حروف|عدد|ابجد|عشر|ده")
EXCHANGE = {"بالعكس", "وبالعكس", "فبالعكس"}
OBJS = "هيكل هياكل صورة صوره انسان اصولكم فروعكم ظاهرك باطنك هيكلك".split()
ALIVE = ("الحي", "حي")
SUPPORT = ("القيوم", "قيوم")
HIGH = ("العلي", "علي", "عليا")
GLYPH = {"ه": "h", "و": "w"}


def between(m, n, vectors):
    return vectors[bisect_left(vectors, (m,)) : bisect_left(vectors, (n + 1,))]


def evidence(w):
    for i, t in enumerate(w):
        f = t.rstrip("ٴ")
        if f in ABC:
            yield i, ABC[f]
        elif f in GLYPH and i and w[i - 1] in NAMEONLY:
            yield i, GLYPH[f]
        elif f in NUM:
            yield i, NUM[f]
        elif f in ("و", "وو") and w[i + 1 : i + 2] == ["او"]:
            yield i, "s"


def tags(w):
    return [(i, TAGS[t]) for i, t in enumerate(w) if t in TAGS]


def possibilities(x, i, j, all_tags, width):
    a = between(i - width, i + width, all_tags)
    b = between(j - width, j + width, all_tags)
    for (p, one), (q, two) in product(a, b):
        if p >= q or one == two or not any(one in k and two in k for k in GROUPS):
            continue
        yield p, q, one + two


def screen(x, rows, stats):
    w = x.w
    ev = list(evidence(w))
    ts = tags(w)
    cols = []
    for kind, pool, classes in (
        ("names", "HW", ("H",)),
        ("wide", "HWwhs", ("H", "h")),
        ("numbers", "56", ("5",)),
    ):
        vs = [(i, s) for i, s in ev if s in pool]
        for n, (i, r) in enumerate(vs):
            for j, s in vs[n + 1 :]:
                if j - i > 50:
                    break
                if (r in classes) == (s in classes):
                    continue
                if kind == "wide" and r + s in ("HW", "WH"):
                    continue
                stat = stats[x.author + "/" + kind + "/" + r + s]
                stat["pairs"] += 1
                raw = list(possibilities(x, i, j, ts, 12))
                ords = [(a, b, f) for a, b, f in raw if max(abs(a - i), abs(b - j)) <= 5]
                stat["near"] += bool(ords)
                stat["other"] += bool(raw and not ords)
                if kind != "numbers" or raw:
                    rows["pairs"].append(
                        (
                            x.key,
                            kind,
                            x.loc(i),
                            x.loc(j),
                            r + s,
                            w[i],
                            w[j],
                            j - i,
                            " ".join(sorted(set(u for a, b, u in ords))),
                            " ".join(sorted(set(u for a, b, u in raw))),
                        )
                    )
                for a, b, f in raw:
                    core = max(abs(a - i), abs(b - j)) <= 5
                    before = range(max(0, min(a, i) - 100), min(a, i))
                    post = range(max(b, j) + 1, min(len(w), max(b, j) + 101))
                    full = list(range(max(0, min(a, i) - 100), min(len(w), max(b, j) + 101)))
                    direction = f if r in classes else f[::-1]
                    vals = []
                    for block in (before, range(min(a, i), max(b, j) + 1), post):
                        bits = [w[p] for p in block]
                        vals.append(
                            "".join(NUM[z] for z in bits if z in NUM)
                            + ("E" if ELEVEN.search(" ".join(bits)) else "")
                        )
                    inversions = [p for p in post if w[p] in EXCHANGE]
                    cols.append((i, j, min(a, i), max(b, j), direction, int(core), kind))
                    rows["arguments"].append(
                        [
                            x.key,
                            kind,
                            x.loc(i),
                            x.loc(j),
                            r + s,
                            x.loc(a),
                            x.loc(b),
                            f,
                            direction,
                            int(core),
                            w[a],
                            w[b],
                            *vals,
                            x.refs(inversions),
                            int(any(DOT.fullmatch(w[p]) for p in full)),
                            int(any(UP.search(w[p]) for p in full)),
                            int(any(DOWN.search(w[p]) for p in full)),
                            " ".join(sorted({a for p in full for a in OBJS if a in w[p]})),
                        ]
                    )
    for i, j, a, b, role, strict, kind in cols:
        for k, m, c, d, nextrole, wide, mode in cols:
            if role != nextrole[::-1] or kind != mode or not 0 < c - b <= 100 or d - b > 100:
                continue
            rows["swaps"].append(
                [x.key, kind, x.refs([i, j]), x.refs([k, m]), role, nextrole, min(strict, wide)]
            )
    for i, t in enumerate(w):
        if (
            t not in ("الحي", "والحي", "فالحي", "حي", "وحي")
            or i + 1 >= len(w)
            or w[i + 1] not in SUPPORT
        ):
            continue
        around = range(max(0, i - 100), min(len(w), i + 102))
        values = [v for v in around if w[v] in ("هو", "وهو", "فهو", "بهو", "الهو")]
        op = [v for v in around if MULT.search(w[v])]
        high = [v for v in around if article(w[v]) in HIGH]
        ct = stats[x.author + "/alive"]
        ct["starts"] += 1
        ct["he"] += bool(values)
        ct["mult"] += bool(op)
        ct["both"] += bool(values and op)
        ct["high"] += bool(values and op and high)
        if op or values and high and any(COUNT.search(w[v]) for v in around):
            rows["arithmetic"].append(
                [
                    x.key,
                    x.loc(i),
                    t,
                    w[i + 1],
                    x.refs(values),
                    x.refs(high),
                    x.refs(op),
                    " ".join(w[v] for v in op),
                ]
            )
    for i, t in enumerate(w):
        if t not in ("الهاء", "فالهاء", "والهاء", "بالهاء", "هاء", "وهاء"):
            continue
        frame = []
        for j, s in between(i, i + 50, ev):
            if s not in "HW":
                continue
            u = [(p, a) for p, a in between(j + 1, j + 7, ts) if a in "1234"]
            if len(u) < 2:
                break
            frame.append((s, j, u[:2]))
            if len(frame) == 4:
                break
        if len(frame) != 4 or frame[0][1] != i:
            continue
        if not all(v[2][-1][0] < m[1] for v, m in zip(frame, frame[1:])):
            continue
        z = " ".join(f[0] + "".join(a for p, a in f[2]) for f in frame)
        rows["paired"].append(
            [
                x.key,
                x.loc(i),
                z,
                x.refs([p for f in frame for p in [f[1], f[2][0][0], f[2][1][0]]]),
                int(z == "H12 W21 H43 W34"),
            ]
        )


def main(path, extra, simple, earlier, schoolpath, volumes):
    rows = defaultdict(list)
    cnt = defaultdict(Counter)
    for x in chain(all_works(path, extra, simple, earlier), samples(schoolpath), brl(volumes)):
        screen(x, rows, cnt)
    for k, h in {
        "pairs": "source form a b sequence first second distance near within12",
        "arguments": "source form a b sequence one two titles H_or_five_first near term1 term2 pre inside after vice point up down subject",
        "swaps": "source form first second role change near",
        "arithmetic": "source position life sustainer he high times operators",
        "paired": "source position frame locations target",
    }.items():
        table("pronoun-" + k + ".csv", h, rows[k])
    save("pronoun.json", cnt)
    print({k: len(v) for k, v in rows.items()})


if __name__ == "__main__":
    main(*sys.argv[1:])
