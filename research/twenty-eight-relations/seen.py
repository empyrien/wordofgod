"""Which of the two sevens goes first? See seen-plan.md for the exposures."""

from collections import Counter, defaultdict
from itertools import groupby

from pathlib import Path
import re
import sys
import unicodedata
from names import inputs, panel, dump, write
from people import FIRST, LATER, extract, FOURTEEN, SPLIT
from lines import forms
from directions import cue
from sources import inv
from one_temple import worth

ROLES = {
    t: r for r, q in (("F", "غيب"), ("R", "شهادة شهاده شهادت")) for z in q.split() for t, a in forms(z)
}
OTHER = {t: "R" for t, a in forms("شهود")}
SIGNALS = {**ROLES, **OTHER}
LISTS = {
    "traditional": FOURTEEN,
    "FR": SPLIT,
    "RF": LATER + FIRST,
    "reverse_FR": SPLIT[::-1],
    "reverse_RF": (LATER + FIRST)[::-1],
    "reverse_trad": FOURTEEN[::-1],
}
CODE = sorted([int(f"{k:b}") for k in range(2, 16)])
assert len(CODE) == 14 and len(set(LISTS.values())) == 6
LOOK = {s: t for t, s in LISTS.items()}
JOIN = {"جعفرموسي", "وجعفرموسي"}


def contexts(x, o):
    links = []
    for a, b, r in o:
        for i in range(a - 1, max(-1, a - 151), -1):
            d = cue(x.w[i]).replace("R", "")
            if d:
                links.append(f"{x.loc(i)}={d}")
                break
    return " ".join(links)


def runs(x, it, kind, rows, cc):
    h = list(it)
    if len(h) < 14:
        return
    w = x.w
    s = "".join(z[2] for z in h)
    p = panel(x)
    for i in range(0, len(s) - 13):
        t = s[i : i + 14]
        if t not in LOOK:
            continue
        sel = h[i : i + 14]
        a, b = sel[0][0], sel[-1][1]
        if b - a > 150:
            continue
        k = LOOK[t]
        cc[p][kind + "_" + k] += 1
        marks = [j for j in range(max(0, a - 150), min(len(w), b + 151)) if w[j] in SIGNALS]

        def sig(lo, hi):
            return "".join(SIGNALS[w[j]] for j in marks if lo <= j <= hi)

        rows.append(
            (
                p,
                x.key,
                kind,
                k,
                t,
                x.refs(j for j, u, c in sel),
                b - a,
                sig(a - 40, a - 1),
                sig(a - 150, a - 1),
                sig(a, b),
                sig(b + 1, b + 40),
                sig(b + 1, b + 150),
                contexts(x, [sel[0]]),
                x.refs(marks),
                " ".join(w[j] for j in marks),
            )
        )


def repair(x):
    h = list(extract(x.w))
    for i, w in enumerate(x.w):
        if w in JOIN:
            h.extend(((i, i, "J"), (i, i, "U")))
    return sorted(h, key=lambda t: t[0])


def genealogy(x):
    # Remove only patronymics, e.g. 'Ali son of Husayn. This rule deliberately
    # does not turn a bare preposition into a pronominal judgement.
    return [(i, k, z) for i, k, z in extract(x.w) if i == 0 or x.w[i - 1] not in ("ابن", "بن", "بنت")]


def amounts(x, results):
    w = x.w
    hits = list(extract(w))
    for p, seq in groupby(range(len(w)), key=lambda i: x.at[i][0]):
        part = list(seq)
        if len(part) < 2:
            continue
        values = [worth(w[i]) for i in part]
        i = 0
        while i + 1 < len(values):
            if (
                values[i] not in CODE
                or values[i] == 1111
                or values[i + 1] != CODE[CODE.index(values[i]) + 1]
            ):
                i += 1
                continue
            j = CODE.index(values[i])
            t = 2
            while t < 14 - j and t + i < len(values) and values[i + t] == CODE[j + t]:
                t += 1
            a, b = part[i], part[i + t - 1]
            rest = [v for v in hits if b < v[0] <= b + 40 and x.at[v[0]][0] == p]
            future = j + t
            results.append(
                (
                    x.key,
                    p,
                    x.refs(range(a, b + 1)),
                    t,
                    " ".join(map(str, values[i : i + t])),
                    j + 1,
                    SPLIT[future : future + 1],
                    FOURTEEN[future : future + 1],
                    x.refs(v[0] for v in rest),
                    "".join(v[2] for v in rest),
                )
            )
            i += t


def numbered(folder):
    result = []
    lex = {c: str(unicodedata.decimal(c)) for c in "0123456789۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩"}
    label = {
        q: "1" for z in ("اسم", "عدد", "مرتبة", "رتبه", "مقام", "لفظ", "حرف") for q, a in forms(z)
    }
    for key, _, raw in inv.records(Path(folder)):
        if not key.startswith(("BB", "BH")):
            continue
        for n, r in enumerate(inv.paragraphs(raw), 1):
            if not any(c in r for c in lex):
                continue
            numbers = [
                (m.start(), m.end(), int(m[0]))
                for m in re.finditer(r"(?<!\d)\d{2,4}(?!\d)", r.translate(str.maketrans(lex)))
                if int(m[0]) in CODE
            ]
            for a, b, k in numbers:
                up = inv.normalize(r[:a]).split()[-40:]
                down = inv.normalize(r[b:]).split()[:40]
                ns = list(extract(down))
                if ns or len(numbers) >= 2:
                    result.append(
                        (
                            key,
                            n,
                            a,
                            k,
                            SPLIT[CODE.index(k)],
                            FOURTEEN[CODE.index(k)],
                            " ".join(str(v) for _, _, v in numbers),
                            " ".join(str(j + 1) + v for j, t, v in ns),
                            " ".join(w for w in up + down if w in label),
                        )
                    )
    return result


def run(args):
    rows, amt = [], []
    cc = defaultdict(Counter)
    for x in inputs(args):
        cc[panel(x)]["works"] += 1
        h = list(extract(x.w))
        runs(x, h, "main", rows, cc)
        if any(t in JOIN for t in x.w):
            runs(x, repair(x), "join_only_affected_works", rows, cc)
        if panel(x) in ("BB", "BH"):
            runs(x, genealogy(x), "omit_fathers", rows, cc)
        if panel(x) == "BH":
            amounts(x, amt)
    dig = numbered(args[0])
    write(
        "seen-orders.csv",
        "panel id mode order seq at span prior40 prior150 inside later40 later150 direction marks forms",
        rows,
    )
    write("seen-digits.csv", "id para offset n split traditional same_para after40 markers", dig)
    write(
        "seen-values.csv", "id para loc k seq position next_split next_traditional after40 order", amt
    )
    dump(
        "seen.json",
        dict(
            orders=LISTS,
            counts=cc,
            values=CODE,
            run_sizes=Counter(r[3] for r in amt),
            digits=Counter(r[0][:2] for r in dig),
        ),
    )


if __name__ == "__main__":
    run(sys.argv[1:])
