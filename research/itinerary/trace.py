#!/usr/bin/env python3
"""Census of who is told to leave, go, stay, or is said to have done so.

    python3 -B trace.py RAW OUT                  write the census
    python3 -B trace.py RAW OUT --read           print the reading packet, names hidden
    python3 -B trace.py RAW OUT --show BH00383:6 print one paragraph with word numbers

See itinerary.md for the question and the rules. Python 3.9, standard library
only, offline. OUT receives codes, coordinates and catalogue metadata. Source
wording is printed only by --read and --show, and is never saved.

The catalogue date of the target is discarded when the catalogue is loaded.
"""
import argparse
import csv
import hashlib
import html
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from math import comb
from pathlib import Path

VERSION = "itinerary-1"
TARGET = "BH00383"
NEAR_PLACE = 12     # words between a verb and a place
NEAR_NAME = 30      # words between a verb and a name
COPY_RUN = 10       # shared consecutive words that make two passages one text
MIN_UNITS = 10      # fewest control units worth summarising
EXPECTED = {"rows": 11907, "Recipient": 9210, "Manuscripts": 10318, "Date": 8788, "Title": 379}

# ---------------------------------------------------------------- spelling

PRESENTATION = re.compile("[%s-%s%s-%s]" % tuple(chr(c) for c in (0xFB50, 0xFDFF, 0xFE70, 0xFEFC)))


def _table():
    table = {}
    dropped = [0x0621, 0x0640, 0x0670, 0x200D, 0x200E, 0x200F, 0xFEFF]
    for low, high in ((0x0610, 0x061A), (0x064B, 0x065F), (0x06D6, 0x06DC), (0x06DF, 0x06E8),
                      (0x06EA, 0x06ED), (0x202A, 0x202E), (0x2066, 0x2069)):
        dropped.extend(range(low, high + 1))
    for code in dropped:
        table[code] = None
    for codes, letter in (((0x064A, 0x0649, 0x0626), "ی"), ((0x0643,), "ک"),
                          ((0x0622, 0x0623, 0x0625, 0x0671), "ا"), ((0x0624,), "و"),
                          ((0x0629, 0x06C0, 0x06C1, 0x06C2, 0x06D5), "ه")):
        for code in codes:
            table[code] = letter
    for digit in range(10):
        table[0x0660 + digit] = table[0x06F0 + digit] = str(digit)
    spaces = ".,:;!?()[]{}<>\"'*-_/\\|«»،؛؟…–—“”‘’"
    for char in spaces:
        table[ord(char)] = " "
    for code in (0x00A0, 0x200C, 0x06D4, 0x06DD, 0x06DE, 0x06E9, 0x066A, 0x066B, 0x066C):
        table[code] = " "
    return table


TABLE = _table()


def norm(text):
    """Searchable spelling. Tabs survive, so written word numbers are unchanged."""
    if PRESENTATION.search(text):
        text = unicodedata.normalize("NFKC", text)
    return text.translate(TABLE)


def lex(text):
    return frozenset(norm(text).split())


def coded(rows):
    """Lines of 'code word word ...' become {word: code}."""
    out = {}
    for row in rows.strip().splitlines():
        code, words = row.split(None, 1)
        for word in norm(words).split():
            out.setdefault(word, code)
    return out


def strip_prefix(word, vocabulary, letters):
    """Return (listed word, joined one-letter prefix), or ("", "")."""
    if word in vocabulary:
        return word, ""
    if len(word) > 2 and word[0] in letters and word[1:] in vocabulary:
        return word[1:], word[0]
    return "", ""


def tokenise(raw_words, norm_words):
    """Split at half-spaces and punctuation, keeping the written word number."""
    tokens, position, hamza = [], [], []
    for number, (raw, plain_word) in enumerate(zip(raw_words, norm_words), 1):
        for part in plain_word.split():
            tokens.append(part)
            position.append(number)
            hamza.append("ء" in raw)
    return tokens, position, hamza


# ---------------------------------------------------------------- word lists

GIVEN = coded("""
muhammad محمد
ali علی
husayn حسین
hasan حسن
taqi تقی
naqi نقی
rida رضا
jafar جعفر
sadiq صادق
baqir باقر
kazim کاظم
mahdi مهدی
hadi هادی
akbar اکبر
asghar اصغر
haydar حیدر
ismail اسمعیل اسماعیل
ibrahim ابراهیم
karim کریم
rahim رحیم
javad جواد
nabil نبیل
ahmad احمد
mahmud محمود
abbas عباس
qasim قاسم
hashim هاشم
quli قلی
askar عسکر
abd عبد
""")
BEFORE = norm("قبل")
ALI = norm("علی")
HAYDAR = norm("حیدر")
HAYDAR_FORMS = lex("حیدر حیدرعلی حیدرقلی")
EPITHET = lex("کرار الکرار صفدر")
YOUNGER_ELDER = lex("اکبر اصغر")
SERVANT_OF = lex("غلام")
IBN = lex("ابن")
ABHAR = lex("ابهر الابهر")
CALL = lex("یا ای ایا ایها")
TITLES = coded("""
janab جناب
haji حاجی حاج
mirza میرزا میرزای
mulla ملا
shaykh شیخ الشیخ
sayyid سید السید
aqa آقا آقای
ustad استاد
karbilai کربلائی
ism اسم
""")
PERSON = lex("جناب میرزا حاجی حاج ملا شیخ سید آقا آقای استاد حضرت")
ORIGIN = coded("""
isfahani اصفهانی
khurasani خراسانی
qaini قائنی
shirazi شیرازی
yazdi یزدی
tihrani طهرانی
kashani کاشانی
tabrizi تبریزی
qazvini قزوینی
abhari ابهری
shirvani شیروانی
ardistani اردستانی
""")

LETTERS = coded("""
kha خا خ
sad صاد ص
ta_heavy طا ط
ya یا ی
kaf کاف ک
qaf قاف ق
shin شین ش
fa فا ف
mim میم م
alif الف
ra را ر
ta تا ت
ba با ب
ha ها ه
za زا ز
nun نون ن
dal دال د
sin سین س
sirr سر
ayn عین ع
ha_heavy حا ح
jim جیم ج
lam لام ل
""")
NEEDS_MARK = lex("را با تا ها یا ب")          # ordinary Persian words after "land"
LETTER_ALONE = lex("خا صاد طا کاف قاف شین")   # accepted without "land" if the article is there
_LAND = "ارض مدینه دیار بلد بلده خطه"
LAND = lex(_LAND) | frozenset("ال" + w for w in lex(_LAND))
WRITTEN = coded("""
isfahan اصفهان اصفاهان اصبهان صفاهان
khurasan خراسان
mashhad مشهد
tihran طهران تهران
shiraz شیراز
yazd یزد
kashan کاشان
qazvin قزوین
tabriz تبریز
hamadan همدان
kirman کرمان
kirmanshah کرمانشاه
rasht رشت
qain قائن قاینات
sabzivar سبزوار
nishapur نیشابور نیشاپور
bushruyih بشرویه
birjand بیرجند
tabas طبس
shahrud شاهرود
ashgabat عشقاباد
ardistan اردستان
zanjan زنجان
baghdad بغداد
akka عکا عکه
misr مصر
bayrut بیروت
istanbul اسلامبول استانبول استنبول
adirnih ادرنه
mawsil موصل
mazindaran مازندران
baku بادکوبه
hindustan هندوستان
""")
TWO_WORD = {tuple(norm(words).split()): code for words, code in (
    ("عشق آباد", "ashgabat"), ("نجف آباد", "najafabad"), ("سجن اعظم", "prison"),
    ("السجن الاعظم", "prison"), ("مدینه کبیره", "great_city"), ("المدینة الکبیرة", "great_city"))}
FIRST_OF_TWO = frozenset(pair[0] for pair in TWO_WORD)
SACRIFICE = lex("فدا الفدا")
DEMO_NOUN = lex("ارض مدینه بلد بلده دیار سمت جهات محل صفحات اطراف شطر اراضی")
DEMO_ARABIC = frozenset("ال" + w for w in DEMO_NOUN)
THAT, THIS = lex("آن"), lex("این")
THAT_AR, THIS_AR = lex("تلک ذلک"), lex("هذه هذا")
THAT_ONE, THIS_ONE = lex("آنجا هناک"), lex("اینجا هنا ههنا")
DEMO, DEMO_AR, DEMO_ONE = THAT | THIS, THAT_AR | THIS_AR, THAT_ONE | THIS_ONE
LETTER_WORD = lex("حرف")
FROM = lex("از من عن واز ومن")
TOWARD = lex("الی والی تا بسوی بسمت بطرف بجانب بشطر بصوب بجهت نحو")
AT = lex("در فی ودر وفی اندر")
BA = lex("به ب وبه")
FILLER = lex("شطر سمت جهت طرف جانب سوی صوب جهات اطراف آن این همان همین")
PEOPLE = lex("اهل باهل لاهل واهل احبا احباب احبای دوستان اولیا اولیای اصحاب حزب نفوس")

# class, form, code, words. A minus sign marks a form that is already negative.
TERMS = {}
for _row in """
depart noun harakat حرکت
depart noun khuruj خروج
depart noun hijrat هجرت مهاجرت
depart noun azimat عزیمت
depart noun safar سفر مسافرت مسافر
depart noun tark ترک
depart noun birun بیرون
depart noun kharij خارج
depart noun azim عازم روانه رهسپار
depart past raft رفت رفتند رفته رفتید
depart -past na_raft نرفت نرفتند نرفته
depart command raw برو بروند برود بروید روند رود
depart -command na_raw نروند نرود نروید مرو
depart present mi_raw میروند میرود
depart past kharaja خرج خرجت خرجوا خرجتم خرجنا
depart command ukhruj اخرج اخرجوا اذهب اذهبوا
depart present yakhruj یخرج تخرج یسافر تسافر
depart unclear hajara هاجر هاجرت هاجروا سافر سافرت سافروا
go noun tawajjuh توجه متوجه
go noun ziyarat زیارت
go noun tashrif تشریف
go noun ubur عبور مرور
go noun qasd قصد عزم
arrive noun varid وارد ورود وصول
arrive past rasid رسید رسیدند رسیده
arrive -past na_rasid نرسید نرسیدند نرسیده
arrive past amad آمد آمدند آمده
arrive command biyayand بیایند بیاید بیا
arrive past dakhala دخل دخلت دخلوا دخلتم ورد وردت وردوا
arrive command udkhul ادخل ادخلوا
return noun murajaat مراجعت رجوع معاودت عودت
return past bargasht برگشت برگشتند برگشته رجع رجعت رجعوا
return command irji ارجع ارجعوا برگردند برگردد
stay noun tavaqquf توقف متوقف
stay noun maks مکث
stay noun iqamat اقامت مقیم
stay noun sakin سکون ساکن سکنی سکونت
stay past mand ماند ماندند مانده
stay -past na_mand نمانده نماندند
stay command bimand بمانند بماند بمانید بمان
stay -command na_manand نمانند نمانید ممان
stay -unclear na_manad نماند
stay past sakana سکن سکنت سکنوا
stay command uskun اسکن اسکنوا امکث
be command bash باشند باشد باشید باش
be -command na_bash نباشند نباشد مباش
be past bud بود بودند
be -past na_bud نبود نبودند
be present hast هستند
letter noun marqum مرقوم معروض ارسال
letter past nivisht نوشته نوشتند نوشت فرستادند فرستاده فرستاد
""".strip().splitlines():
    _cls, _form, _code, _words = _row.split(None, 3)
    for _word in norm(_words).split():
        TERMS.setdefault(_word, (_cls, _form, _code))

MI, NEG_MI, LA = norm("می"), norm("نمی"), norm("لا")
ARABIC_NOT = lex("لا لم لن")
FORBID = lex("منع نهی اجتناب احتراز")
MUST = lex("باید لازم")
IF = lex("اگر چنانچه هرگاه")
MAHBUB = norm("محبوب")
AFTER_MAHBUB = lex("است نه نیست بوده")
PAST = lex("نمود نمودند نموده نمودی نمودیم نمودید کرد کردند کرده کردی شد شدند شده شدی گشت گشتند "
           "گشته گردید گردیدند گردیده فرمود فرمودند فرموده بود بودند بوده داشت داشتند داشته "
           "برد بردند برده آورد آوردند آورده")
DIRECT = lex("نماید نمایند نمایید نما کند کنند کنید کن شود شوند شوید شو گردد گردند فرماید "
             "فرمایند فرمایید فرما باشد باشند باشید")
JUDGED = lex("باید لازم جایز محبوب بهتر اولی احسن مقبول مصلحت سزاوار واجب ارجح انسب")
FINITE = {}


def _finite():
    def add(words, mood, negative):
        for word in words:
            FINITE.setdefault(word, (mood, negative))
    add(PAST, "report", False)
    add(DIRECT | JUDGED, "direct", False)
    add(lex("مکن منما مشو مفرما نباید"), "direct", True)
    add(lex("است هست هستند دارند دارد اند"), "present", False)
    add(lex("خواهند خواهد خواهید خواهی"), "plan", False)
    add(lex("نخواهند نخواهد"), "plan", True)
    add(lex("نه نیست نیستند نمی لا لم لن لیس"), "", True)
    add({"ن" + w for w in PAST}, "report", True)
    add({"ن" + w for w in DIRECT}, "direct", True)
    add({"ب" + w for w in DIRECT}, "direct", False)
    add({MI + w for w in DIRECT}, "present", False)
    add({MI + w for w in PAST}, "report", False)
    add({NEG_MI + w for w in DIRECT}, "present", True)
    add({NEG_MI + w for w in PAST}, "report", True)


_finite()

LETTER_STEMS = tuple(lex("نامه مکتوب مکاتیب عریضه عرایض دستخط مراسله رقیمه پاکت"))
REPORT_CUES = lex("نوشته نوشتند نوشت مرقوم معروض عرض عریضه نامه مکتوب دستخط خبر اخبار اطلاع مذکور")
SPEECH_CUES = lex("قوله قال یقول فرمودند فرمود میفرماید میفرمایند لسان")
SERVANT = norm("خادم")
BACK_WORDS = lex("قبلا سابقا سابق مکرر مکررا پیشتر")

NAME_SEED = re.compile("|".join((HAYDAR, norm("ابهر"), BEFORE)))
PLACE_SEED = re.compile("|".join(re.escape(w) for w in sorted(
    lex("ارض مدین دیار بلد خطه الصاد الخا الطا الکاف القاف الشین انجا اینجا هناک هنا سمت محل صفحات اطراف جهات")
    | frozenset(WRITTEN) | FIRST_OF_TWO)))
YEAR = re.compile(r"(?<!\d)1[23]\d\d(?!\d)")

MAIN = ("haydar_before_ali", "haydar_ali", "recipient_haydar_ali")
GROUP = {"sad": "first", "isfahan": "first", "kha": "second", "khurasan": "second"}
REPORTS = ("report_left_first", "report_second")


def is_watch(key):
    return "haydar" in key or "abhar" in key


# ---------------------------------------------------------------- reading a paragraph

def find_names(t):
    out, used, n = [], set(), len(t)

    def at(k):
        return t[k] if 0 <= k < n else ""

    for i in range(n):
        if i in used:
            continue
        key, end = "", i
        given, _ = strip_prefix(t[i], GIVEN, "وفبل")
        if given and at(i + 1) == BEFORE and at(i + 2) in GIVEN and at(i + 2) != given:
            key, end = GIVEN[given] + "_before_" + GIVEN[at(i + 2)], i + 2
        elif strip_prefix(t[i], IBN, "وفبل")[0] and at(i + 1) in ABHAR:
            key, end = "ibn_abhar", i + 1
        else:
            form, _ = strip_prefix(t[i], HAYDAR_FORMS, "وفبل")
            following, previous = at(i + 1), at(i - 1)
            if form and form != HAYDAR:
                key = "haydar_ali" if form.endswith(ALI) else "haydar_other"
            elif form:
                if following in EPITHET:
                    key = "haydar_epithet"
                elif following == BEFORE:
                    key = "haydar_before_unread"
                elif following == ALI and at(i + 2) not in YOUNGER_ELDER:
                    key, end = "haydar_ali", i + 1
                elif previous == ALI:
                    key = "haydar_after_ali"
                elif following in GIVEN or previous in GIVEN or previous in SERVANT_OF:
                    key = "haydar_other"
                else:
                    key = "haydar_alone"
        if not key:
            continue
        used.update(range(i, end + 1))
        titles, called, j = [], False, i - 1
        while j >= 0 and i - j <= 5:
            if t[j] in CALL:
                called = True
                break
            if t[j] not in TITLES:
                break
            titles.insert(0, TITLES[t[j]])
            j -= 1
        origin = next((ORIGIN[w] for w in t[end + 1:end + 4] if w in ORIGIN), "")
        out.append({"key": key, "start": i, "end": end, "lead": j + 1, "called": called,
                    "titles": "+".join(titles), "origin": origin})
    return out


def letter_label(word, has_hamza):
    if word in LETTERS:
        return "ambiguous" if word in NEEDS_MARK and not has_hamza else LETTERS[word]
    if word.startswith("ال") and len(word) > 3 and word[2:] in LETTERS:
        return LETTERS[word[2:]]
    return ""


def relation(t, start, prefix):
    if prefix == "ب":
        return "ba"
    j = start - 1
    if j >= 0 and t[j] in PEOPLE:
        return "people"
    if j >= 0 and t[j] in FILLER:
        j -= 1
    if j < 0:
        return "none"
    if t[j] in PEOPLE:
        return "people"
    for name, words in (("from", FROM), ("to", TOWARD), ("at", AT), ("ba", BA)):
        if t[j] in words:
            return name
    return "none"


def find_places(t, hamza):
    out, i, n, last = [], 0, len(t), ""

    def at(k):
        return t[k] if 0 <= k < n else ""

    while i < n:
        label, kind, prefix, end = "", "", "", i
        first, pre = strip_prefix(t[i], FIRST_OF_TWO, "وبل")
        if first and (first, at(i + 1)) in TWO_WORD:
            label, kind, prefix, end = TWO_WORD[(first, at(i + 1))], "written", pre, i + 1
        if not label and i + 1 < n:
            land, pre = strip_prefix(t[i], LAND, "وبل")
            letter = letter_label(t[i + 1], hamza[i + 1]) if land else ""
            if letter:
                kind = "ambiguous" if letter == "ambiguous" else "letter"
                label, prefix, end = letter, pre, i + 1
        if not label:
            word, pre = strip_prefix(t[i], DEMO, "وب")
            named_next = i + 2 < n and letter_label(t[i + 2], hamza[i + 2]) not in ("", "ambiguous")
            if word and at(i + 1) in DEMO_NOUN and not named_next:
                label, prefix, end = ("that_land" if word in THAT else "this_land"), pre, i + 1
            elif t[i] in DEMO_AR and at(i + 1) in DEMO_ARABIC and not named_next:
                label, end = ("that_land" if t[i] in THAT_AR else "this_land"), i + 1
            else:
                word, pre = strip_prefix(t[i], DEMO_ONE, "وب")
                if word:
                    label, prefix = ("that_land" if word in THAT_ONE else "this_land"), pre
            if label:
                kind = "pointing"
        if not label:
            word, pre = strip_prefix(t[i], WRITTEN, "وبل")
            if word:
                label, kind, prefix = WRITTEN[word], "written", pre
        if not label and t[i].startswith("ال") and t[i][2:] in LETTER_ALONE:
            if (at(i - 1) in FROM | TOWARD | AT | PEOPLE) and at(i - 2) not in LETTER_WORD:
                label, kind = LETTERS[t[i][2:]], "letter_only"
        if label:
            rel = relation(t, i, prefix)
            if label == "mashhad" and (rel == "none" or at(i + 1) in SACRIFICE):
                i += 1
                continue
            out.append({"label": label, "kind": kind, "rel": rel, "start": i, "end": end,
                        "after": last if label == "that_land" else ""})
            if kind in ("letter", "written", "letter_only"):
                last = label
        i = end + 1
    return out


def find_terms(t):
    out = []
    for i, word in enumerate(t):
        base, _ = strip_prefix(word, TERMS, "و")
        if not base:
            continue
        cls, form, code = TERMS[base]
        if code.endswith("rasid") and any(w.startswith(LETTER_STEMS) for w in t[max(0, i - 8):i]):
            cls = "letter"      # the letter arrived, not the person
        out.append({"i": i, "cls": cls, "form": form, "code": code})
    return out


def action_for(term, place):
    cls, rel = term["cls"], place["rel"]
    just_before = place["start"] - term["i"] == 1
    if cls == "letter":
        return "LETTER_FROM" if rel == "from" else ""
    if cls == "be":
        return "STAY" if rel == "at" and 0 < term["i"] - place["end"] <= 3 else ""
    if rel == "from":
        return "" if cls == "stay" else "LEAVE"
    if cls == "stay":
        return "STAY" if rel in ("at", "ba") or (rel == "none" and just_before) else ""
    if rel in ("to", "ba"):
        return "ARRIVE" if cls == "arrive" else "GO"
    if rel == "at":
        if term["code"] == "tashrif":
            return "STAY"
        return "ARRIVE" if cls == "arrive" else "UNCLEAR"
    if term["code"] == "tark":
        return "LEAVE"
    if just_before and cls in ("arrive", "go"):
        return "ARRIVE" if cls == "arrive" else "GO"
    return "UNCLEAR"


def mood_of(t, term, stops):
    """Return (mood, negative, conditional) for one verb or verbal noun."""
    i, form = term["i"], term["form"]
    negative = form.startswith("-")
    form = form.lstrip("-")
    last = t[i - 1] if i else ""
    if last in ARABIC_NOT or last == NEG_MI:
        negative = True
    forbidden = any(w in FORBID for w in t[max(0, i - 4):i])
    if forbidden:
        negative = True
    mood = {"past": "report", "command": "direct", "present": "present"}.get(form, "")
    if form == "command" and last in (MI, NEG_MI):
        mood = "present"
    if form == "present" and last == LA and t[i].startswith("ت"):
        mood = "direct"
    if form == "noun":
        marker = None
        for j in range(i + 1, min(len(t), i + 11)):
            if j in stops or (marker is not None and j > marker + 2):
                break
            if t[j] not in FINITE:
                continue
            if t[j] == MAHBUB and j + 1 < len(t) and t[j + 1] not in AFTER_MAHBUB:
                continue        # more likely "the Beloved" than "preferable"
            found, no = FINITE[t[j]]
            if no:
                negative = True
            if found and marker is None:
                if found == "direct" and t[j - 1] in (MI, NEG_MI):
                    found = "present"
                mood, marker = found, j
        if not mood and (forbidden or any(w in MUST for w in t[max(0, i - 8):i])):
            mood = "direct"
    conditional = any(w in IF for w in t[max(0, i - 12):i])
    if term["code"] == "qasd" or (conditional and mood == "report"):
        mood = "plan"
    return mood or "unclear", negative, conditional


def speaker_of(t, first, name):
    """Nearest cue in the 40 words before the passage. A cue is not a proof."""
    if name and name["called"]:
        return "calls_person", None
    for j in range(first - 1, max(-1, first - 41), -1):
        if t[j] in REPORT_CUES:
            return "letter_or_report", j
        if t[j] in SPEECH_CUES:
            return "quoted_speech", j
    return "unmarked", None


def read_events(t, names, places, fallback=""):
    """One row per place, its nearest fitting verb, and the names near that verb."""
    terms = find_terms(t)
    stops = {q["i"] for q in terms if q["cls"] not in ("be", "letter")}
    events = []
    for p in places:
        if p["rel"] == "people" or p["kind"] == "ambiguous":
            continue
        best = None
        for q in terms:
            action = action_for(q, p)
            gap = p["start"] - q["i"] if q["i"] < p["start"] else q["i"] - p["end"]
            if not action or gap > NEAR_PLACE:
                continue
            rank = (action == "UNCLEAR", gap, q["i"])
            if best is None or rank < best[0]:
                best = (rank, q, action)
        if best is None:
            continue
        q, action = best[1], best[2]
        mood, negative, conditional = mood_of(t, q, stops)
        people = []
        for name in names:
            if name["end"] < q["i"]:
                distance = q["i"] - name["end"]
            elif name["start"] > q["i"]:
                distance = name["start"] - q["i"] + 10      # subjects usually come first
            else:
                continue
            if distance <= NEAR_NAME:
                people.append((distance, name["start"], name))
        people.sort(key=lambda row: row[:2])
        if not people and fallback:
            people = [(0, 0, None)]
        for rank, (_, _, name) in enumerate(people):
            key = name["key"] if name else fallback
            if rank and not is_watch(key):
                continue
            first, last = min(p["start"], q["i"]), max(p["end"], q["i"])
            between = False
            if name:
                first, last = min(first, name["start"]), max(last, name["end"])
                if name["end"] < q["i"]:
                    gap_words = range(name["end"] + 1, q["i"])
                else:
                    gap_words = range(q["i"] + 1, name["lead"])
                between = (any(t[k] in PERSON for k in gap_words)
                           or any(o["start"] in gap_words for o in names))
            speaker, cue = speaker_of(t, first, name)
            events.append({
                "key": key, "name_span": (name["start"], name["end"]) if name else None,
                "titles": name["titles"] if name else "", "origin": name["origin"] if name else "",
                "called": bool(name and name["called"]), "action": action, "place": p["label"],
                "kind": p["kind"], "rel": p["rel"], "after": p["after"],
                "place_span": (p["start"], p["end"]), "verb": q["code"], "verb_at": q["i"],
                "mood": mood, "negative": negative, "conditional": conditional,
                "speaker": speaker, "cue": cue, "between": between, "nearest": rank == 0,
                "first": first, "last": last,
                "window": t[max(0, first - 12):last + 13]})
    return events


def role_of(event):
    """What the passage would mean for the itinerary, if its reading is right."""
    place = event["after"] if event["place"] == "that_land" else event["place"]
    group = GROUP.get(place)
    if not group:
        return "other_place"
    action, mood, yes = event["action"], event["mood"], not event["negative"]
    if action == "UNCLEAR" or mood == "unclear":
        return "unclear"
    if mood == "plan":
        return "plan_" + group
    if group == "first":
        away = (action == "LEAVE") == yes
        if mood == "direct":
            return "other" if action == "LETTER_FROM" else "warning_first" if away else "contrary"
        if (action == "LEAVE" and yes) or (action == "STAY" and not yes):
            return "report_left_first"
        return "seen_in_first" if yes or action == "LEAVE" else "other"
    if mood == "direct":
        if action == "LETTER_FROM":
            return "other"
        return "direction_second" if yes and action != "LEAVE" else "contrary"
    return "report_second" if yes else "report_not_second"


def assumptions(event):
    """Everything that must be granted before the passage bears on the target."""
    need = ["same_person", "same_place"]
    if event["key"].startswith("recipient_"):
        need.append("addressee_moves")
    elif event["key"] not in ("haydar_before_ali", "ibn_abhar"):
        need.append("name_form")
    if event["kind"] == "written":
        need.append("city_is_letter")
    if event["kind"] == "letter_only":
        need.append("letter_is_place")
    if event["place"] == "that_land":
        need.append("that_land_is_" + (event["after"] or "unknown"))
    if event["between"] or not event["nearest"]:
        need.append("subject")
    if event["action"] == "LETTER_FROM":
        need.append("letter_shows_presence")
    return need


# ---------------------------------------------------------------- catalogue

def plain(value):
    return " ".join(html.unescape(re.sub(r"<[^>]*>", " ", value or "")).split())


def fold(value):
    text = unicodedata.normalize("NFKD", plain(value)).lower()
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"[^a-z]+", " ", text).strip()


def recipient_key(folded):
    if "haydar" in folded:
        plain_ali = re.search(r"haydar ?ali\b(?! (akbar|asghar))", folded)
        return "recipient_haydar_ali" if plain_ali else "recipient_haydar_other"
    if re.search(r"\bibn (i )?abhar\b", folded):
        return "recipient_ibn_abhar"
    return ""


ISO = re.compile(r"(?<!\d)(1[89]\d\d)[-./–](\d{1,2}|xx)(?:[-./](\d{1,2}|xx))?(?!\d)")


def parse_date(text):
    """Return (first month, last month, kind). Months are counted from year 0."""
    text = plain(text).lower()
    if not text:
        return None, None, "none"
    if re.search(r"\b(before|after|bef|aft|pre|post|until|since)\b|[<>]", text):
        return None, None, "open"
    spans = []

    def dated(match):
        year, tail = int(match.group(1)), match.group(2)
        if tail.isdigit() and 1 <= int(tail) <= 12:
            month = year * 12 + int(tail) - 1
            spans.append((month, month, "month"))
        elif tail.isdigit() and match.group(3) is None and int(tail) > year % 100:
            spans.append((year * 12, (year - year % 100 + int(tail)) * 12 + 11, "range"))
        else:
            spans.append((year * 12, year * 12 + 11, "year"))
        return " "

    rest = ISO.sub(dated, text)
    for match in re.finditer(r"(?<!\d)(1[89]\d\d)(?!\d)", rest):
        year = int(match.group(1))
        spans.append((year * 12, year * 12 + 11, "year"))
    spans = [s for s in spans if 1840 * 12 <= s[0] and s[1] < 1926 * 12]
    if not spans:
        for match in YEAR.finditer(text):
            year = int(match.group())
            if 1256 <= year <= 1345:
                low = int((622.54 + (year - 1) * 0.970224) * 12)
                spans.append((low, low + 12, "hijri"))
    if not spans:
        return None, None, "unparsed"
    low, high = min(s[0] for s in spans), max(s[1] for s in spans)
    kind = spans[0][2] if len(spans) == 1 else "range"
    if re.search(r"\bca?\b|\bca?\.?\s*(?=1[89]\d\d)|\bcirca\b|\babout\b|\bapprox|\?|~|\bearly\b|\blate\b|\bmid\b", text):
        low, high, kind = low - 12, high + 12, kind + "_approx"
    return low, high, kind


def month(value):
    return "" if value is None else "%04d-%02d" % (value // 12, value % 12 + 1)


def load_catalogue(path):
    rows, filled, kinds, shapes, repeated = {}, Counter(), Counter(), Counter(), 0
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            match = re.match(r"[A-Z]+\d+", plain(row.get("PIN")))
            if not match:
                continue
            pin = match.group()
            if pin.startswith("BH"):
                filled["rows"] += 1
                for field in ("Recipient", "Manuscripts", "Date", "Title"):
                    filled[field] += bool(plain(row.get(field)))
            if pin in rows:
                repeated += 1
                continue
            if pin == TARGET:
                low, high, kind = None, None, "masked"      # never read
            else:
                low, high, kind = parse_date(row.get("Date"))
                if kind == "unparsed":
                    shape = re.sub(r"[a-z]+", "a", re.sub(r"\d", "9", plain(row.get("Date")).lower()))
                    shapes[shape[:40]] += 1
            kinds[kind] += 1
            recipient = plain(row.get("Recipient"))
            rows[pin] = {"recipient": recipient, "fold": fold(recipient), "lo": low, "hi": high,
                         "date_kind": kind}
    notes = {"BH_counts": {k: filled[k] for k in EXPECTED}, "expected_v6.01": EXPECTED,
             "counts_match": all(filled[k] == v for k, v in EXPECTED.items()),
             "repeated_PINs": repeated, "date_kinds": dict(kinds),
             "unparsed_date_shapes": shapes.most_common(20)}
    return rows, notes


def load_records(path):
    records, words = {}, 0
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            pin = (row.get("pin") or "").strip()
            if not pin:
                continue
            count = (row.get("words") or "").strip()
            words += int(count) if count.isdigit() else 0
            records[pin] = {"family": (row.get("family") or pin).strip(),
                            "panel": (row.get("panel") or pin[:2]).strip(),
                            "lang": (row.get("lang") or "-").strip()}
    return records, words


# ---------------------------------------------------------------- corpus

def paragraphs(path):
    """Yield (pin, paragraph, tab-joined words). Malformed lines give an empty pin."""
    with path.open(encoding="utf-8-sig") as handle:
        for line in handle:
            if not line.strip():
                continue
            parts = line.rstrip("\r\n").split("\t", 2)
            if len(parts) < 2 or not parts[1].strip().isdigit():
                yield "", 0, ""
            elif len(parts) == 3 and parts[2].strip():
                yield parts[0].strip(), int(parts[1]), parts[2]


def scan(raw, records, catalogue):
    data = {"events": [], "unread": [], "target": [], "servants": set(), "years": defaultdict(set),
            "lengths": defaultdict(dict), "names": defaultdict(set), "places": defaultdict(set),
            "pairs": defaultdict(dict), "counts": Counter()}
    unknown = set()
    counts = data["counts"]
    for pin, number, rest in paragraphs(raw / "forms.tsv"):
        if not pin:
            counts["malformed_lines"] += 1
            continue
        raw_words = rest.split("\t")
        text = norm(rest)
        counts["paragraphs"] += 1
        counts["words"] += len(raw_words)
        data["lengths"][pin][number] = len(raw_words)
        meta = records.get(pin)
        if meta is None:
            unknown.add(pin)
            meta = {"family": pin, "panel": pin[:2], "lang": "-"}
        family, panel = meta["family"], meta["panel"]
        if SERVANT in text:
            data["servants"].add(pin)
        data["years"][pin].update(y for y in YEAR.findall(text) if 1256 <= int(y) <= 1345)
        is_target = family == TARGET
        has_name = NAME_SEED.search(text)
        if not (is_target or has_name or PLACE_SEED.search(text)):
            continue
        t, position, hamza = tokenise(raw_words, text.split("\t"))
        places = find_places(t, hamza)
        names = find_names(t) if has_name else []

        letters = {p["label"] for p in places if p["kind"] == "letter"}
        written = {p["label"] for p in places if p["kind"] == "written"}
        for p in places:
            data["places"][(panel, p["kind"], p["label"])].add(family)
        for a in letters:
            for b in written:
                data["pairs"][(panel, a, b)].setdefault(family, "%s:%d" % (pin, number))
        for name in names:
            data["names"][(name["key"], panel)].add(family)

        fallback = recipient_key(catalogue.get(family, {}).get("fold", ""))
        found = read_events(t, names, places, fallback)
        for e in found:
            e.update(pin=pin, family=family, panel=panel, lang=meta["lang"], paragraph=number)
            for field in ("name_span", "place_span"):
                if e[field]:
                    e[field] = (position[e[field][0]], position[e[field][1]])
            for field in ("verb_at", "first", "last"):
                e[field] = position[e[field]]
            e["cue"] = "" if e["cue"] is None else position[e["cue"]]
            e["also"] = "+".join(sorted({n["key"] for n in names if is_watch(n["key"])} - {e["key"]}))
        data["events"].extend(found)

        done = {e["name_span"] for e in found}
        near = sorted({p["label"] for p in places if p["label"] in GROUP})
        for name in names:
            span = (position[name["start"]], position[name["end"]])
            if near and is_watch(name["key"]) and span not in done:
                data["unread"].append([pin, family, panel, number, name["key"],
                                       "%d-%d" % span, "+".join(near)])
        if is_target:
            data["target"].append({"pin": pin, "paragraph": number, "tokens": t,
                                   "position": position, "names": names, "places": places})
    counts["pins_not_in_records_csv"] = len(unknown)
    return data


def check_lengths(path, lengths):
    """Compare paragraph lengths in records.tsv with those counted in forms.tsv."""
    if not path.exists():
        return {"status": "records.tsv absent"}
    same = different = unreadable = absent = 0
    with path.open(encoding="utf-8-sig") as handle:
        for line in handle:
            head = line.split(None, 5)
            if not head:
                continue
            try:
                count = int(head[4])
                ends = [int(x) for x in head[5].split(None, count)[:count]]
            except (IndexError, ValueError):
                unreadable += 1
                continue
            have = lengths.get(head[0])
            if have is None:
                absent += 1
                continue
            sizes = [end - start for start, end in zip([0] + ends, ends)]
            if all(have.get(k, 0) == size for k, size in enumerate(sizes, 1)):
                same += 1
            else:
                different += 1
    return {"records_same": same, "records_different": different,
            "records_not_in_forms": absent, "unreadable_lines": unreadable}


# ---------------------------------------------------------------- comparison

def digest(text):
    return hashlib.sha256((VERSION + "|" + text).encode("utf-8")).hexdigest()


def runs(tokens):
    return {" ".join(tokens[i:i + COPY_RUN]) for i in range(len(tokens) - COPY_RUN + 1)}


def finish_events(data, catalogue):
    """Number the events and add copies, dates, roles and assumptions."""
    events = data["events"]
    events.sort(key=lambda e: (e["pin"], e["paragraph"], e["place_span"], e["verb_at"],
                               e["name_span"] or (0, 0), e["key"]))
    target_runs = set()
    for part in data["target"]:
        target_runs |= runs(part["tokens"])
    parent, owner = list(range(len(events))), {}

    def root(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    target_fold = catalogue.get(TARGET, {}).get("fold", "")
    for k, e in enumerate(events):
        e["id"] = "E%05d" % (k + 1)
        shared = runs(e.pop("window"))
        e["copy"] = e["family"] != TARGET and not shared.isdisjoint(target_runs)
        for run in shared:
            if run in owner:
                parent[root(k)] = root(owner[run])
            else:
                owner[run] = k
        entry = catalogue.get(e["family"], {})
        if e["family"] == TARGET or e["copy"]:
            e["lo"], e["hi"], e["date_kind"], e["years"] = None, None, "masked", "withheld"
        else:
            e["lo"], e["hi"] = entry.get("lo"), entry.get("hi")
            e["date_kind"] = entry.get("date_kind", "not_in_catalogue")
            e["years"] = "+".join(sorted(data["years"].get(e["pin"], ())))
        e["same_recipient"] = bool(target_fold) and entry.get("fold") == target_fold
        e["servant"] = e["pin"] in data["servants"]
        e["role"], e["assumes"] = role_of(e), assumptions(e)
    for k, e in enumerate(events):
        e["group"] = events[root(k)]["id"]
    return events


def sign_test(a, b):
    """Exact two-sided sign test on the pairs that differ."""
    n = a + b
    if not n:
        return None
    return round(min(1.0, 2 * sum(comb(n, i) for i in range(min(a, b) + 1)) / 2 ** n), 4)


def paired_controls(events):
    """Other 'X before Y' names: does a dated direction have a later dated report?"""
    active, asked, done = defaultdict(set), {}, defaultdict(list)
    for e in events:
        if (e["panel"] != "BH" or not e["nearest"] or "_before_" not in e["key"] or is_watch(e["key"])
                or e["family"] == TARGET or e["copy"] or e["lo"] is None
                or e["kind"] not in ("letter", "written")):
            continue
        active[e["key"]].add(e["family"])
        if e["action"] in ("GO", "ARRIVE", "STAY", "LETTER_FROM") and not e["negative"]:
            side = "to"
        elif (e["action"] == "LEAVE" and not e["negative"]) or (e["action"] == "STAY" and e["negative"]):
            side = "away"
        else:
            continue
        unit = (e["key"], e["place"], side)
        if e["mood"] == "direct" and e["action"] != "LETTER_FROM":
            if unit not in asked or (e["lo"], e["id"]) < (asked[unit]["lo"], asked[unit]["id"]):
                asked[unit] = e
        elif e["mood"] in ("report", "present"):
            done[unit].append(e)
    rows, tally = [], Counter()
    for unit in sorted(asked):
        name, place, side = unit
        d = asked[unit]
        others = [n for n in active if n != name]
        if not others:
            continue
        partner = min(others, key=lambda n: (abs(len(active[n]) - len(active[name])), digest(name + "|" + n)))

        def separate(r):
            return r["family"] != d["family"] and r["group"] != d["group"]

        later = any(separate(r) and r["lo"] > d["hi"] for r in done.get(unit, ()))
        earlier = any(separate(r) and r["hi"] < d["lo"] for r in done.get(unit, ()))
        swapped = any(separate(r) and r["lo"] > d["hi"] for r in done.get((partner, place, side), ()))
        for label, true in (("units", True), ("later", later), ("earlier", earlier), ("swapped", swapped),
                            ("later_only", later and not earlier), ("earlier_only", earlier and not later),
                            ("own_only", later and not swapped), ("swapped_only", swapped and not later)):
            tally[label] += int(true)
        rows.append([name, place, side, d["id"], month(d["lo"]), month(d["hi"]), int(later),
                     int(earlier), partner, int(swapped)])
    summary = {k: tally[k] for k in ("units", "later", "earlier", "swapped")}
    summary["status"] = "usable" if tally["units"] >= MIN_UNITS else "too_few_units"
    summary["later_against_earlier"] = {
        "later_only": tally["later_only"], "earlier_only": tally["earlier_only"],
        "sign_test": sign_test(tally["later_only"], tally["earlier_only"])}
    summary["own_name_against_partner"] = {
        "own_only": tally["own_only"], "partner_only": tally["swapped_only"],
        "sign_test": sign_test(tally["own_only"], tally["swapped_only"])}
    return rows, summary


def one_journey(rows):
    """Latest date for the instruction, granted one person and one journey."""
    reports = [e for e in rows if e["role"] in REPORTS and e["lo"] is not None]
    if not reports:
        return {"status": "no_dated_report"}
    first = min(reports, key=lambda e: (e["hi"], e["id"]))
    back = [e["id"] for e in rows if e["role"] == "seen_in_first" and e["lo"] is not None
            and e["lo"] > first["hi"]]
    if back:
        return {"status": "more_than_one_journey_possible", "first_report": first["id"],
                "in_first_place_afterwards": back}
    return {"status": "conditional", "first_report": first["id"],
            "instruction_no_later_than": month(first["hi"])}


def summarise(rows):
    rows = sorted(rows, key=lambda e: (len(e["assumes"]), e["id"]))
    return {"passages": len(rows), "separate_texts": len({e["group"] for e in rows}),
            "dated": sum(e["lo"] is not None for e in rows),
            "fewest_assumptions": len(rows[0]["assumes"]) if rows else None,
            "ids": [e["id"] for e in rows[:40]]}


def describe_target(parts, events, entry):
    """What was found in the target itself, by coordinate."""
    mine = [e for e in events if e["family"] == TARGET and e["nearest"]]
    haydar = [e for e in mine if e["key"] == "haydar_before_ali"]
    listed, back, labels, keys = [], [], set(), set()
    for part in parts:
        t, position = part["tokens"], part["position"]
        labels.update(p["label"] for p in part["places"])
        keys.update(n["key"] for n in part["names"])
        watched = [n for n in part["names"] if is_watch(n["key"])]
        if not watched:
            continue
        where = "%s:%d" % (part["pin"], part["paragraph"])
        listed.append({
            "paragraph": where,
            "names": [[n["key"], position[n["start"]], position[n["end"]]] for n in part["names"]],
            "places": [[p["label"], p["rel"], position[p["start"]], position[p["end"]], p["after"]]
                       for p in part["places"]]})
        for i, word in enumerate(t):
            following = t[i + 1] if i + 1 < len(t) else ""
            after = t[i + 2] if i + 2 < len(t) else ""
            if word in BACK_WORDS or (word in FROM and following == BEFORE and after not in GIVEN):
                back.append("%s word %d" % (where, position[i]))
    wanted = ("warning_first", "direction_second", "plan_second")
    return {
        "paragraphs_read": len(parts),
        "catalogue_recipient": entry.get("recipient", ""),
        "catalogue_date": "masked",
        "found": {"haydar_before_ali": "haydar_before_ali" in keys, "ibn_abhar": "ibn_abhar" in keys,
                  "sad": "sad" in labels, "kha": "kha" in labels},
        "instruction_recognised": any(e["role"] in wanted for e in haydar),
        "events_haydar": [[e["id"], e["role"]] for e in haydar],
        "events_ibn_abhar": [[e["id"], e["role"], e["place"], e["after"]] for e in mine
                             if e["key"] == "ibn_abhar"],
        "possible_back_references": back,
        "relevant_paragraphs": listed}


def pick(rows, limit):
    chosen, per_family = [], Counter()
    for e in rows:
        if len(chosen) == limit:
            break
        if per_family[e["family"]] < 2:
            per_family[e["family"]] += 1
            chosen.append(e)
    return chosen


# ---------------------------------------------------------------- output

CENSUS = ("id pin family panel lang paragraph person name_words titles origin called action negative "
          "place place_form relation that_land_follows place_words verb verb_word mood conditional "
          "speaker speaker_cue_word servant_in_text other_person_between nearest_name also_named role "
          "assumes date_from date_to date_kind hijri_years_in_text copy_group copy_of_target "
          "same_recipient_as_target").split()


def yes(value):
    return "yes" if value else "no"


def census_row(e):
    return [e["id"], e["pin"], e["family"], e["panel"], e["lang"], e["paragraph"], e["key"],
            "%d-%d" % e["name_span"] if e["name_span"] else "", e["titles"], e["origin"],
            yes(e["called"]), e["action"], yes(e["negative"]), e["place"], e["kind"], e["rel"],
            e["after"], "%d-%d" % e["place_span"], e["verb"], e["verb_at"], e["mood"],
            yes(e["conditional"]), e["speaker"], e["cue"], yes(e["servant"]), yes(e["between"]),
            yes(e["nearest"]), e["also"], e["role"], "+".join(e["assumes"]), month(e["lo"]),
            month(e["hi"]), e["date_kind"], e["years"], e["group"], yes(e["copy"]),
            yes(e["same_recipient"])]


def write_tsv(path, header, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def person_rows(catalogue):
    groups = defaultdict(list)
    for pin, entry in catalogue.items():
        key = recipient_key(entry["fold"])
        if key:
            groups[(key, entry["recipient"], pin[:2])].append(pin)
    rows = []
    for (key, recipient, panel), pins in sorted(groups.items()):
        lows = [catalogue[p]["lo"] for p in pins if catalogue[p]["lo"] is not None]
        highs = [catalogue[p]["hi"] for p in pins if catalogue[p]["hi"] is not None]
        rows.append([key, recipient, panel, len(pins), len(lows), month(min(lows)) if lows else "",
                     month(max(highs)) if highs else "", " ".join(sorted(pins))])
    return rows


def place_rows(data):
    size = {}
    for (panel, kind, label), families in data["places"].items():
        size[(panel, kind, label)] = len(families)
    rows = [[panel, label, kind, count, "", "", "", ""]
            for (panel, kind, label), count in sorted(size.items())]
    for (panel, a, b), families in sorted(data["pairs"].items()):
        rows.append([panel, a, "letter", size.get((panel, "letter", a), 0), b,
                     size.get((panel, "written", b), 0), len(families),
                     " ".join(sorted(families.values())[:5])])
    return rows


# ---------------------------------------------------------------- invented examples

CHECKS = (
    ("جناب حیدر قبل علی از ارض صاد حرکت نمایند",
     {("haydar_before_ali", "LEAVE", "sad", "direct", False)}),
    ("توقف حیدر قبل علی در ارض صاد جایز نه",
     {("haydar_before_ali", "STAY", "sad", "direct", True)}),
    ("جناب حیدر قبل علی باید در ارض صاد توقف ننمایند",
     {("haydar_before_ali", "STAY", "sad", "direct", True)}),
    ("حیدر قبل علی به ارض خا وارد شدند",
     {("haydar_before_ali", "ARRIVE", "kha", "report", False)}),
    ("حیدر قبل علی از ارض صاد به ارض خا توجه نمودند",
     {("haydar_before_ali", "LEAVE", "sad", "report", False),
      ("haydar_before_ali", "GO", "kha", "report", False)}),
    ("حیدر علیه بهاء الله در ارض خا ساکن",
     {("haydar_alone", "STAY", "kha", "unclear", False)}),
    ("این ارض را حیدر قبل علی ترک نمودند",
     {("haydar_before_ali", "LEAVE", "this_land", "report", False)}),
    ("نامه جناب حیدر قبل علی از ارض خا رسید",
     {("haydar_before_ali", "LETTER_FROM", "kha", "report", False)}),
    ("یا محمد قبل علی اخرج من ارض الصاد",
     {("muhammad_before_ali", "LEAVE", "sad", "direct", False)}),
    ("اگر جناب ابن ابهر در آن ارض بمانند محبوب است و حیدر قبل علی بارض خا توجه نماید",
     {("ibn_abhar", "STAY", "that_land", "direct", False),
      ("haydar_before_ali", "GO", "kha", "direct", False)}),
    ("حیدر کرار در خراسان بودند",
     {("haydar_epithet", "STAY", "khurasan", "report", False)}),
    ("علی قبل حیدر در ارض صاد ساکن است",
     {("ali_before_haydar", "STAY", "sad", "present", False)}),
    ("قبل از آنکه به ارض طا بروند", set()),
)
DATE_CHECKS = (
    ("1889", (1889 * 12, 1889 * 12 + 11, "year")),
    ("1887-06-25", (1887 * 12 + 5, 1887 * 12 + 5, "month")),
    ("1885-87", (1885 * 12, 1887 * 12 + 11, "range")),
    ("1885-1887", (1885 * 12, 1887 * 12 + 11, "range")),
    ("ca. 1889", (1888 * 12, 1890 * 12 + 11, "year_approx")),
    ("after 1885", (None, None, "open")),
    ("", (None, None, "none")),
)


def example(sentence):
    words = sentence.split()
    t, _, hamza = tokenise(words, norm("\t".join(words)).split("\t"))
    return [e for e in read_events(t, find_names(t), find_places(t, hamza)) if e["nearest"]]


def self_check():
    failures = []
    for number, (sentence, wanted) in enumerate(CHECKS, 1):
        got = {(e["key"], e["action"], e["place"], e["mood"], e["negative"]) for e in example(sentence)}
        if got != wanted:
            failures.append({"example": number, "wanted": sorted(map(str, wanted)),
                             "got": sorted(map(str, got))})
    told = example("نوشته بودند که حیدر قبل علی از ارض صاد رفتند")
    if [(e["speaker"], role_of(e)) for e in told] != [("letter_or_report", "report_left_first")]:
        failures.append({"example": "speaker", "got": [e["speaker"] for e in told]})
    for text, wanted in DATE_CHECKS:
        if parse_date(text) != wanted:
            failures.append({"example": "date " + text, "got": str(parse_date(text))})
    return failures


# ---------------------------------------------------------------- printing for readers

def show(raw, place):
    pin, _, number = place.partition(":")
    for found, paragraph, rest in paragraphs(raw / "forms.tsv"):
        if found == pin and (not number or paragraph == int(number)):
            words = rest.split("\t")
            print("\n%s paragraph %d" % (pin, paragraph))
            print(" ".join("%s(%d)" % (w, i) if i % 10 == 0 else w for i, w in enumerate(words, 1)))


def read_packet(raw, out):
    wanted, texts = defaultdict(list), {}
    with (out / "key.tsv").open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            wanted[(row["pin"], int(row["paragraph"]))].append(
                (int(row["item"]), int(row["first_word"]), int(row["last_word"])))
    for pin, number, rest in paragraphs(raw / "forms.tsv"):
        if (pin, number) not in wanted:
            continue
        words = rest.split("\t")
        t, position, _ = tokenise(words, norm(rest).split("\t"))
        hidden = {position[k] for n in find_names(t) for k in range(n["start"], n["end"] + 1)}
        for item, first, last in wanted[(pin, number)]:
            low, high = max(1, first - 30), min(len(words), last + 30)
            texts[item] = " ".join("[N]" if i in hidden else words[i - 1] for i in range(low, high + 1))
    for item in sorted(texts):
        print("\n%d.\n%s" % (item, texts[item]))


# ---------------------------------------------------------------- main

def main():
    parser = argparse.ArgumentParser(description="Census of named journeys")
    parser.add_argument("raw", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--read", action="store_true", help="print the reading packet, names hidden")
    parser.add_argument("--show", metavar="PIN[:PARAGRAPH]", help="print one record or paragraph")
    args = parser.parse_args()
    csv.field_size_limit(10 ** 8)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if args.show:
        return show(args.raw, args.show)
    if args.read:
        return read_packet(args.raw, args.out)

    args.out.mkdir(parents=True, exist_ok=True)
    failures = self_check()
    records, listed_words = load_records(args.raw / "records.csv")
    catalogue, notes = load_catalogue(args.raw / "catalog.csv")
    data = scan(args.raw, records, catalogue)
    events = finish_events(data, catalogue)
    target = describe_target(data["target"], events, catalogue.get(TARGET, {}))

    watch = [e for e in events if is_watch(e["key"])]
    outside = [e for e in watch if e["family"] != TARGET and not e["copy"] and e["nearest"]]
    haydar = [e for e in outside if e["panel"] == "BH" and e["key"] in MAIN]
    strict = [e for e in haydar if e["key"] == "haydar_before_ali" and e["kind"] == "letter"
              and not e["between"]]
    abhar = [e for e in outside if e["panel"] == "BH" and e["key"] in ("ibn_abhar", "recipient_ibn_abhar")]
    roles = REPORTS + ("seen_in_first", "warning_first", "direction_second", "plan_first",
                       "plan_second", "contrary", "report_not_second", "unclear", "other_place")

    def by_role(rows):
        return {r: summarise([e for e in rows if e["role"] == r]) for r in roles
                if any(e["role"] == r for e in rows)}

    reports = [e for e in haydar if e["role"] in REPORTS]
    warnings = [e for e in haydar if e["role"] == "warning_first"]
    if failures:
        outcome = "self_check_failed"
    elif not data["target"]:
        outcome = "target_missing"
    elif not target["instruction_recognised"]:
        outcome = "instruction_not_recognised"
    elif reports:
        outcome = "reports_to_read"
    elif warnings:
        outcome = "warnings_to_read"
    else:
        outcome = "no_candidate_under_these_rules"

    control_rows, controls = paired_controls(events)
    results = {
        "version": VERSION,
        "outcome": outcome,
        "note": "Counts are passages to read, not findings.",
        "self_check_failures": failures,
        "target": target,
        "answers": {
            "completed_movement_elsewhere": summarise(reports),
            "warning_about_first_place_elsewhere": summarise(warnings),
            "earlier_wording_inside_target": target["possible_back_references"],
            "one_journey_strict": one_journey(strict),
            "one_journey_loose": one_journey(haydar)},
        "haydar_by_role": by_role(haydar),
        "haydar_alone_by_role": by_role([e for e in outside if e["panel"] == "BH"
                                         and e["key"] == "haydar_alone"]),
        "ibn_abhar_by_role": by_role(abhar),
        "later_author_by_role": by_role([e for e in outside if e["panel"] == "AB"
                                         and (e["key"] in MAIN or "abhar" in e["key"])]),
        "copies_of_target": sorted({e["family"] for e in watch if e["copy"]}),
        "haydar_places": dict(Counter(e["place"] for e in haydar).most_common()),
        "paired_controls": controls,
        "name_forms_by_panel": {"%s %s" % k: len(v) for k, v in sorted(data["names"].items())
                                if is_watch(k[0])},
        "inputs": {"forms": dict(data["counts"]), "records_csv_words": listed_words,
                   "paragraph_lengths": check_lengths(args.raw / "records.tsv", data["lengths"]),
                   "catalogue": notes}}

    write_tsv(args.out / "census.tsv", CENSUS, [census_row(e) for e in watch])
    timeline = [e for e in watch if e["nearest"] and (e["key"] in MAIN or "abhar" in e["key"])]
    timeline.sort(key=lambda e: (e["lo"] is None, e["lo"] or 0, e["hi"] or 0, e["id"]))
    write_tsv(args.out / "timeline.tsv",
              "date_from date_to date_kind person role action negative place mood speaker panel "
              "pin paragraph id copy_group assumes".split(),
              [[month(e["lo"]), month(e["hi"]), e["date_kind"], e["key"], e["role"], e["action"],
                yes(e["negative"]), e["place"], e["mood"], e["speaker"], e["panel"], e["pin"],
                e["paragraph"], e["id"], e["group"], "+".join(e["assumes"])] for e in timeline])
    write_tsv(args.out / "unread.tsv",
              "pin family panel paragraph person name_words places".split(), data["unread"])
    write_tsv(args.out / "controls.tsv",
              "name place side direction_id date_from date_to later_report earlier_report "
              "partner partner_later_report".split(), control_rows)
    write_tsv(args.out / "persons.tsv",
              "person recipient panel tablets dated earliest latest pins".split(), person_rows(catalogue))
    write_tsv(args.out / "places.tsv",
              "panel place form families city_in_same_paragraph city_families shared_families "
              "examples".split(), place_rows(data))

    useful = [e for e in watch if e["nearest"] and not e["copy"] and e["role"] != "other_place"
              and e["key"] != "haydar_epithet"]
    useful.sort(key=lambda e: (len(e["assumes"]), digest(e["id"])))
    ordinary = [e for e in events if not is_watch(e["key"]) and e["nearest"] and e["panel"] == "BH"
                and e["kind"] == "letter" and e["mood"] in ("direct", "report")]
    ordinary.sort(key=lambda e: digest(e["id"]))
    packet = [("census", e) for e in pick(useful, 30)] + [("control", e) for e in pick(ordinary, 15)]
    packet.sort(key=lambda row: digest("packet|" + row[1]["id"]))
    write_tsv(args.out / "reading.tsv",
              "item who_moves from to_or_at told_or_done who_says_so unclear_words".split(),
              [[k, "", "", "", "", "", ""] for k in range(1, len(packet) + 1)])
    write_tsv(args.out / "key.tsv",
              "item group id pin paragraph first_word last_word".split(),
              [[k, group, e["id"], e["pin"], e["paragraph"], e["first"], e["last"]]
               for k, (group, e) in enumerate(packet, 1)])
    (args.out / "results.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("outcome: " + outcome)


if __name__ == "__main__":
    main()
