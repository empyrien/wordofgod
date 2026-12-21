"""Read local before/after grammar separately from colour placement, functions and angels."""

from collections import Counter, defaultdict
from itertools import chain, permutations
import sys
from pathlib import Path
from names import write, dump
from sources import works
from school import samples
from colours import index, COL, ADDED
from gems import A, ROLE, PLAIN, GEM, D, positions
from directions import ALIASES

ANGEL = index(
    (
        "جبريل جبرئيل جبرائيل جبرايل جبرئل جبرييل جبرءيل جبرءل جبراليل",
        "ميكائيل ميكاييل ميكئيل ميكايل ميكال ميكائل ميكئل ميكاءيل",
        "اسرافيل اسرافئيل اسرفيل اسراڤيل اسرافييل",
        "عزرائيل عزرئيل عزرايل عزراييل عزرايل عزرائل عزرئل عزرايل عزراليل",
    )
)
ACT = A | index(
    (
        "خلق ايجاد خلقة خلقت انشاء",
        "رزق ارزاق ارتزاق",
        "موت ممات اماته اماتة",
        "حياة حيوة حياه حيوه احياء",
    )
)
LAY = index(
    (
        "يمين يمن ايمن يمني راست يمينها يمينه",
        "يسار يسر ايسر يسري شمال شماله شمالها چپ",
        "فوق فوقه فوقها اعلي عليا اعلاه بالا",
        "تحت تحته تحتها اسفل اسفله پايين زير",
    )
)
THRONE = index(("عرش عرشه كرسي كرسيه عرشا", "ركن اركان ركنه اركانه قوائم"))
LINK = {
    p + t: v
    for p in ("", "و", "ف", "ب", "من")
    for t, v in [("قبل", "B"), ("بعد", "A"), ("پس", "A"), ("پيش", "B")]
}
BOUNDARY = COL | ADDED | index(("بيض بياض", "صفر", "خضر", "حمر"))
GRID = set("1234")
VERTICAL = {"3421", "1243", "2134", "4312"}


def square():
    r = []
    for first, second in permutations(["12", "34"]):
        for a in "BA":
            for b in "BA":
                phrase = (first if a == "B" else first[::-1]) + (second if b == "B" else second[::-1])
                circ = all(
                    set([i, j]) not in [{"1", "4"}, {"2", "3"}]
                    for i, j in zip(phrase, phrase[1:] + phrase[0])
                )
                assert (a != b) == circ == (phrase in VERTICAL)
                r.append((first + second, a, b, phrase, int(circ)))
    write("square-options.csv", "fixed left right text perimeter", r)


def fragment(x, i, j, left=5, right=5):
    return " ".join(x.w[max(0, i - left) : j + right + 1])


def seq(w, L):
    return "".join(L[t] for t in w if t in L)


def windows(z, n=150):
    for k in range(len(z) - 3):
        q = z[k : k + 4]
        if q[-1][0] - q[0][0] <= n and {r for i, r in q} == GRID:
            yield k, q


def lex(x, rs):
    w = x.w
    key = x.key
    cs = positions(w, BOUNDARY)
    locs = {p for p, t in cs}
    vocab = {
        "colour": BOUNDARY,
        "role": ROLE,
        "name": PLAIN,
        "devotion": D,
        "element": ALIASES["elements"],
        "gem": GEM,
    }
    prev = None
    for i, t in enumerate(w):
        if t not in LINK or not i or i + 1 == len(w):
            continue
        if x.at[i - 1][0] != x.at[i + 1][0]:
            continue
        a, b = w[i - 1], w[i + 1]
        fam = " ".join(k for k, gr in vocab.items() if a in gr and b in gr)
        rs["words"].append((key, x.loc(i), a, t, b, fam))
        if prev is not None and 3 <= i - prev <= 12 and x.at[prev][0] == x.at[i][0]:
            p = prev
            terms = (w[p - 1], w[p + 1], w[i - 1], w[i + 1])
            matched = " ".join(k for k, gr in vocab.items() if all(u in gr for u in terms))
            v = "".join(BOUNDARY.get(q, "-") for q in terms)
            rs["pairs"].append(
                (
                    key,
                    x.loc(p),
                    x.loc(i),
                    i - p,
                    LINK[w[p]] + LINK[w[i]],
                    len(set(terms)),
                    matched,
                    v,
                    int(v in VERTICAL),
                    fragment(x, p - 1, i + 1, 0, 0),
                )
            )
        prev = i
    for kind, lut in [("colours", BOUNDARY), ("stations", ROLE), ("names", PLAIN)]:
        pts = cs if kind == "colours" else positions(w, lut)
        for (a, u), (b, v) in zip(pts, pts[1:]):
            if u == v or b - a > 12:
                continue
            inside = seq(w[a + 1 : b], LAY)
            if inside:
                rs["edges"].append((key, kind, x.loc(a), x.loc(b), u + v, inside, fragment(x, a, b)))
        for k, g in windows(pts):
            a, b = g[0][0], g[-1][0]
            z = w[max(0, a - 40) : b + 41]
            labels = "".join(t for _, t in g)
            layout = seq(z, LAY)
            throne = seq(z, THRONE)
            if kind != "colours" and not (layout or throne or set(seq(z, BOUNDARY)) == GRID):
                continue
            following = "".join(t for i, t in pts[k + 4 : k + 7] if i - b <= 150)
            rs["views"].append(
                (
                    key,
                    kind,
                    x.loc(a),
                    x.loc(b),
                    labels,
                    b - a,
                    following,
                    layout,
                    throne,
                    int(set(layout) == GRID),
                    seq(z, BOUNDARY),
                    seq(z, ANGEL),
                    seq(z, ACT),
                    seq(z, PLAIN),
                    seq(z, GEM),
                    seq(z, D),
                    seq(z, LINK),
                )
            )
            if kind == "colours" and (labels in {"4132", "1423", "4123"} or (throne and layout)):
                rs["specific"].append(
                    (
                        key,
                        x.loc(a),
                        x.loc(b),
                        labels,
                        seq(w[a : b + 1], ACT),
                        seq(w[a : b + 1], ANGEL),
                        fragment(x, a, b, 4, 4),
                    )
                )
    for k in range(len(cs) - 15):
        a, b = cs[k][0], cs[k + 15][0]
        z = "".join(q for i, q in cs[k : k + 16])
        if b - a <= 600 and all(set(z[i : i + 4]) == GRID for i in range(0, 16, 4)):
            rs["groups"].append(
                (key, x.loc(a), x.loc(b), z, int(len(set(z[i : i + 4] for i in range(0, 16, 4))) == 1))
            )
    for i, g in cs:
        for j in range(max(0, i - 12), min(len(w), i + 13)):
            if w[j] in PLAIN:
                rs["writing"].append(
                    (
                        key,
                        x.loc(i),
                        x.loc(j),
                        g,
                        PLAIN[w[j]],
                        j - i,
                        int(any(m in locs for m in range(min(i, j) + 1, max(i, j)))),
                        fragment(x, min(i, j), max(i, j), 3, 3),
                    )
                )


def messengers(x, rs):
    w = x.w
    z = positions(w, ANGEL)
    if not z:
        return
    key = x.key
    for i, t in z:
        p = w[max(0, i - 40) : i + 41]
        rs["names"].append(
            (
                key,
                x.loc(i),
                w[i],
                t,
                seq(p, ACT),
                seq(p, BOUNDARY),
                seq(p, THRONE),
                fragment(x, i, i, 9, 9),
            )
        )
    # all windows, allowing a name to recur, one shortest completion per left endpoint
    for k, (a, t) in enumerate(z):
        order = ""
        for j, (b, u) in enumerate(z[k:], k):
            if b - a > 150:
                break
            if u not in order:
                order += u
            if len(order) == 4:
                s = w[max(0, a - 40) : b + 41]
                rs["four"].append(
                    (
                        key,
                        x.loc(a),
                        x.loc(b),
                        order,
                        j - k + 1,
                        seq(s, ACT),
                        seq(s, BOUNDARY),
                        seq(s, THRONE),
                        fragment(x, a, b, 9, 9),
                    )
                )
                break


def main(coll, school, comparison=None):
    square()
    r = defaultdict(list)
    for x in chain(works(Path(coll), comparison), samples(Path(school))):
        if x.key[:2] in ("BB", "BH", "AB", "SK", "SA"):
            lex(x, r)
            messengers(x, r)
    for k, path, h in [
        ("names", "angels.csv.gz", "id at form who acts colours throne context"),
        ("four", "four-angels.csv", "id start end order size acts colours throne context"),
        ("words", "before-after.csv.gz", "id at first how second family"),
        (
            "pairs",
            "square-grammar.csv.gz",
            "id start end gap links different family colours perimeter clause",
        ),
        ("edges", "square-edges.csv", "id family start end pair between text"),
        (
            "views",
            "square-groups.csv.gz",
            "id family start end order gap next3 position throne all4 colours angels acts inscriptions gems devotion grammar",
        ),
        ("specific", "specific-colours.csv.gz", "id start end order acts angels text"),
        ("groups", "sixteen-colours.csv", "id start end colours same"),
        ("writing", "square-inscriptions.csv", "id colour_at name_at colour name gap blocked context"),
    ]:
        write(path, h, r[k])
    result = {}
    for pn in ("BB", "BH", "SA", "SK", "AB"):

        def rows(k):
            return [q for q in r[k] if q[0][:2] == pn]

        colours = [q for q in rows("views") if q[1] == "colours"]
        result[pn] = dict(
            all=Counter(q[4] for q in rows("pairs")),
            noncolour=Counter(q[4] for q in rows("pairs") if "-" * 4 == q[7]),
            four=Counter(q[4] for q in rows("pairs") if set(q[7]) == GRID),
            angles=Counter(q[7] for q in rows("pairs") if set(q[7]) == GRID),
            all_spatial=Counter(q[1] for q in rows("views") if q[9]),
            vertical=Counter(q[4] for q in colours if q[4] in VERTICAL),
            next=Counter(q[6] for q in colours if q[4] == "1234"),
            groups=len(rows("groups")),
            angels=Counter(q[3] for q in rows("names")),
            angel_orders=Counter(q[3] for q in rows("four")),
            inscriptions=Counter(q[3] + q[4] for q in rows("writing") if not q[6]),
        )
    dump("square.json", result)


if __name__ == "__main__":
    main(*sys.argv[1:])
