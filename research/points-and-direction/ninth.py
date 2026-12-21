"""Specific lexical test from BB00047 in the exposed and six other BH frames."""

from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import json
import re
import sys
from hidden import works, digits
from sources import HERE, Work, table, save
from nine import author, P, R, reshuffle, stem, weight, raw_weight
from ladder import HIGH, LOW
from copies import reference
from newer import texts, work

F = re.compile("تفرس|تفريس|فراس[هةت]")
SHOW = re.compile("ظهر|ظهور|ظاهر|ظهيرا|ظهير[هة]")
Q = re.compile(r"^[وف]?(?:ال)?(?:ال)?قائم$")
LITERAL = {
    a + t: n
    for n, forms in (
        (9, "تسع تسعا تسعة تسعه نه"),
        (90, "تسعون تسعين نود"),
        (900, "تسعمائة تسعمايه تسعمائه تسعمئة تسعمئه نهصد"),
    )
    for a in ("", "ف", "و", "ال", "وال", "فال", "ب", "بال", "وب", "وبال", "لل", "ل")
    for t in forms.split()
}
GLYPH = {
    z + a + t: g
    for g, forms in (
        (9, "ط طاء طا"),
        (90, "ص صاد"),
        (900, "ظ ظاء ظا"),
    )
    for z in ("", "و", "ف")
    for a in ("", "ال", "ب", "بال", "لل", "ك", "كال")
    for t in forms.split()
    if len(t) > 1 or not a
}
HUNDRED = set("مائة مائه مئة مئه صد مايه".split())
CANDIDATES = {"البهاء", "الملك", "الظهور", "الظاهر", "الظاء", "الطاء", "الصاد"}
ROOTS = {
    q + p + t: n
    for t, n in (("بهاء", 9), ("ملك", 90))
    for q in ("", "و", "ف")
    for p in ("", "ال", "ب", "بال", "لل", "ل", "ك", "كال")
}
TECH = re.compile(r"هندس|رقمي|رقوم|ابجد|مراتب|عدد|حساب|رقم|رتب[هة]")
SPEC = {"الظهور", "الظاهر", "ظهور", "ظاهر", "الظاء", "ظاء", "ظ"}
PREFIX = re.compile(r"^(?:و|ف)?(?:(?:بال|كال|لل|ال))")


def stripped(t):
    v = PREFIX.sub("", t, count=1)
    return raw_weight(v)


def article(t):
    return t[1:] if t.startswith(("و", "ف")) else t


def compare(letters, values, words, stats, rows, x):
    s = stats[author(x) + "/numbers"]
    w = x.w
    for target, sites in (("glyph", letters), ("number", values), ("combined", letters + values)):
        ordered = sorted(sites)
        for i, (a, v) in enumerate(ordered):
            if v not in (9, 90, 900):
                continue
            if target != "combined":
                s[target + str(v)] += 1
            seen = {v}
            ps = [a]
            vs = [v]
            for b, u in ordered[i + 1 :]:
                if b - a >= 250:
                    break
                if u in seen:
                    continue
                seen.add(u)
                ps.append(b)
                vs.append(u)
                if seen == {9, 90} or len(seen) == 3:
                    s[target + "_" + str(len(seen))] += 1
                    if (
                        len(seen) == 3
                        or target == "glyph"
                        or x.author in ("BB", "BH")
                        and target == "number"
                    ):
                        rows["ranks"].append(
                            [
                                x.key,
                                target,
                                "-".join(map(str, vs)),
                                x.refs(ps),
                                " ".join(w[p] if p < len(w) else "-" for p in ps),
                                b - a + 1,
                            ]
                        )
                if len(seen) == 3:
                    break
    for i, k in words:
        matches = [j for j, m in values if m == k and abs(i - j) <= 40]
        nearby = [j for j, m in letters if m == k and abs(i - j) <= 40]
        if nearby or matches:
            rows["labels"].append([x.key, x.loc(i), w[i], k, x.refs(matches), x.refs(nearby)])
    for i, (a, v) in enumerate(words):
        if v != 9:
            continue
        for b, u in words[i + 1 :]:
            if b - a >= 250:
                break
            if u != 90:
                continue
            n = [j for j, k in values if a - 40 <= j <= b + 40]
            g = [j for j, k in letters if a - 40 <= j <= b + 40]
            if n or g:
                rows["pair-numbers"].append(
                    [
                        x.key,
                        x.loc(a),
                        w[a],
                        x.loc(b),
                        w[b],
                        " ".join(str(k) for j, k in values if a - 40 <= j <= b + 40),
                        x.refs(n),
                        x.refs(g),
                    ]
                )


def search(x, numbers, stats, rows, eligible):
    w = x.w
    k = "typed" if x.key.startswith("V") and x.key[1:].isdigit() else author(x)
    letters = []
    forms = []
    f = []
    for i, t in enumerate(w):
        if t in GLYPH:
            letters.append((i, GLYPH[t]))
        if t in LITERAL:
            n = LITERAL[t]
            if n == 9 and i + 1 < len(w) and w[i + 1] in HUNDRED:
                n = 900
            numbers.append((i, n))
        if t in ROOTS:
            forms.append((i, ROOTS[t]))
        if ("فرس" in t or "تفري" in t or "فراس" in t) and F.search(t):
            f.append(i)
    numbers.sort()
    compare(letters, numbers, forms, stats, rows, x)
    if x.key == "BB00047":
        for i, t in enumerate(w):
            if 15 <= x.at[i][0] <= 19 and (
                weight(t) in (9, 90, 900) or t in GLYPH or t in LITERAL or F.search(t) or t in ROOTS
            ):
                rows["source"].append(
                    [
                        x.loc(i),
                        i + 1,
                        t,
                        weight(t),
                        GLYPH.get(t),
                        LITERAL.get(t),
                        int(bool(F.search(t))),
                    ]
                )
    if f:
        stats[k + "/terms"]["discernment"] += len(f)
    for code in ("exact", "plain", "root"):
        if code == "exact":
            a = [i for i, v in forms if w[i] == P]
            b = [i for i, v in forms if w[i] == R]
        elif code == "plain":
            a = [i for i, v in forms if w[i] == "بهاء"]
            b = [i for i, v in forms if w[i] == "ملك"]
        else:
            a = [i for i, v in forms if v == 9]
            b = [i for i, v in forms if v == 90]
        sn = stats[k + "/" + code]
        sn["B"] += len(a)
        sn["K"] += len(b)
        if not a or not b:
            continue
        for p in f:
            aa = a[bisect_left(a, p - 249) : bisect_right(a, p + 249)]
            bb = b[bisect_left(b, p - 249) : bisect_right(b, p + 249)]
            seq = set()
            for i in aa:
                for j in bb:
                    if max(p, i, j) - min(p, i, j) >= 250:
                        continue
                    seq.add("".join(t for _, t in sorted(((i, "B"), (j, "K"), (p, "F")))))
            if seq:
                for v in seq:
                    sn[v] += 1
                rows["roots"].append(
                    [x.key, code, x.loc(p), w[p], " ".join(sorted(seq)), x.refs(aa), x.refs(bb)]
                )
        for order, outer, inner in (("BK", a, b), ("KB", b, a)):
            interior = set()
            zones = set()
            amount = 0
            for i in outer:
                js = inner[bisect_right(inner, i) : bisect_left(inner, i + 250)]
                sn[order + "_pairs"] += len(js)
                if not js:
                    continue
                zones.update(range(js[0] + 1, min(len(w), i + 250)))
                last = outer[bisect_left(outer, i + 250) - 1]
                stop = bisect_left(js, last)
                if stop >= 2 and js[stop - 1] - js[0] >= 2:
                    interior.update(range(js[0] + 1, js[stop - 1]))
                    amount += 1
            if order == "BK" and zones:
                outside = zones - interior
                sn["outside_positions"] += len(outside)
                sn["outside_F"] += sum(t in outside for t in f)
                sn["outside_900"] += sum(weight(w[t]) == 900 for t in outside)
                sn["outside_exact_z"] += sum(article(w[t]) in SPEC for t in outside)
            if not interior:
                continue
            sn[order + "_records"] += 1
            sn[order + "_starts"] += amount
            sn[order + "_positions"] += len(interior)
            names = {
                "main": [i for i in sorted(interior) if article(w[i]) in SPEC],
                "initial": [i for i in sorted(interior) if stem(w[i]).startswith("ظ")],
                "show": [i for i in sorted(interior) if SHOW.search(w[i])],
                "qa": [i for i in sorted(interior) if Q.fullmatch(w[i])],
                "discernment": [i for i in f if i in interior],
                "900": [i for i in sorted(interior) if weight(w[i]) == 900],
                "stripped": [i for i in sorted(interior) if stripped(w[i]) == 900],
                "technical": [i for i in sorted(interior) if TECH.search(w[i])],
                "motion": [i for i in sorted(interior) if HIGH.search(w[i]) or LOW.search(w[i])],
            }
            values = []
            for name, inds in names.items():
                sn[order + "_" + name] += int(bool(inds))
                values.append(x.refs(inds))
                values.append(" ".join(w[t] for t in inds))
            if k == "BH" and code == "exact" and order == "BK":
                eligible.update(w[i] for i in interior if weight(w[i]))
            rows["check"].append(
                [
                    x.key,
                    code,
                    order,
                    amount,
                    len(interior),
                    sum(bool(weight(w[i])) for i in interior),
                    *values,
                ]
            )


def material(paths, typed, updated):
    for key, ps in works(*paths):
        w = []
        at = []
        nums = []
        for p, t in ps:
            count = 0
            for z in digits(t):
                if isinstance(z, int):
                    if z in (9, 90, 900):
                        nums.append((len(w), z))
                else:
                    count += 1
                    w.append(z)
                    at.append((p, count))
        if w:
            # A final terminal numeral has no following word. Mark it separately.
            if nums and nums[-1][0] == len(w):
                w.append("-")
                at.append((at[-1][0], "end"))
            yield Work(key, w, at), nums
    for x in reference(typed):
        yield x, []
    seen = set()
    with (HERE / "changed.csv").open(encoding="utf8") as f:
        import csv

        for row in csv.reader(f):
            for t in row:
                if len(t) == 7 and t.startswith(("BB", "BH")) and t[2:].isdigit():
                    seen.add(t)
    for key, _, raw in texts(updated, json.loads((HERE / "newer.json").read_bytes())):
        if key in seen:
            x = work(key, raw)
            x.key = "NV-" + key
            yield x, []


def main(*args):
    stats = defaultdict(Counter)
    rows = defaultdict(list)
    eligible = Counter()
    for x, nums in material(args[:6], *args[6:]):
        search(x, nums, stats, rows, eligible)
    for name, header in {
        "labels": "source position word value numbers letters",
        "ranks": "source mode series positions terms span",
        "pair-numbers": "source first name next word numbers number_at letter_at",
        "roots": "source mode position word orders B K",
        "source": "at index word value letter number discernment",
        "check": "source mode order starts positions eligible main_at main initial_at initial show_at show qa_at qa f_at f turn_at turn stripped_at stripped tech_at tech motion_at motion",
    }.items():
        table("ninth-" + name + ".csv", header, rows[name])
    save("ninth.json", dict(counts=stats, shuffle=reshuffle(eligible)))
    print({name: len(v) for name, v in rows.items()})


if __name__ == "__main__":
    main(*sys.argv[1:])
