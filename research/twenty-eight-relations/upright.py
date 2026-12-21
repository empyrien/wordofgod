"""Distinguish prose order, reconstructed order, and the two alifs in the upright-letter proposal."""

import sys
from collections import Counter, defaultdict
from itertools import chain
from pathlib import Path
import re
from names import dump, write
from point_name import LETTER, POINT
from school import samples
from sources import works
from forecast import brl

HA = set("به")
BAA = HA | {"ا"}
G = {**LETTER, **{k: k for k in BAA}}
UP = re.compile("قائم|مستقيم|منتصب")
FLAT = re.compile("بسط|مبسوط|مدود|راقد|نائم")
REL = {"قبل": 1, "بعد": -1, "منقبل": 1, "منبعد": -1, "پيش": 1, "پس": -1}
GLOSS = re.compile(
    r"\w*بهاء\w*|\w*اسم(?: ال)?(?:اعظم|مخزون|مكنون)\w*|\w*اسم (?:ال)?(?:اعظم|مخزون|مكنون)\w*|\w*اسم\w*"
)


def gloss(w):
    return " ".join(GLOSS.findall(" ".join(w)))


def feature(x, i):
    words = " ".join(x.w[i + 1 : i + 3])
    return (
        int(bool(UP.search(words))),
        int(bool(FLAT.search(words))),
        int(any(POINT.fullmatch(t) for t in x.w[i + 1 : i + 13])),
    )


def same(x, i, j):
    return int(x.at[i][0] == x.at[j][0])


def go(x, rows):
    w = x.w
    if not any(a in G for a in w):
        return
    letters = [(i, LETTER[t]) for i, t in enumerate(w) if t in LETTER]
    paragraph = defaultdict(list)
    for i, s in enumerate(w):
        paragraph[x.at[i][0]].append(s)
    for s, (i, c) in enumerate(letters):
        if c not in BAA:
            continue
        fo = letters[s : s + 3]
        if len(fo) > 1 and fo[1][0] > i + 12:
            fo = fo[:1]
        if len(fo) > 2 and fo[2][0] > fo[1][0] + 12:
            fo = fo[:2]
        j = fo[-1][0]
        seq = "".join(t for p, t in fo)
        if c == "ا" and feature(x, i)[0]:
            rows["upright"].append(
                (
                    x.key,
                    x.loc(i),
                    " ".join(w[i : i + 3]),
                    seq,
                    x.refs([p for p, v in fo]),
                    same(x, i, j),
                    int(j - i <= 12),
                    int(seq in ("اهب", "اها")),
                    int(seq == "اهب" or seq == "اها" and feature(x, j)[1:] == (1, 1)),
                    gloss(w[j + 1 : j + 41]),
                )
            )
        if set(seq) == BAA or seq.count("ا") == 2 and "ه" in seq:
            pos = [p for p, v in fo]
            signs = [feature(x, p) for p in pos]
            rows["triple"].append(
                (
                    x.key,
                    x.loc(i),
                    seq,
                    x.refs(pos),
                    same(x, i, j),
                    *["".join(str(g[n]) for g in signs) for n in range(3)],
                    " ".join(w[i : j + 3]),
                    gloss(w[j + 1 : j + 41]),
                    gloss(paragraph[x.at[j][0]]) if same(x, i, j) else "",
                )
            )
        if c == "ا" and (
            UP.search(" ".join(w[i + 1 : i + 3])) or FLAT.search(" ".join(w[i + 1 : i + 3]))
        ):
            rows["alif"].append(
                (
                    x.key,
                    x.loc(i),
                    " ".join(w[i : i + 3]),
                    *feature(x, i),
                    seq,
                    x.refs([p for p, v in fo]),
                    same(x, i, j),
                    " ".join(
                        x.loc(p)
                        for p, t in letters[max(0, s - 5) : s + 6]
                        if t == "ا" and 0 < abs(p - i) <= 80
                    ),
                    " ".join(
                        a for a in w[max(0, i - 40) : i + 41] if "هاء" in a or "باء" in a or "بها" in a
                    ),
                )
            )
    for k, t in enumerate(w):
        if t not in REL or k < 1 or k + 1 >= len(w):
            continue
        for i in range(k - 1, max(-1, k - 12), -1):
            if w[i] not in G:
                continue
            if G[w[i]] not in BAA:
                break
            for j in range(k + 1, min(k + 12, len(w))):
                if w[j] not in G:
                    continue
                if j - i <= 12 and G[w[j]] in BAA and G[w[i]] != G[w[j]]:
                    pair = G[w[i]] + G[w[j]]
                    kind = "".join("F" if w[p] in LETTER else "G" for p in (i, j))
                    rows["priority"].append(
                        (
                            x.key,
                            x.loc(i),
                            x.loc(j),
                            kind,
                            t,
                            pair,
                            pair[:: REL[t]],
                            j - i,
                            same(x, i, j),
                            " ".join(w[i : j + 1]),
                        )
                    )
                break
            break
    pairs = [(i, t) for i, t in letters if t in HA]
    for r, (i, t) in enumerate(pairs):
        for j, u in pairs[r + 1 :]:
            if j - i > 40:
                break
            if u == t:
                continue
            orders = [REL[a] for a in w[i + 1 : j] if a in REL]
            pair = t + u
            rows["letter"].append(
                (
                    x.key,
                    x.loc(i),
                    x.loc(j),
                    pair,
                    j - i,
                    same(x, i, j),
                    " ".join(a for a in w[i + 1 : j] if a in REL),
                    pair[:: orders[0]] if len(orders) == 1 else "",
                    " ".join(w[i : j + 1]) if orders else "",
                )
            )


def main(path, school, official):
    rows = defaultdict(list)
    for x in chain(works(Path(path)), samples(Path(school)), brl(Path(official))):
        go(x, rows)
    for key, header in [
        ("priority", "work first last forms operator visible stated gap same_p phrase"),
        ("letter", "work first last visible gap same_p operator stated phrase"),
        ("upright", "work start phrase next refs same_p within12 sequence flat_point name40"),
        ("triple", "work start letters refs same_p upright flat point12 phrase name40 name_p"),
        ("alif", "work start phrase upright flat point12 next refs same_p nearby other"),
    ]:
        write(
            "shape-" + key + ".csv",
            "panel " + header,
            [(k[:2] if k[0].isupper() else "BRL", k, *r) for k, *r in rows[key]],
        )
    result = {}
    for a in ("BB", "BH", "SA", "SK", "BRL"):

        def select(key):
            return [r for r in rows[key] if (r[0][:2] if r[0][0].isupper() else "BRL") == a]

        visible = defaultdict(set)
        stated = defaultdict(set)
        for k, _, _, pair, _, _, t, d, _ in select("letter"):
            visible[k].add(pair)
            if d:
                stated[k].add(d)
        result[a] = dict(
            triples=Counter(r[2] for r in select("triple")),
            following=Counter(r[3] for r in select("upright")),
            explicit=Counter(r[6] for r in select("priority") if r[3] == "FF" and r[7] == 2),
            word_order_both=sorted(k for k, v in visible.items() if len(v) == 2),
            semantic_both=sorted(k for k, v in stated.items() if len(v) == 2),
        )
    dump("shape-summary.json", result)


if __name__ == "__main__":
    main(*sys.argv[1:])
