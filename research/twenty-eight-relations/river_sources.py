"""Do four named river sources retain the same associations in a second work?"""

from collections import Counter, defaultdict
from bisect import bisect_left
from itertools import permutations
import csv
import sys
import re
from names import inputs, panel, write, dump, HERE
from directions import frames
from acts import AR, PLAIN, LIQ
from diadem import PREFIX
from second_rank import L
from chain import noun_forms

MORE = LIQ | noun_forms(
    (
        "ماء مياه اب انهارالماء",
        "لبن البان حليب شير",
        "خمر خمره خمرة خمور شراب رحيق مدام باده مي",
        "عسل انگبين شهد",
    )
)
SPRING = re.compile(
    "منبع|[يث]نبع|تنبع|صدر|مجري|نبع|عين|عيون|نبوع|ينابيع|يجري|تجري|جريان|جر[يت]|مبد[ءا]|اغترف|خرج|سق[يا]|ظهر|سال|كوثر|مشل|مشرق"
)
INVISIBLE = re.compile(
    "غيب|بطون|باطن|خفي|اختف|مختف|مخفي|مستتر|حذف|محذوف|مستر|مسترو|مستور|محجوب|پنهان|نهان|مقدر|تقدير|اسقط|ساقط|محذوف"
)
TERMS = {
    p + t: s
    for s, g in [
        ("1", "بسم باسم اول الاولي الاول الاولى الاولية اولين"),
        ("2", "الله ثانية الثاني الثانيه ثاني ثانيه"),
        ("3", "الرحمن الرحمنية رحمن الثالث ثالثة"),
        ("4", "الرحيم رحيم الرابع رابعة"),
        ("0", "غيب الغيب الغيبية المحذوفة المخفي الباطن المكنون مستتر"),
    ]
    for p in PREFIX
    for t in g.split()
}
BASM = {p + v for v in ("بسم", "باسم", "بسملة", "بسمله", "بسملت", "بسملات") for p in PREFIX}
RIVER = {
    p + t
    for p in PREFIX
    for t in (
        "نهر",
        "نهرها",
        "انهار",
        "نهرا",
        "نهري",
        "انهارا",
        "الانهار",
        "انهاره",
        "انهر",
        "انهارها",
        "نهرين",
        "نهور",
    )
}
CUE = {
    "تمام",
    "اتمام",
    "يتم",
    "كمل",
    "كمال",
    "اكمل",
    "كملت",
    "تمامها",
    "تمت",
    "تمامه",
    "تم",
    "بتمام",
    "والتمام",
    "وتمام",
}
BE = {p + "كن" for p in PREFIX}
ADV = re.compile("قدم|تقديم|مقدم|مخفي|تاخر|تال|حذف|اسقاط|قبل|بعد|بين|استتر|غيب")
SET = {"ب", "س", "ا", "م", "ك", "ن", "ه"}
Z = {"1": "M1", "2": "H", "3": "M2", "4": "M3", "0": "A"}
letters = "بسماللهالرحمنالرحيم"
assert len(letters) == 19 and [j for j, t in enumerate(letters, 1) if t == "م"] == [3, 12, 19]


def window(seq, i, j):
    return seq[bisect_left(seq, i) : bisect_left(seq, j + 1)]


def spans(x, rows):
    w = x.w
    a, k = panel(x), x.key
    head = a, k
    markers = [i for i, t in enumerate(w) if t in BASM]
    river = [i for i, t in enumerate(w) if t in RIVER]
    digits = {i: L[t] for i, t in enumerate(w) if L.get(t) in SET}
    ids = list(digits)
    by = {s: [i for i, d in digits.items() if d == s] for s in SET}

    def positions(pts):
        return "".join(digits[j] for j in pts)

    def view(i, j, h):
        return " ".join(w[max(0, i - h) : min(len(w), j + h + 1)])

    def pane(i, j, h):
        return window(ids, i - h, j + h)

    def terms(i, j, pat):
        return [s for s in w[max(0, i) : j + 1] if pat.search(s)]

    def ordered(ds, slots):
        return all(s in ds for s in slots)

    labels = {}
    for i, m in digits.items():
        if m not in ("م", "ه", "ا"):
            continue
        for g in range(i + 1, min(len(w), i + 4)):
            if g > i + 1 and w[g - 1] not in ("من", "الموجودة", "اسم", "كلمة", "في", "لفظ", "حرف"):
                break
            t = TERMS.get(w[g])
            if (
                (m == "م" and t in ("1", "3", "4"))
                or (m == "ه" and t == "2")
                or (m == "ا" and t == "0")
            ):
                labels[i] = Z[t]
                break
    for i in by["ا"]:
        if (
            INVISIBLE.search(view(i, i, 2))
            and window(by["ب"], i - 12, i + 12)
            and window(by["س"], i - 12, i + 12)
        ):
            labels[i] = "A"
    # Keep the three mīms and other basmala discussions even with repeated
    # unnamed letters. This does not require an allusion to four rivers.
    for i in by["م"]:
        prev = window(by["م"], i, i + 150)
        names = window(markers, i - 40, i + 150)
        near = window(river, i - 80, i + 150)
        clues = terms(i - 10, i + 10, INVISIBLE)
        if len(prev) >= 3 and (names or near or clues):
            rows["three"].append(
                (
                    *head,
                    x.loc(i),
                    x.refs(prev),
                    x.refs(names),
                    x.refs(near),
                    " ".join(clues),
                    view(i, prev[2], 5),
                )
            )
    labels = dict(sorted(labels.items()))
    for i in labels:
        js = window(list(labels), i, i + 300)
        if not (
            {"M2", "M3"} <= set(labels[n] for n in js)
            or (len(js) >= 3 and len({labels[n] for n in js}) > 1)
            or window(river, i - 40, i + 40)
        ):
            continue
        hits = " ".join(labels[j] for j in js)
        sm = [j for j in range(max(i - 20, 0), min(len(w), js[-1] + 21)) if w[j] in AR]
        rows["from"].append(
            (
                *head,
                x.loc(i),
                x.loc(js[-1]),
                hits,
                x.refs(js),
                x.refs(sm),
                " ".join(w[j] for j in sm),
                x.refs(window(river, i - 40, js[-1] + 40)),
                view(i, js[-1], 6)[:600],
            )
        )
    for key, forms in [("plain", PLAIN), ("arabic", AR), ("mixed", LIQ), ("wide", MORE)]:
        items = [(i, forms[v]) for i, v in enumerate(w) if v in forms]
        if len({b for _, b in items}) != 4:
            continue
        for order, p in frames(items, 4, 300):
            if len(set(order)) != 4:
                continue
            i, j = p[0], p[-1]
            line = window(list(labels), i - 40, j + 40)
            close = pane(i, j, 40)
            lift = pane(i, j, 150)
            ns = window(river, i - 40, j + 40)
            vs = window(markers, i - 40, j + 40)
            forms0 = " ".join(w[z] for z in p)
            rows["runs"].append(
                (
                    *head,
                    key,
                    order,
                    x.refs(p),
                    j - i + 1,
                    int(x.at[i][0] == x.at[j][0]),
                    forms0,
                    x.refs(ns),
                    x.refs(vs),
                    positions(close),
                    positions(lift),
                    x.refs(line),
                    " ".join(labels[z] for z in line),
                    " ".join(terms(i - 8, j + 8, SPRING)),
                )
            )
            if key == "plain" and a in ("BB", "BH", "SA", "SK") and j - i < 150:
                end = j
                while end + 1 < len(w) and x.at[end + 1][0] <= x.at[j][0] + 1:
                    end += 1
                following = window(ids, j + 1, end)
                rows["clauses"].append(
                    (
                        *head,
                        x.loc(i),
                        order,
                        x.refs(p),
                        x.loc(end),
                        x.refs(following),
                        positions(following),
                        x.refs(window(markers, j + 1, end)),
                        view(i, j, 26),
                    )
                )
    for i in by["س"]:
        for j in pane(i, i, 40):
            if digits[j] not in ("ب", "م"):
                continue
            b, c = sorted((i, j))
            r = window(markers, b - 40, c + 40)
            q = window(river, b - 80, c + 80)
            z = terms(b - 12, c + 12, INVISIBLE)
            if z or r or q:
                rows["hidden"].append(
                    (
                        *head,
                        x.loc(b),
                        x.loc(c),
                        digits[b] + digits[c],
                        c - b,
                        x.refs(r),
                        x.refs(q),
                        " ".join(z),
                        view(b, c, 8),
                    )
                )
    for i, v in enumerate(w):
        if v not in BE:
            continue
        marks = [j for j in (i - 2, i - 1, i + 1, i + 2) if j in range(len(w)) and w[j] in CUE]
        for n in (40, 150):
            ds = pane(i, i, n)
            ls = positions(ds)
            linked = window(markers, i - n, i + n)
            if not (
                marks or "ب" in ls and "س" in ls or linked and len(set(ls) & {"ب", "س", "ك", "ن"}) >= 2
            ):
                continue
            rows["kun"].append(
                (
                    *head,
                    x.loc(i),
                    n,
                    v,
                    x.refs(marks),
                    ls,
                    int(ordered(ls, "بسكن")),
                    x.refs(linked),
                    " ".join(terms(i - 12, i + 12, ADV)),
                    view(i, i, 14),
                )
            )
    for i in by["ب"]:
        z = window(by["س"], i - 25, i + 25)
        if z:
            near = positions(pane(i, i, 150))
            if "ك" in near and "ن" in near:
                rows["all"].append((*head, x.loc(i), x.refs(z), near, view(i, i, 16)))


def compare(rows):
    grid = []
    for seq in permutations("1234"):
        s = "".join(seq)
        grid.append(
            (
                s,
                s[1:] + s[0],
                s[::-1],
                int(s[1:] + s[0] == "2431"),
                int(s[::-1] == "2431"),
                int(s[0] == "1" and s[-1] == "3"),
            )
        )
    write("river-24.csv", "start first_to_last reverse fits_shift fits_reverse endpoints", grid)
    # The original screens counted 80 inclusive. Compare for the same PI panels only.
    previous = {
        (r[0], r[2], r[3])
        for r in csv.reader((HERE.parent / "points-and-direction" / "acts.csv").open(encoding="utf-8"))
        if r[0].startswith(("BB", "BH")) and r[1] == "raw"
    }
    now = {
        (r[1], r[3], r[4])
        for r in rows["runs"]
        if r[0] in ("BB", "BH") and r[2] == "plain" and r[5] <= 80
    }
    assert previous == now, (len(previous), len(now))
    result = {}
    for a in sorted({r[0] for r in rows["runs"]}):
        result[a] = {}
        for typ in ("plain", "arabic", "mixed", "wide"):
            data = [r for r in rows["runs"] if r[0] == a and r[2] == typ]
            result[a][typ] = {h: Counter(r[3] for r in data if r[5] <= h) for h in (40, 80, 150, 300)}
    dump("river-order.json", result)


def main(*args):
    rows = defaultdict(list)
    for x in inputs(args):
        spans(x, rows)
    for ty, f, h in [
        (
            "runs",
            "river-groups.csv.gz",
            "lexicon order sites width same_p input rivers basmala letters40 letters150 places sources springs",
        ),
        (
            "clauses",
            "river-following.csv",
            "first order all last next_sites next_letters next_basmala context",
        ),
        ("three", "river-mims.csv.gz", "first mims basmala rivers hidden context"),
        ("from", "river-heads.csv", "first last labels positions words nouns rivers context"),
        ("hidden", "river-hidden.csv.gz", "first last labels gap basmala rivers hidden context"),
        ("kun", "river-kun.csv.gz", "pos radius token complete letters four basmala cues context"),
        ("all", "river-signs.csv.gz", "pos other letters context"),
    ]:
        write(f, "panel work " + h, rows[ty])
    compare(rows)


if __name__ == "__main__":
    main(*sys.argv[1:])
