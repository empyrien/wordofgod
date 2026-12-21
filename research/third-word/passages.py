"""Locate written counts, products, missing letters and possible gaps in the editions."""

from collections import Counter, defaultdict
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "forty-eight"))
from references import raw_rows  # noqa: E402
from middle import c, value  # noqa: E402
from openings import save  # noqa: E402

GOALS = (328, 329, 454, 298, 288, 289, 785, 786, 787)
DIGITS = re.compile(r"\d+(?:[٬,]\d{3})?")
# Arabic prose can put the hundreds on either side of a lower number.
HUNDREDS = {
    2: r"م(?:ا?[يئ]|ا)ت(?:[اي]ن)",
    3: r"ثلا?ث *م(?:ا?[يئ]|ا)[ةه]?",
    4: r"اربع *م(?:ا?[يئ]|ا)[ةه]?",
    7: r"سبع *م(?:ا?[يئ]|ا)[ةه]?",
}
UNITS = {4: r"اربع", 5: r"خمس", 6: r"ست", 7: r"سبع", 8: r"ثماني?", 9: r"تسع"}
TENS = {2: "عشر", 5: "خمس", 8: "ثمان", 9: "تسع"}
P100 = {2: "دو *صد|دويست", 3: "سي *صد", 4: "چهار *صد", 7: "هفت *صد"}
P10 = {2: "بيست", 5: "پنجاه", 8: "هشتاد", 9: "نود"}
P1 = {4: "چهار", 5: "پنج", 6: "شش", 7: "هفت", 8: "هشت", 9: "نه"}


def pattern(n):
    a, b, d = map(int, str(n))
    hi = HUNDREDS[a]
    lo = UNITS[d] + r"[هة]? *و *(?:ال)?" + TENS[b] + r"[وي]ن"
    per = "(?:" + P100[a] + ") *و *" + P10[b] + " *و *" + P1[d]
    return (
        r"(?<!\S)(?:و|ف|ب|ك|ل|ال|بال|وال)?(?:"
        + hi
        + " *و *"
        + lo
        + "|"
        + lo
        + " *و *"
        + hi
        + "|"
        + per
        + r")(?!\S)"
    )


NUM = re.compile("|".join("(?P<n" + str(n) + ">" + pattern(n) + ")" for n in GOALS))
PROD = re.compile(r"(?:ضرب|مضروب|ضارب|تضريب)")
WAW = re.compile(r"(?<!\S)(?:و|ب|ف|ل|ال|بال|وال|فال|لل)?واو(?:ا|ي[هة]?|ين)?(?!\S)")
HU = re.compile(r"(?<!\S)(?:و|ب|ف|ل|ال|بال|وال|فال)?هو(?!\S)")
SIX = re.compile(r"(?<!\S)(?:و|ب|ف|ل|ال|بال|وال|فال)?(?:ست[هة]?|شش|6)(?!\S)")
ELEVEN = re.compile(
    r"(?<!\S)(?:و|ب|ف|ل|ال|بال|وال|فال)?(?:احد[يا]? *عشر[هة]?|يازده|11)(?!\S)"
)
RM = re.compile(r"(?<!\S)(?:و|ب|ف|ل|ال|بال|وال|فال|لل)?رحم(?:ا?ن|يم)(?!\S)")
HIDE = re.compile(
    r"(?:خف[اي]|مخف|غ[اي]ب|مغي|حجب|محتج|مستتر|طرح|حذف|محذوف|اسقط|ساقط|نقص|ناقص|بغير|بدون|ستر|پنهان|محجوب|مستور|سقط)"
)
ALIF = re.compile(r"(?<!\S)(?:و|ب|ف|ل|ال|بال|وال|فال|لل)?الف(?:ا|ين|ات|ي)?(?!\S)")
BEFORE = re.compile(
    r"عدد|عدت|عدة|عده|افق|هندس|حساب|مربع|تربيع|مثلث|شكل|دائر|مستدير|مخمس|سطور|جدول|رسم|رقم|رقوم|مقام العد|استنطاق|صورت|صورة|اشكال|اضلاع|نقش"
)
FIG = re.compile(r"(?<!\S)(?:و|ف|ب|ل|ك)?هكذا(?!\S)")
NAME = re.compile(r"محمد *رسول *الله")
NUMBERED = re.compile(
    r"عدد|عدت|عد[ةه]|حساب|ارقام|رقم|جمل|هندس|بالابجد|بحروف|مقدار|استنطاق"
)


def normalized(s):
    pieces = []
    off = 0
    for d in DIGITS.finditer(s):
        pieces.append(c.inv.normalize(s[off : d.start()]))
        pieces.append(str(int(d.group().replace(",", "").replace("٬", ""))))
        off = d.end()
    pieces.append(c.inv.normalize(s[off:]))
    return " ".join(t for t in pieces if t)


def numbers(t):
    for m in DIGITS.finditer(t):
        n = int(m[0])
        if n in GOALS:
            yield m.start(), n, m[0]
    if not any(
        s in t for s in ("عشر", "خمس", "ثمان", "تسع", "بيست", "پنجاه", "هشتاد", "نود")
    ):
        return
    for m in NUM.finditer(t):
        yield m.start(), int(m.lastgroup[1:]), m[0]


def gaps(t):
    if "هكذا" not in t:
        return
    words = t.split()
    for i, w in enumerate(words[:-1]):
        if not FIG.fullmatch(w):
            continue
        before = " ".join(words[max(0, i - 12) : i])
        if not BEFORE.search(before):
            continue
        nxt = words[i + 1]
        if nxt.startswith("و") or nxt.isdecimal():
            yield dict(
                word=i + 1,
                following=nxt,
                kind="digits" if nxt.isdecimal() else "and",
                cue=BEFORE.search(before)[0],
            )


def anchors(t):
    flags = set()
    if "واو" in t and WAW.search(t):
        flags.add("waw")
    if "هو" in t and HU.search(t):
        flags.add("hu")
    if PROD.search(t):
        flags.add("times")
    if ("عشر" in t or "يازده" in t or "11" in t) and ELEVEN.search(t):
        flags.add("eleven")
    if ("ست" in t or "شش" in t or "6" in t) and SIX.search(t):
        flags.add("six")
    if "رحم" in t and RM.search(t):
        flags.add("mercy")
    if "الف" in t and ALIF.search(t):
        flags.add("alif")
    if "رحم" in t and "الف" in t and HIDE.search(t):
        flags.add("loss")
    return flags


def tags(f):
    if {"hu", "waw", "times"} <= f:
        yield "letters"
    if {"eleven", "six", "times"} <= f:
        yield "factors"
    if {"mercy", "alif", "loss"} <= f:
        yield "omission"


def examples():
    return [
        dict(
            word=w,
            value=n,
            digit_sum=sum(int(i) for i in str(n)),
            equals328=int(n == 328),
            sum13=int(sum(map(int, str(n))) == 13),
        )
        for w in (
            "محمد رسول الله",
            "الرحمن",
            "رحمن",
            "لرحمن",
            "الرحيم",
            "لرحيم",
            "الملك",
            "ملك",
            "محمد",
            "واحد",
            "احد",
            "بسم",
            "الله",
            "هو",
            "و",
            "قدر",
        )
        if (n := value(w.replace(" ", ""))) is not None
    ]


def main(base, school, out):
    out.mkdir(exist_ok=True, parents=True)
    nums = []
    examples_all = []
    spans = []
    counts = defaultdict(Counter)
    written = []
    for k, rows in raw_rows(base, school):
        group = k[:2]
        counts[group]["files"] += 1
        prev = None
        for p, s in rows:
            t = normalized(s)
            if not t:
                prev = None
                continue
            counts[group]["rows"] += 1
            parts = t.split()
            if k == "BB00032":
                for i, w in enumerate(parts, 1):
                    if w.isdecimal():
                        written.append(dict(pin=k, p=p, word=i, number=w))
            for offset, n, form in sorted(numbers(t)):
                i = t.count(" ", 0, offset)
                near = " ".join(parts[max(0, i - 32) : i + len(form.split()) + 32])
                nums.append(
                    dict(
                        pin=k,
                        p=p,
                        word=i + 1,
                        n=n,
                        form=form,
                        name=int(bool(RM.search(near))),
                        prophet=int(bool(NAME.search(near))),
                        count=int(bool(NUMBERED.search(near))),
                        opening=int("بسم" in near or "بسمل" in near),
                    )
                )
            if group in ("BB", "BH"):
                examples_all.extend(dict(pin=k, p=p, **d) for d in gaps(t))
            f = anchors(t)
            matches = set(tags(f))
            for tag in sorted(matches):
                spans.append(dict(pin=k, p=p, end=p, tag=tag))
            if prev and p == prev[0] + 1:
                old, fl, ms = prev
                for tag in sorted(set(tags(f | fl)) - matches - ms - {"omission"}):
                    spans.append(dict(pin=k, p=old, end=p, tag=tag))
            prev = (p, f, matches)
    for name, rows in [
        ("numbers", nums),
        ("products", spans),
        ("gaps", examples_all),
        ("commentary", written),
        ("values", examples()),
    ]:
        c.write(out / (name + ".csv"), rows)
    save(out / "coverage.json", dict(counts))
    print("numbers", Counter(t["n"] for t in nums))
    print(
        "contexts", Counter((t["pin"][:2], t["tag"], t["p"] == t["end"]) for t in spans)
    )
    print("digits", written)
    print("deictic", Counter((t["pin"][:2], t["kind"]) for t in examples_all))
    return nums, spans, examples_all, written


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]), HERE)
