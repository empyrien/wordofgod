"""The roles on either side of في. Identify lexical twins, tense and exceptions by reading."""

from collections import defaultdict, Counter
import re
import sys
from names import panel, inputs, write, dump

FIRST = {"اول": "1", "اولي": "1", "اولى": "1", "اخر": "2", "اخري": "2", "اخرى": "2"}
TERMS = {
    q + p + t + s: (a, s)
    for t, a in (
        ("ابدع", "E"),
        ("اقدر", "P"),
        ("بارئ", "B"),
        ("باري", "B"),
        ("بارء", "B"),
        ("موجد", "M"),
    )
    for p in ("", "ال", "ب", "بال", "ك", "ل", "لل")
    for q in ("", "ف", "و")
    for s in ("", "ين", "ون", "ها", "ه", "هما", "نا", "ي", "ك")
}
# Keep الله as its own token and recover compound أولىفي where present.
HEAD = re.compile("^[وف]?(?:ال)?(اول[يى]?|اخر[يى]?)(في)?$")


def label(t):
    m = HEAD.fullmatch(t)
    return (FIRST[m[1]], bool(m[2])) if m else ("", False)


def forms(w, i):
    if not ("اول" in w[i] or "اخر" in w[i]):
        return
    a, attached = label(w[i])
    if not a:
        return
    j = i + 1
    if attached:
        yield a, j
    elif j < len(w):
        if w[j] in ("في", "فى", "وفي", "ففي"):
            yield a, j + 1
        elif w[j].startswith("في") and len(w[j]) > 2:
            yield a, j


def screen(x, rows):
    w = x.w
    terms = []
    links = []
    for i, t in enumerate(w):
        if t in TERMS:
            a, s = TERMS[t]
            if s not in ("ين", "ون"):
                terms.append((i, a))
        if "اول" not in t and "اخر" not in t:
            continue
        for a, j in forms(w, i):
            if j + 1 >= len(w):
                continue
            obj = w[j].removeprefix("في") if j == i + 1 and "في" not in t else w[j]
            b, _ = label(w[j + 1])
            if b:
                links.append((i, j + 1, a + b, obj))
    for ix, (i, h, ab, obj) in enumerate(links):
        rows["one"].append(
            (panel(x), x.key, x.loc(i), x.loc(h), ab, obj, w[i - 1] if i else "", w[i], w[h])
        )
        for j, k, cd, other in links[ix + 1 :]:
            if j - i > 40:
                break
            if h >= j:
                continue
            p = w[i - 1] if i else ""
            q = w[j - 1]
            rows["two"].append(
                (
                    panel(x),
                    x.key,
                    x.refs([i, h, j, k]),
                    ab + cd,
                    obj,
                    other,
                    p,
                    q,
                    int(p == q),
                    int(obj == other),
                    int(ab != cd and ab == cd[::-1]),
                    int(x.at[i][0] == x.at[k][0]),
                    " ".join(w[i : h + 1]),
                    " ".join(w[j : k + 1]),
                )
            )
    for ix, (i, a) in enumerate(terms):
        for j, b in terms[ix + 1 :]:
            if j - i > 40:
                break
            if a + b not in ("BM", "MB", "EP", "PE"):
                continue
            double = int(
                w[i + 1 : i + 2] == ["ال" + w[i] + "ين"] and w[j + 1 : j + 2] == ["ال" + w[j] + "ين"]
            )
            rows["words"].append(
                (
                    panel(x),
                    x.key,
                    x.loc(i),
                    x.loc(j),
                    a + b,
                    j - i,
                    w[i],
                    w[j],
                    int(x.at[i][0] == x.at[j][0]),
                    double,
                    " ".join(w[max(0, i - 2) : i + 2]),
                    " ".join(w[max(0, j - 2) : j + 2]),
                )
            )


def main(*args):
    rows = defaultdict(list)
    for x in inputs(args):
        screen(x, rows)
    for k, name, h in [
        ("one", "one-temple.csv", "panel work left right ab noun lead first second"),
        (
            "two",
            "two-temples.csv",
            "panel work positions pattern obj1 obj2 lead1 lead2 lead_same obj_same reversed same_p phrase1 phrase2",
        ),
        ("words", "makers.csv", "panel work left right pattern gap first last same_p double a b"),
    ]:
        write(name, h, rows[k])
    result = {}
    for a in sorted({r[0] for r in rows["words"] + rows["one"]}):
        s = [r for r in rows["two"] if r[0] == a]
        result[a] = dict(
            singles=sum(r[0] == a for r in rows["one"]),
            pairs=len(s),
            reciprocal=sum(r[10] for r in s),
            same_noun=sum(r[9] * r[10] for r in s),
            both_nouns=sum(r[8] * r[9] * r[10] for r in s),
            words=Counter(r[4] for r in rows["words"] if r[0] == a),
            doubled=sum(r[9] for r in rows["words"] if r[0] == a),
        )
    dump("temples.json", result)


if __name__ == "__main__":
    main(*sys.argv[1:])
