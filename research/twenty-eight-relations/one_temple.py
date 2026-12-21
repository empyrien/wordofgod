"""Name arithmetic and a fixed list of six duals. See one-temple-plan.md."""

from collections import Counter, defaultdict
from itertools import groupby
from functools import lru_cache
import sys
from names import inputs, write, panel, dump
from lines import forms
from orientation import VALUE, sum_letters

ROOTS = "رمز سر نور ظهور اسم كتاب".split()
DUAL = {
    w: str(j)
    for j, root in enumerate(ROOTS, 1)
    for end in ["ين", "ان"]
    for w, article in forms(root + end)
    if article
}
FIRST = {"اول", "الاول", "اولين", "نخست", "نخستين", "يكم"}
SECOND = {"ثاني", "الثاني", "دوم", "دومين"}
NAME = {w for t in ("اسم", "نام") for w, _ in forms(t)}
H = {w for w, art in forms("حمد") if art}
PLUS = {
    "اضافه",
    "اضافة",
    "اضيف",
    "اضف",
    "زياده",
    "زيادة",
    "يزاد",
    "يزيد",
    "ازيد",
    "زياد",
    "يزيدون",
    "زد",
    "ضف",
    "افزود",
    "افزوده",
    "افزودن",
    "بيفزا",
    "بيفزاييد",
    "اضفت",
    "افزايش",
    "افزائي",
    "ضيف",
    "مضاف",
    "مزيد",
    "افزا",
    "بيفزائي",
    "ضم",
    "ضممت",
    "يضم",
}
ADDITION = {p + t for t in PLUS for p in ("", "و", "ف")}
NUM = {w for t in ("عدد", "حساب", "جمل", "قيمه", "قيمة", "ارزش") for w, _ in forms(t)}
MARKERS = {w: n for n, root in enumerate(("اول", "اخر", "ظاهر", "باطن"), 1) for w, _ in forms(root)}


@lru_cache(None)
def worth(t):
    return sum_letters(t) if all(c in VALUE for c in t) else -1


def marks(x, indices):
    words = x.w
    row = []
    for i in indices:
        if words[i] in MARKERS:
            row.append(f"{x.loc(i)}={words[i]}")
    return " ".join(row)


def compare(x, score, locs, six, near, vals):
    p = panel(x)
    d = score[p]
    d["works"] += 1
    w = x.w
    first, second, third, fourth, plus = [], [], [], [], []
    selected = []
    for i, t in enumerate(w):
        if t in DUAL:
            selected.append(i)
            d["term" + DUAL[t]] += 1
            locs.append((p, x.key, x.loc(i), DUAL[t], t))
        if (p == "BH" or x.key == "BB00096") and worth(t) == 92:
            vals[p, t, x.key if p == "BB" else "", x.loc(i) if p == "BB" else ""] += 1
        if t in ADDITION:
            plus.append(i)
        if i + 1 >= len(w):
            continue
        u = w[i + 1]
        if t in NAME and u in FIRST or u in NAME and t in FIRST:
            first.append((i, i + 1))
        if t in NAME and u in SECOND or u in NAME and t in SECOND:
            second.append((i, i + 1))
        if t in NUM and u == "علي":
            third.append(i)
        if t in NUM and u in NAME and w[i + 2 : i + 3] == ["علي"]:
            third.append(i)
        if t in NAME and u == "علي" and i + 2 < len(w) and w[i + 2] in NUM:
            third.append(i)
        if t in H and u == "لك":
            fourth.append(i)
    d["first"] += len(first)
    d["second"] += len(second)
    d["ali"] += len(third)
    d["praise"] += len(fourth)
    for i, end in first:

        def rel(seq, r=150):
            return [j for j in seq if abs(j - i) <= r]

        s = rel([a for a, b in second])
        num = rel(third)
        h = rel(fourth)
        add = rel(plus)
        ma = [j for j in range(end + 1, min(len(w), end + 3)) if w[j] == "ما"]
        pos = [end] + ma
        if s and num:
            d["first_second_ali"] += 1
        if ma:
            d["ma2"] += 1
        a = [j for j in rel(plus, 40) if x.at[j][0] == x.at[i][0]]
        b = [j for j in rel(fourth, 40) if x.at[j][0] == x.at[i][0] and x.at[j + 1][0] == x.at[i][0]]
        if a and b:
            d["same40"] += 1
        if h and add:
            d["both150"] += 1
        if s and num and h and add:
            d["full"] += 1
        if s or num or h or add or ma:
            near.append(
                (
                    p,
                    x.key,
                    x.loc(i),
                    w[i] + " " + w[end],
                    x.refs(pos[1:]),
                    x.refs(add),
                    x.refs(s),
                    x.refs(num),
                    x.refs(h),
                    int(bool(a and b)),
                    int(bool(s and num and h and add)),
                )
            )
    for pid, ii in groupby(selected, key=lambda i: x.at[i][0]):
        ii = list(ii)
        mapped = {}
        for i in ii:
            mapped.setdefault(DUAL[w[i]], i)
        if len(mapped) < 3:
            continue
        perm = "".join(mapped)
        first_at = list(mapped.values())
        span = max(first_at) - min(first_at)
        if span > 150:
            continue
        direction = (
            "same"
            if sorted(perm) == list(perm)
            else "reverse"
            if sorted(perm, reverse=True) == list(perm)
            else "other"
        )
        for h in (40, 150):
            if span <= h:
                d[str(h) + "_" + direction] += 1
        m = range(first_at[0] + 1 - x.at[first_at[0]][1], min(len(w), first_at[-1] + 151))
        tags = marks(x, [i for i in m if x.at[i][0] == pid])
        six.append(
            (
                p,
                x.key,
                pid,
                perm,
                len(perm),
                span,
                direction,
                x.refs(first_at),
                "".join(DUAL[w[i]] for i in ii),
                x.refs(ii),
                tags,
            )
        )


def run(it):
    score = defaultdict(Counter)
    locs = []
    six = []
    near = []
    vals = Counter()
    for x in it:
        compare(x, score, locs, six, near, vals)
    write("temple-places.csv", "panel id at term token", locs)
    write(
        "temple-orders.csv",
        "panel id para order k span direction at all_terms all_positions labels",
        six,
    )
    write("temple-near.csv", "panel id start first ma2 added second ali praise same40 full", near)
    write("temple-values.csv", "panel term id at count", [(*k, n) for k, n in vals.items()])
    targets = {
        t: worth(t) for t in "ما الحمد لك محمد علي اسمك العظيم الحمدلك الحمدلله محمدعلي".split()
    }
    dump(
        "one-temple.json",
        dict(
            counts=score,
            sums=targets,
            forms92=sum(a[0] == "BH" for a in vals),
            tokens92=sum(n for k, n in vals.items() if k[0] == "BH"),
        ),
    )


if __name__ == "__main__":
    run(inputs(sys.argv[1:]))
