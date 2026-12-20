"""Can a last letter get a fourfold exposition before the first is taken up?"""

from collections import Counter, defaultdict
from bisect import bisect_left, bisect_right
from itertools import permutations
import csv
import re
import sys
from names import panel, inputs, write, dump, HERE
from diadem import PREFIX
from amounts import VALUES
from second_rank import L

SUF = ("", "ه", "ها", "هما", "ش", "يه", "ي", "تي", "ته", "ك", "هم", "نا", "ا", "تان", "ين", "ات")


def forms(s):
    return {p + b + t for b in s.split() for p in PREFIX for t in SUF}


FIRST = forms("اول اولين اولي ابتدا ابتداء نخست نخستين صدر بدو بدء")
LAST = forms("اخر اخرين اخير انتهاء انتها پايان خاتم خاتمة خاتمه ختم ختام نهايت منتهي")
LETTER = forms("حرف حروف احرف")
DAL = {s for s, v in L.items() if v == "د"} | {"د", "الدالين"}
PILLAR = forms("ركن اركان اربعة اربع اربعه چهار عرش")
WORDS = {
    s: t
    for t, b in enumerate(
        (
            "توحيد",
            "نبوة نبوه نبوت نبوءة",
            "ولاية ولايه ولايت ولايته",
            "معاد",
            "امامة امامه امامت",
            "قيامة قيامه قيامت رجوع",
        ),
        1,
    )
    for s in forms(b)
}
REL = forms("قبل بعد سابق پيش پس مقدم مؤخر اخر قدام")
BEGIN = re.compile(
    "قد[مّ]|تاخ|ابتد|ابدا|فسر|تفسير|تقدي|اختت|اخذ|اولت|ابتدا|يبدا|نبدا|ابدا|ختم|مقدم|قبل|پيش|قراء|اقرا|ابتدا|بدء|برعكس|عكس|نكوس|تنكيس"
)


def score(w):
    return sum(VALUES.get(t, 0) for t in w)


def sliceat(ids, i, m):
    return ids[bisect_left(ids, i - m) : bisect_right(ids, i + m)]


def read(x, rows):
    key = x.key
    w = x.w
    panel_id = panel(x)
    if panel_id not in ("BB", "BH", "SK", "SA", "BRL", "AB"):
        return
    st = []
    en = []
    letters = []
    d = []
    p = []
    z = {}
    for i, t in enumerate(w):
        if t in FIRST:
            st.append(i)
        if t in LAST:
            en.append(i)
        if t in LETTER:
            letters.append(i)
        if t in DAL:
            d.append(i)
        if t in PILLAR:
            p.append(i)
        if t in WORDS:
            z[i] = WORDS[t]

    def excerpt(i, j, n=5):
        return " ".join(w[max(0, i - n) : j + n + 1])

    def annot(a, i, h):
        return " ".join(w[v] for v in sliceat(a, i, h))

    for i in letters:
        a = sliceat(st, i, 150)
        b = sliceat(en, i, 150)
        if not a or not b:
            continue
        for side, u, v in [("last", b, a), ("first", a, b)]:
            matches = [
                (max(abs(i - j), abs(i - k), abs(k - j)), abs(i - j) + abs(i - k), j, k)
                for j in u
                for k in v
                if j < k
            ]
            if not matches:
                continue
            width, _, j, k = min(matches)
            if width > 150:
                continue
            seq = w[max(0, min(i, j) - 4) : max(i, k) + 5]
            signals = " ".join(t for t in seq if BEGIN.search(t))
            near = min(abs(i - j), abs(i - k))
            rows["first"].append(
                (
                    panel_id,
                    key,
                    x.loc(i),
                    side,
                    x.loc(j),
                    x.loc(k),
                    width,
                    near,
                    int(x.at[min(i, j)][0] == x.at[max(k, i)][0]),
                    signals,
                    annot(d, i, 40),
                    excerpt(min(i, j), max(i, k)) if width <= 40 and near <= 5 else "",
                )
            )
            if near <= 4 and width <= 40 and (signals or side == "last"):
                rows["review"].append(
                    (panel_id, key, x.loc(i), side, width, signals, excerpt(min(i, j), max(i, k), 9))
                )
    for i in d:
        nearby = sliceat(p, i, 150)
        if not nearby:
            continue
        after = sliceat(sorted(z), i, 150)
        width = min(abs(i - j) for j in nearby)
        close = sliceat(letters, i, 4)
        rows["dal"].append(
            (
                panel_id,
                key,
                x.loc(i),
                w[i],
                width,
                x.refs(close),
                annot(p, i, 40),
                annot(p, i, 150),
                " ".join(w[v] for v in after),
                excerpt(i, i, 10) if width <= 40 or close else "",
            )
        )
    idx = sorted(z)
    for mode in ("literal", "wide"):
        group = [i for i in idx if mode == "wide" or z[i] <= 4]
        for k, i in enumerate(group):
            seen = {}
            for j in group[k:]:
                if j - i > 300:
                    break
                v = z[j] - 2 if z[j] > 4 else z[j]
                if v in seen:
                    if v == next(iter(seen)):
                        break
                    continue
                seen[v] = j
                if len(seen) == 4:
                    pre = [a for a in d if i - 300 <= a <= i]
                    before = [a for a in letters if i - 300 <= a <= i]
                    order = "".join(map(str, seen))
                    rows["four"].append(
                        (
                            panel_id,
                            key,
                            x.loc(i),
                            mode,
                            order,
                            j - i,
                            x.refs(seen.values()),
                            " ".join(w[a] for a in seen.values()),
                            int(x.at[i][0] == x.at[j][0]),
                            x.refs(pre),
                            i - pre[-1] if pre else -1,
                            x.refs(before),
                            annot(p, i, 40),
                            excerpt(i, j, 4) if j - i <= 40 else "",
                        )
                    )
                    break
    # Independently flag the exact example and variants even without a turn verb.
    for i, t in enumerate(w):
        if t not in ("كن", "بكن", "لكن", "وكن", "فكن", "وبكن"):
            continue
        if t == "لكن":
            continue
        others = [j for j in range(max(0, i - 20), min(len(w), i + 21)) if L.get(w[j]) == "ع"]
        if not others:
            continue
        rows["be"].append((panel_id, key, x.loc(i), x.refs(others), excerpt(i, i, 10)))
    if key == "BB00012":
        rest = [j for j in range(len(w)) if x.at[j][0] >= 73][:150]
        rows["next"] = [
            (x.loc(i), w[i], L.get(w[i], ""))
            for i in rest
            if w[i] in L or w[i] in LETTER or w[i] in WORDS
        ]
        for j, t in enumerate(w):
            if x.at[j][0] not in (69, 70, 71, 72):
                continue
            for form in sorted(
                {t} | {t[len(pr) :] for pr in PREFIX if pr and t.startswith(pr) and t[len(pr) :]}
            ):
                if score(form) in (180, 195, 98, 278, 92, 15):
                    rows["numbers"].append((x.loc(j), t, form, score(form)))


def main(*args):
    rows = defaultdict(list)
    for x in inputs(args):
        read(x, rows)
    for k, f, fields in [
        (
            "first",
            "dal-ends.csv.gz",
            "letter side earlier later width near same_p signals dal40 context",
        ),
        ("review", "dal-reading.csv.gz", "letter side width signals context"),
        (
            "dal",
            "dal-pillars.csv.gz",
            "pos token gap letter4 pillars40 pillars150 concepts150 context",
        ),
        ("be", "dal-ayn.csv", "be named_ayn text"),
        (
            "four",
            "dal-four.csv.gz",
            "first mode order width places labels same_p dal300 gap letters300 pillars40 text",
        ),
    ]:
        write(f, "panel work " + fields, rows[k])
    write("dal-values.csv", "pos written stripped value", rows["numbers"])
    q = {r[1] for r in csv.reader((HERE / "kun-openings.csv").open()) if r[1] != "letters"}
    assert score("مسعود") + score("و") + score("محمد") == score("حمعسق") == 278
    assert score("كهيعص") == 195
    dump(
        "dal.json",
        dict(
            next150=rows["next"],
            openings={t: score(t) for t in q},
            sums={
                s: score(s)
                for s in (
                    "محمود",
                    "محمد",
                    "مسعود",
                    "مفقود",
                    "موجود",
                    "مقصود",
                    "و",
                    "كن",
                    "عين",
                    "ع",
                    "كهيعص",
                    "حمعسق",
                )
            },
            possible_orders=len(list(permutations(range(4)))),
            full={
                a: {
                    mode: Counter(r[4] for r in rows["four"] if r[0] == a and r[3] == mode)
                    for mode in ("literal", "wide")
                }
                for a in ("BB", "BH", "AB", "SK", "SA", "BRL")
            },
        ),
    )


if __name__ == "__main__":
    main(*sys.argv[1:])
