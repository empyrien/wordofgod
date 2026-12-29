#!/usr/bin/env python3
"""Find directions to put two or more specified writings in one material object.

    python3 -B leaf.py RAW OUT

Reads RAW/records.csv and RAW/forms.tsv. Writes only inside OUT. Offline,
standard library only, Python 3.9. The rules are explained in book.md.
Labels say which words stand near each other. They are not readings.
"""
import csv
import hashlib
import json
import os
import re
import sys
import unicodedata
from collections import defaultdict

VERSION = "leaf-1"
ANCHOR, ANCHOR_PARAGRAPH = "BH00383", 6     # the example already observed
RESERVED = "BB00373"                        # kept unread, as in units.md
MAIN = ("BH", "BB")
CARDS = 50
QUOTA = (("joint_specified", 22), ("joint_unlisted", 8), ("one_texts", 8),
         ("object_only", 4), ("comparison", 6), ("no_action", 2))
ACT_BEFORE, ACT_AFTER = 14, 10              # verb to object, in words
PIECE_BEFORE, PIECE_AFTER = 30, 12          # named writings to object
SHOW_BEFORE, SHOW_AFTER = 36, 25            # words shown on a card

ZWNJ, TATWEEL = chr(0x200C), chr(0x0640)
FOLD = str.maketrans({
    "ي": "ی", "ى": "ی", "ې": "ی", "ئ": "ی", "ك": "ک", "ڪ": "ک", "أ": "ا",
    "إ": "ا", "آ": "ا", "ٱ": "ا", "ؤ": "و", "ة": "ه", "ۀ": "ه", "ە": "ه",
    "ہ": "ه", "ھ": "ه", "ۃ": "ه", "ء": None})


def words_of(text):
    return frozenset(text.split())


# ---------------------------------------------------------------- word lists
# All lists are in folded spelling: hamza seats and marks removed, ة as ه.

# noun -> plurals
WORDS = {
    "لوح": "الواح", "صحیفه": "صحف صحایف", "رساله": "رسایل", "کتاب": "",
    "مکتوب": "مکاتیب مکتوبات", "نامه": "نامجات", "مراسله": "مراسلات",
    "عریضه": "عرایض", "رقیمه": "رقایم", "دستخط": "", "توقیع": "توقیعات تواقیع",
    "سوره": "سور", "ایه": "ایات", "دعا": "ادعیه", "مناجات": "",
    "زیارت": "زیارات", "زیاره": "", "زیارتنامه": "", "خطبه": "خطب",
    "قصیده": "قصاید", "مثنوی": "", "غزل": "غزلیات", "تفسیر": "تفاسیر",
    "ورقه": "اوراق ورقات", "جواب": "اجوبه جوابات", "سوال": "سوالات اسیله",
    "حدیث": "احادیث", "فقره": "فقرات", "ایقان": "", "ابیات": "",
    "اشعار": "", "اثار": "", "کلمات": "", "بیانات": "", "نوشتجات": "",
    "جلد": "", "مجلد": "مجلدات", "جزوه": "جزوات", "کتابچه": "",
    "دفتر": "دفاتر", "دفترچه": "", "مجموعه": "مجموعات مجامیع",
    "مصحف": "مصاحف", "کراسه": "کراریس", "طومار": "طوامیر", "ورق": "",
    "صفحه": "صفحات", "رقعه": "رقاع", "کاغذ": "", "قرطاس": "قراطیس",
    "نسخه": "", "جزو": "", "دیوان": "", "پاکت": "", "لفافه": "",
    "صندوق": "", "کیسه": "", "محفظه": "", "جعبه": "", "بسته": "", "ظرف": ""}
PLURAL_ONLY = words_of("ابیات اشعار اثار کلمات بیانات نوشتجات")
PERSIAN_ONLY = words_of("نامه کتابچه دفترچه دستخط کاغذ پاکت بسته جعبه کیسه "
                        "مثنوی زیارتنامه ایقان")
CODEX = words_of("جلد مجلد جزوه کتابچه دفتر دفترچه مجموعه مصحف کراسه طومار")
SHEET = words_of("کتاب ورقه ورق صفحه صحیفه لوح رقعه کاغذ قرطاس نسخه رساله "
                 "جزو دیوان")
BOX = words_of("پاکت لفافه صندوق کیسه محفظه جعبه بسته ظرف")
OBJECT = CODEX | SHEET | BOX
TEXT = frozenset(WORDS) - CODEX - BOX - words_of(
    "ورق صفحه رقعه کاغذ قرطاس نسخه جزو دیوان")
SAME_OK = CODEX | words_of("ورقه ورق صفحه کاغذ قرطاس نسخه جزو")
COVER = words_of("دفتین الدفتین الدفتان صحافی الصحافی تجلید التجلید بتجلید "
                 "شیرازه")
JOIN_NOUNS = ("لوح صحیفه رساله کتاب مکتوب نامه سوره خطبه قصیده ورقه ورق جلد "
              "مجلد جزوه کتابچه دفتر دفترچه مجموعه صفحه نسخه کاغذ رقعه پاکت "
              "مناجات زیارت دعا توقیع").split()

ONE_AFTER = words_of("واحد واحده واحدا الواحد الواحده")
ONE_INDEFINITE = words_of("واحد واحده واحدا")
SAME = words_of("همان همین نفس")
DEICTIC = words_of("این ان همین همان هذا هذه ذلک تلک هذین هذان هاتین هاتان")
SKIP_BACK = DEICTIC | SAME | {"یک"}
LOC = words_of("در به ب بر فی وفی ففی علی وعلی داخل ضمن بین اندر میان")
NUMBER = words_of("دو سه چهار پنج شش هفت هشت ده یازده دوازده نوزده بیست "
                  "ثلاث ثلاثه ثلثه اربع اربعه خمس خمسه سته سبع سبعه ثمان "
                  "ثمانیه تسع تسعه عشره")
NUMBER_AFTER = words_of("الاثنین الثلاث الثلاثه الثلثه الاربع الاربعه الخمس "
                        "الخمسه السته السبع السبعه الثمانیه التسعه")
CLASSIFIER = words_of("تا عدد فقره قطعه طغرا ثوب")
BOTH = words_of("کلاهما کلیهما کلتاهما کلتیهما هما ایاهما بهما منهما")
WHOLE = words_of("جمیع همه سایر بعضی کل")
REVEALED = words_of("نازل نزل نزلت انزل انزلناه انزلناها مرقوم جری")
LINK = words_of("و ثم مع با ایضا همچنین کذلک پس")
STOP = words_of("و در از به که را است بود بوده هم نیز تا با بر ان این فی من "
                "علی الی عن الذی التی ما لا قد هو هی هذا هذه ذلک تلک یا او ای "
                "لم لن ثم نازل نزل نزلت مذکور یک دو سه هر باید اگر چون پس")
ORDINAL = words_of("اول دوم دویم سوم سیم چهارم پنجم ششم هفتم ثانی ثالث رابع "
                   "خامس سادس سابع اولی ثانیه ثالثه")

SKIN = words_of("بدن لحم عظم عظام جلود جسد پوست گوشت استخوان خون")
LASH = words_of("جلده زانی زانیه تازیانه")
TREE = words_of("شجر شجره اشجار سدره غصن اغصان افنان شاخه شاخسار ثمر ثمره "
                "اثمار برگ دوحه")
FIGURE = words_of("قلب قلوب دل دلها صدر صدور فواد افیده جان وجود عالم امکان "
                  "افاق محفوظ هستی ایجاد ابداع تکوین اعمال قضا قدر ایام روزگار")
SCROLL = words_of("نطوی تطوی یطوی مطویات کطی سجل")
PRAYER = words_of("اللهم سبحانک اسیلک اسالک فاسیلک فاسالک ربنا یاالهی یارب")
CALL = words_of("یا ای ایا")
CALLED = words_of("الهی رب ربی ربنا")

PREVERB = {}
for _kind, _text in (
        ("collect", "جمع جمعاوری گرداوری فراهم تدوین تالیف ترتیب مرتب منضم "
                    "ضمیمه ملحق مجتمع"),
        ("copy", "نوشته ثبت درج مندرج نقل تحریر مرقوم کتابت استنساخ سواد "
                 "مسطور محرر"),
        ("bind", "جلد مجلد تجلید صحافی شیرازه"),
        ("put", "قرار گذاشته گذارده نهاده"),
        ("circulate", "ارسال روانه نشر منتشر انتشار طبع چاپ مطبوع")):
    for _w in _text.split():
        PREVERB[_w] = _kind

LIGHT = {}
for _mood, _text in (
        ("dir", "شود شوند بشود بشوند گردد گردند نمایند نمایید نماید نما بنما "
                "بنمایید بنمایند کنند کنید کند کن بکن بکنید بکنند فرمایند "
                "فرمایید فرماید فرما بفرمایید بفرمایند دارند دارید دار سازند "
                "سازید ساز دهند دهید دهد ده بدهند بدهید اورند اورید اور اید "
                "بیاورید بیاورند بردارند بردارید بردار گیرند گیرید گیرد"),
        ("unc", "کردن نمودن شدن داشتن دادن"),
        ("past", "شد شدند شده گشت گشته گردید گردیده نمود نموده نمودند کرد "
                 "کرده کردند فرمود فرمودند فرموده داشت داشته داشتند ساخت "
                 "ساخته ساختند داد داده دادند اورد اورده اوردند امد امده "
                 "یافت یافته اند"),
        ("pres", "است بود بوده دارد باشد باشند میباشد میشود میشوند میگردد "
                 "مینمایند مینماید مینمایید میکنند میکند میکنید میفرمایند "
                 "میشد"),
        ("first", "نمایم نماییم کنم کنیم نمودم نمودیم کردم کردیم مینمایم "
                  "میکنم مینماییم میکنیم دارم داریم داشتم سازم سازیم"),
        ("neg", "نشود نشوند نگردد ننمایند ننمایید ننماید نکنند نکنید نکند "
                "مکن مکنید منما منمایید نفرمایند")):
    for _w in _text.split():
        LIGHT[_w] = _mood
for _w in ("شده نموده کرده گشته گردیده فرموده داشته ساخته داده "
           "اورده").split():
    for _tail in ("اند", "است", "بود", "بودند"):
        LIGHT[_w + _tail] = "past"

MUST = words_of("باید میباید بایست بایستی میبایست")
MUST_ARABIC = words_of("ینبغی یجب وجب لابد فرض امرنا امرناک امرناکم امرکم "
                       "علیکم")

PERSIAN_VERBS = (
    ("copy", "dir", "بنویس بنویسید بنویسند بنویسد نویسند نویسید نویسد"),
    ("copy", "unc", "نویس"),
    ("copy", "past", "نوشت نوشتند نوشتهاند"),
    ("copy", "pres", "مینویسند مینویسد مینویسید"),
    ("copy", "first", "بنویسم بنویسیم مینویسم نوشتم نوشتیم"),
    ("copy", "neg", "ننویسند ننویسید منویس منویسید"),
    ("put", "dir", "بگذار بگذارید بگذارند بگذارد گذارند گذارید"),
    ("put", "past", "گذاشت گذاشتند گذاردند وضع وضعه وضعها وضعنا وضعت"),
    ("put", "unc", "وضعوا"),
    ("circulate", "dir", "بفرست بفرستید بفرستند بفرستد فرستید فرستند برسان "
                         "برسانید برسانند رسانند ببر ببرید ببرند"),
    ("circulate", "past", "فرستاد فرستادند فرستاده رساندند"),
    ("circulate", "first", "فرستادم فرستادیم"))
# stem, kind, mood of the bare form (None: a common homograph), mood with وا
IMPERATIVE = (
    ("اجمع", "collect", "unc", "dir"), ("ضم", "collect", "unc", "unc"),
    ("اضمم", "collect", "dir", "dir"), ("رتب", "collect", None, "unc"),
    ("الحق", "collect", None, "unc"), ("الف", "collect", None, "unc"),
    ("اکتب", "copy", "unc", "dir"), ("انسخ", "copy", "dir", "dir"),
    ("استنسخ", "copy", "unc", "unc"), ("اثبت", "copy", "unc", "unc"),
    ("ادرج", "copy", "unc", "unc"), ("انقل", "copy", "dir", "dir"),
    ("حرر", "copy", "unc", "unc"), ("سطر", "copy", None, "unc"),
    ("جلد", "bind", None, "unc"), ("اجعل", "put", "unc", "dir"),
    ("ضع", "put", "dir", "dir"), ("ارسل", "circulate", "unc", "unc"),
    ("ابعث", "circulate", "unc", "dir"), ("انشر", "circulate", "unc", "dir"),
    ("اطبع", "circulate", "dir", "dir"))
IMPERFECT = (
    ("collect", "جمع ضم لحق ولف رتب"), ("copy", "کتب نسخ ستنسخ ثبت درج نقل"),
    ("bind", "جلد"), ("put", "جعل ضع"), ("circulate", "رسل بعث نشر طبع"))
PAST = (("collect", "جمع"), ("copy", "کتب اثبت"), ("put", "جعل"),
        ("circulate", "ارسل بعث"))

COPULA = words_of("است اند بوده بود باشد باشند هستند میباشد میباشند شود شوند "
                  "شده شد گردد محسوب دانید دانند بدانید بدان میدانند")
LIKE = words_of("حکم بحکم بمنزله منزله بمثابه مثابه")
TOTAL = words_of("کلها جمیعها انها کلهن")
EACH = words_of("کل لکل بکل هر")
NOT_PREDICATE = ORDINAL | words_of("من منهما منها منهم از بعد")
PLACE = words_of("محل مکان موضع")
RESPECT = {
    "volume": CODEX,
    "content": words_of("مضمون مطلب معنی معانی مقصود مراد مفاد مدلول"),
    "wording": words_of("عبارت عبارات لفظ الفاظ کلمه حرف حروف"),
    "ruling": words_of("حکم احکام"),
    "bearer": words_of("اسم اسما نام صاحب مخاطب شخص"),
    "source": words_of("نازل نزل نزلت منزل قلم مصدر مبدا"),
    "reading": words_of("قرایت تلاوت بخوانند بخوانید اقروا"),
    "count": words_of("عدد حساب شمار")}

SPECIFIED = ("counted", "dual", "both", "two_named")
LOOSE = ("two_mentions", "both_unnamed", "set")
LABELS = ("joint_specified", "joint_unlisted", "one_texts", "object_only",
          "report", "petition", "place_only", "many_volumes", "friend",
          "no_action")


# ------------------------------------------------------------ generated forms
PREFIXES = [c + p for c in ("", "و", "ف")
            for p in ("", "ال", "ب", "بال", "ل", "لل", "ک", "کال")]


def build_nouns():
    """form -> (noun, s/d/p, with ب, accusative, definite, with ک, with و/ف)"""
    first, rest = [], []
    for noun, plurals in WORDS.items():
        first.append((noun, noun, "p" if noun in PLURAL_ONLY else "s", False))
        for plural in plurals.split():
            first.append((plural, noun, "p", False))
            for tail in ("را", "ه", "ها", "هم", "ک"):
                rest.append((plural + tail, noun, "p", False))
        if noun in PLURAL_ONLY or noun == "ایقان":
            continue
        for tail in ("ها", "های", "هایی", "هارا"):
            rest.append((noun + tail, noun, "p", False))
        for tail in ("ی", "ای", "یی", "را"):
            rest.append((noun + tail, noun, "s", False))
        if noun in PERSIAN_ONLY:
            continue
        if noun.endswith("ه"):
            stem, pronouns = noun[:-1] + "ت", ("ه", "ها", "هم", "هما", "ک",
                                               "کم", "ی", "نا")
        else:
            stem, pronouns = noun, ("ه", "هم", "هما", "ک", "کم", "نا", "ش",
                                    "شان")
            rest.append((noun + "ا", noun, "s", True))
        rest.append((stem + "ین", noun, "d", False))
        rest.append((stem + "ان", noun, "d", False))
        for tail in pronouns:
            rest.append((stem + tail, noun, "s", False))
    rest.append(("دعایین", "دعا", "d", False))
    table = {}
    for form, noun, number, acc in first:
        table.setdefault(form, (noun, number, False, acc, False, False, False))
    for form, noun, number, acc in first + rest:
        for prefix in PREFIXES:
            conj = prefix[:1] in ("و", "ف")
            core = prefix[1:] if conj else prefix
            table.setdefault(prefix + form, (
                noun, number, core.startswith("ب"), acc,
                core in ("ال", "بال", "لل", "کال"), core.startswith("ک"),
                conj))
    for homograph in ("ایتها", "جلده"):      # "O thou"; "a lash"
        for prefix in PREFIXES:
            table.pop(prefix + homograph, None)
    return table


def build_verbs():
    """form -> (kind of action, mood)"""
    table = {}
    objects = ("ه", "ها", "هم", "هما", "هن")
    for kind, mood, text in PERSIAN_VERBS:
        for form in text.split():
            table.setdefault(form, (kind, mood))
    for stem, kind, single, plural in IMPERATIVE:
        forms = {stem + "وا": plural, stem + "هما": single or "unc"}
        for tail in objects:
            forms[stem + "و" + tail] = plural
            if single:
                forms[stem + tail] = single
        if single:
            forms[stem] = single
        for form, mood in forms.items():
            for conj in ("", "و", "ف"):
                table.setdefault(conj + form, (kind, mood))
    for kind, text in IMPERFECT:
        for stem in text.split():
            for person in ("ی", "ت", "ن"):
                base = person + stem
                forms = {base: "pres", base + "ون": "pres", base + "وا": "dir"}
                for tail in objects:
                    forms[base + tail] = "pres"
                    forms[base + "ون" + tail] = "pres"
                    forms[base + "و" + tail] = "dir"
                for form, mood in forms.items():
                    if person == "ن":
                        mood = "first"
                    for conj in ("", "و", "ف", "س"):
                        table.setdefault(conj + form, (kind, mood))
                    table.setdefault("ل" + form, (kind, "unc"))
                    table.setdefault("ول" + form, (kind, "dir"))
                    table.setdefault("فل" + form, (kind, "dir"))
    for kind, text in PAST:
        for stem in text.split():
            for tail in ("نا", "ت", "وا", "ناه", "ناها", "ناهما", "ته", "تها",
                         "تهما", "هما"):
                for conj in ("", "و", "ف"):
                    table.setdefault(conj + stem + tail, (kind, "past"))
    for form, kind in (("کتب", "copy"), ("جعل", "put"), ("جعله", "put"),
                       ("جعلها", "put"), ("بعث", "circulate")):
        table.setdefault(form, (kind, "past"))
    return table


NOUN = build_nouns()
VERB = build_verbs()
SPLIT = {"بیک": ("به", "یک"), "دریک": ("در", "یک"), "یکیست": ("یکی", "است"),
         "یکجا": ("یک", "جا"), "دریکجا": ("در", "یک", "جا"),
         "بیکجا": ("به", "یک", "جا")}
for _w in PREVERB:
    for _tail in LIGHT:
        SPLIT.setdefault(_w + _tail, (_w, _tail))
_PREP, _WHICH = "(در|به|ب|از|با)?", "(همین|همان|این|ان|هر)"
JOINED = re.compile("^(و)?" + _PREP + _WHICH +
                    "?(یک|دو|سه|چهار|پنج|شش|هفت|هشت|ده)?(" +
                    "|".join(sorted(JOIN_NOUNS, key=len, reverse=True)) +
                    ")(را|ی|ها|های)?$")
PAIR = re.compile("^(و)?" + _PREP + _WHICH + "(دو|سه)(را)?$")
ARTICLE = re.compile("^(?:و|ف)?(?:ال|بال|لل|کال)")
SUFFIX = words_of("ی ای یی ها های هایی اند ام ات اش شان")


# ------------------------------------------------------------ reading tokens
def letters(raw):
    """Fold spelling. Punctuation and the non-joiner divide a written token."""
    parts, cur = [], []
    for ch in unicodedata.normalize("NFKC", raw):
        cat = unicodedata.category(ch)
        if ch == TATWEEL or cat[0] == "M" or (cat == "Cf" and ch != ZWNJ):
            continue
        digit = unicodedata.digit(ch, None)
        if cat[0] == "L":
            cur.append(ch)
        elif digit is not None:
            cur.append(str(digit))
        elif cur:
            parts.append("".join(cur))
            cur = []
    if cur:
        parts.append("".join(cur))
    # keep "part, quire" (جزء) apart from "except" (جز)
    folded = [p.replace("جزء", "جزو").translate(FOLD) for p in parts]
    return [p for p in folded if p]


def split_joined(form):
    if form in NOUN:
        return (form,)
    if form in SPLIT:
        return SPLIT[form]
    m = JOINED.match(form)
    if m and (m.group(3) or m.group(4) or m.group(2) in ("در", "از", "با")):
        conj, prep, which, number, noun, tail = m.groups()
        if tail and tail != "را":
            noun, tail = noun + tail, None
        prep = "به" if prep == "ب" else prep
        return tuple(x for x in (conj, prep, which, number, noun, tail) if x)
    m = PAIR.match(form)
    if m:
        conj, prep, which, number, tail = m.groups()
        prep = "به" if prep == "ب" else prep
        return tuple(x for x in (conj, prep, which, number, tail) if x)
    return (form,)


def is_seed(form):
    entry = NOUN.get(form)
    return (form in COVER or form in ONE_AFTER or bare(form) == "قاینی"
            or form in ("یکی", "یک", "جا", "نبیل")
            or (entry is not None and entry[0] in OBJECT))


def bare(form):
    m = ARTICLE.match(form)
    return form[m.end():] if m and len(form) - m.end() >= 2 else form


CACHE = {}


def analyse(raw):
    got = CACHE.get(raw)
    if got is None:
        parts = []
        for p in letters(raw):
            if parts and (p in SUFFIX or parts[-1] in ("می", "نمی")):
                parts[-1] += p
            else:
                parts.append(p)
        forms = tuple(f for p in parts for f in split_joined(p))
        got = CACHE[raw] = (forms, any(is_seed(f) for f in forms))
    return got


def prepare(words):
    """Search forms F and, for each, the number P of its written word."""
    F, P = [], []
    for number, raw in enumerate(words, 1):
        for form in analyse(raw)[0]:
            if F and F[-1] in ("می", "نمی"):
                F[-1] += form
            else:
                F.append(form)
                P.append(number)
    return F, P


# ------------------------------------------------------------------ the rules
def is_number(form):
    return form in NUMBER or (form.isdigit() and 2 <= int(form) <= 99)


def text_at(F, k):
    form = F[k]
    if form in ("کتب", "وکتب"):              # "books", or "he wrote"
        if k and (F[k - 1] in DEICTIC or F[k - 1] in WHOLE
                  or is_number(F[k - 1])):
            return ("کتاب", "p", False, False, False, False, form != "کتب")
        return None
    entry = NOUN.get(form)
    return entry if entry and entry[0] in TEXT else None


def counted(F, k):
    if k and is_number(F[k - 1]):
        return True
    if k > 1 and F[k - 1] in CLASSIFIER and is_number(F[k - 2]):
        return True
    return k + 1 < len(F) and F[k + 1] in NUMBER_AFTER


def identified(F, k):
    if NOUN[F[k]][4] or (k and F[k - 1] in DEICTIC):
        return True
    nxt = F[k + 1] if k + 1 < len(F) else ""
    return bool(nxt) and not (nxt in STOP or nxt in PREVERB or nxt in VERB
                              or nxt in LIGHT)


def pieces(F, lo, hi, skip):
    """How the writings near an object are picked out: best kind, all, where"""
    lo, hi = max(0, lo), min(len(F), hi)
    kinds, single, where, both = set(), [], [], []
    for k in range(lo, hi):
        if k in skip:
            continue
        form, entry = F[k], text_at(F, k)
        if entry:
            where.append(k)
            if entry[1] == "d":
                kinds.add("dual")
            elif counted(F, k):
                kinds.add("counted")
            elif entry[1] == "p":
                kinds.add("set")
            else:
                single.append(k)
        elif form in ("دو", "سه"):
            if k and (F[k - 1] in DEICTIC or F[k - 1] == "هر") and not (
                    k + 1 < len(F) and text_at(F, k + 1)):
                both.append(k)
        elif form in BOTH or (form in VERB and form.endswith("هما")):
            both.append(k)
        elif form in ("انچه", "ما") and REVEALED.intersection(F[k + 1:k + 4]):
            kinds.add("set")
            where.append(k)
    if both:
        kinds.add("both" if where else "both_unnamed")
        where.extend(both)
    for a, b in zip(single, single[1:]):
        if b - a > 14:
            continue
        linked = NOUN[F[b]][6] or LINK.intersection(F[a + 1:b])
        differ = (NOUN[F[a]][0] != NOUN[F[b]][0]
                  or F[a + 1:a + 2] != F[b + 1:b + 2])
        if linked and differ:
            named = identified(F, a) and identified(F, b)
            kinds.add("two_named" if named else "two_mentions")
    if single:
        kinds.add("single")
    for kind in SPECIFIED + LOOSE + ("single",):
        if kind in kinds:
            return kind, sorted(kinds), sorted(where)
    return "none", [], []


def settle(F, k, mood):
    """Adjust a verb's mood for negation, باید and Arabic ان."""
    before = F[max(0, k - 12):k]
    prev = before[-1] if before else ""
    if mood == "neg" or "نباید" in before:
        return "neg"
    if prev in ("لا", "ولا", "فلا"):
        return "neg"
    if prev in ("لم", "ولم", "فلم"):
        return "past"
    if mood in ("past", "pres") and MUST.intersection(before):
        return "dir"
    if mood == "pres" and (prev in ("ان", "بان", "وان")
                           or MUST_ARABIC.intersection(before[-6:])):
        return "dir"
    return mood


def action_at(F, k):
    kind = PREVERB.get(F[k])
    if kind:
        reach = 2 if F[k] in ("جلد", "مجلد") else 4
        for m in range(k + 1, min(len(F), k + reach)):
            if F[m] in LIGHT:
                return kind, settle(F, m, LIGHT[F[m]])
    got = VERB.get(F[k])
    return (got[0], settle(F, k, got[1])) if got else None


def located(F, i, entry):
    if entry[2]:
        return True
    j = i - 1
    while j >= 0 and i - j <= 3 and F[j] in SKIP_BACK:
        j -= 1
    return j >= 0 and F[j] in LOC


def made(F, i):
    """'have them bound', 'arrange a collection': the noun with its verb"""
    n = len(F)
    if i + 1 < n and LIGHT.get(F[i + 1], "pres") != "pres":
        return True
    if i + 2 < n and F[i + 2] in LIGHT and (
            PREVERB.get(F[i + 1]) in ("collect", "bind")):
        return True
    return (i + 3 < n and F[i + 1] == "و" and F[i + 2] in PREVERB
            and F[i + 3] in LIGHT)


def object_kind(F, i):
    form, n = F[i], len(F)
    before = F[i - 1] if i else ""
    after = F[i + 1] if i + 1 < n else ""
    if form in COVER:
        return "cover"
    if (form == "جا" and before == "یک") or (
            form in PLACE and after in ONE_AFTER and before in LOC):
        return "place"
    entry = NOUN.get(form)
    if entry is None or entry[0] not in OBJECT:
        return None
    noun = entry[0]
    if is_number(before):
        return "many" if noun in CODEX else None
    if entry[1] != "s":
        return None
    one = before == "یک" or after in ONE_AFTER
    inside = located(F, i, entry)
    placed = any(VERB.get(f, ("",))[0] == "put" for f in F[max(0, i - 6):i])
    if noun in CODEX:
        if one:
            return "one"
        if made(F, i) or (entry[3] and placed):
            return "made"
        if inside:
            return "same" if before in SAME else "in"
        return None
    if noun in BOX:
        return "one" if one and inside else None
    if one and (inside or entry[3] or placed):
        return "one"
    return "same" if before in SAME and inside and noun in SAME_OK else None


def friend(F, i, kind):
    """A figurative or technical use that only resembles a shared object"""
    entry = NOUN.get(F[i])
    if entry is None:
        return ""
    noun, n = entry[0], len(F)

    def near(radius):
        return {bare(f) for f in F[max(0, i - radius):i + radius + 1]}

    k = i + 2 if i + 1 < n and F[i + 1] in ONE_AFTER else i + 1
    nxt = bare(F[k]) if k < n else ""
    if noun == "جلد" and near(6) & SKIN:
        return "skin"
    if noun == "جلد" and near(6) & LASH:
        return "lash"
    if noun in ("ورق", "ورقه") and near(5) & TREE:
        return "tree"
    if nxt in FIGURE:
        return "figurative"
    if near(5) & SCROLL:
        return "scroll"
    if noun in CODEX and nxt in ORDINAL:
        return "numbered"
    if (kind == "one" and noun in ("جلد", "مجلد", "نسخه") and i
            and F[i - 1] == "یک" and not located(F, i, entry)
            and i + 1 < n and text_at(F, i + 1)):
        return "classifier"
    return ""


def in_prayer(F, i):
    for j in range(max(0, i - 20), i):
        if F[j] in PRAYER or (F[j] in CALL and F[j + 1] in CALLED):
            return True
    return False


def notes(F, i):
    out = []
    if F[i + 1:i + 2] and F[i + 1] in ONE_AFTER and any(
            bare(f) in ORDINAL or bare(f) in ("باب", "ابواب")
            for f in F[i + 2:i + 5]):
        out.append("vahid_unit?")
    if any(abs(k - i) > 1 and (F[k] in ONE_AFTER or F[k] == "یک")
           for k in range(max(0, i - 6), min(len(F), i + 7))):
        out.append("another_one")
    return out


def respect(F, k):
    near = {bare(f) for f in F[max(0, k - 10):k + 11]}
    return sorted(name for name, group in RESPECT.items() if near & group)


def hit(label, i, kind, found, mood="none", acts=(), senses=(), note=()):
    return {"label": label, "i": i, "kind": kind, "mood": mood,
            "actions": sorted(set(acts)), "pieces": found[0],
            "all_pieces": found[1], "where": found[2],
            "respect": list(senses), "note": list(note)}


def object_hits(F):
    out = []
    for i in range(len(F)):
        kind = object_kind(F, i)
        if kind is None:
            continue
        acts = [a for a in (action_at(F, k) for k in range(
            max(0, i - ACT_BEFORE), min(len(F), i + ACT_AFTER + 1))) if a]
        moods = {a[1] for a in acts}
        mood = ("direct" if "dir" in moods else "negated" if "neg" in moods
                else "unclear" if "unc" in moods else "report" if moods
                else "none")
        found = pieces(F, i - PIECE_BEFORE, i + PIECE_AFTER + 1, {i})
        asks = mood in ("direct", "negated", "unclear")
        why = friend(F, i, kind)
        if kind == "place":
            if not asks or found[0] in ("single", "none"):
                continue
            label = "place_only"
        elif kind == "many":
            label = "many_volumes"
        elif why:
            label = "friend:" + why
        elif not asks:
            label = "report" if mood == "report" else "no_action"
        elif in_prayer(F, i):
            label = "petition"
        elif found[0] in SPECIFIED:
            label = "joint_specified"
        elif found[0] in LOOSE:
            label = "joint_unlisted"
        else:
            label = "object_only"
        out.append(hit(label, i, kind, found, mood, [a[0] for a in acts],
                       respect(F, i), notes(F, i)))
    return out


def one_hits(F):
    """Statements that two or more writings are, or count as, one"""
    out, n = [], len(F)
    for k, form in enumerate(F):
        prev, nxt = (F[k - 1] if k else ""), (F[k + 1] if k + 1 < n else "")
        kind, skip, reach, need = "", set(), 14, SPECIFIED + LOOSE
        if prev in EACH:
            continue
        if form in ("یکی", "یک"):
            after = NOUN.get(nxt)
            if after:
                skip = {k + 1}
            if nxt in COPULA:
                kind = "predicate"
            elif LIKE.intersection(F[max(0, k - 2):k]) or (
                    prev in ("مثل", "مانند") and after):
                kind = "as_one"
            elif (form == "یک" and after and text_at(F, k + 1)
                  and not located(F, k + 1, after)
                  and COPULA.intersection(F[k + 2:k + 5])):
                kind = "one_text"
        elif form in ONE_INDEFINITE and nxt not in NOT_PREDICATE:
            entry = NOUN.get(prev)
            if entry and located(F, k - 1, entry):
                continue                     # "in one book": an object phrase
            if entry:
                skip = {k - 1}
            if (entry and entry[5]) or LIKE.intersection(F[max(0, k - 3):k]):
                kind = "as_one"
            elif TOTAL.intersection(F[max(0, k - 4):k]):
                kind = "predicate"
            else:
                kind, reach, need = "predicate", 8, SPECIFIED
        if not kind:
            continue
        found = pieces(F, k - reach, k, skip)
        if found[0] in need:
            out.append(hit("one_texts", k, kind, found, senses=respect(F, k)))
    return out


def name_hits(F):
    """A lead from plan.md: the two names near each other and a writing"""
    first = [k for k in range(len(F)) if bare(F[k]) == "قاینی" or (
        F[k] == "نبیل" and k + 1 < len(F) and F[k + 1] in ("اکبر", "الاکبر"))]
    if not first:
        return []
    second = [k for k in range(len(F) - 2)
              if F[k:k + 3] == ["محمد", "قبل", "علی"]]
    for a in first:
        for b in second:
            if abs(a - b) <= 60:
                found = pieces(F, min(a, b) - 10, max(a, b) + 13, set())
                if found[2]:
                    return [hit("names_lead", a, "names", found)]
    return []


def examine(F):
    return object_hits(F) + one_hits(F) + name_hits(F)


# -------------------------------------------------- invented sentences only
CHECKS = (
    ("این دو رساله باید در یکجلد نوشته شود", "joint_specified"),
    ("دو لوح ارسال شد هر دو را در یک مجلّد جمع نمائید", "joint_specified"),
    ("اكتبوا السورتين في مجلّد واحد", "joint_specified"),
    ("لا تكتبوا السورتين في مجلد واحد", "joint_specified"),
    ("لوح حکمت و لوح برهان را در یک ورقه بنویسند", "joint_specified"),
    ("این دو صحیفه را یک" + ZWNJ + "جلد نمایند", "joint_specified"),
    ("ایندو لوح دریکجلد جمعشود", "joint_specified"),
    ("ضعوا الرسالتين بين الدفّتين", "joint_specified"),
    ("اجعلوا الرسالتين كتاباً واحداً", "joint_specified one_texts"),
    ("الواح را در یک مجموعه ثبت نمایند", "joint_unlisted"),
    ("اجمعوهما في كتاب واحد", "joint_unlisted"),
    ("زیارت و مناجات مجلّد شود", "joint_unlisted"),
    ("اكتبوها في مجلد واحد", "object_only"),
    ("باید در یک جلد کتاب جمع نمود", "object_only"),
    ("دو لوح در یک جلد نوشته شد", "report"),
    ("اللهم اجعل السورتين في كتاب واحد", "petition"),
    ("باید هر دو لوح را در یک جا جمع کنند", "place_only"),
    ("هر دو لوح در دو جلد نوشته شود", "many_volumes"),
    ("در جلد و لحم بنویسند", "friend:skin"),
    ("اكتبوا الآيتين على ورقة واحدة من الشجرة", "friend:tree"),
    ("در دفتر عالم ثبت شد", "friend:figurative"),
    ("یک جلد کتاب ایقان ارسال شد", "friend:classifier"),
    ("این دو لوح یکی است", "one_texts"),
    ("كلتا السورتين سورة واحدة", "one_texts"),
    ("یکی از این دو لوح نزد شماست", ""),
    ("كلّ واحد من اللوحين", ""),
    ("اكتب هذا اللوح", ""))


def self_check():
    failures = []
    for number, (sentence, expected) in enumerate(CHECKS, 1):
        got = sorted({h["label"] for h in examine(prepare(sentence.split())[0])})
        if got != sorted(expected.split()):
            failures.append({"check": number, "expected": expected.split(),
                             "got": got})
    return failures


# ---------------------------------------------------------- corpus and output
def digest(*parts):
    text = "|".join(str(p) for p in (VERSION,) + parts)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def read_records(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return {row["pin"].strip(): row for row in csv.DictReader(fh)
                if (row.get("pin") or "").strip()}


def paragraphs(path):
    with open(path, encoding="utf-8-sig", errors="replace") as fh:
        for line in fh:
            cells = line.rstrip("\r\n").split("\t")
            if len(cells) > 2 and any(c.strip() for c in cells[2:]):
                yield cells[0].strip(), cells[1].strip(), cells[2:]


def group_copies(hits):
    """One passage: neighbours, or copies sharing six consecutive words"""
    parent = list(range(len(hits)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    owners, families, places = (defaultdict(list), defaultdict(set),
                                defaultdict(list))
    for n, h in enumerate(hits):
        places[(h["pin"], h["paragraph"])].append(n)
        for shingle in h["shingles"]:
            owners[shingle].append(n)
            families[shingle].add(h["family"])
    for shingle, who in owners.items():
        if len(families[shingle]) <= 4:      # commoner runs are formulas
            for n in who[1:]:
                parent[find(n)] = find(who[0])
    for who in places.values():
        who.sort(key=lambda n: hits[n]["i"])
        for a, b in zip(who, who[1:]):
            if hits[b]["i"] - hits[a]["i"] <= 12:
                parent[find(b)] = find(a)
    members = defaultdict(list)
    for n in range(len(hits)):
        members[find(n)].append(n)
    groups = []
    for who in sorted(members.values(), key=min):
        rows = [hits[n] for n in sorted(who)]
        label = min((h["label"] for h in rows),
                    key=lambda x: LABELS.index(x.split(":")[0]))
        lead = min((h for h in rows if h["label"] == label),
                   key=lambda h: digest("lead", h["pin"], h["paragraph"],
                                        h["word"]))
        group = {"id": "G%04d" % (len(groups) + 1), "rows": rows,
                 "label": label, "lead": lead, "parallel": False}
        for h in rows:
            h["group"] = group["id"]
        groups.append(group)
    return groups


def stratum(label):
    names = [name for name, _ in QUOTA]
    return label if label in names else "comparison"


def draw(groups):
    """Fixed quotas, then salted hash order. No score is used."""
    pools = {name: [] for name, _ in QUOTA}
    for g in groups:
        if not g["parallel"]:
            pools[stratum(g["label"])].append(g)
    for pool in pools.values():
        pool.sort(key=lambda g: digest("draw", g["lead"]["pin"],
                                       g["lead"]["paragraph"],
                                       g["lead"]["word"]))
    take = {name: min(q, len(pools[name])) for name, q in QUOTA}
    spare = CARDS - sum(take.values())
    for name, _ in QUOTA:
        extra = min(spare, len(pools[name]) - take[name])
        take[name] += extra
        spare -= extra
    chosen = [g for name, _ in QUOTA for g in pools[name][:take[name]]]
    chosen.sort(key=lambda g: digest("order", g["lead"]["pin"],
                                     g["lead"]["paragraph"],
                                     g["lead"]["word"]))
    report = {name: {"passages": len(pools[name]), "drawn": take[name]}
              for name, _ in QUOTA}
    return chosen, report


def tally(rows):
    out = {}
    for label in sorted({h["label"] for h in rows}):
        out[label] = {}
        for panel in sorted({h["panel"] for h in rows}):
            some = [h for h in rows
                    if h["label"] == label and h["panel"] == panel]
            if some:
                out[label][panel] = {
                    "hits": len(some),
                    "passages": len({h["group"] or (h["pin"], h["paragraph"],
                                                    h["i"]) for h in some}),
                    "families": len({h["family"] for h in some})}
    return out


def write_tsv(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        for row in [header] + rows:
            fh.write("\t".join(re.sub(r"[\t\r\n]+", " ", str(cell))
                               for cell in row) + "\n")


PLACES = ["panel", "pin", "family", "paragraph", "word", "first_word",
          "last_word", "object_kind", "mood", "actions", "pieces",
          "all_pieces", "piece_words", "respect", "note"]


def place_cells(h):
    return [h["panel"], h["pin"], h["family"], h["paragraph"], h["word"],
            h["first"], h["last"], h["kind"], h["mood"],
            ",".join(h["actions"]), h["pieces"], ",".join(h["all_pieces"]),
            ",".join(str(x) for x in h["piece_words"]),
            ",".join(h["respect"]), ",".join(h["note"])]


def main(argv):
    if len(argv) != 3:
        print("usage: python3 -B leaf.py RAW OUT", file=sys.stderr)
        return 2
    raw, out = argv[1], argv[2]
    private = os.path.join(out, "private")
    if os.path.realpath(raw) == os.path.realpath(out):
        print("OUT must differ from RAW", file=sys.stderr)
        return 2
    if os.path.exists(os.path.join(out, "cards.tsv")):
        print("OUT already has cards.tsv, which may hold ratings. "
              "Use a new OUT.", file=sys.stderr)
        return 2
    failures = self_check()
    records = read_records(os.path.join(raw, "records.csv"))

    def family_of(pin):
        return (records.get(pin, {}).get("family") or pin).strip()

    anchor_family, reserved = family_of(ANCHOR), family_of(RESERVED)
    main_hits, other, leads, anchor, anchor_text = [], [], [], [], []
    counted_words, seen_paragraphs, unlisted = defaultdict(int), 0, set()
    for pin, number, words in paragraphs(os.path.join(raw, "forms.tsv")):
        family = family_of(pin)
        if pin == RESERVED or family == reserved:
            continue
        seen_paragraphs += 1
        counted_words[pin] += len(words)
        if pin not in records:
            unlisted.add(pin)
        if pin == ANCHOR and number in (str(ANCHOR_PARAGRAPH - 1),
                                        str(ANCHOR_PARAGRAPH),
                                        str(ANCHOR_PARAGRAPH + 1)):
            anchor_text.append([pin, number, " ".join(words)])
        seeded = False
        for w in words:
            if analyse(w)[1]:
                seeded = True
        if not seeded:
            continue
        F, P = prepare(words)
        panel = (records.get(pin, {}).get("panel") or pin[:2]).strip()
        for h in examine(F):
            i = h["i"]
            h.update(pin=pin, family=family, panel=panel, paragraph=number,
                     word=P[i], first=max(1, P[i] - SHOW_BEFORE),
                     last=min(len(words), P[i] + SHOW_AFTER), group="",
                     piece_words=sorted({P[k] for k in h["where"]}),
                     shingles={tuple(F[j:j + 6]) for j in range(
                         max(0, i - 10), min(len(F) - 5, i + 6))})
            h["context"] = " ".join(words[h["first"] - 1:h["last"]])
            if family == anchor_family:
                anchor.append(h)
            elif h["label"] == "names_lead":
                leads.append(h)
            elif panel in MAIN:
                main_hits.append(h)
            else:
                other.append(h)

    groups = group_copies(main_hits)
    known = set()
    for h in anchor:
        if h["pin"] == ANCHOR and h["paragraph"] == str(ANCHOR_PARAGRAPH):
            known |= h["shingles"]
    for g in groups:
        g["parallel"] = any(h["shingles"] & known for h in g["rows"])
    chosen, drawn = draw(groups)

    at_anchor = {h["label"] for h in anchor if h["pin"] == ANCHOR
                 and h["paragraph"] == str(ANCHOR_PARAGRAPH)}
    calibrated = {"joint_specified", "one_texts"} <= at_anchor
    candidates = [g for g in groups if g["label"] == "joint_specified"
                  and not g["parallel"]]
    status = ("self_check_failed" if failures else
              "not_calibrated" if not calibrated else
              "candidates_need_reading" if candidates else
              "no_candidate_under_these_rules")
    mismatched = 0
    for pin, row in records.items():
        stated = (row.get("words") or "").strip()
        if stated.isdigit() and pin in counted_words:
            mismatched += int(stated) != counted_words[pin]
    summary = {
        "version": VERSION, "status": status,
        "self_check": {"sentences": len(CHECKS), "failures": failures},
        "calibration": {"record": ANCHOR, "paragraph": ANCHOR_PARAGRAPH,
                        "labels_found": sorted(at_anchor),
                        "passed": calibrated},
        "input": {"records": len(records), "paragraphs_read": seen_paragraphs,
                  "words_read": sum(counted_words.values()),
                  "records_whose_word_count_differs": mismatched,
                  "pins_missing_from_records_csv": len(unlisted),
                  "reserved_family_skipped": reserved},
        "main_panels": tally(main_hits),
        "candidate_passages": len(candidates),
        "passages_parallel_to_anchor": [g["id"] for g in groups
                                        if g["parallel"]],
        "other_panels_not_on_cards": tally(other),
        "names_leads": len(leads),
        "cards": {"total": len(chosen), "strata": drawn},
        "settings": {"quota": dict(QUOTA),
                     "verb_window": [ACT_BEFORE, ACT_AFTER],
                     "piece_window": [PIECE_BEFORE, PIECE_AFTER]}}

    os.makedirs(private, exist_ok=True)
    everything = main_hits + other + leads + anchor
    scope = (["main"] * len(main_hits) + ["other_panel"] * len(other)
             + ["names_lead"] * len(leads) + ["anchor"] * len(anchor))
    write_tsv(os.path.join(out, "coordinates.tsv"),
              ["scope", "group", "label"] + PLACES,
              [[s, h["group"], h["label"]] + place_cells(h)
               for s, h in zip(scope, everything)])
    write_tsv(os.path.join(private, "all.tsv"),
              ["scope", "group", "label", "pin", "paragraph", "word",
               "context"],
              [[s, h["group"], h["label"], h["pin"], h["paragraph"],
                h["word"], h["context"]] for s, h in zip(scope, everything)])
    write_tsv(os.path.join(private, "anchor.tsv"),
              ["pin", "paragraph", "text"], anchor_text)
    cards, key = [], []
    for n, g in enumerate(chosen, 1):
        card, lead = "L%02d" % n, g["lead"]
        cards.append([card, lead["context"], "", "", "", ""])
        key.append([card, g["id"], g["label"],
                    ",".join(sorted({h["label"] for h in g["rows"]}))]
                   + place_cells(lead)
                   + ["; ".join("%s:%s:%s" % (h["pin"], h["paragraph"],
                                              h["word"])
                                for h in g["rows"] if h is not lead)])
    write_tsv(os.path.join(private, "KEY.tsv"),
              ["card", "group", "label", "all_labels"] + PLACES
              + ["other_places"], key)
    with open(os.path.join(out, "summary.json"), "w", encoding="utf-8",
              newline="\n") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=2, sort_keys=True)
        fh.write("\n")
    write_tsv(os.path.join(out, "cards.tsv"),
              ["card", "context", "level", "pieces_and_object", "one_in_what",
               "remarks"], cards)
    print("%s: %d candidate passages, %d cards" % (
        status, len(candidates), len(chosen)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
