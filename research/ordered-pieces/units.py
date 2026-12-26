#!/usr/bin/env python3
"""Census of directions to use two identified pieces of text, in both authors.

Usage: python3 -B units.py RAW OUT

Reads   RAW/records.csv and RAW/forms.tsv
Writes  OUT/results.json            counts only
        OUT/coordinates.tsv         positions and labels, no source wording
        OUT/private/contexts.tsv    numbered contexts, author and label withheld
        OUT/private/key.tsv         what each number is; open after reading

The labels sort passages for reading. They do not decide what a passage means.
The rules are explained in units.md. Python 3.9 standard library only.
"""
import csv
import hashlib
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import zip_longest
from pathlib import Path

PANELS = ("BB", "BH")
WITHHELD = "BB00373"                      # never searched, counted or printed
EXPOSED = ("BB00461", "BB00674", "BB00675")   # the notice that prompted this
CALIBRATION = (("BB00461", 8), ("BB00674", 1))

REACH = 12          # a verb must stand this close to the pieces
PAIR_GAP = 25       # most words between two pieces
QUOTE_REACH = 45    # most words between "from his saying" and "to his saying"
EDGE_REACH = 15     # the same for "from the beginning ... to the end"
RUN = 6             # shared words that make two hits one passage
COMMON = 4          # a run in more families than this is a formula

PAIRS = ("ordered_pair", "joined_pair", "listed_pair")
TIERS = PAIRS + ("range_direction", "single_join", "negated", "petition",
                 "first_person", "statement", "range_citation", "letters")
CAPS = {"ordered_pair": 60, "joined_pair": 60, "listed_pair": 30,
        "range_direction": 40, "single_join": 20, "negated": 20, "petition": 8,
        "first_person": 6, "statement": 12, "range_citation": 12, "letters": 8}
STATUS = ("usable", "negated", "petition", "first_person", "statement")

# ---------------------------------------------------------------- spelling

FOLD = str.maketrans({
    "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا",
    "ى": "ي", "ی": "ي", "ې": "ي", "ئ": "ي",
    "ؤ": "و", "ک": "ك", "ڪ": "ك",
    "ة": "ه", "ۃ": "ه", "ۀ": "ه", "ہ": "ه", "ۂ": "ه", "ھ": "ه", "ە": "ه",
    "ٴ": None,
})
FATHA, KASRA, SHADDA = chr(0x64E), chr(0x650), chr(0x651)


@lru_cache(maxsize=None)
def letters(token):
    """Letters as written. Vowel signs, joiners, digits and punctuation go."""
    text = unicodedata.normalize("NFKC", token)
    return "".join(c for c in text if unicodedata.category(c) == "Lo")


@lru_cache(maxsize=None)
def norm(token):
    """Search spelling."""
    w = letters(token).translate(FOLD)
    return w[:-1] if len(w) > 3 and w.endswith("هء") else w


def vocab(text):
    return frozenset(norm(w) for w in text.split())


def table(rows):
    """{word: label} from (label, words) rows. The first label wins."""
    out = {}
    for label, text in rows:
        for w in text.split():
            out.setdefault(norm(w), label)
    return out


AND, SO, AL = norm("و"), norm("ف"), norm("ال")
AND_SO = AND + SO
PREPOSITION = norm("بلك")
ARTICLES = (AL, norm("لل"))


@lru_cache(maxsize=None)
def heads(w):
    """The word, then the word without one leading and/so."""
    return (w, w[1:]) if len(w) > 3 and w[0] in AND_SO else (w,)


@lru_cache(maxsize=None)
def nouns(w):
    """The word without and/so, by/for/as and the article. Longest first."""
    out = set(heads(w))
    out |= {s[1:] for s in out if len(s) > 3 and s[0] in PREPOSITION}
    out |= {s[2:] for s in out if len(s) > 4 and s[:2] in ARTICLES}
    return tuple(sorted(out, key=lambda s: (-len(s), s)))


def article(w):
    return any(len(s) > 4 and s[:2] == AL for s in nouns(w))


def vowel_after(token, letter):
    text = unicodedata.normalize("NFD", token)
    i = text.find(letter)
    return text[i + 1:i + 2] if i >= 0 else ""


# ------------------------------------------------------------- small words
# Fixed before any run. Matched after at most one leading and/so.

PLAIN = {
    "from": vocab("من از ز"),
    "to": vocab("الى تا حتى لغایت"),
    "fused_from": vocab("منقوله"),
    "fused_to": vocab("الیقوله"),
    "where": vocab("آنجا اینجا آنجائیکه حیث موضع"),
    "says": vocab("میفرماید میفرمایند فرموده یقول قال"),
    "this": vocab("هذه هذا هاتین هاتان هذین هذان تلک ذلک این همین"),
    "then": vocab("ثم بعد بعده بعدها بعدهما سپس پس آنگاه عقب عقبه قبل ثانیا ثالثا"),
    "no": vocab("لا"),
    "not": vocab("لم لن ما"),
    "mustnot": vocab("نباید نشاید"),
    "except": vocab("الا مگر جز غیر"),
    "that": vocab("ان بان"),
    "if": vocab("من اذا لو کلما متی اگر هر هرکس هرکه هرکسی"),
    "must": vocab("""فرض یجب وجب ینبغی امر امرتم امرنا اذن علیک علیکم علیه
                     باید بباید بایست لازم واجب لابد"""),
    "vocative": vocab("""اللهم ربی ربنا الهی الهنا سبحانک اسألک اسئلک نسألک نسئلک
                         ادعوک پروردگارا خداوندا خدایا الها"""),
    "for_me": vocab("لی لنا لعبدک لعبادک لامتک لامائک لاحبائک لاولیائک لاصفیائک"),
    "cite": vocab("""کما قال یقول چنانچه چنانکه میفرماید میفرمایند فرموده نازل
                     تفسیر"""),
}
DROP = vocab("ی ء")                      # detached Persian ending
PREFIX = vocab("می نمی همی")             # detached Persian verb prefix

# ----------------------------------------------------------- nouns of text

PRONOUNS = tuple(norm(x) for x in ("ه", "ها", "هما", "هم", "ک", "کم"))
PASSAGE, DUAL = {}, set()


def text_noun(label, singular, plural=""):
    for b in (norm(w) for w in singular.split()):
        stem = b[:-1] + "ت" if b.endswith("ه") else b
        forms = [b, b + "ي", b + "اي", b + "ها", b + "هاي"]
        forms += [stem + p for p in PRONOUNS]
        two = [stem + "ين", stem + "ان"]
        DUAL.update(two)
        for f in forms + two:
            PASSAGE.setdefault(f, label)
    for b in (norm(w) for w in plural.split()):
        for f in [b, b + "ي"] + [b + p for p in PRONOUNS]:
            PASSAGE.setdefault(f, label)


text_noun("verse", "آیه", "آیات")
text_noun("sura", "سوره", "سور")
text_noun("line", "سطر", "سطور اسطر")
text_noun("couplet", "بیت", "ابیات")
text_noun("half_line", "مصرع مصراع")
text_noun("poem", "قصیده شعر", "قصائد اشعار")
text_noun("prayer", "دعاء دعا مناجات", "ادعیه")
text_noun("sermon", "خطبه")
text_noun("visitation", "زیاره زیارت", "زیارات")
text_noun("tablet", "لوح", "الواح")
text_noun("leaf", "صحیفه صفحه", "صحف صفحات")
text_noun("paragraph", "فقره", "فقرات")
text_noun("letter_sent", "توقیع", "توقیعات")
text_noun("chapter", "باب فصل", "ابواب فصول")
text_noun("part", "جزء", "اجزاء")
text_noun("book", "کتاب")
text_noun("phrase", "کلمه عباره عبارت", "کلمات عبارات")
# "O thou" (feminine) has the same letters as "its verse".
for _w in ("أیتها", "أیته"):
    PASSAGE.pop(norm(_w), None)
STRONG = frozenset(("verse", "sura", "line", "couplet", "half_line", "poem", "prayer",
                    "sermon", "visitation", "tablet", "leaf", "paragraph"))
NAMABLE = frozenset(("sura", "prayer", "sermon", "visitation", "poem"))
VERSE_NAMES = vocab("کرسی")
NOT_A_NAME = vocab("""الله الذی التی الذین اللهم المبارکه المبارک المقدسه الشریفه
    العظیمه الکریمه را که با به در بر است بود هم نیز فی علی مع هو هی ما لا الا
    او یا""")
FAMILY = vocab("اهل ال آل")
HOUSE = vocab("الله الحرام العتیق المعمور العدل المقدس الاعظم")
FATIHA, BOOK, TWO = norm("فاتحه"), norm("کتاب"), norm("دو")
HIS_SAYING = norm("قوله")
AFTERLIFE = norm("آخره")
ENDS = vocab("آخره آخر")
POSSESSORS = norm("اولی")

ORD = table((
    (1, "اول اولی اولین نخست نخستین حادی حادیه"),
    (2, "ثانی ثانیه دوم دویم دومین"), (3, "ثالث ثالثه سوم سیم سیوم سومین"),
    (4, "رابع رابعه چهارم"), (5, "خامس خامسه پنجم"), (6, "سادس سادسه ششم"),
    (7, "سابع سابعه هفتم"), (8, "ثامن ثامنه هشتم"), (9, "تاسع تاسعه نهم"),
    (10, "عاشر عاشره دهم"), (99, "اخیر اخیره"),
))
TENS = table(((10, "عشر عشره"), (20, "عشرین عشرون")))
BEFORE_NOUN = vocab("اولین نخست نخستین دومین سومین")
PERSIAN_ORD = vocab("دوم دویم سوم سیم سیوم چهارم پنجم ششم هفتم هشتم نهم دهم")

EDGE = {}
for _side, _text in (("first", "اول اوائل ابتدا ابتداء ابتدای بدایه بدایت"),
                     ("last", "آخر اواخر انتها انتهاء انتهای خاتمه ختام نهایه نهایت")):
    for _w in _text.split():
        EDGE.setdefault(norm(_w), (_side, False))
        for _p in ("ه", "ها", "ش"):
            EDGE.setdefault(norm(_w) + _p, (_side, True))

SLOT = table((("day", "یوم روز"), ("night", "لیله شب"), ("rakah", "رکعه رکعت"),
              ("hour", "ساعه ساعت"), ("month", "شهر ماه"), ("week", "اسبوع هفته")))
WEEKDAY = table((("sat", "سبت شنبه"), ("sun", "الاحد یکشنبه"),
                 ("mon", "اثنین اثنان دوشنبه"),
                 ("tue", "ثلثاء ثلاثاء ثلثا ثلاثا سهشنبه"),
                 ("wed", "اربعاء اربعا چهارشنبه"), ("thu", "خمیس پنجشنبه"),
                 ("fri", "جمعه آدینه")))
SHANBE = norm("شنبه")
SHANBE_NUMBER = table((("sun", "یک"), ("mon", "دو"), ("tue", "سه"),
                       ("wed", "چهار"), ("thu", "پنج")))

# Matched after and/so, by/for/as and the article.
NOUN_SETS = {
    "other": vocab("آخر اخری دیگر دیگری"),
    "letter": vocab("حرف حروف احرف اسم اسماء اسما نقطه عدد اعداد"),
    "poetry": vocab("شعر اشعار ابیات قصیده قصائد مصرع مصراع غزل"),
    "repeat": vocab("مره مرات مرتبه دفعه دفعات کره"),
    "fatiha": frozenset((FATIHA,)),
    "material": vocab("زعفران مشک گلاب حریر کاغذ مداد"),
    "substance": vocab("زیبق کبریت نحاس رصاص دهن دواء عسل"),
}

# ------------------------------------------------------------------- verbs
# {word: (act, form)}. imp1: a written hamza means "I ..."; imp4: it does not.

ACTS = {}
OBJECTS = tuple(norm(x) for x in ("ه", "ها", "هما", "هم", "هن"))


def put(words, act, form):
    for w in words:
        ACTS.setdefault(w, (act, form))


def governed(bodies, act):
    plain = [p + b for p in ("ي", "ت") for b in bodies]
    put(["ل" + p for p in plain], act, "lam")
    put(plain, act, "imperfect")


def arabic(act, imperative, stem, form="imp1"):
    base, body = norm(imperative), norm(stem)
    put([base + e for e in ("", "ي", "ا", "وا", "ن")]
        + [base + j + o for j in ("", "و") for o in OBJECTS], act, form)
    governed([body + e for e in ("", "وا", "ون", "ن", "ان")]
             + [body + j + o for j in ("", "و", "ون", "ن") for o in OBJECTS], act)


put(vocab("اقرأ اقرء اقرئی اقرؤا اقرءوا اقرأوا اقرؤوا اقرئوا"), "read", "imp1")
put([norm(b) + o for b in ("اقرأ", "اقرء", "اقرئ", "اقرؤ", "اقرؤو", "اقرءو")
     for o in OBJECTS], "read", "imp1")
governed(sorted(vocab("""قرأ قرء قرئ قرؤن قرؤا قرءون قرءوا قرأون قرأوا قرئون قرئوا
                         قرؤون قرؤوا قرئن قرءن قرأن"""))
         + [norm(b) + o for b in ("قرأ", "قرء", "قرئ", "قرؤ", "قرؤن") for o in OBJECTS],
         "read")
put(vocab("اتل اتلوا اتله اتلها اتلوه اتلوها رتل رتلوا"), "read", "imp1")
put(vocab("لیتل لتتل لیتلوا لتتلوا لیتلون لتتلون لیتلن لتتلن"), "read", "lam")
put(vocab("""یتلو تتلو یتلون تتلون یتلوا تتلوا یتلی تتلی یتلوه تتلوه یتلوها
             تتلوها"""), "read", "imperfect")
arabic("write", "اکتب", "کتب")
arabic("write", "استنسخ", "ستنسخ")
arabic("join", "اجمع", "جمع")
arabic("join", "اقرن", "قرن")
arabic("join", "اوصل", "وصل", "imp4")
put(vocab("اضمم اضممه اضممها ضموا ضموه"), "join", "imp1")
governed([norm("ضم") + e for e in ("", "وا", "ون", "ن") + OBJECTS], "join")
put(vocab("اضف اضفه اضفها اضیفوا اضیفوه زد زیدوا فزد وزد الحقوا الحقوه الحقوها"),
    "join", "imp4")
governed([norm(s) + e for s in ("ضیف", "ضف", "لحق") for e in ("", "وا", "ون", "ن") + OBJECTS],
         "join")
arabic("transfer", "انقل", "نقل")
arabic("transfer", "اجعل", "جعل")
put(vocab("ضع ضعوا ضعه ضعها فضع"), "transfer", "imp4")
governed([norm("ضع") + e for e in ("", "وا", "ون", "ن") + OBJECTS], "transfer")
put(vocab("خذ خذوا خذه خذها خذی فخذ وخذ"), "take", "imp4")
arabic("take", "استخرج", "ستخرج")
arabic("look", "انظر", "نظر")
arabic("look", "ارجع", "رجع")
arabic("order", "اختم", "ختم")
put(vocab("ابدء ابدءوا ابتدء ابتدئ"), "order", "imp4")   # not "ever", ابدا

put(vocab("بخوان بخوانید بخواند بخوانند بخوانی برخوان برخوانید"), "read", "persian")
put(vocab("بنویس بنویسید بنویسد بنویسند بنویسی بنگار بنگارید"), "write", "persian")
put(vocab("""بپیوند بپیوندید بپیوندد بیفزا بیفزای بیفزائید بیفزاید بیفزایند
             بیامیز بیامیزد"""), "join", "persian")
put(vocab("بگذار بگذارید بگذارد بگذارند بنه بنهید بیاور بیاورید بیاورد بیاورند"),
    "transfer", "persian")
put(vocab("بگیر بگیرید بگیرد بگیرند"), "take", "persian")
put(vocab("بنگر بنگرید ببین ببینید"), "look", "persian")
put(vocab("مخوان مخوانید نخواند نخوانند نخوانید"), "read", "persian_no")
put(vocab("منویس منویسید ننویسد ننویسند ننویسید"), "write", "persian_no")
put(vocab("خواند"), "read", "persian_past")
put(vocab("نوشت"), "write", "persian_past")
put(vocab("میخواند میخوانند"), "read", "persian_plain")
put(vocab("مینویسد مینویسند"), "write", "persian_plain")

# Persian compounds such as "tilávat namáyad"; also Arabic verbal nouns.
COMPOUND = table((
    ("read", "تلاوت تلاوه قرائت قراءت قراءه قرائه"),
    ("write", "تحریر مرقوم کتابت استنساخ ثبت نوشته"),
    ("join", """وصل ضم ضمیمه منضم جمع ملحق الحاق متصل اضافه علاوه ترکیب مرکب
                مقرون ممزوج"""),
    ("transfer", "نقل منتقل مقدم موخر قرار"),
    ("look", "ملاحظه رجوع مراجعه نظر"),
    ("order", "ابتدا شروع ختم"),
))
LIGHT = table((
    ("direct", """کن کنید کند کنند کنی نما نمائید نماید نمایند نمائی بنما بنمائید
                  بنماید بنمایند فرما فرمائید فرماید فرمایند ساز سازید سازد سازند
                  دار دارید دارند بدار ده دهید دهد دهند بده بدهید گردان گردانید
                  شود شوند گردد گردند گیرد گیرند"""),
    ("no", """مکن مکنید منما منمائید مفرما نکن نکنید نکند نکنند ننماید ننمایند
              ننمائید نسازد نسازند ندهد ندهند نشود نشوند نگردد"""),
    ("past", "نمود کرد ساخت داشت داد فرمود شد گشت"),
    ("plain", """میکند میکنند مینماید مینمایند میفرماید میفرمایند میشود میگردد
                 نمیکند نمیکنند نمینماید نمینمایند نمیشود نمیگردد نموده کرده
                 فرموده شده گشته ساخته"""),
))
READ_ROOT, READ_ALIF = norm("قر"), norm("قرا")
HAMZAS = frozenset("أؤئء")
WHICH = re.compile("أ[يیى]")
LORD, CALLS = norm("رب"), vocab("یا ای")
FROM_OR_WHO, MIM = norm("من"), "م"
OF = vocab("من از")
SIMPLE = frozenset(("ordinal", "edge", "named", "deictic", "other", "dual"))
GOOD = frozenset(("direct", "lam", "obligation", "conditional", "continued", "persian"))


@lru_cache(maxsize=None)
def info(w):
    """Every label a search spelling can carry."""
    d = {}
    short = (w, w[1:]) if len(w) > 2 and w[0] in AND_SO else (w,)
    for s in short:
        for key, words in PLAIN.items():
            if s in words:
                d[key] = True
    for s in heads(w):
        if s in ACTS:
            d.setdefault("act", ACTS[s])
        if s in LIGHT:
            d.setdefault("light", LIGHT[s])
    for s in nouns(w):
        for key, words in NOUN_SETS.items():
            if s in words:
                d[key] = True
        for key, labels in (("passage", PASSAGE), ("ord", ORD), ("edge", EDGE),
                            ("slot", SLOT), ("weekday", WEEKDAY), ("compound", COMPOUND)):
            if s in labels:
                d.setdefault(key, labels[s])
        if s in DUAL:
            d["dual"] = True
        if s == HIS_SAYING:
            d["saying"] = "his"
        elif s == HIS_SAYING[:-1]:
            d.setdefault("saying", "some")
    return d


EMPTY = {}

# --------------------------------------------------------------- paragraph


def piece(start, end, kind, noun, value, mask=None, ellipsis=False):
    """One identified part of a text. `mask` bounds a quotation inside a range."""
    key = (kind, start) if kind in ("range", "to_end") else (kind, noun, value)
    return {"start": start, "end": end, "kind": kind, "noun": noun, "value": value,
            "id": key, "mask": mask, "ellipsis": ellipsis, "inside": "",
            "names": (value,) if kind == "named" else ()}


class Paragraph:
    def __init__(self, raw, tally):
        self.raw, self.tally = raw, tally
        self.words, self.pos, self.led = [], [], []
        led, carry, at = False, "", 0
        for k, token in enumerate(raw):
            w = norm(token)
            if not w or w in DROP:
                continue
            if w == AND:
                led = True
                continue
            if w in PREFIX:
                carry, at = w, k
                continue
            start = at if carry else k
            w, carry = carry + w, ""
            self.words.append(w)
            self.pos.append(start)
            self.led.append(led or w[0] in AND_SO)
            led = False
        self.size = len(self.words)
        self.inf = [info(w) for w in self.words]
        self.marked = [i for i, d in enumerate(self.inf) if d]
        self.num = {}
        for i in self.marked:
            if "ord" in self.inf[i]:
                n = self.read_number(i)
                if n is not None:
                    self.num[i] = n
        self.pas = {}
        for i in self.marked:
            p = self.inf[i].get("passage")
            if p == "verse" and WHICH.search(self.written(i)):
                tally["which_not_verse"] += 1
            elif p == "couplet" and not self.is_couplet(i):
                tally["house_not_couplet"] += 1
            elif p:
                self.pas[i] = p

    # ---- small helpers

    def at(self, i):
        return self.inf[i] if 0 <= i < self.size else EMPTY

    def has(self, key, lo, hi):
        return any(key in self.inf[k] for k in range(max(0, lo), min(self.size, hi)))

    def written(self, i):
        return letters(self.raw[self.pos[i]])

    def read_number(self, i):
        w = self.words[i]
        if POSSESSORS in nouns(w) and not article(w) and i + 1 < self.size \
                and self.words[i + 1][:2] == AL:
            self.tally["possessors_not_first"] += 1
            return None
        n = self.inf[i]["ord"]
        if i + 1 < self.size and "repeat" not in self.at(i + 2):
            for s in nouns(self.words[i + 1]):
                if s in TENS:
                    return n + TENS[s]
        return n

    def is_couplet(self, i):
        if i and self.words[i - 1] in FAMILY:
            return False
        if i + 1 < self.size and self.words[i + 1] in HOUSE:
            return False
        return i + 1 in self.num or self.has("poetry", i - 6, i + 7)

    def hereafter(self, i):
        w = self.words[i]
        return AFTERLIFE in nouns(w) and (article(w) or self.written(i).endswith("ة"))

    def text_before(self, i):
        for k in range(i - 1, max(-1, i - 13), -1):
            if k in self.pas:
                return self.pas[k]
        return None

    # ---- directions

    def mood(self, i, act, form, earlier):
        """(mood, negated), or (None, False) when the word is not this verb."""
        w, prev = self.words[i], self.at(i - 1)
        neg = self.has("mustnot", i - 8, i)
        s = self.written(i)
        if len(s) > 1 and s[0] in AND_SO:
            s = s[1:]
        if form in ("imp1", "imp4", "lam", "imperfect"):
            # The first letter is left out: "they affirmed" may open with a hamza.
            if act == "read" and READ_ROOT in w and READ_ALIF not in w \
                    and not HAMZAS & set(s[1:]):
                self.tally["affirm_not_read"] += 1
                return None, False
        if form in ("imp1", "imp4"):
            if form == "imp1" and s[:1] == "أ":
                return "first_person", neg
            return ("statement", False) if "no" in prev or "not" in prev else ("direct", neg)
        if form == "lam":
            return "lam", neg
        if form == "imperfect":
            if "no" in prev:
                return "prohibition", True
            if "not" in prev:
                return "statement", False
            if "that" in prev and self.has("must", i - 6, i):
                return "obligation", neg
            for k in range(max(0, i - 3), i):
                if "if" in self.inf[k] and not (
                        self.words[k][-2:] == FROM_OR_WHO
                        and vowel_after(self.raw[self.pos[k]], MIM) == KASRA):
                    return "conditional", neg
            if earlier and i - earlier[-1]["at"] <= 20 and earlier[-1]["mood"] in GOOD \
                    and (self.led[i] or "then" in prev):
                return "continued", earlier[-1]["neg"]
            return "statement", False
        if form == "persian":
            return "persian", neg
        if form == "persian_no":
            return "persian", True
        if form == "persian_past":
            return ("obligation", neg) if self.has("must", i - 8, i) else ("statement", False)
        if form == "persian_plain":
            return "statement", False
        light = None                                          # a compound
        for j in range(i + 1, min(self.size, i + 4)):
            light = self.inf[j].get("light")
            if light:
                break
        if light == "direct":
            return "persian", neg
        if light == "no":
            return "persian", True
        if light == "past":
            return ("obligation", neg) if self.has("must", i - 8, i) else ("statement", False)
        if light == "plain":
            return "statement", False
        return ("obligation", neg) if self.has("must", i - 4, i) else (None, False)

    def called_on(self, i):
        """An address to God shortly before the verb, or 'for me' just after it."""
        if self.has("vocative", i - 15, i) or self.has("for_me", i + 1, i + 3):
            return True
        return any(self.words[k] == LORD and self.words[k - 1] in CALLS
                   for k in range(max(1, i - 15), i))

    def directions(self):
        out = []
        for i in self.marked:
            d = self.inf[i]
            if "act" in d:
                act, form = d["act"]
            elif "compound" in d:
                act, form = d["compound"], "compound"
            else:
                continue
            mood, neg = self.mood(i, act, form, out)
            if mood is None:
                continue
            if mood in ("first_person", "statement"):
                status = mood
            elif act != "read" and self.called_on(i):
                status = "petition"
            else:
                status = "negated" if neg else "usable"
            out.append({"at": i, "act": act, "mood": mood, "neg": neg, "status": status})
        return out

    # ---- pieces of text

    def endpoint(self, i):
        """What follows a word for from or to: (type, last word, noun, edge)."""
        a = i + 1
        d = self.at(a)
        if "saying" in d:
            return "quote", a, None, ""
        if "where" in d:
            for k in range(a + 1, min(self.size, a + 5)):
                if "says" in self.inf[k]:
                    return "quote", k, None, ""
        if "this" in d:
            a += 1
            d = self.at(a)
        if "edge" in d and not self.hereafter(a):
            side, pronoun = d["edge"]
            b = a + 2 if "this" in self.at(a + 1) else a + 1
            if "slot" in self.at(b):
                return "time", b, None, side
            if b in self.pas:
                return "edge", b, self.pas[b], side
            return ("edge" if pronoun else "edge_open"), a, None, side
        if a in self.pas:
            if a + 1 in self.num:
                return "ordinal", a + 1, self.pas[a], ""
            return "noun", a, self.pas[a], ""
        if a in self.num and article(self.words[a]):
            return "ordinal", a, None, ""
        if "slot" in d:
            return "time", a, None, ""
        return None

    def range_noun(self, i, s, t):
        """The text a range belongs to, or None for ranges of anything else."""
        kinds = {s[0], t[0]}
        noun = s[2] or t[2]
        if "time" in kinds:
            self.tally["range_of_time"] += 1
            return None
        if "quote" in kinds:
            return noun or "quoted"
        if kinds == {"noun"}:
            self.tally["range_between_bare_nouns"] += 1
            return None
        noun = noun or self.text_before(i)
        if noun is None:
            self.tally["range_without_a_text"] += 1
        return noun

    def ranges(self):
        found, done = [], -1
        for i in self.marked:
            d = self.inf[i]
            fused = "fused_from" in d
            if i <= done or not (fused or "from" in d):
                continue
            if fused:
                s = ("quote", i, None, "")
            elif vowel_after(self.raw[self.pos[i]], MIM) == FATHA:
                self.tally["man_written_as_who"] += 1
                continue
            else:
                s = self.endpoint(i)
            if s is None:
                continue
            reach = QUOTE_REACH if s[0] == "quote" else EDGE_REACH
            for j in range(s[1] + 1, min(self.size, s[1] + 1 + reach)):
                e = self.inf[j]
                if "fused_to" in e:
                    t = ("quote", j, None, "")
                elif "to" in e:
                    token = unicodedata.normalize("NFD", self.raw[self.pos[j]])
                    if SHADDA in token and self.words[j].endswith("الي"):
                        self.tally["to_me_not_to"] += 1
                        continue
                    t = self.endpoint(j)
                else:
                    continue
                if t is None or (fused and t[0] != "quote"):
                    continue
                noun = self.range_noun(i, s, t)
                if noun:
                    mask = (s[1], j) if s[0] == "quote" else None
                    found.append(piece(i, t[1], "range", noun, "", mask))
                    done = t[1]
                break
        covered = {k for s in found for k in range(s["start"], s["end"] + 1)}
        for i in self.marked:
            if i in covered or "to" not in self.inf[i]:
                continue
            t = self.endpoint(i)
            if t and t[0] == "edge" and t[3] == "last":
                noun = t[2] or self.text_before(i)
                if noun:
                    found.append(piece(i, t[1], "to_end", noun, ""))
                    covered.update(range(i, t[1] + 1))
                else:
                    self.tally["to_the_end_without_a_text"] += 1
        return found, covered

    def identified(self, i, p):
        """How this noun of text is picked out, if it is."""
        before, after = self.at(i - 1), self.at(i + 1)
        if "dual" in self.inf[i] or (i and self.words[i - 1] == TWO):
            return piece(i, i, "dual", p, 2)
        if i + 1 in self.num:
            return piece(i, i + 1, "ordinal", p, self.num[i + 1])
        if i - 1 in self.num and BEFORE_NOUN & set(nouns(self.words[i - 1])):
            return piece(i - 1, i, "ordinal", p, self.num[i - 1])
        if "other" in after:
            return piece(i, i + 1, "other", p, "other")
        if "edge" in before and not before["edge"][1]:
            return piece(i - 1, i, "edge", p, before["edge"][0])
        if i + 1 < self.size:
            w = self.words[i + 1]
            if p == "verse":
                named = bool(VERSE_NAMES & set(nouns(w)))
            else:
                named = p in NAMABLE and w not in NOT_A_NAME and (
                    article(w) or (p == "sura" and not after and len(w) > 1))
            if named:
                return piece(i, i + 1, "named", p, w)
        if "this" in before or "this" in after:
            return piece(i, i, "deictic", p, "this")
        return None

    def stands_alone(self, i):
        """'the second', with its noun left out."""
        if i + 1 in self.pas or "slot" in self.at(i + 1):
            return False
        for k in range(max(0, i - 2), min(self.size, i + 3)):
            if k != i and ENDS & set(nouns(self.words[k])):
                self.tally["first_beside_last_or_hereafter"] += 1
                return False
        w = self.words[i]
        return article(w) or bool(PERSIAN_ORD & set(nouns(w)))

    def weekday(self, i):
        day = self.inf[i].get("weekday")
        if not day:
            return None
        if SHANBE in self.words[i]:
            if SHANBE in nouns(self.words[i]) and i:
                return SHANBE_NUMBER.get(self.words[i - 1], day)
            return day
        return day if self.at(i - 1).get("slot") in ("day", "night") else None

    def selectors(self):
        """Identified pieces in order, and the occasions they are assigned to."""
        found, covered = self.ranges()
        slots, used, last = [], set(), None
        for i in self.marked:
            if i in covered or i in used:
                continue
            d = self.inf[i]
            if "fatiha" in d and (article(self.words[i]) or (
                    i + 1 < self.size and BOOK in nouns(self.words[i + 1]))):
                found.append(piece(i, i, "named", "sura", FATIHA))
                used.add(i + 1)
                continue
            n = self.num.get(i + 1)
            if i in self.pas:
                s = self.identified(i, self.pas[i])
                if s:
                    found.append(s)
                if n is not None:
                    used.add(i + 1)
                    last = ("piece", self.pas[i], n, i)
                continue
            if "slot" in d and n is not None:
                slots.append((i, (d["slot"], n)))
                used.add(i + 1)
                last = ("slot", d["slot"], n, i)
                continue
            day = self.weekday(i)
            if day:
                slots.append((i, ("day", day)))
                continue
            if d.get("saying") == "his":
                found.append(piece(i, i, "quoted", "quoted",
                                   tuple(self.words[i + 1:i + 3])))
                continue
            n = self.num.get(i)
            if n is None or last is None or i - last[3] > 30 or n == last[2]:
                continue
            if self.stands_alone(i):
                if last[0] == "piece":
                    found.append(piece(i, i, "ordinal", last[1], n, ellipsis=True))
                else:
                    slots.append((i, (last[1], n)))
        found.sort(key=lambda s: (s["start"], s["end"]))
        return self.places(found), slots

    def places(self, found):
        """'the third verse of the second sura' is one place, and 'this sura'
        after a sura already picked out refers back to it."""
        out = []
        for p in found:
            a = out[-1] if out else None
            if a and p["kind"] == "deictic" and a["noun"] == p["noun"]:
                self.tally["this_refers_back"] += 1
                continue
            if a and a["noun"] != p["noun"] and a["kind"] in SIMPLE and p["kind"] in SIMPLE \
                    and not self.led[p["start"]] and p["start"] - a["end"] <= 2 \
                    and all(self.words[k] in OF for k in range(a["end"] + 1, p["start"])):
                self.tally["one_place_inside_another"] += 1
                out[-1] = dict(a, end=p["end"], id=(a["id"], p["id"]), inside=p["noun"],
                               names=a["names"] + p["names"])
                continue
            out.append(p)
        return out

    # ---- putting them together

    def judge(self, parts, near, slots):
        status = min((d["status"] for d in near), key=STATUS.index)
        same = [d for d in near if d["status"] == status]
        acts = {d["act"] for d in same}
        lo, hi = parts[0]["start"], parts[-1]["end"]
        order = set()
        if any("then" in self.inf[k] and "from" not in self.at(k - 1)
               for k in range(lo, parts[-1]["start"] + 1)):
            order.add("then")
        if len(parts) == 2 \
                and all(p["kind"] == "ordinal" and not p["inside"] for p in parts) \
                and parts[0]["noun"] == parts[1]["noun"] \
                and parts[0]["value"] < parts[1]["value"]:
            order.add("ordinals")
        if len({name for k, name in slots if lo - 8 <= k <= hi + REACH}) > 1:
            order.add("occasions")
        if "order" in acts:
            order.add("begin_or_end")
        if status != "usable":
            tier = status
        elif acts & {"join", "transfer"}:
            tier = "joined_pair"
        else:
            tier = "ordered_pair" if order else "listed_pair"
        start = min([lo] + [d["at"] for d in same])
        end = max([hi] + [d["at"] for d in same])
        flags = set()
        if acts == {"look"}:
            flags.add("look_only")
        if any(self.has("except", d["at"] + 1, d["at"] + 13) and d["neg"] for d in same):
            flags.add("except")
        return self.finish(tier, parts, start, end, acts, {d["mood"] for d in same},
                           order, flags)

    def finish(self, tier, parts, start, end, acts=(), moods=(), order=(), flags=()):
        flags = set(flags)
        if any(p["ellipsis"] for p in parts):
            flags.add("noun_left_out")
        for key in ("cite", "material", "substance"):
            if self.has(key, start - 6, end + 7):
                flags.add(key)
        return {"tier": tier, "parts": list(parts), "start": start, "end": end,
                "acts": set(acts), "moods": set(moods), "order": set(order),
                "flags": flags}

    def hits(self):
        pieces, slots = self.selectors()
        inside_quotation = {k for p in pieces if p["mask"]
                            for k in range(p["mask"][0] + 1, p["mask"][1])}
        dirs = [d for d in self.directions() if d["at"] not in inside_quotation]
        chains, taken = [], set()
        separate = [p for p in pieces if p["kind"] != "to_end"]
        for a, b in zip(separate, separate[1:]):
            if a["id"] == b["id"] or b["start"] - a["end"] > PAIR_GAP:
                continue
            near = [d for d in dirs
                    if a["start"] - REACH <= d["at"] <= b["end"] + REACH]
            if not near:
                self.tally["pairs_without_a_verb"] += 1
                continue
            h = self.judge([a, b], near, slots)
            taken |= {a["start"], b["start"]}
            if chains and chains[-1]["parts"][-1] is a:
                merge(chains[-1], h)
            else:
                chains.append(h)
        out = list(chains)
        for s in pieces:
            if s["start"] in taken or s["kind"] not in ("dual", "range", "to_end"):
                continue
            if s["kind"] == "to_end" and any(
                    h["start"] <= s["start"] <= h["end"] + 6 for h in chains):
                continue
            near = [d for d in dirs if s["start"] - REACH <= d["at"] <= s["end"] + REACH]
            h = self.judge([s], near, slots) if near else None
            if s["kind"] == "dual":
                if h:
                    out.append(h)
            elif h and h["tier"] != "statement":
                if h["tier"] in PAIRS:
                    h["tier"] = "range_direction"
                out.append(h)
            elif s["kind"] == "range":
                out.append(self.finish("range_citation", [s], s["start"], s["end"]))
            else:
                self.tally["to_the_end_without_a_direction"] += 1
        spans = [(h["start"], h["end"]) for h in out]
        for d in dirs:
            i = d["at"]
            if d["status"] != "usable" or d["act"] != "join" \
                    or any(lo <= i <= hi for lo, hi in spans):
                continue
            around = [k for k in range(max(0, i - 6), min(self.size, i + 7)) if k != i]
            text = [k for k in around if self.pas.get(k) in STRONG]
            letter = [k for k in around if "letter" in self.inf[k]]
            if text or letter:
                k = min(text or letter, key=lambda k: (abs(k - i), k))
                h = self.finish("single_join" if text else "letters", [], min(i, k),
                                max(i, k), {"join"}, {d["mood"]})
                h["noun"] = self.pas.get(k, "letter_or_name")
                out.append(h)
        return out

    def context(self, h):
        """Written words around a hit. Words inside a quoted range become a count."""
        first, last = self.pos[h["start"]], self.pos[h["end"]]
        spans = {}
        for p in h["parts"]:
            if p["mask"]:
                lo, hi = self.pos[p["mask"][0]] + 1, self.pos[p["mask"][1]] - 1
                if hi >= lo:
                    spans[lo] = hi
        out, k, stop = [], max(0, first - 10), min(len(self.raw), last + 15)
        while k < stop:
            if k in spans:
                out.append("⟦{}⟧".format(spans[k] - k + 1))
                k = spans[k] + 1
            else:
                out.append(self.raw[k])
                k += 1
        return " ".join(out[:110] + (["…"] if len(out) > 110 else []))


def merge(old, new):
    """Three or more pieces in a row are one hit."""
    old["parts"].append(new["parts"][-1])
    for key in ("acts", "moods", "order", "flags"):
        old[key] |= new[key]
    old["start"] = min(old["start"], new["start"])
    old["end"] = max(old["end"], new["end"])
    if TIERS.index(new["tier"]) < TIERS.index(old["tier"]):
        old["tier"] = new["tier"]


def sources(parts):
    """Are two texts named, or could both pieces come from one?"""
    if len({p["names"] for p in parts if p["names"]}) > 1:
        return "two_named"
    if len({p["noun"] for p in parts}) > 1:
        return "two_kinds_of_text"
    return "one_or_unstated"


# Invented sentences. They test the labels and are not quotations.
SELF_CHECK = [
    ("اكتب البيت الأول يوم الخميس والبيت الثاني يوم الثلثاء", "ordered_pair"),
    ("اقرأ من قوله الحمد لله الى قوله العالمين ثم اكتب الآية الثالثة من السورة",
     "ordered_pair"),
    ("فلتقرئن سورة الحمد في الركعة الأولى وسورة التوحيد في الثانية", "ordered_pair"),
    ("سوره توحید را با آیه الکرسی جمع نمایند", "joined_pair"),
    ("اقرأ أول آية من سورة يس ثم أول آية من سورة طه", "ordered_pair"),
    ("اقرأ هاتين الآيتين", "listed_pair"),
    ("اقرأ الآية الأولى الى آخرها", "range_direction"),
    ("قال من قوله اقرأ كذا الى قوله كذا", "range_citation"),
    ("اقرأ الآية الثالثة من سورة يس", "none"),
    ("اقرأ سورة يس فمن قرأ هذه السورة", "none"),
    ("از اول سوره تا آخر آیه دوم بخوانند", "range_direction"),
    ("لا تجمعوا آية الكرسي مع سورة يس", "negated"),
    ("نباید آیه اول را با آیه دوم ضمیمه کنند", "negated"),
    ("اللهم اجعل الآية الأولى في اللوح الثاني", "petition"),
    ("أكتب الآية الأولى والآية الثانية", "first_person"),
    ("يقرؤن الآية الأولى ثم الآية الثانية", "statement"),
    ("قال من قوله كذا الى قوله كذا", "range_citation"),
    ("اجمع الحرف الأول مع الحرف الثاني", "letters"),
    ("يا الهي اكتب لي خير الآخرة والأولى", "none"),
    ("از اول شب تا آخر شب بخوانند", "none"),
    ("اكتبوا الكتاب يا أهل البيت", "none"),
    ("يا أيتها الورقة اقرئي الآية الأولى", "none"),
    ("اقروا بالآية الأولى والآية الثانية", "none"),
]

# ------------------------------------------------------------------ corpus


def digest(*parts):
    return hashlib.sha256(":".join(str(p) for p in parts).encode("utf-8")).hexdigest()


def number_groups(hits):
    """Hits sharing six consecutive words that are not a formula are one passage."""
    parent = list(range(len(hits)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    where = defaultdict(list)
    for i, h in enumerate(hits):
        for run in set(h.pop("runs")):
            where[run].append(i)
    for members in where.values():
        if len({hits[i]["family"] for i in members}) > COMMON:
            continue
        for j in members[1:]:
            a, b = root(members[0]), root(j)
            if a != b:
                parent[max(a, b)] = min(a, b)
    names = {}
    for i, h in enumerate(hits):
        h["group"] = names.setdefault(root(i), len(names) + 1)
    spread = defaultdict(set)
    for h in hits:
        spread[h["group"]].add(h["family"])
    for h in hits:
        h["group_families"] = len(spread[h["group"]])


def choose(hits, cap):
    """One hit per passage, the authors in turn, and their families in turn."""
    first = {}
    for h in sorted(hits, key=lambda h: h["hash"]):
        first.setdefault(h["group"], h)
    columns = []
    for panel in PANELS:
        turn, rows = Counter(), []
        for h in first.values():
            if h["panel"] == panel:
                rows.append((turn[h["family"]], h["hash"], h))
                turn[h["family"]] += 1
        columns.append([r[2] for r in sorted(rows, key=lambda r: r[:2])])
    mixed = [h for pair in zip_longest(*columns) for h in pair if h is not None]
    return mixed[:cap]


def count(hits):
    """Passages, not hits, are the unit to quote."""
    panels = defaultdict(set)
    for h in hits:
        panels[h["group"]].add(h["panel"])
    return {
        "hits": len(hits),
        "passages": len(panels),
        "passages_bab_only": sum(p == {"BB"} for p in panels.values()),
        "passages_bahaullah_only": sum(p == {"BH"} for p in panels.values()),
        "passages_in_both": sum(len(p) == 2 for p in panels.values()),
        "families": len({h["family"] for h in hits}),
        "hits_by_language": dict(sorted(Counter(h["lang"] for h in hits).items())),
    }


def load_records(path):
    need = {"pin", "family", "panel", "lang", "split", "words"}
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        missing = need - set(reader.fieldnames or ())
        if missing:
            sys.exit("records.csv lacks columns: " + ", ".join(sorted(missing)))
        return {r["pin"]: r for r in reader}


def self_check():
    out = []
    for sentence, expected in SELF_CHECK:
        found = Paragraph(sentence.split(), Counter()).hits()
        out.append([expected, "+".join(h["tier"] for h in found) or "none"])
    return out


def main(raw_dir, out_dir):
    everything = load_records(raw_dir / "records.csv")
    closed = {WITHHELD}
    if WITHHELD in everything:
        closed.add(everything[WITHHELD]["family"])
    records = {p: r for p, r in everything.items()
               if r["panel"] in PANELS and p not in closed and r["family"] not in closed}
    withheld = sum(p in closed or r["family"] in closed for p, r in everything.items())
    if not records:
        sys.exit("records.csv has no usable rows in panels BB and BH")
    exposed = set(EXPOSED) | {everything[p]["family"] for p in EXPOSED if p in everything}

    check = self_check()
    hits, tally, tokens, bad_rows = [], Counter(), Counter(), 0
    present = set()
    with open(raw_dir / "forms.tsv", encoding="utf-8-sig", newline="\n") as f:
        for line in f:
            pin, _, rest = line.rstrip("\r\n").partition("\t")
            r = records.get(pin)
            if r is None:
                continue
            cells = rest.split("\t")
            raw = cells[1:]
            while raw and not raw[-1].strip():
                raw.pop()
            if not raw:
                continue
            if not re.fullmatch("[0-9]+", cells[0].strip()):
                bad_rows += 1
                continue
            paragraph = int(cells[0])
            tokens[pin] += len(raw)
            if (pin, paragraph) in CALIBRATION:
                present.add((pin, paragraph))
            text = Paragraph(raw, tally)
            for h in text.hits():
                lo, hi = max(0, h["start"] - 3), min(text.size, h["end"] + 7)
                window = text.words[lo:hi][:80]
                h["runs"] = [tuple(window[k:k + RUN]) for k in range(len(window) - RUN + 1)]
                h["context"] = text.context(h)
                h["first"], h["last"] = text.pos[h["start"]] + 1, text.pos[h["end"]] + 1
                h.update(pin=pin, paragraph=paragraph, family=r["family"], panel=r["panel"],
                         lang=r["lang"], split=r["split"],
                         exposed=pin in exposed or r["family"] in exposed)
                h["kinds"] = "+".join(p["kind"] for p in h["parts"])
                h["texts"] = "+".join(
                    p["noun"] + ("_in_" + p["inside"] if p["inside"] else "")
                    for p in h["parts"]) or h.get("noun", "")
                h["different"] = len({p["kind"] for p in h["parts"]}) > 1
                h["sources"] = sources(h["parts"]) if h["parts"] else ""
                h["hash"] = digest("units", pin, paragraph, h["first"], h["last"], h["tier"])
                hits.append(h)
    hits.sort(key=lambda h: (h["family"], h["pin"], h["paragraph"], h["first"], h["last"]))
    number_groups(hits)

    # A copy of the notice in another family is not a fresh example of it.
    notice = {h["group"] for h in hits if h["exposed"]}
    fresh = [h for h in hits if h["group"] not in notice]
    tiers = {t: [h for h in fresh if h["tier"] == t] for t in TIERS}
    strong = tiers["ordered_pair"] + tiers["joined_pair"]

    known = {}
    for pin, paragraph in CALIBRATION:
        found = [h["tier"] for h in hits if (h["pin"], h["paragraph"]) == (pin, paragraph)]
        known["{} {}".format(pin, paragraph)] = {
            "present": (pin, paragraph) in present, "labels": found}
    check_ok = all(a == b for a, b in check)
    found_notice = any(t in PAIRS for k in known.values() for t in k["labels"])
    if not check_ok:
        outcome = "self_check_failed"
    elif not found_notice:
        outcome = "not_calibrated"
    elif strong:
        outcome = "candidates_need_reading"
    else:
        outcome = "no_candidate_under_these_rules"

    # Private contexts, numbered in an order unrelated to author or label.
    chosen, listed = [], {}
    for t in TIERS:
        picked = choose(tiers[t], CAPS[t])
        listed[t] = {"passages": len({h["group"] for h in tiers[t]}), "listed": len(picked)}
        chosen.extend(picked)
    chosen.sort(key=lambda h: digest("number", h["hash"]))

    results = {
        "summary": {
            "outcome": outcome,
            "meaning": "Labels select passages for reading. No label is a finding.",
            "ordered_or_joined": count(strong),
            "ordered_or_joined_by_different_selectors":
                count([h for h in strong if h["different"]]),
            "ordered_or_joined_with_two_named_texts":
                count([h for h in strong if h["sources"] == "two_named"]),
        },
        "input": {
            "records_with_text": dict(sorted(Counter(
                records[p]["panel"] for p in tokens).items())),
            "words": dict(sorted(sum((Counter({records[p]["panel"]: c})
                                      for p, c in tokens.items()), Counter()).items())),
            "records_matching_stated_word_count": sum(
                (records[p]["words"] or "").strip() == str(c) for p, c in tokens.items()),
            "records_withheld_unread": withheld,
            "malformed_rows": bad_rows,
        },
        "self_check": {"passed": check_ok, "expected_and_found": check},
        "calibration": known,
        "hits_grouped_with_the_known_notice": sum(h["group"] in notice for h in hits),
        "survey": {t: count(tiers[t]) for t in TIERS},
        "selectors_used": {t: dict(Counter(
            "+".join(sorted(set(h["kinds"].split("+")))) for h in tiers[t]).most_common(25))
            for t in PAIRS},
        "order_shown_by": dict(sorted(Counter(
            "+".join(sorted(h["order"])) or "nothing" for h in strong).items())),
        "false_friends_and_side_counts": dict(sorted(tally.items())),
        "contexts_listed": listed,
    }

    private = out_dir / "private"
    private.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=1)
        f.write("\n")

    def write(path, header, rows):
        with open(path, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(header)
            w.writerows(rows)

    columns = ["label", "pin", "family", "panel", "lang", "split", "paragraph",
               "first_word", "last_word", "acts", "moods", "selectors", "texts",
               "different_selectors", "sources", "order", "flags", "passage",
               "passage_families", "known_notice"]

    def row(h):
        return [h["tier"], h["pin"], h["family"], h["panel"], h["lang"], h["split"],
                h["paragraph"], h["first"], h["last"], "+".join(sorted(h["acts"])),
                "+".join(sorted(h["moods"])), h["kinds"], h["texts"], int(h["different"]),
                h["sources"], "+".join(sorted(h["order"])), "+".join(sorted(h["flags"])),
                h["group"], h["group_families"], int(h["group"] in notice)]

    write(out_dir / "coordinates.tsv", columns,
          [row(h) for h in sorted(hits, key=lambda h: TIERS.index(h["tier"]))])
    write(private / "contexts.tsv",
          ["number", "text", "reader_level", "different_selectors", "reader_note"],
          [[k, h["context"], "", "", ""] for k, h in enumerate(chosen, 1)])
    write(private / "key.tsv", ["number"] + columns,
          [[k] + row(h) for k, h in enumerate(chosen, 1)])
    print(json.dumps(results["summary"], ensure_ascii=False))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: python3 -B units.py RAW OUT")
    main(Path(sys.argv[1]), Path(sys.argv[2]))
