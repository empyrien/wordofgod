"""The Point, the two consonants and the inherited clause. PI, BRL, and Shaykhī controls."""

import re
import sys
from pathlib import Path
from itertools import chain
from collections import Counter
from bisect import bisect_right
from names import write, dump, panel
from sources import works
from school import samples
from forecast import brl
from rectangle import ABC
from dust import WIDE, BA, HA

LETTER = {
    f + p + w: c
    for c, name in zip(
        ABC + "ء",
        "الف باء جيم دال هاء واو زاي حاء طاء ياء كاف لام ميم نون سين عين فاء صاد قاف راء شين تاء ثاء خاء ذال ضاد ظاء غين همزة".split(),
    )
    for w in ((name, "همزه") if c == "ء" else (name,))
    for f in ("", "و", "ف")
    for p in ("", "ال", "ب", "بال", "ك", "كال", "ل", "لل")
    if not (c == "ه" and p == "ب")  # بهاء is a name. Do not promote it to a letter by default.
}
POINT = re.compile("^[وف]?(?:ب|ك|ل)?(?:ال|ل)?نقط[ةه]$")
PAIR = set("به")
EXPOSED = {"BH00388", "BH01787", "BH02215"}
PRIOR = {"BH00550", "BH04736", "BB00012"}


def status(k):
    if k in EXPOSED:
        return "starting"
    if k in PRIOR:
        return "known_quote"
    return "other"


def symbols(x):
    return [
        (i, "P" if POINT.fullmatch(s) else LETTER[s])
        for i, s in enumerate(x.w)
        if "نقط" in s and POINT.fullmatch(s) or s in LETTER
    ]


def match_words(w):
    return " ".join(
        t
        for t in w
        if re.search(
            "فصل|استقر|اقتر|اتصل|تركيب|ركب|برز|بارز|ظهر|ظاهر|بسط|وصل|اقام|[تب]قديم|تقدم|تاخر|عكس|قلب|انقلاب|اول|بعد|قبل",
            t,
        )
    )


def singular(x, stre, i, j, k, kind, letters):
    w = x.w
    region = w[i : j + 1] if k is not None else w[i : j + 4]
    z = letters[:]
    lead = w[max(i - 3, 0) : i]
    between = w[j + 1 : k] if k is not None else []
    slot = k if k is not None else j
    nextname = w[slot + 1 : slot + 41]
    return (
        x.key,
        x.loc(i),
        x.loc(j),
        x.loc(k) if k is not None else "",
        status(x.key),
        kind,
        stre,
        z,
        j - i,
        k - j if k is not None else "",
        int(bool(lead and "فصل" in lead[-1])),
        int(any("فصل" in a for a in lead)),
        int(any("استقر" in a for a in between)),
        int(any("بهاء" in a for a in nextname)),
        match_words(lead + region + between),
        int(x.at[i][0] == x.at[slot][0]),
    )


def read(x, rows, full, formula, dust, explain):
    candidates = symbols(x)
    ind = [p for p, _ in candidates]
    parts = [(i, c) for i, c in candidates if c in PAIR or c == "P"]
    spelling = [(i, c) for i, c in candidates if c != "P"]
    for a, (i, c) in enumerate(parts):
        if c != "P" or a + 1 >= len(parts):
            continue
        j, b = parts[a + 1]
        if b == "P" or j - i > 12:
            continue
        k = None
        t = ""
        if a + 2 < len(parts):
            pos, f = parts[a + 2]
            if pos <= j + 12 and f != "P":
                k = pos
                t = f
        end = k if k is not None else j
        extra = "".join(ch for _, ch in candidates[bisect_right(ind, i) : bisect_right(ind, end)])
        rows.append(singular(x, b + t, i, j, k, "strict" if extra == b + t else "intervening", extra))
    for a, (i, c) in enumerate(spelling):
        if c not in PAIR:
            continue
        sub = spelling[a : a + 4]
        seq = "".join(v for p, v in sub)
        if seq[:2] not in ("به", "هب"):
            continue
        j = sub[1][0]
        if j - i > 40:
            continue
        short = 0
        for h in range(1, len(sub)):
            if sub[h][0] - sub[h - 1][0] > 12:
                break
            short = h
        near = spelling[a : a + short + 1]
        state = "".join(y for p, y in near)
        full.append(
            (
                x.key,
                x.loc(i),
                x.loc(j),
                seq[:2],
                j - i,
                state,
                x.refs([d for d, t in near]),
                status(x.key),
                int(x.at[i][0] == x.at[j][0]),
                int(state in ("بهاء", "هباء")),
            )
        )
    if not any("نقط" in t or "هاء" in t or "هباء" in t for t in x.w):
        return
    for i, t in enumerate(x.w):
        if "نقط" in t and any(LETTER.get(h) == "ه" for h in x.w[i + 1 : i + 10]):
            s = x.w[i : i + 20]
            w = " ".join(s)
            if "اشباع" in w or "انشقاق" in w or "البينون" in w or "بارز" in w and "الف" in w:
                formula.append(
                    (
                        x.key,
                        x.loc(i),
                        status(x.key),
                        int("اشباع" in w),
                        int("انشقاق" in w),
                        int("الالف" in w),
                        int("عنها" in w),
                        int("منها" in w),
                    )
                )
            explain.append(
                (
                    x.key,
                    x.loc(i),
                    status(x.key),
                    match_words(s),
                    int("الباء" in w),
                    int("الاسم الاعظم" in " ".join(x.w[i : i + 45])),
                )
            )
    if panel(x) != "BRL":
        return
    pairs = {BA: [], HA: []}
    for i, t in enumerate(x.w):
        if m := WIDE.fullmatch(t):
            pairs[m.group(1)].append(i)
    for i in pairs[HA]:
        for j in pairs[BA]:
            if abs(i - j) <= 150 or x.at[i][0] == x.at[j][0]:
                dust.append(
                    (
                        x.key,
                        x.loc(i),
                        x.w[i],
                        x.loc(j),
                        x.w[j],
                        abs(i - j),
                        int(x.at[i][0] == x.at[j][0]),
                    )
                )


def main(path, school, official):
    rows = []
    full = []
    formula = []
    dust = []
    explain = []
    for x in chain(works(Path(path)), samples(Path(school)), brl(Path(official))):
        read(x, rows, full, formula, dust, explain)
    write(
        "point-forms.csv",
        "work point first second set path sequence all d1 d2 adjacent_fasl fasl settled name40 verbs same_p",
        rows,
    )
    write("spelling.csv", "work start second prefix gap chain refs set same_p complete", full)
    write("kazim.csv", "work point set ishba inshiqaq alif from_it_1 from_it_2", formula)
    write("point-h.csv", "work point set cues ba greatest", explain)
    write("brl-dust.csv", "volume dust form glory form2 gap same_p", dust)
    report = {}
    for author in ("BB", "BH", "SA", "SK", "BRL"):

        def member(k):
            return k.startswith(author) if author != "BRL" else k[0].islower()

        items = [r for r in rows if member(r[0])]
        report[author] = dict(
            pairs=Counter(r[6] for r in items),
            strict=Counter(r[6] for r in items if r[5] == "strict"),
            other=Counter(r[6] for r in items if r[4] == "other"),
            spelling=Counter(
                r[5] for r in full if member(r[0]) and r[5] in ("بهاء", "هباء", "بها", "هبا")
            ),
            formula=len([r for r in formula if member(r[0])]),
        )
    dump("point-name.json", report)


if __name__ == "__main__":
    main(*sys.argv[1:])
