"""Separate letter names, written figures, compounds, and rival maps."""

from collections import Counter
import csv
import re
import sys
from sources import HERE, works, save, table
from amounts import NUMWORD, VALUES, QUANT, LONG, pairs, find_joins, EXPLICIT

NUM = NUMWORD | {q + "ال" + t: v for t, v in QUANT.items() for q in ("", "و", "ف", "ب", "وب", "فب")}
OP = re.compile(EXPLICIT.pattern + r"|تقسيم|حاصل|تقسيم|مقسوم|تكثير|مضاعف|قسمت|مضروب|جمعهما|عددهما")
TRANSPARENT = re.compile(r"^[وف]?[لب]?(?:ال)?كن$")
GLOSS = re.compile(r"حرف|كلمة|كلمه|لفظ|اسم|الامر|قول|كن|عدد")
UNITS = re.compile(
    r"^[وفب]?(?:ال)?(?:سنة|سنه|عام|عاما|اعوام|سني|سنين|سنوات|سال|روز|يوم|يوما|ايام|مره|مرة|مرات|خطوة|خطوه|خطوات|گام|قدم|اقدام|قدمها|وقت|اوقات|ساعة|ساعت|ليلة|ليله|ليال|ميل|اميال|ذراع|فرسخ|فراسخ)$"
)
ROUTES = {"BH00058", "BH00071", "BH01536"}
COUNTS = {20, 50, 70, 1000}


def amounts(w):
    """Modest sensitivity to 11–19, X and Y, and unit times 100/1000.
    Does not interpret if it is a count, article, or letter name.
    Use the position of the last component for matching units.
    """
    j = 0
    while j < len(w) - 1:
        if w[j] not in NUM:
            j += 1
            continue
        a = NUM[w[j]]
        first = j
        while j + 1 < len(w):
            k = j + 1 + int(w[j + 1] == "و")
            if k >= len(w) or w[k] not in NUM:
                break
            t, b = w[k], NUM[w[k]]
            link = k == j + 2 or t.startswith("و") and not t.startswith("واحد")
            if not link and b == 10 and a < 10:
                a += b
            elif not link and b in (100, 1000) and a < 10:
                a *= b
            elif link and (a < 10 <= b or b < a and a % 10 == 0):
                a += b
            else:
                break
            j = k
        if j + 1 < len(w):
            yield first, j, a
        j += 1


def addresses(w):
    seq = [(i, LONG[t][0]) for i, t in enumerate(w) if t in LONG and LONG[t][0] in "كن"]
    for j, (b, t) in enumerate(seq):
        for q in range(j - 1, -1, -1):
            a, s = seq[q]
            if b - a > 40:
                break
            if t != s:
                yield a, b, s + t
    for i, t in enumerate(w):
        if TRANSPARENT.fullmatch(t):
            yield i, i, "كن_word"


def reflection():
    values = {v: k for k, v in VALUES.items()}
    rows = []
    for i, (ch, v) in enumerate(VALUES.items()):
        r = values.get(1000 // v) if 1000 % v == 0 else None
        # The letter families as ordinary Arabic abjad place groups,
        # plus the possible partners at the opposite decimal rank.
        g = [c for j, c in enumerate(VALUES) if i % 9 == j % 9]
        flip = g[~g.index(ch)]
        opposite = "".join(c for j, c in enumerate(VALUES) if i // 9 + j // 9 == 3)
        rows.append(
            [
                ch,
                v,
                r or "",
                list(VALUES)[27 - i],
                flip,
                values.get(v * 10, ""),
                values.get(v // 10, "") if v % 10 == 0 else "",
                opposite,
            ]
        )
    assert len([r for r in rows if r[2]]) == 10
    table("partners.csv", "letter value product1000 backwards within up10 down10 other_rank", rows)


def main(path, extra):
    reflection()
    out, joined, routes = [], [], []
    by_type, counts = Counter(), Counter()
    digits = {}
    for r in csv.DictReader((HERE / "digits.csv").open(encoding="utf8")):
        digits.setdefault(r["id"], []).append((int(r["paragraph"]), int(r["after"]), int(r["number"])))
    for x in works(path, extra):
        w = x.w
        if x.author in ("BB", "BH"):
            for a, b, kind in addresses(w):
                by_type[x.author + "/" + kind] += 1
                lo, hi = max(0, a - 100), min(len(w), b + 101)
                nums = [(j, NUM[w[j]]) for j in range(lo, hi) if NUM.get(w[j]) in COUNTS]
                ops = [i for i in range(lo, hi) if OP.search(w[i])]
                d = [
                    f"{p}.{n}={v}"
                    for p, n, v in digits.get(x.key, ())
                    if x.at[lo] <= (p, n + 1) <= x.at[hi - 1]
                ]
                if kind == "كن_word" and not (nums or d or ops):
                    continue
                context = any(GLOSS.search(z) for z in w[max(0, a - 5) : a] + w[b + 1 : b + 6])
                out.append(
                    [
                        x.key,
                        x.loc(a),
                        x.loc(b),
                        kind,
                        b - a,
                        int(context),
                        " ".join(f"{x.loc(i)}={v}" for i, v in nums),
                        " ".join(d),
                        " ".join(x.loc(i) + "=" + w[i] for i in ops),
                    ]
                )
        pp = [(a, b, s, t) for a, b, s, t in pairs(w) if t != "short"]
        if not pp and x.key not in ROUTES:
            continue
        amounts_here = list(amounts(w))
        if x.key in ROUTES:
            for p, q, n in amounts_here:
                if UNITS.fullmatch(w[q + 1]) or p < q:
                    routes.append([x.key, x.loc(p), x.loc(q), n, " ".join(w[p : q + 1]), w[q + 1]])
            for j, t in enumerate(w):
                if UNITS.fullmatch(t) and all(q + 1 != j for p, q, n in amounts_here):
                    routes.append([x.key, "-", x.loc(j), "", " ".join(w[max(0, j - 3) : j]), t])
        for p, q, i, j, m, n, s, t, u, near, flags in find_joins(
            w, pp, [(q, n) for _, q, n in amounts_here]
        ):
            key = x.author + "/" + t
            counts[key + "/all"] += 1
            counts[key + "/near"] += near
            if near or flags or x.key in ROUTES:
                joined.append(
                    [x.key, x.loc(p), x.loc(q), x.loc(i), m, n, s, t, u, near, " ".join(flags)]
                )
    table("wide.csv", "id a b type gap clue numbers figures operators", out)
    table("route.csv", "id start end number words unit", routes)
    table(
        "compounds.csv",
        "id amount1 amount2 first_letter first later pair type unit near matches",
        joined,
    )
    save("joining.json", dict(addresses=by_type, choices=counts))
    print(by_type, len(out), len(routes), len(joined))


if __name__ == "__main__":
    main(*sys.argv[1:])
