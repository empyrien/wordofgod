"""Are the two lines a reversible pair? Surface forms are not morphological judgements."""

from collections import Counter, defaultdict
from itertools import product
import re
import sys
from names import inputs, panel, write, dump
from directions import UP, DOWN, BACK, DOT, ALIASES

DERIVED = {
    "lines": "سطر",
    "hemistichs": "شطر",
    "secrets": "سر",
    "names": "اسم",
    "easts": "مشرق",
    "wests": "مغرب",
    "gulfs": "طتنج تطنج ططنج طتنح",
}
ROLES = {}


def forms(s):
    for p, b, d in product(("", "و", "ف"), ("", "ب", "ل", "ك"), ("", "ال")):
        yield p + b + ("ل" if d and b == "ل" else d) + s, bool(d)


for k, roots in DERIVED.items():
    for t, root in product(("ين", "ان"), roots.split()):
        for word, article in forms(root + t):
            ROLES[word] = k, article

# Includes forms with no article and no restriction on consonantal roots.
# For general comparison require the article and two final letters on each side.
DEF = re.compile(r"^(?:[وف]?(?:[بك]?ال|لل))(.+ين)$")
SINGULAR = {w for k in ("سطر", "سطرا") for w, _ in forms(k)}
NUM = {
    w
    for k in "اول اولي ثاني ثان ثانية اثنان اثنين اثنتين دو دوم يكم نخست نخستين يک يك اولين دومين".split()
    for w, _ in forms(k)
}
CUES = dict(
    up=UP,
    down=DOWN,
    back=BACK,
    points=DOT,
    abjad=re.compile("ابجد|جمل|هندسه|هندسة|ايقغ|حروف|هجاء|الفبا"),
    reverse=re.compile("قلب|عكس|معكوس|تقديم|تاخير|موخر|مؤخر|اخره|اوله|معکوس|وارون"),
    ends=re.compile("^(?:[فوبك]?ال|لل)?(?:اول|اخر|اولي|اخري|اخره|اوله|اولها|اخرها)$"),
    elixir=re.compile("اكسير|كيمياء|كيميا|اكاسير|حجر"),
)
LINKED = set(("lines", "hemistichs", "secrets"))
SHORT = (10, 40, 150)


def screen(p, words):
    lo = max(0, p - 150)
    win = words[lo : p + 151]
    tags = [tag for tag, pattern in CUES.items() if any(pattern.search(w) for w in win)]
    for family in ("letters", "elements"):
        d = ALIASES[family]
        if len({d[w] for w in win if w in d}) == 4:
            tags.append(family)
    return " ".join(tags)


def counterparts(evidence, where):
    keys = list(evidence)
    for a, b in keys:
        if a > b:
            continue
        occurrences = evidence[(a, b)]
        other = evidence.get((b, a), [])
        for f in ("BB", "BH"):
            r = "BH" if f == "BB" else "BB"
            left = [q for q in occurrences if q[0] == f]
            right = [q for q in other if q[0] == r]
            if left and right and (a != b or f == "BB"):
                where.append(
                    (
                        f,
                        a,
                        b,
                        r,
                        len(left),
                        len(right),
                        " ".join(row[1] + ":" + row[2] for row in left),
                        " ".join(row[1] + ":" + row[2] for row in right),
                    )
                )


def analyse(data):
    counts = defaultdict(Counter)
    crosses, dualrows, lexical, links, near, numbered = [], [], [], [], [], []
    evidence = defaultdict(list)
    for x in data:
        b = panel(x)
        c = counts[b]
        w = x.w
        c["works"] += 1
        c["words"] += len(w)
        lex = {}
        for i, t in enumerate(w):
            if t == "في" and 0 < i < len(w) - 1:
                if (u := DEF.fullmatch(w[i - 1])) and (v := DEF.fullmatch(w[i + 1])):
                    k, m = "ال" + u[1], "ال" + v[1]
                    c["x_fi_y"] += 1
                    if k != m:
                        c["different"] += 1
                    key = (
                        b,
                        x.key,
                        x.loc(i - 1),
                        w[i - 1],
                        w[i + 1],
                        k,
                        m,
                        int(x.at[i + 1][0] == x.at[i - 1][0]),
                    )
                    evidence[(k, m)].append(key)
                    dualrows.append(key)
            if t in SINGULAR:
                for j in (i - 1, i + 1):
                    if 0 <= j < len(w) and w[j] in NUM:
                        numbered.append((b, x.key, x.loc(i), x.loc(j), w[i], w[j], screen(i, w)))
                        c["numbered_lines"] += 1
            if t in ROLES:
                name, definite = ROLES[t]
                c[name] += 1
                lex[i] = name
                if name in LINKED:
                    lexical.append((b, x.key, x.loc(i), name, t, int(definite), screen(i, w)))
        for i, r in lex.items():
            if r not in LINKED | {"names", "easts"}:
                continue
            for j in range(max(0, i - 150), min(len(w), i + 151)):
                if j == i or j not in lex:
                    continue
                m = lex[j]
                if r not in LINKED and {r, m} != {"names", "easts"}:
                    continue
                if r in LINKED and m in LINKED and j < i or r == "easts":
                    continue
                if r in LINKED and m in LINKED and r != m:
                    required = all(ROLES[w[h]][1] for h in (i, j))
                    exact = int(
                        i + 2 == j
                        and w[i + 1] == "في"
                        and required
                        and w[i].endswith("ين")
                        and w[j].endswith("ين")
                    )
                    near.append(
                        (
                            b,
                            x.key,
                            x.loc(i),
                            x.loc(j),
                            w[i],
                            w[j],
                            j - i,
                            r,
                            m,
                            int(required),
                            exact,
                            int(x.at[i][0] == x.at[j][0]),
                        )
                    )
                    for h in SHORT:
                        if j - i <= h:
                            c[r + "_then_" + m + "_" + str(h)] += 1
                    if exact:
                        c[r + "_fi_" + m] += 1
                links.append(
                    (
                        b,
                        x.key,
                        x.loc(i),
                        r,
                        w[i],
                        x.loc(j),
                        m,
                        w[j],
                        j - i,
                        int(x.at[i][0] == x.at[j][0]),
                    )
                )
    counterparts(evidence, crosses)
    for b in counts:
        keys = {k for k, v in evidence.items() if any(z[0] == b for z in v)}
        counts[b]["types"] = len(keys)
        counts[b]["different_types"] = sum(k != m for k, m in keys)
        counts[b]["both_orders_internal_types"] = sum((m, k) in keys and k < m for k, m in keys)
    write("dual-in.csv", "panel key at left right bare_left bare_right same_paragraph", dualrows)
    write("crossed.csv", "panel x y opposite n opposite_n occurrences returns", crosses)
    write("line-duals.csv", "panel key at class token article cues150", lexical)
    write("line-links.csv", "panel key at class token near class2 token2 delta same_paragraph", links)
    write(
        "line-proximity.csv",
        "panel key first second a b gap class1 class2 articles exact same_paragraph",
        near,
    )
    write("line-numbers.csv", "panel key line number word marker cues150", numbered)
    dump(
        "lines.json",
        dict(
            counts=counts,
            crossed_different=sum(q[1] != q[2] for q in crosses),
            crossed_same=sum(q[1] == q[2] for q in crosses),
        ),
    )


if __name__ == "__main__":
    analyse(inputs(sys.argv[1:]))
