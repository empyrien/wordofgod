"""Turn a typed text into words that carry no date and as little of the typist's spelling as possible."""
import re, sys, unicodedata
from collections import Counter

sys.dont_write_bytecode = True
BRACKET = re.compile(r"\[[^\]]*\]")
MARKS = {c: None for c in range(0x610, 0x700) if unicodedata.category(chr(c)).startswith("M")}
MARKS.update({ord(c): None for c in "ـ\u200c\u200d\u200e\u200f\u0674"})
FOLD = {ord(a): ord(b) for a, b in ("آا", "أا", "إا", "ٱا", "یي", "ىي", "ئي", "کك", "ۀه", "ەه", "ہه", "ھه", "ةه", "ؤو")}
FOLD[ord("ء")] = None
WORD = re.compile(r"[\u0621-\u064a\u066e-\u06d3]+")
MONTH = set("محرم المحرم صفر رجب الرجب شعبان رمضان شوال ذيقعده ذيقعد ذيالقعده ذيحجه ذيالحجه ذيالحج "
            "جمادي ربيع جماديالاولي جماديالاول جماديالثاني جماديالثانيه ربيعالاول ربيعالاولي ربيعالثاني ربيعالثانيه "
            "رمضانالمبارك جماديالاخر جماديالاخره ربيعالاخر القعده الحجه قعده "
            "شهر الشهر سنه السنه سنهء سلخ غره مورخه بتاريخ تاريخ تاريخه".split())
AFTER = set("الاول الاولي الثاني الثانيه الاخر الاخره اول ثاني اولي".split())       # only after ربيع or جمادي
NUMBER = set("""دو سه چهار پنج شش هفت هشت ده يازده دوازده سيزده چهارده پانزده شانزده هفده هجده هيجده هيجدهم نوزده
بيست سي چهل پنجاه شصت هفتاد هشتاد نود صد دويست سيصد هزار
ثلاث ثلاثه اربع اربعه خمس خمسه ست سته سبع سبعه ثمان ثمانيه تسع تسعه عشر عشره
عشرين ثلاثين اربعين خمسين ستين سبعين ثمانين تسعين مايه ماتين مايتين ثلاثمايه ثلاثماه الف الستين السبعين الثمانين التسعين
العشرين التسع الالف ثاني ثالث رابع خامس سادس سابع ثامن تاسع عاشر""".split())


def fold(text):
    return unicodedata.normalize("NFKC", text).translate(MARKS).translate(FOLD)


MONTH, AFTER, NUMBER = ({fold(w) for w in s} for s in (MONTH, AFTER, NUMBER))


def words(text):
    """Words after removing editors' brackets, figures, months, year words and number words."""
    out, last = [], ""
    for w in WORD.findall(fold(BRACKET.sub(" ", text))):
        if w in MONTH or w in NUMBER or (w in AFTER and last in ("ربيع", "جمادي")) or (w == "ذي"):
            last = w; continue
        if out and last in ("مي", "نمي") and out[-1] == last:     # «می شود» and «میشود» are one word
            out[-1] += w; last = w; continue
        out.append(w); last = w
    return out


def raw_words(text):
    """The same masking, with the typist's spelling and marks left as they are (used only as a contrast)."""
    out = []
    text = BRACKET.sub(" ", unicodedata.normalize("NFC", text))
    for w in re.findall(r"[^\s\d۰-۹٠-٩.,،؛:!؟()«»\"*|/-]+", text):
        f = "".join(WORD.findall(fold(w)))
        if f and f not in MONTH and f not in NUMBER:
            out.append(w)
    return out


def grams(ws, kind):
    c = Counter()
    if "1" in kind: c.update(ws)
    if "2" in kind: c.update(a + " " + b for a, b in zip(ws, ws[1:]))
    if "c" in kind:
        s = " ".join(ws); c.update(s[i:i + 5] for i in range(len(s) - 4))
    return c
