"""Find years written in a tablet's own text and say, by a fixed rule, whether the year is the tablet's own.

own      signed    the secretary's name (خادم) stands in the 12 words before the year, and so does a month or the word year
         closing   at most 6 words of the whole text follow the year
         heading   the year stands in the first 25 words
receipt  one of the above, but «رسید» (arrived, was received) stands in the 12 words before: a note of money received
mention  any other place. The tablet then cannot be earlier than the year, if the year is a date already past.
"""
import re, sys

sys.dont_write_bytecode = True
import words as W  # noqa: E402

DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
TOKEN = re.compile(r"\d+|[\u0621-\u064a\u066e-\u06d3]+")
YEARWORD = {"سنه", "السنه", "سال", "عام"}
MONTHS = W.MONTH - {"شهر", "الشهر", "سنه", "السنه", "سلخ", "غره", "مورخه", "تاريخ", "تاريخه", "بتاريخ"}
JOINED = ("فيشهر", "فيسنه", "فيذي")                    # «فیشهر», «فیسنة» and «فی‌ذیقعدة» are sometimes typed as one word
def look(s): return {W.fold(x): v for x, v in s.items()}
UNITS = look(dict(zip("یک دو سه چهار پنج شش هفت هشت نه".split(), range(1, 10))))
UNITS.update(look(dict(zip("احدی اثنتین ثلاث اربع خمس ست سبع ثمان تسع".split(), range(1, 10)))))
UNITS.update(look(dict(zip("واحد اثنین ثلاثة اربعة خمسة ستة سبعة ثمانیة تسعة".split(), range(1, 10)))))
TENS = look(dict(zip("شصت هفتاد هشتاد نود".split(), (60, 70, 80, 90))))
TENS.update(look(dict(zip("ستین سبعین ثمانین تسعین".split(), (60, 70, 80, 90)))))
HUNDREDS = look({"دویست": 200, "سیصد": 300, "مأتین": 200, "مائتین": 200, "مأتان": 200, "ثلاثمائة": 300, "ثلثمائة": 300})
THOUSAND = {W.fold(x) for x in ("هزار", "الف", "الألف", "ألف")}
FIRST, LAST, SIGNED, CLOSING, HEADING = 1260, 1310, 12, 6, 25


def tokens(text):
    """Folded words and figures, with a flag for those an editor put in square brackets."""
    text = W.fold(text.translate(DIGITS)); out, depth, at = [], 0, 0
    for m in re.finditer(r"[\[\]]|" + TOKEN.pattern, text):
        t = m.group()
        if t == "[": depth += 1
        elif t == "]": depth = max(0, depth - 1)
        else: out.append((t, depth > 0))
    return out


def spelled(ts, i):
    """A year of 1260 to 1310 spelled out from place i, such as هزار و دویست و نود و هشت or ثمان و تسعین و مأتین و الف."""
    total, seen, j, last = 0, [], i, i
    while j < len(ts) and j < i + 9:
        w = ts[j]
        if w in ("و", "بعد", "من"): j += 1; continue
        kind = ("u", UNITS[w]) if w in UNITS else ("t", TENS[w]) if w in TENS else ("h", HUNDREDS[w]) if w in HUNDREDS else ("k", 1000) if w in THOUSAND else None
        if not kind or kind[0] in seen: break
        seen.append(kind[0]); total += kind[1]; last = j; j += 1
    if "k" in seen and "h" in seen and FIRST <= total <= LAST: return total, last
    return None


def years(text):
    """Every stated year: dict(year, form, place, cls, rule, supplied, words)."""
    tk = tokens(text); ts = [t for t, _ in tk]; out, i = [], 0
    while i < len(ts):
        y = end = None; form = "figures"
        if re.fullmatch(r"1[23]\d\d", ts[i]) and FIRST <= int(ts[i]) <= LAST: y, end = int(ts[i]), i
        elif re.fullmatch(r"[6-9]\d", ts[i]) and i and (ts[i - 1] in YEARWORD or ts[i - 1] == "فيسنه"): y, end, form = 1200 + int(ts[i]), i, "two figures"
        else:
            s = spelled(ts, i)
            if s and not (YEARWORD & set(ts[max(0, i - 3):i]) or MONTHS & set(ts[max(0, i - SIGNED):i])): i = s[1] + 1; continue   # «هزار و سیصد سنه», a span of 1,300 years
            if s: (y, end), form = s, "words"
        if y is None: i += 1; continue
        before = ts[max(0, i - SIGNED):i]
        dated = any(w in MONTHS or w in YEARWORD or w.startswith(JOINED) for w in before)
        signed = any(w.startswith("خادم") for w in before) and dated
        rule = "signed" if signed else "closing" if len(ts) - 1 - end <= CLOSING else "heading" if i < HEADING and dated else ""
        cls = "mention" if not rule else "receipt" if "رسيد" in before else "own"
        out.append(dict(year=y, form=form, place=i + 1, of=len(ts), cls=cls, rule=rule, supplied=tk[i][1], words=" ".join(ts[max(0, i - 9):end + 4])))
        i = end + 1
    return out


def own(found):
    """The tablet's own year, if every year that the rule calls its own agrees."""
    ys = {f["year"] for f in found if f["cls"] == "own"}
    return ys.pop() if len(ys) == 1 else None
