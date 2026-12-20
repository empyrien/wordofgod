"""Read the actual words after 'the gate' without reference to their ordinal positions.
The Haykal scores against sequence within each unit *before* any editorial emendation.
"""

from collections import Counter, defaultdict
import sys
from pathlib import Path
from names import write, dump
from sources import inv, pack
from tables import value

# From the five-name forecast. The final, incomplete unit can test only two.
FIVE = {11: "البهاج", 14: "الوهاب", 16: "البدي", 17: "البهي", 18: "الحي"}
# A sensitivity analysis with assumed gemination, NOT recorded in the PI headings.
DOUBLE = {"البهاج": "ه", "الوهاب": "ه", "البهي": "ي", "الحي": "ي", "الاواب": "و", "الجاد": "د"}
ORD = dict(
    zip("الاول الثاني الثالث الرابع الخامس السادس السابع الثامن التاسع العاشر".split(), range(1, 11))
)
SYMBOL = dict(zip("الالف الباء الجيم الدال الهاء الواو الزاي الحاء الطاء".split(), "ابجدهوزحط"))
SINGLE = (
    "الاب الاد الابد الابدي الجاد البهاء الاواب البهاج الاحد الوهاب البدي البهي الحي الواحد".split()
)
PRE = "باب ابواب واحد حرف حروف اسم اسماء عدد اعداد فصل فصول اصحاح يوم ايام".split()
ANCHOR = {a + q: q for a in ("", "ال") for q in PRE}
PREFIX = ("و", "ف", "ل", "ب", "ك", "ول", "وب", "فل", "فب")
TYPES = "ordinal letter name sum".split()
RULES = "primary articles pronounced omit_hamza final_ya_as_alif assumed_shadda count_wa".split()


def parse(w):
    """Only initial word(s) of w. Do not use the expected position."""
    first = w[0]
    if first in ORD:
        for t in ("من بعد العشر", "بعد العشر", "والعشر"):
            q = t.split()
            if w[1 : 1 + len(q)] == q:
                return ("ordinal", w[: 1 + len(q)], ORD[first] + 10)
        return ("ordinal", [first], ORD[first])
    if first in SYMBOL:
        return ("letter", [first], value(SYMBOL[first]))
    if first in SINGLE:
        if first == "الجاد" and w[1:2] == ["والابد"]:
            return ("sum", w[:2], None)
        return ("name", [first], None)
    return None


def measure(group):
    kind, words, ordinal = group
    values = dict.fromkeys(RULES, ordinal)
    if kind == "ordinal":
        return values
    terms = [word.removeprefix("و") for word in words]
    if kind == "letter":
        values["pronounced"] = value(terms[0][2:].replace("ء", "ا"))
        return values
    bare = [word[2:] for word in terms]
    assert all(word.startswith("ال") for word in terms)
    for rule in RULES:
        total = 0
        for term, stem in zip(terms, bare):
            if rule == "articles":
                stem = term
            if rule == "final_ya_as_alif" and stem.endswith("ي"):
                stem = stem[:-1] + "ا"
            if rule == "assumed_shadda":
                stem += DOUBLE.get(term, "")
            total += value(stem.replace("ء", "" if rule == "omit_hamza" else "ا"))
        values[rule] = total + (6 if rule == "count_wa" and kind == "sum" else 0)
    return values


def gates(raw):
    unit = 0
    for n, paragraph in enumerate(inv.paragraphs(raw), 1):
        w = inv.normalize(paragraph).split()
        if w[0] == "الواحد" or w[:3] == ["ثم", "لتذكرون", "الواحد"]:
            unit += 1
            count = 0
            assert ORD[w[w.index("الواحد") + 1]] == unit
            continue
        if n in [2, 142]:
            continue  # two introductory paragraphs without labels
        count += 1
        j = next(i for i, a in enumerate(w[:8]) if a in ("الباب", "الواحد"))
        assert w[j] == "الباب" or n == 62
        g = parse(w[j + 1 :])
        assert g, (n, w[:10])
        kind, words, _ = g
        yield (
            unit,
            count,
            n,
            w[j],
            " ".join(words),
            kind,
            measure(g),
            w[j + len(words) + 1 :],
            w[0] == "الابد",
        )


def score(raw):
    data = list(gates(raw))
    rows = []
    slots = {}
    info = {}
    for u, slot, n, anchor, word, kind, marks, body, opening in data:
        slots[u, slot] = word
        rows.append(
            (
                u,
                slot,
                n,
                anchor,
                word,
                kind,
                *(marks[r] for r in RULES),
                int(slot == marks["primary"]),
                int(opening),
            )
        )
    write(
        "gate-heads.csv",
        "unit slot paragraph anchor text kind " + " ".join(RULES) + " fits opens_abad",
        rows,
    )
    for name in (
        "total",
        "has_gate",
        *TYPES,
        "fixed_all",
        "fixed_later",
        "nineteen",
        *(f"unit_{u}" for u in range(1, 9)),
    ):
        part = [
            r
            for r in data
            if name in ("total", r[5], f"unit_{r[0]}")
            or (name == "has_gate" and r[3] == "الباب")
            or (name == "nineteen" and r[1] == 19)
            or (name.startswith("fixed") and r[1] in FIVE and (name == "fixed_all" or r[0] > 1))
        ]
        info[name] = {"n": len(part), **{r: sum(row[6][r] == row[1] for row in part) for r in RULES}}
        if name.startswith("fixed"):
            info[name]["literal"] = sum(row[4] == FIVE[row[1]] for row in part)
    info["fixed_prediction"] = {
        num: dict(Counter(w for (u, s), w in slots.items() if s == num and u > 1)) for num in FIVE
    }
    info["missing"] = {u: [s for s in range(1, 20) if (u, s) not in slots] for u in (1, 8)}
    info["openers"] = sum(r[-1] for r in data)
    info["mismatches"] = [
        (u, s, n, word, a["primary"])
        for u, s, n, anchor, word, kind, a, *_ in data
        if s != a["primary"]
    ]
    info["results_by_head"] = {}
    for f in sorted(set(row[4] for row in data)):
        part = [r for r in data if r[4] == f]
        info["results_by_head"][f] = [
            part[0][5],
            part[0][6]["primary"],
            len(part),
            sum(row[6]["primary"] == row[1] for row in part),
        ]
    more = [
        (u, s, n)
        for u, s, n, anchor, x, kind, z, w, op in data
        if all(any(c in a for a in w) for c in ("الماس", "لعل", "زمرد", "ياقوت"))
    ]
    info["gemset"] = more
    return info


def has(word, lex):
    if word in lex:
        return "plain", word
    for p in PREFIX:
        if word.startswith(p):
            v = word[len(p) :]
            if p.endswith("ل") and v.startswith("ل") and "ا" + v in lex:
                return "prefix", "ا" + v
            if v in lex:
                return "prefix", v
    return "", None


def search(x, anchors, pairs, ordered, extra):
    w = x.w
    pending = defaultdict(list)
    for i, a in enumerate(w[:-1]):
        mode, b = has(a, ANCHOR)
        if not b:
            continue
        m, t = has(w[i + 1], SINGLE)
        if not t:
            continue
        e = "plain" if mode == m == "plain" else "prefix"
        g = parse([t] + w[i + 2 : i + 5])
        lab = " ".join(g[1])
        name = ANCHOR[b]
        v = measure(g)["primary"]
        fixed = lab in FIVE.values()
        row = (
            x.key,
            x.at[i][0],
            x.at[i][1],
            a,
            w[i + 1],
            name,
            lab,
            v,
            e,
            int(fixed),
            int(x.at[i][0] == x.at[i + 1][0]),
        )
        anchors.append(row)
        pending[name].append((i, row))
    for q, a in pending.items():
        for primary in (False, True):
            for strict in (False, True):
                words = [
                    (j, r) for j, r in a if (not primary or r[9]) and (not strict or r[8] == "plain")
                ]
                for (i, r), (j, s) in zip(words, words[1:]):
                    if r[6] == s[6]:
                        continue
                    distance = j - i
                    pairs.append(
                        (
                            x.key,
                            x.loc(i),
                            x.loc(j),
                            q,
                            int(primary),
                            int(strict),
                            r[6],
                            s[6],
                            r[7],
                            s[7],
                            distance,
                        )
                    )
                if len({r[6] for j, r in words}) > 1:
                    ordered.append(
                        (
                            x.key,
                            q,
                            int(primary),
                            int(strict),
                            len(words),
                            " ".join(str(r[7]) for j, r in words),
                            " ".join(x.loc(j) for j, r in words),
                        )
                    )
    for i, t in enumerate(w):
        if t in ("الجاد", "والجاد") and w[i + 1 : i + 2] == ["والابد"]:
            extra.append((x.key, x.loc(i), "8+7", " ".join(w[max(0, i - 2) : i])))
        if t in ("الابد", "والابد") and w[i + 1 : i + 2] == ["والجاد"]:
            extra.append((x.key, x.loc(i), "7+8", " ".join(w[max(0, i - 2) : i])))
        if t == "الابد" and any(
            p in ("سبع", "السبع", "السابع", "سبعة", "السبعة", "سبعه", "السبعه")
            for p in w[max(0, i - 10) : i + 11]
        ):
            extra.append((x.key, x.loc(i), "7?", " ".join(w[max(0, i - 2) : i])))


def main(folder):
    anchors = []
    pairs = []
    ordered = []
    extras = []
    for k, _, raw in inv.records(Path(folder)):
        if k[:2] not in ("BB", "BH"):
            continue
        if k == "BB00035":
            info = score(raw)
        x = pack(k, ((i, inv.normalize(s)) for i, s in enumerate(inv.paragraphs(raw), 1)))
        search(x, anchors, pairs, ordered, extras)
    write("head-locations.csv", "work p i left right type phrase number scope fixed same_p", anchors)
    write("head-pairs.csv", "work start stop anchor fixed_only plain_only a b n1 n2 gap", pairs)
    write("head-strings.csv", "work anchor fixed_only plain_only count values refs", ordered)
    write("abad.csv", "work ref target left", extras)
    for k in ("BB", "BH"):
        out = {}
        z = [r for r in anchors if r[0].startswith(k) and r[0] != "BB00035"]
        for which, subset in [("five", [r for r in z if r[9]]), ("extended", z)]:
            out[which] = {
                mode: dict(Counter(r[5] for r in subset if r[8] == mode))
                for mode in ("plain", "prefix")
            }
        info[k] = out
    dump("gates.json", info)


if __name__ == "__main__":
    main(*sys.argv[1:])
