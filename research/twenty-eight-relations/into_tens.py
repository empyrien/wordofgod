"""Words for a place, the letter before it, and the first letter or number that follows."""

from collections import Counter, defaultdict
import sys
import re
from names import inputs, panel, write, dump
from geometry import ABC
from amounts import VALUES, pairs, LABELS, QUANT
from diadem import PREFIX, PREF, INV
from directions import GROUPS

NAMES = {p + name: (VALUES[g], 1) for p in PREF for name, g in LABELS.items()}
NAMES.update(
    {
        p + name: (VALUES[g] * 2, 2)
        for p in PREFIX
        for name, g in [
            ("الفين", "ا"),
            ("الفان", "ا"),
            ("بائين", "ب"),
            ("هائين", "ه"),
            ("واوين", "و"),
            ("لامين", "ل"),
            ("ميمين", "م"),
            ("نونين", "ن"),
            ("عينين", "ع"),
            ("ياءين", "ي"),
        ]
    }
)
NUM = {p + word: n for p in PREF for word, n in QUANT.items() if word != "الف"}
PLACES = {p + s: 10**i for i, g in enumerate(GROUPS["places"]) for s in g.split() for p in PREFIX}
SING = {
    p + s: 10**i
    for i, g in enumerate(
        ["واحد واحده واحدة احد", "عشر عشرة عشره ده", "مائة مئة مائه مئه صد", "الف هزار"]
    )
    for s in g.split()
    for p in PREFIX
}
LEVEL = {
    p + s
    for p in PREFIX
    for s in "رتبة رتبه مرتبة مرتبه مراتب مقام مقامات منزلة منزله منازل درجات درجه درجة مرتبت طبقه طبقة جايگاه دور رتبت".split()
}
UP = re.compile("رفع|ارتفع|صع[ود]|صاعد|عروج|عرج|ارتقا|ترقي|يرتقي|بالارفت|برامد")
DOWN = re.compile("نزل|نزول|نازل|هبوط|هبط|هابط|فرود|سرازير")
TRIGGER = re.compile(
    "^[وف]?[لكب]?(ال)?(عدد|مقدار|احصاء|مبلغ|حساب|وزن|اعداد|معادل|يساوي|بقدر|بلغ|يبلغ|عده|عدة)(ه|ها|هما|ا)?$"
)
VALUE = VALUES | dict(zip("ءآأإؤئپچژگةى", [1, 1, 1, 1, 6, 10, 2, 3, 7, 20, 5, 10]))


def total(t):
    return sum(VALUE[c] for c in t) if set(t) <= VALUE.keys() else -1


def rank(w, i):
    t = w[i]
    if t in PLACES:
        return PLACES[t]
    if i and w[i - 1] in LEVEL and t in SING:
        return SING[t]
    return None


def shifts(x, near, rows):
    w = x.w
    for i in near:
        n = rank(w, i)
        prev = [
            j for j in range(i - 1, max(-1, i - 151), -1) if w[j] in NAMES and x.at[j][0] == x.at[i][0]
        ]
        for mode in ("letter", "either", "number"):
            after = [
                j
                for j in range(i + 1, min(len(w), i + 151))
                if x.at[j][0] == x.at[i][0]
                and ((w[j] in NAMES and mode != "number") or (w[j] in NUM and mode != "letter"))
            ]
            if mode == "either":
                for j in range(max(0, i - 16), min(i + 17, len(w))):
                    if UP.search(w[j]) or DOWN.search(w[j]):
                        rows["cues"].append(
                            (
                                panel(x),
                                x.key,
                                x.loc(i),
                                w[i],
                                n,
                                x.loc(j),
                                w[j],
                                int(bool(UP.search(w[j]))),
                                int(bool(DOWN.search(w[j]))),
                                " ".join(w[max(0, i - 14) : i + 15]),
                            )
                        )
            if not prev or not after:
                continue
            j, k = prev[0], after[0]
            v, m = NAMES[w[j]]
            actual = NAMES[w[k]][0] if mode != "number" and w[k] in NAMES else NUM[w[k]]
            root = int(str(v)[0])
            out = root * n
            text = w[max(0, j - 1) : k + 1]
            up = " ".join(t for t in text if UP.search(t))
            dn = " ".join(t for t in text if DOWN.search(t))
            same = int(v == out)
            controls = dict(
                target=out, identity=v, zero=root, up=v * 10, down=v / 10, complement=(10 - root) * n
            )
            if v in INV:
                t = ABC.index(INV[v])
                if t < 27:
                    controls["next"] = VALUES[ABC[t + 1]]
                if t:
                    controls["previous"] = VALUES[ABC[t - 1]]
            hits = " ".join(q for q, r in controls.items() if r == actual)
            rows["test"].append(
                (
                    panel(x),
                    x.key,
                    x.loc(i),
                    mode,
                    n,
                    w[i],
                    x.loc(j),
                    w[j],
                    v,
                    m,
                    i - j,
                    x.loc(k),
                    w[k],
                    actual,
                    k - i,
                    max(i - j, k - i),
                    up,
                    dn,
                    out,
                    INV.get(out, ""),
                    same,
                    int(out == actual),
                    hits,
                    " ".join(text[:45]),
                )
            )


def linked(x, rows):
    w = x.w
    for i, j, s, kind in pairs(w):
        if kind == "short" or x.at[i][0] != x.at[j][0]:
            continue
        a, b = map(VALUES.get, s)
        dest = (
            "up"
            if b == a * 10
            else "down"
            if a == b * 10
            else "level"
            if len(str(a)) == len(str(b))
            else "other"
        )
        mark = [
            k
            for k in range(max(0, i - 4), min(j + 5, len(w)))
            if x.at[i][0] == x.at[k][0] and TRIGGER.fullmatch(w[k])
        ]
        neighbors = [k for k in (i - 1, j + 1) if 0 <= k < len(w) and x.at[k][0] == x.at[i][0]]
        more = sorted(
            {
                k
                for g in mark
                for k in (g - 1, g + 1)
                if 0 <= k < len(w) and (k < i or k > j) and x.at[k][0] == x.at[i][0]
            }
        )
        direct = [k for k in neighbors if total(w[k]) == a + b]
        target = [k for k in more if total(w[k]) == a + b]
        rows["group"].append(
            (
                panel(x),
                x.key,
                x.loc(i),
                x.loc(j),
                s,
                kind,
                a,
                b,
                dest,
                a + b,
                x.refs(mark),
                x.refs(direct),
                x.refs(target),
                " ".join(w[g] for g in sorted(set(direct + target))),
                " ".join(w[max(0, i - 5) : j + 6]),
            )
        )


def main(*args):
    rows = defaultdict(list)
    for x in inputs(args):
        linked(x, rows)
        near = [i for i, t in enumerate(x.w) if t in PLACES or t in SING and i and x.w[i - 1] in LEVEL]
        shifts(x, near, rows)
    write(
        "tens-first.csv",
        "panel work pos mode level destination start left v copies dist1 end right observed dist2 radius up down forecast letter unchanged hit agree context",
        rows["test"],
    )
    write(
        "tens-verbs.csv", "panel work pos destination level operator cue up down context", rows["cues"]
    )
    write(
        "tens-pairs.csv.gz",
        "panel work start end letters form a b class total marks adjacent next_to_mark tokens context",
        rows["group"],
    )
    d = {}
    for a in sorted({r[0] for r in rows["group"]}):
        s = [r for r in rows["test"] if r[0] == a and not r[-4]]
        t = [r for r in rows["group"] if r[0] == a]
        d[a] = dict(
            cued=Counter(r[3] for r in s if (r[16] or r[17]) and r[15] <= 20),
            hits=Counter(r[3] for r in s if r[-3] and r[15] <= 20),
            groups=Counter(r[8] for r in t),
            marked=Counter(r[8] for r in t if r[10]),
            related=Counter(r[8] for r in t if r[12]),
            adjacent=Counter(r[8] for r in t if r[11]),
        )
    dump("tens.json", d)


if __name__ == "__main__":
    main(*sys.argv[1:])
