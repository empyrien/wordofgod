"""Compare the explicitly named sides of the Point with the older throne.
Retain source coordinates even when a split article is joined for the sensitivity reading.
"""

from collections import Counter, defaultdict
from itertools import chain, permutations
from pathlib import Path
import sys
import re
from names import write, dump
from school import samples
from sources import works
from square import ANGEL, ACT, LAY, BOUNDARY, GRID, fragment, windows
from gems import ROLE
from colours import index, COL
from acts import VERB, FORM

SIDE = {w: "R" if t == "1" else "L" for w, t in LAY.items() if t in "12"}
SIDE.update(
    {
        a + b: q
        for a in ["", "و", "ف", "ال", "وال", "فال", "بال", "وبال"]
        for b, q in [
            ("ايمن", "R"),
            ("ايسر", "L"),
            ("شمال", "L"),
            ("يسار", "L"),
            ("يمين", "R"),
            ("ميمنة", "R"),
            ("ميسرة", "L"),
            ("ميمنه", "R"),
            ("ميسره", "L"),
        ]
    }
)
# Keep spelling families separate from verbs. A bare Arabic root can have either sense.
NOUN = FORM | index(
    (
        "خلق ايجاد خلقة خلقت انشاء",
        "رزق ارزاق ارتزاق",
        "موت ممات اماته اماتة",
        "حياة حيوة حياه حيوه احياء",
    )
)
ANG = {t: "1243"[int(c) - 1] for t, c in ANGEL.items()}
MIK = re.compile(r"مي[كقخ](?:ا|اي|ا?ئ|ء|ي|ءي|ا?ئي|ايي|ا?ءي|يا|ايئ)?ل|مي[كقخ].{0,2}يل")
CHOICES = {
    "colour": BOUNDARY,
    "base": COL,
    "role": ROLE,
    "act": ACT,
    "verb": VERB,
    "noun": NOUN,
    "angel": ANG,
    "side": SIDE,
}
COSMOS = {"point": "RLRL", "throne": "RRLL"}
EXT = {w for idx in CHOICES.values() for w in idx}
START = {
    "الا",
    "والا",
    "فالا",
    "للا",
    "بالا",
    "كالـا",
    "ال",
    "وال",
    "فال",
    "بال",
    "لل",
    "وبالا",
    "و",
    "ف",
    "ب",
    "ل",
}
HEAD = {"الا", "والا", "فالا", "للا", "بالا", "وبالا", "ال"}


def side_pattern(s, key):
    return "".join(COSMOS[key][int(c) - 1] for c in s)


def render(z):
    return "".join(q for i, q in z)


def scope(z, a, b):
    return [(i, t) for i, t in z if a <= i <= b]


def coordinates(x, rows):
    w = x.w
    values = defaultdict(list)
    parts = set()
    for i, t in enumerate(w):
        if any(k in t for k in ("ميك", "ميخ", "ميق")):
            if MIK.search(t) or t in ANG:
                rows["michael"].append((x.key, x.loc(i), t, int(t in ANG), fragment(x, i, i)))
        # Only recover the specified article break. Do not fuse arbitrary letters into words.
        if t in HEAD and i + 1 < len(w) and x.at[i + 1][0] == x.at[i][0]:
            together = t + w[i + 1]
            if together in BOUNDARY or together in SIDE:
                rows["joined"].append((x.key, x.loc(i), t, w[i + 1], together, fragment(x, i, i + 1)))
                t = together
                parts.add(i + 1)
        if i in parts or t not in EXT:
            continue
        for k, z in CHOICES.items():
            if t in z:
                values[k].append((i, z[t]))
    return values


def pairs(x, items, kind, rows):
    sides = items["side"]
    tags = items[kind]
    if not sides or not tags:
        return
    assoc = []
    for k, (i, t) in enumerate(tags):
        left = max(i - 6, tags[k - 1][0] + 1 if k else 0)
        right = min(i + 6, tags[k + 1][0] - 1 if k + 1 < len(tags) else len(x.w) - 1)
        q = [(j, u) for j, u in sides if left <= j <= right and x.at[i][0] == x.at[j][0]]
        if not q:
            continue
        d = min(abs(i - j) for j, u in q)
        for j, u in q:
            closest = abs(i - j) == d
            if closest:
                assoc.append((i, t, j, u))
            rows["sides"].append(
                (
                    x.key,
                    kind,
                    x.loc(i),
                    x.loc(j),
                    x.w[i],
                    x.w[j],
                    t,
                    u,
                    j - i,
                    int(closest),
                    int(side_pattern(t, "point") == u),
                    int(side_pattern(t, "throne") == u),
                    fragment(x, min(i, j), max(i, j)),
                )
            )
    for a, (i, t, j, u) in enumerate(assoc):
        for b, (k, p, locus, v) in enumerate(assoc[a + 1 :], a + 1):
            if k - i > 150:
                break
            if i == k or p == t or j == locus:
                continue
            z = t + p
            rows["double"].append(
                (
                    x.key,
                    kind,
                    x.loc(i),
                    x.loc(k),
                    z,
                    u + v,
                    int(side_pattern(z, "point") == u + v),
                    int(side_pattern(z, "throne") == u + v),
                    int(x.at[i][0] == x.at[k][0]),
                    fragment(x, min(i, j), max(k, locus), 3, 3),
                )
            )


def relations(x, items, target, rows):
    # Every unblocked role -> act or angel, retaining forms for reading.
    roles = dict(items["role"])
    sequence = items[target]
    if not roles or not sequence:
        return
    matches = []
    last = -1
    for i, t in sequence:
        a = next((k for k in range(i - 1, max(i - 5, last, -1), -1) if k in roles), None)
        last = i
        if a is None or x.at[i][0] != x.at[a][0]:
            continue
        slots = roles[a] + t
        matches.append((a, roles[a], i, t))
        rows["links"].append(
            (x.key, target, x.loc(a), x.loc(i), slots, i - a, x.w[a], x.w[i], fragment(x, a, i, 3, 3))
        )
    for start, (a, f, _, _) in enumerate(matches):
        for count in (2, 3, 4):
            chosen = matches[start : start + count]
            if len(chosen) < count:
                break
            end = chosen[-1][2]
            if end - a > 150:
                break
            z = "".join(r[1] for r in chosen)
            v = "".join(r[3] for r in chosen)
            if len(set(z)) < count or len(set(v)) < count:
                break
            d = dict(zip(z, v))
            link = "".join(d.get(k, "-") for k in "1234")
            rows["sets"].append(
                (
                    x.key,
                    target,
                    x.loc(a),
                    x.loc(end),
                    count,
                    z,
                    v,
                    link,
                    int(x.at[a][0] == x.at[end][0]),
                    fragment(x, a, end, 4, 4),
                )
            )


def series(x, items, kind, rows):
    z = items[kind]
    for k, q in windows(z):
        a, b = q[0][0], q[-1][0]
        idx = render(q)
        same = x.at[a][0] == x.at[b][0]
        for r in (40, 150):
            st = a - r
            en = b + r
            observed = {
                n: render(scope(items[n], st, en))
                for n in ("colour", "base", "role", "angel", "verb", "noun", "side")
            }
            links = [
                (n, t)
                for n, t in observed.items()
                if n not in (kind, "base") and (kind != "base" or n != "colour") and GRID <= set(t)
            ]
            spatial = {"L", "R"} <= set(observed["side"])
            if r == 150 and not spatial and not links and kind not in ("colour", "angel"):
                continue
            if kind in ("verb", "noun") and not GRID <= set(observed["role"]) and not spatial:
                continue
            rows["series"].append(
                (
                    x.key,
                    kind,
                    x.loc(a),
                    x.loc(b),
                    idx,
                    r,
                    int(same),
                    int(spatial),
                    side_pattern(idx, "point"),
                    side_pattern(idx, "throne"),
                    *observed.values(),
                    fragment(x, a, b, 1, 1)[:450],
                )
            )


def main(coll, school):
    rows = defaultdict(list)
    for x in chain(works(Path(coll)), samples(Path(school))):
        if x.key[:2] not in ("BB", "BH", "SA", "SK", "AB"):
            continue
        items = coordinates(x, rows)
        for k in ("verb", "noun", "angel"):
            relations(x, items, k, rows)
        for k in ("colour", "role", "act", "angel"):
            pairs(x, items, k, rows)
        for k in ("colour", "base", "role", "verb", "noun", "angel"):
            series(x, items, k, rows)
    files = [
        ("joined", "corner-breaks.csv", "work position first second revised context"),
        ("michael", "michael.csv", "work position form exact context"),
        (
            "sides",
            "corner-sides.csv.gz",
            "work family sign direction word marker role side gap nearest point throne context",
        ),
        (
            "double",
            "corner-doubles.csv.gz",
            "work family start end pair sides point throne same_p context",
        ),
        ("links", "corner-links.csv.gz", "work family start end code gap station result context"),
        (
            "sets",
            "corner-linked.csv",
            "work family start end length stations events map same_p context",
        ),
        (
            "series",
            "corner-runs.csv.gz",
            "work family start end order radius same_p separate point throne colours base roles angels verbs nouns sides context",
        ),
    ]
    for k, path, head in files:
        write(path, head, rows[k])
    full = [q for q in rows["sets"] if q[4] == 4]
    assert any(z[0] == "BB00003" and z[1] == "verb" and z[7] == "1234" for z in full), full[:2]
    assert any(z[0] == "BB00003" and z[1] == "angel" and z[7] == "1234" for z in full)
    assert any(
        z[0] == "BB00003" and z[1] == "colour" and z[2].startswith("326.") and z[4] == "1234"
        for z in rows["series"]
    )
    out = {}
    for p in ("BB", "BH", "SA", "SK", "AB"):
        out[p] = dict(
            four=Counter(z[1] + " " + z[7] for z in full if z[0][:2] == p),
            few=Counter((z[1] + " " + str(z[4])) for z in rows["sets"] if z[0][:2] == p),
            doubles=Counter(z[1] + str(z[6]) + str(z[7]) for z in rows["double"] if z[0][:2] == p),
            point=Counter(
                z[1] + " " + z[4]
                for z in rows["series"]
                if z[0][:2] == p and z[1] == "colour" and z[5] == 40 and z[7]
            ),
        )
    out["layouts"] = {
        "".join(perm): [side_pattern(perm, k) for k in COSMOS] for perm in permutations("1234")
    }
    dump("corners.json", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
