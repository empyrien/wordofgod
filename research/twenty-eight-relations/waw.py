"""Keep the direction of the letters apart from numerical, orthographic and expository clues."""

from collections import Counter, defaultdict
from functools import lru_cache
import re
import sys
from names import inputs, panel, write, dump
from amounts import LABELS, VALUES, NUMS
from diadem import PREFIX

BASE = {
    "W": "واو واوين واوان",
    "H": "هاء هاءين هاءان",
    "two": "الفين الفان",
    "A": "الف",
    "P": "نقطة نقطه",
    "B": "باء",
    "h": "همزة همزه",
    "5": NUMS[5],
    "6": NUMS[6],
    "9": NUMS[9],
    "60": NUMS[60],
    "11": "احدعشر احدعشرة احديعشرة احدعشره احديعشر يازده",
    "13": "ثلاثةعشر ثلثةعشر ثلاثعشرة ثلثعشرة سيزده",
    "66": "ستةوستين ستوستين ستةوستون ستوستون شصتوشش",
    "seat": "عرش عرشه عرشها استوا استوي استواء استقر استقرت مستويا مستوي استقراره استوائه استواها",
}
DIV = {
    "sixth": "سدس",
    "quarter": "ربع",
    "four": "رابع",
    "six": "سادس",
    "three": "ثالث",
    "five": "خامس",
    "half": "نصف",
    "third": "ثلث",
    "fifth": "خمس",
    "seventh": "سبع",
    "seven": "سابع",
}
TAG = {
    p + b: k
    for k, v in DIV.items()
    for s in ("", "ه", "ها", "هما", "هن", "هم", "نا", "ك", "ي", "ة", "ته", "تها", "ا", "ةا")
    for b in (v + s,)
    for p in PREFIX
}
for k, v in BASE.items():
    for s in v.split():
        for p in PREFIX:
            TAG[p + s] = k
TURN = re.compile("منكوس|مقلوب|معكوس|تنكيس|انعكاس|انتكاس|واژگون|وارونه")
FILL = re.compile("اشباع|شبع")
ECHO = re.compile("مهموس|مندمج|القائمين|المندمجين|منبسطين|الممدودين")
LINK = {"قبل", "بعد", "علي", "فوق", "تحت", "بين", "من", "الي", "پيش", "پس", "بالا", "بر"}
LINK = {p + s for s in LINK for p in ("", "و", "ف")}
MULTI = {
    q + v: k
    for k, words in [
        ("11", "احد عشر|احدي عشر|احدي عشرة|احد عشرة|احدعشر|احدي عشره"),
        ("13", "ثلاثة عشر|ثلاث عشرة|ثلثة عشر|ثلث عشرة|ثلاث عشر|ثلث عشر|ثلاثه عشر"),
        (
            "66",
            "|".join(
                a + " " + s + b
                for a in ("ست", "ستة", "سته", "شش")
                for s in ("و", "و ")
                for b in ("ستين", "ستون", "شصت", "الستين", "الستون")
            )
            + "|شصت و شش",
        ),
    ]
    for v in words.split("|")
    for q in PREFIX
}


@lru_cache(None)
def tags(t):
    if TURN.search(t):
        return "turn"
    if FILL.search(t):
        return "fill"
    if ECHO.search(t):
        return "echo"
    return TAG.get(t)


def marked(w):
    d = {}
    for i, t in enumerate(w):
        g = tags(t)
        if g:
            d[i] = g
        if t.endswith(
            ("احد", "احدي", "ثلاث", "ثلاثة", "ثلاثه", "ثلث", "ثلثة", "ست", "ستة", "سته", "شصت")
        ):
            for j in [3, 2]:
                m = MULTI.get(" ".join(w[i : i + j]))
                if m:
                    d[i] = m
                    break
    return d


def sweep(x, rows, counts):
    a = panel(x)
    key = x.key
    w = x.w
    d = marked(w)

    def bounds(i, h):
        return range(max(i - h, 0), min(i + h + 1, len(w)))

    def members(i, h, what=()):
        return [j for j in bounds(i, h) if j != i and j in d and (not what or d[j] in what)]

    def span(i, j, n):
        return " ".join(w[max(i - n, 0) : j + n + 1])

    primary = a in ("SA", "SK", "BB", "BH", "BRL", "AB")
    for i, t in d.items():
        if t in ("H", "W"):
            near = members(
                i,
                150,
                {
                    "turn",
                    "echo",
                    "fill",
                    "quarter",
                    "sixth",
                    "11",
                    "13",
                    "66",
                    "two",
                    "W",
                    "H",
                    "6",
                    "9",
                    "P",
                    "seat",
                },
            )
            for j in near:
                if j > i and d[j] in ("H", "W") and d[j] != t and j - i <= 40:
                    sub = w[i + 1 : j]
                    p = " ".join(v for v in sub if v in LINK)
                    rows["hw"].append(
                        (
                            a,
                            key,
                            x.loc(i),
                            x.loc(j),
                            t + d[j],
                            j - i,
                            int(x.at[i][0] == x.at[j][0]),
                            p,
                            span(i, j, 3),
                        )
                    )
            for h in [40, 150]:
                z = [j for j in near if abs(j - i) <= h]
                typ = {d[j] for j in z}
                counts[(a, t, h, "total")] += 1
                for g in typ:
                    counts[(a, t, h, g)] += 1
                if (
                    typ & {"turn", "fill", "quarter", "sixth", "echo", "two", "11", "13", "66"}
                    or {"6", "9"} <= typ
                ):
                    rows["witness"].append(
                        (
                            a,
                            key,
                            x.loc(i),
                            t,
                            h,
                            " ".join(sorted(typ)),
                            x.refs(z),
                            " ".join(w[j] for j in z),
                        )
                    )
        if t in ("fill", "turn", "echo", "quarter", "sixth", "two"):
            if not primary:
                continue
            z = members(
                i,
                150,
                {
                    "W",
                    "H",
                    "11",
                    "13",
                    "66",
                    "two",
                    "6",
                    "9",
                    "quarter",
                    "sixth",
                    "turn",
                    "echo",
                    "fill",
                },
            )
            if any(d[j] in ("H", "W") for j in z):
                rows["text"].append(
                    (
                        a,
                        key,
                        x.loc(i),
                        t,
                        w[i],
                        x.refs(j for j in z if d[j] in ("W", "H")),
                        span(i, i, 10),
                    )
                )
        if t in ("four", "six", "quarter", "sixth") and primary:
            nearby = members(
                i,
                40,
                {
                    "three",
                    "five",
                    "seven",
                    "half",
                    "third",
                    "quarter",
                    "sixth",
                    "four",
                    "six",
                    "fifth",
                    "seventh",
                },
            )
            ty = {d[j] for j in nearby}
            left, right = ("three", "five") if t in ("four", "quarter") else ("five", "seven")
            definite = any(d[j] == left and j < i for j in nearby) and any(
                d[j] == right and j > i for j in nearby
            )
            counts[(a, t, 40, "all")] += 1
            if definite:
                counts[(a, t, 40, "between")] += 1
            if {"half", "third"} & ty:
                counts[(a, t, 40, "fractions")] += 1
            rows["ordinal"].append(
                (
                    a,
                    key,
                    x.loc(i),
                    t,
                    w[i],
                    int(definite),
                    " ".join(sorted(ty)),
                    x.refs(nearby),
                    span(i, i, 4),
                )
            )


def main(*args):
    rows = defaultdict(list)
    counts = Counter()
    for x in inputs(args):
        sweep(x, rows, counts)
    for k, f, hd in [
        ("hw", "hw-order.csv.gz", "first last order gap same_p link context"),
        ("witness", "hw-terms.csv.gz", "pos sign radius types locations terms"),
        ("text", "hw-excerpts.csv", "pos clue token letters context"),
        ("ordinal", "ordinal-forms.csv.gz", "pos type token between others refs context"),
    ]:
        write(f, "panel work " + hd, rows[k])
    write("hw-counts.csv", "panel term radius cue count", [(*k, v) for k, v in counts.items()])
    names = sorted(
        set(LABELS) | {"باب", "نون", "ميم", "عين", "هاء", "هو", "بهاء", "احد", "الله", "و", "ه", "واو"}
    )
    write(
        "waw-values.csv",
        "name inverse invariant values total",
        [
            (
                s,
                s[::-1],
                int(s == s[::-1]),
                " ".join(str(VALUES.get(g, 1)) for g in s),
                sum(VALUES.get(g, 1) for g in s),
            )
            for s in names
            if set(s) <= set(VALUES) | {"ء"}
        ],
    )
    dump(
        "waw.json",
        {
            a: {g: dict(Counter(r[3] for r in rows[g] if r[0] == a)) for g in ("text", "ordinal")}
            for a in ("SA", "SK", "BB", "BH", "BRL", "AB")
        },
    )


if __name__ == "__main__":
    main(*sys.argv[1:])
