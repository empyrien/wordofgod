"""Direction of the explicit image of fire and light. Candidate counts, not semantic decisions."""

from collections import Counter, defaultdict
from pathlib import Path
from functools import lru_cache
import re
import sys
import unicodedata
from names import panel, inputs, write, dump
from sources import inv
from diadem import PREFIX
from amounts import NUMS
from second_rank import L

BASE = ("نار", "نور")
SUF = ("", "ا", "ه", "ها", "هم", "نا", "كم", "ك", "ي", "م", "ش", "شان", "مان", "تان", "هن", "هما")
FORM = {
    p + t + s: i + 1
    for i, t in enumerate(BASE)
    for p in PREFIX
    for s in SUF
    if "ال" not in p and not p.endswith("لل") or s == ""
}
PLAIN = {p + t for p in ("", "ال", "و", "وال", "ف", "فال") for t in BASE}
TIGHT = {p + t for p in ("", "ال") for t in BASE}
CHANGE = re.compile("بدل|انقلب|ينقلب|تنقلب|يقلب|تقلب|قلبت|مقلوب|صير|حول|جعل")
INSIDE = re.compile("دخل|يدخل|دخول|وارد|داخل|درامد|ورود")
NEG = re.compile("اعرض|اعراض|معرض|مدبر|انكر|انكار|كفر|جحد|ادبر|ادبار|ناكث|اعتراض|صدوا|روگردان")
POS = re.compile("اقبل|اقبال|توجه|مقبل|امنوا|ايمان|اهتد|توجّه|امن|روي")
DIST = re.compile("فرق|فارق|تفريق|اختلاف|تفاوت|فصل|تباين|بينهما|ضد")
MATH = re.compile(
    "عدد|حساب|مقدار|حروف|الحرف|هندس|خمّس|مخمس|اضف|زياد|نقص|بافزا|بيفزا|اضاف|كمتر|زياد|زد$"
)
GATE = {
    p + t + s for t in ("باب", "ابواب") for p in PREFIX for s in ("", "ه", "ها", "نا", "هم", "ك", "ي")
}
NUM = {p + t: k for k in (5, 6) for t in NUMS[k].split() for p in PREFIX}
HUNDRED = re.compile("مائتي|مائتا|مئتي|مئتا|دويست")
FIFTY = re.compile("خمسين|خمسون|پنجاه")


@lru_cache(None)
def tag(t):
    codes = []
    for c, pattern in (
        ("change", CHANGE),
        ("entry", INSIDE),
        ("away", NEG),
        ("toward", POS),
        ("difference", DIST),
        ("count", MATH),
        ("200", HUNDRED),
        ("50", FIFTY),
    ):
        if pattern.search(t):
            codes.append(c)
    if t in GATE:
        codes.append("gate")
    if t in NUM:
        codes.append(str(NUM[t]))
    if L.get(t) in ("ا", "ه", "و"):
        codes.append(L[t])
    return tuple(codes)


def screen(x, rows):
    p = panel(x)
    key = x.key
    w = x.w
    places = [i for i, t in enumerate(w) if t in FORM]
    if len(places) < 2:
        return
    marked = {}
    for i, j in zip(places, places[1:]):
        if FORM[w[i]] == FORM[w[j]] or j - i > 150:
            continue
        a = x.at[i][0]
        same = a == x.at[j][0]
        direction = str(FORM[w[i]]) + str(FORM[w[j]])
        core = int(w[i] in TIGHT and w[j] in TIGHT)
        base = int(w[i] in PLAIN and w[j] in PLAIN)
        c = min(len(w), i + 151)
        b = max(0, j - 150)
        for k in range(b, c):
            if k not in marked:
                marked[k] = tag(w[k])

        def scan(m, para=False):
            h = defaultdict(list)
            for k in range(max(0, j - m), min(len(w), i + m + 1)):
                if para and x.at[k][0] != a:
                    continue
                for cat in marked[k]:
                    h[cat].append(k)
            return h

        def context(m, para=False):
            return " ".join(
                w[k]
                for k in range(max(0, i - m), min(j + m + 1, len(w)))
                if not para or x.at[k][0] == a
            )

        def summary(h, flags):
            return " ".join(w[k] for k in sorted({j for g in flags for j in h.get(g, [])}))

        def yn(h):
            return " ".join(t for t in sorted(h))

        flags = ("5", "6", "ا", "و", "ه")
        common = (p, key, x.loc(i), x.loc(j), w[i], w[j], direction, j - i, int(same), base, core)
        for radius in (40, 150):
            if j - i > radius:
                continue
            h = scan(radius)
            counts = summary(h, flags)
            high = "200" in h and "50" in h
            rows["all"].append(
                (
                    *common,
                    radius,
                    yn(h),
                    counts,
                    int(high),
                    summary(h, ["difference", "count", "200", "50"]),
                )
            )
            if (counts or high) and (
                p in ("BB", "BH", "SK", "SA", "AB", "BRL")
                or (h.keys() & {"gate", "count", "difference"})
            ):
                rows["numbers"].append(
                    (
                        *common,
                        radius,
                        yn(h),
                        counts,
                        int(high),
                        summary(h, ["difference", "count", "200", "50"]),
                        context(8),
                    )
                )
        if j - i <= 12 and same:
            h = scan(12, True)
            # Independent of trigger, keep a longer human-readable concordance.
            rows["near"].append((*common, yn(h), summary(h, list(h)), context(12, True)))
        if j - i <= 40 and same:
            h = scan(40, True)
            if {"change", "gate", "entry", "difference"} & h.keys():
                rows["extra"].append(
                    (
                        *common,
                        yn(h),
                        summary(h, ["entry", "change", "gate", "difference"]),
                        context(6, True),
                    )
                )


def main(*args):
    rows = defaultdict(list)
    for x in inputs(args):
        screen(x, rows)
    # Inventory normalization strips digits. Supplement within the same paragraph on every Arabic numeric form.
    for k, _, raw in inv.records(Path(args[0])):
        if not any(char.isdecimal() for char in raw.decode("utf8")):
            continue
        for n, para in enumerate(inv.paragraphs(raw), 1):
            if not any(char.isdecimal() for char in para):
                continue
            text = "".join(str(unicodedata.decimal(c)) if c.isdecimal() else c for c in para)
            hits = re.findall(r"(?<!\d)(?:251|256|5|6)(?!\d)", text)
            words = inv.normalize(text).split()
            if hits and {FORM[t] for t in words if t in FORM} == {1, 2}:
                rows["digits"].append((k, n, " ".join(hits)))
    prefix = "panel work start end first second direction gap same_p plain tight "
    write("fire-pairs.csv.gz", prefix + "radius cues arithmetic hundreds math", rows["all"])
    write(
        "fire-numbers.csv.gz", prefix + "radius cues arithmetic hundreds math context", rows["numbers"]
    )
    write("fire-near.csv.gz", prefix + "cues markers context", rows["near"])
    write("fire-review.csv.gz", prefix + "cues markers context", rows["extra"])
    write("fire-digits.csv", "work paragraph values", rows["digits"])
    counts = {}
    for p in sorted({r[0] for r in rows["near"]}):
        z = [r for r in rows["near"] if r[0] == p]
        counts[p] = {}
        for mode, col in (("broad", None), ("plain", 9), ("tight", 10)):
            v = [r for r in z if col is None or r[col]]
            counts[p][mode] = {}
            for label in ("all", "change", "entry", "gate", "away", "toward", "difference"):
                h = [r for r in v if label == "all" or label in r[11].split()]
                d = defaultdict(set)
                for r in h:
                    d[r[1]].add(r[6])
                counts[p][mode][label] = dict(
                    pairs=Counter(r[6] for r in h),
                    works=Counter("+".join(sorted(v)) for v in d.values()),
                )
    dump("fire.json", counts)


if __name__ == "__main__":
    main(*sys.argv[1:])
