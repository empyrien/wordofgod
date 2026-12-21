"""Four named letters in their original orders. First complete windows and literal transitions."""

from collections import Counter, defaultdict
from bisect import bisect_left
from itertools import permutations
from pathlib import Path
import csv
import gzip
import re
import sys
from names import panel, inputs, write, dump, HERE
from diadem import PREF, INV
from amounts import LABELS, SHORT, VALUES
from echo import titles
from sources import inv

L = {p + s: g for p in PREF for s, g in LABELS.items()}
A = {p + s: g for p in PREF for s, g in SHORT.items()}
MARK = {
    "حرف",
    "عدد",
    "اسم",
    "مقام",
    "رتبة",
    "لفظ",
    "صورة",
    "اشباع",
    "والحرف",
    "بالحرف",
    "حرفي",
    "وحرف",
    "الحرف",
    "العدد",
}
DIC = {"ه": "H", "و": "W", "ن": "N", "س": "S"}
STEPS = {k: INV[10 * v] for k, v in VALUES.items() if v <= 9}
PLAIN = {p + "علي" for p in PREF}
HUNDRED = {p + t for p in PREF for t in "مائة مئة مائه مئه صد".split()}
TEN = {p + t for p in PREF for t in "عشر عشرة عشره ده".split()}
GATE = {p + "باب" for p in PREF}
LETTERB = {p + "باء" for p in PREF}
KEY = re.compile(
    "نزل|نزول|مرتبة|مرتبه|رتبة|رتبه|العشرات|العشرة|الثاني|عشرات|احاد|تنزل|صعود|يرفع|ترفع|بتنزل|تولد|هبوط|الظاهر|الباطن|باطن|اشباع|منكوس|استنطاق"
)
DELETE = re.compile("حذف|تحذف|اسقط|تسقط|اسقاط|يحذف|محذوف|طرح|اخذ|ارفع|يزال|عكس|اعكس")
SIGNS = re.compile(r"(?<![0-9])110(?![0-9])")


def raw_numbers(src):
    data = []
    for k, _, o in inv.records(Path(src)):
        if k[:2] not in ("BB", "BH"):
            continue
        for i, s in enumerate(inv.paragraphs(o), 1):
            t = s.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789"))
            for m in SIGNS.finditer(t):
                data.append(
                    (k, i, m.start() + 1, t[max(0, m.start() - 28) : m.end() + 28].replace("\n", " "))
                )
    write("numeral-110.csv", "work paragraph character context", data)


def sums(w):
    found = []
    for i, v in enumerate(w):
        if v in HUNDRED or v in TEN:
            j = i + 1
            if j < len(w) and w[j] == "و":
                j += 1
            if (
                j < len(w)
                and (j > i + 1 or w[j].startswith("و"))
                and w[j] in (TEN if v in HUNDRED else HUNDRED)
            ):
                found.append(i)
    return found


def interval(ls, i, j):
    return ls[bisect_left(ls, i) : bisect_left(ls, j + 1)]


def test(x, rows):
    a, k = panel(x), x.key
    w = x.w
    full = {i: L[t] for i, t in enumerate(w) if t in L}
    gate = [i for i, t in enumerate(w) if t in GATE]
    if not full and not gate:
        return
    step = [(i, full[i]) for i in full]
    for t, (i, f) in enumerate(step):
        for j, g in step[t + 1 : t + 41]:
            if j - i > 40:
                break
            if STEPS.get(f) != g and STEPS.get(g) != f:
                continue
            z = [h for h in range(max(0, i - 5), min(len(w), j + 6)) if KEY.search(w[h])]
            rows["decade"].append(
                (
                    a,
                    k,
                    x.loc(i),
                    x.loc(j),
                    f + g,
                    "up" if STEPS.get(f) == g else "down",
                    j - i,
                    int(x.at[i][0] == x.at[j][0]),
                    x.refs(z),
                    " ".join(w[h] for h in z),
                    " ".join(w[max(0, i - 3) : j + 4]),
                )
            )
    names = [i for i, t in enumerate(w) if t in LETTERB]
    for g in gate:
        nn = interval(names, g - 40, g + 40)
        if nn:
            drop = [j for j in range(max(0, g - 40), min(g + 41, len(w))) if DELETE.search(w[j])]
            if drop:
                rows["drop"].append(
                    (
                        a,
                        k,
                        x.loc(g),
                        x.refs(nn),
                        x.refs(drop),
                        " ".join(w[d] for d in drop),
                        " ".join(w[max(0, g - 12) : g + 13]),
                    )
                )
    if not any(g in DIC for g in full.values()) and not any(t in ("ه", "ن", "س") for t in w):
        return
    focus = {i: full[i] for i in full if full[i] in DIC}
    short = dict(focus)
    signs = dict(focus)
    for i, t in enumerate(w):
        if i and w[i - 1] in MARK and A.get(t) in DIC:
            short[i] = A[t]
        if t in DIC:
            signs[i] = t
    qs = list(titles(w))
    value = sums(w)
    byname = [i for i, u in enumerate(w) if u in PLAIN and "ال" in u]
    if k == "BH00073":
        for i, t in enumerate(w):
            if (
                i in focus
                or i in value
                or i in byname
                or i in [q for _, ps in qs for q in ps]
                or t == "عشرة"
            ):
                rows["hu"].append(
                    (
                        a,
                        k,
                        x.loc(i),
                        i - x.at.index((33, 61)),
                        t,
                        DIC.get(focus.get(i), ""),
                        " ".join(w[max(0, i - 4) : i + 5]),
                    )
                )
    loc = list(full)
    cand = set()
    for typ, marks in [("long", focus), ("labelled", short), ("single", signs)]:
        if len(set(marks.values())) < 4:
            continue
        pts = sorted(marks)
        for h, i in enumerate(pts):
            seen = {marks[i]}
            ps = [i]
            for j in pts[h + 1 :]:
                if j - i > 150 or marks[j] == marks[i]:
                    break
                if marks[j] in seen:
                    continue
                seen.add(marks[j])
                ps.append(j)
                if len(ps) == 4:
                    break
            if len(ps) != 4 or tuple(ps) in cand:
                continue
            cand.add(tuple(ps))
            last = ps[-1]
            order = "".join(DIC[marks[j]] for j in ps)
            near = [t for t in range(max(0, i - 15), min(last + 16, len(w))) if KEY.search(w[t])]
            qrs = " ".join(t + "/" + x.loc(b[0]) for t, b in qs if i - 150 <= b[0] <= last + 150)
            rows["four"].append(
                (
                    a,
                    k,
                    x.loc(i),
                    x.loc(last),
                    typ,
                    order,
                    last - i,
                    x.refs(ps),
                    int(x.at[i][0] == x.at[last][0]),
                    len(interval(loc, i, last)),
                    "".join(full[j] for j in interval(loc, i, last)),
                    qrs,
                    x.refs(interval(value, i - 150, last + 150)),
                    x.refs(interval(byname, i - 150, last + 150)),
                    " ".join(w[z] for z in near[:20]),
                )
            )
    # Include possible 110s near either pair even when the four are absent.
    for b in value:
        both = interval(list(focus), b - 150, b + 150)
        if both:
            rows["sums"].append(
                (
                    a,
                    k,
                    x.loc(b),
                    x.refs(both),
                    "".join(DIC[focus[i]] for i in both),
                    x.refs(interval(byname, b - 150, b + 150)),
                    " ".join(w[max(0, b - 6) : b + 9]),
                )
            )
    # Strictly ordered subsequences, one shortest completion of each type per start.
    where = {v: [i for i, c in focus.items() if c == letter] for letter, v in DIC.items()}
    if all(where.values()):
        for ptn in permutations("HWNS"):
            best = None
            for i in where[ptn[0]]:
                ps = [i]
                for t in ptn[1:]:
                    ar = where[t]
                    h = bisect_left(ar, ps[-1] + 1)
                    if h == len(ar):
                        break
                    ps.append(ar[h])
                if len(ps) == 4 and (best is None or (ps[-1] - ps[0], ps) < best):
                    best = ps[-1] - ps[0], ps
            if best:
                n, pp = best
                rows["least"].append(
                    (
                        a,
                        k,
                        "".join(ptn),
                        n,
                        x.refs(pp),
                        len(interval(loc, pp[0], pp[-1])),
                        "".join(full[j] for j in interval(loc, pp[0], pp[-1]))[:80],
                    )
                )


def directional(x, source, rows):
    for g in source.get(x.key, []):
        i = x.at.index(tuple(map(int, g["start"].split("."))))
        j = x.at.index(tuple(map(int, g["end"].split("."))))
        w = x.w
        wide = [
            (t, v)
            for t in range(max(0, i - 150), min(len(w), j + 151))
            if KEY.search(v := w[t]) or v.endswith(("عدد", "حساب", "ارقام", "اعداد"))
        ]
        rows["usage"].append(
            (
                g["panel"],
                x.key,
                g["start"],
                g["letters"],
                w[i - 1] if i else "",
                int("ارض" in g["context"]),
                " ".join(v for t, v in wide if i - 40 <= t <= j + 40),
                " ".join(v for _, v in wide),
                g["context"],
            )
        )


def main(*args):
    rows = defaultdict(list)
    raw_numbers(args[0])
    tab = list(csv.DictReader(gzip.open(HERE / "tens-pairs.csv.gz", "rt", encoding="utf8")))
    source = defaultdict(list)
    for t in tab:
        if t["class"] in ("up", "down") and t["panel"] in ("BH", "BB", "SA", "SK", "AB", "BRL"):
            source[t["work"]].append(t)
    for x in inputs(args):
        test(x, rows)
        directional(x, source, rows)
    for ty, f, hd in [
        (
            "decade",
            "decimal-relations.csv.gz",
            "start end signs direction gap same_p markers cues context",
        ),
        (
            "four",
            "four-signs.csv.gz",
            "start end form order width positions same_p length letters names number title cues",
        ),
        ("least", "least-letters.csv", "order width positions length letters"),
        ("drop", "remove-ba.csv", "pos letters edits verbs context"),
        ("sums", "number-nearby.csv", "pos places orders title context"),
        ("hu", "treatise-hu.csv", "pos relative term sign context"),
        ("usage", "tens-places.csv", "pos signs before land near broad context"),
    ]:
        write(f, "panel work " + hd, rows[ty])
    report = {}
    for a in sorted({r["panel"] for r in tab}):
        ss = [r for r in tab if r["panel"] == a]
        groups = {}
        for h, v in [
            ("decade", [s for s in ss if s["class"] in ("up", "down")]),
            ("all_other", [s for s in ss if s["class"] == "other"]),
        ]:
            if not v:
                continue
            major = Counter(t["letters"] for t in v).most_common(1)[0][0]
            g = {"major": major}
            for key, fn in [
                ("all", lambda t: str(t)),
                ("work_pair", lambda t: (t["work"], t["letters"])),
                ("one_of_each", lambda t: t["letters"]),
                ("remainder", lambda t: str(t)),
            ]:
                s = {fn(t): t for t in v if (key != "remainder" or t["letters"] != major)}
                g[key] = Counter("up" if int(t["a"]) < int(t["b"]) else "down" for t in s.values())
            groups[h] = g
        groups["changes"] = Counter(t[4] for t in rows["decade"] if t[0] == a)
        groups["four"] = Counter(t[5] for t in rows["four"] if t[0] == a and t[4] == "long")
        groups["minima"] = Counter(t[2] for t in rows["least"] if t[0] == a and t[3] <= 150)
        report[a] = groups
    dump("second-rank.json", report)


if __name__ == "__main__":
    main(*sys.argv[1:])
