#!/usr/bin/env python3
"""Census of sahifa beside other document nouns, with masked reading contexts.

Usage: python3 -B locate.py RAW OUT

Offline, Python 3.9 standard library only. See rubric.md for the question, the
labels and the limits. Labels come from nearby words. They choose what to read
and are not findings about meaning.
"""
import csv
import hashlib
import json
import sys
import unicodedata
from collections import Counter, defaultdict
from math import comb
from pathlib import Path

SEED = "sahifa-1"
KNOWN = {"BH00383"}       # already read by colleagues: calibration only
HELD = {"BB00373"}        # set aside unread in units.md; kept aside here
RESERVED_SPLIT = 4        # families kept for a second reading
NEAR = 6                  # words either side searched for a cue
PARTNER = 12              # furthest distance to a different document noun
WINDOW = 25               # words shown either side of the noun
OPENING = 60              # first words of a record, for opening self-names
SHARED = 6                # shared consecutive words that make one passage
FORMULA = 4               # a run in more families than this is a formula
CAP = 80                  # most sahifa items in one packet
SHORT = 8                 # a paragraph this short may be a heading

# ------------------------------------------------------------ spelling

DAGGER = "ٰ"
TA = "ة"
MAP = str.maketrans({
    "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا",
    "ى": "ي", "ی": "ي", "ې": "ي", "ئ": "ي",
    "ؤ": "و", "ک": "ك", "ڪ": "ك",
    "ة": "ه", "ۀ": "ه", "ہ": "ه", "ۂ": "ه",
    "ۃ": "ه", "ە": "ه", "ھ": "ه",
    "ء": None,
})


def letters(word, dagger=False):
    """Letters and digits only; vowel signs, joiners and punctuation go."""
    out = []
    for ch in unicodedata.normalize("NFKC", word):
        if ch == DAGGER and dagger:
            out.append("ا")
            continue
        kind = unicodedata.category(ch)
        if kind != "Lm" and kind[0] in "LN":
            out.append(ch)
    return "".join(out)


def norm(word, dagger=False):
    return letters(word, dagger).translate(MAP)


def W(text):
    """A word list, normalised the same way as the corpus."""
    return frozenset(norm(w) for w in text.split())


AL = norm("ال")
HEADS = tuple(norm(x) for x in ("و", "ف", "ب", "ل", "وب", "ول", "فب", "فل"))
AND = tuple(norm(x) for x in ("و", "ف"))


def peel(word, table, heads=HEADS):
    """The listed word, allowing an attached conjunction or preposition."""
    if word in table:
        return word
    for head in heads:
        rest = word[len(head):]
        if word.startswith(head) and len(rest) >= 3 and rest in table:
            return rest
    return None


# ------------------------------------------------------------ document nouns

# name: gender, singular, stem before a pronoun, duals, plurals
NOUNS = {
    "sahifa": ("f", "صحيفة", "صحيفت", "صحيفتين صحيفتان", "صحائف صحف"),
    "risala": ("f", "رسالة", "رسالت", "رسالتين رسالتان", "رسائل"),
    "sura": ("f", "سورة", "سورت", "سورتين سورتان", "سور"),
    "khutba": ("f", "خطبة", "خطبت", "خطبتين خطبتان", "خطب"),
    "waraqa": ("f", "ورقة", "ورقت", "ورقتين ورقتان", "اوراق ورقات"),
    "kitab": ("m", "كتاب", "كتاب", "كتابين كتابان", "كتب"),
    "lawh": ("m", "لوح", "لوح", "لوحين لوحان", "الواح"),
    "tawqi": ("m", "توقيع", "توقيع", "توقيعين توقيعان", "توقيعات تواقيع"),
    "mushaf": ("m", "مصحف", "مصحف", "مصحفين مصحفان", "مصاحف"),
    "nama": ("n", "نامه", "", "", ""),
}
GENDER = {name: row[0] for name, row in NOUNS.items()}
# Unvowelled look-alikes: kutub / kataba, suwar / sur, khutab / khatb.
UNSURE_BARE = W("كتب")          # unsafe unless it has the article
UNSURE_ALWAYS = W("سور خطب")    # unsafe either way
LEADS = tuple((norm(x), art) for x, art in (
    ("", False), ("ال", True), ("ب", False), ("بال", True),
    ("ل", False), ("لل", True), ("ك", False), ("كال", True)))
PRONOUNS = tuple(norm(x) for x in ("ي", "ك", "ه", "نا", "كم", "هم"))
HER = norm("ها")
THIS_FA = norm("این")
TWO_FA = norm("دو")


def build_forms():
    """Every accepted spelling: (noun, number, head, article, tail, fused, unsure)."""
    table, clashes = {}, []

    def add(form, value):
        if form not in table:
            table[form] = value
        elif table[form][:2] != value[:2]:
            clashes.append([value[0], value[1], table[form][0], table[form][1]])

    for name, (gender, one, stem, two, many) in NOUNS.items():
        one = norm(one)
        bare = [(one, "sg"), (one + HER, "pl")]
        if gender == "m":
            bare.append((one + norm("ا"), "sg"))
        else:
            bare.extend((one + norm(t), "sg") for t in ("ای", "یی", "ی"))
        bare.extend((norm(w), "dual") for w in two.split())
        bare.extend((norm(w), "pl") for w in many.split())
        for form, number in bare:
            for conj in ("",) + AND:
                for lead, article in LEADS:
                    unsure = form in UNSURE_ALWAYS or (form in UNSURE_BARE and not article)
                    add(conj + lead + form,
                        (name, number, conj + lead, article, "", "", unsure))
            if number == "dual" or form in UNSURE_ALWAYS or form in UNSURE_BARE:
                continue
            for conj in ("", AND[0]):
                add(conj + THIS_FA + form, (name, number, conj, False, "", "this", False))
                if number == "sg":
                    add(conj + TWO_FA + form, (name, number, conj, False, "", "two", False))
        if stem:
            tails = PRONOUNS + ((HER,) if gender == "f" else ())
            for conj in ("",) + AND:
                for lead, article in LEADS:
                    if article:
                        continue
                    for tail in tails:
                        add(conj + lead + norm(stem) + tail,
                            (name, "sg", conj + lead, False, tail, "", False))
    return table, clashes


FORMS, CLASHES = build_forms()
CACHE = {}


def look(word):
    """Normalised word and its document-noun reading, if any."""
    hit = CACHE.get(word)
    if hit is None:
        plain = norm(word)
        noun = FORMS.get(norm(word, True)) if DAGGER in word else None
        if noun is None:
            noun = FORMS.get(plain)
        # kitaba "writing" and lawha "panel" end in ta marbuta, not "his"
        if noun and noun[4] == norm("ه") and letters(word).endswith(TA):
            noun = None
        hit = CACHE[word] = (plain, noun)
    return hit


# ------------------------------------------------------------ cue words

CARD = {}
for value, text in {
        2: "دو ایندو آندو", 3: "ثلاثة ثلاث ثلثة ثلث سه", 4: "اربعة اربع چهار",
        5: "خمسة خمس پنج", 6: "ستة ست شش", 7: "سبعة سبع هفت",
        8: "ثمانية ثماني ثمان هشت", 9: "تسعة تسع", 10: "عشرة عشر ده",
        11: "یازده", 12: "دوازده", 13: "سیزده", 14: "چهارده", 15: "پانزده",
        16: "شانزده", 17: "هفده", 18: "هجده هیجده", 19: "نوزده",
        20: "عشرون عشرين بیست", 40: "اربعون اربعين چهل"}.items():
    for item in text.split():
        CARD[norm(item)] = value
TEEN = {}
for value, text in {
        1: "احد احدى", 2: "اثنا اثني اثنتا اثنتي", 3: "ثلاثة ثلاث ثلثة ثلث",
        4: "اربعة اربع", 5: "خمسة خمس", 6: "ستة ست", 7: "سبعة سبع",
        8: "ثمانية ثماني ثمان", 9: "تسعة تسع"}.items():
    for item in text.split():
        TEEN[norm(item)] = value
TEN = W("عشر عشرة")

ORDINALS = W("اول اولى ثاني ثانية ثالث ثالثة رابع رابعة خامس خامسة سادس سادسة "
             "سابع سابعة ثامن ثامنة تاسع تاسعة عاشر عاشرة حادي حادية "
             "دوم دویم سوم سیم چهارم پنجم ششم هفتم هشتم نهم دهم یازدهم دوازدهم نوزدهم")
FIRST_F = norm("اولى")
OTHER = W("اخرى آخر دیگر دیکر دیگری")

THIS_M = W("هذا ذلك هذين هذان")
THIS_F = W("هذه تلك هاتين هاتان")
THIS_AR = THIS_M | THIS_F
THIS_PERSIAN = W("این همین همان بدین درین ازین دراین ازاین")
THAT_PERSIAN = W("آن بآن وآن درآن ازآن")
AFTER_NOUN = W("هذا هذه")
SELF = W("هذا هذه این همین بدین درین ازین دراین ازاین")   # "this", not "that"
THAT = norm("ذلك")

WROTE = W("كتبت كتبنا انشأت انشأنا صنفت صنفنا رتبت رتبنا حررت حررنا "
          "سميت سمينا شرحت شرحنا")
GIVEN = W("لك له اليك اليه لكم")

SINGLE = {
    "naming": W("سميت سمينا سميتها سميته سميناها سميناه المسماة مسماة المسمى "
                "موسوم موسومة نامیدم نامیده نامیدیم نامیدند"),
    "comment": W("شرح شرحا الشرح تفسير تفسيرا التفسير ترجمة الترجمة تتمة ملحق "
                 "ملحقة منضم منضمة ضميمة مقدمة المقدمة دیباچه"),
    "alike": W("بمنزلة منوال بمثابة"),
    "differ": W("تفاوت مغاير مغايرة بخلاف برخلاف الفرق"),
    "compose": W("كتبت كتبنا كتبتها كتبته كتبناها كتبناه انشأت انشأنا انشأتها "
                 "انشأته صنفت صنفنا رتبت رتبنا رتبتها رتبته حررت حررنا مشتمل "
                 "مشتملة مشتملا تشتمل يشتمل نوشته نوشتم نوشتیم تأليف"),
    "same": W("بعينها بعينه یکیست یکی‌است"),
    "volume": W("یکجلد مجلد مجلدين مجلدات"),
}
OPENED = W("شرح شرحا")
BREAST = W("صدر الصدر صدره صدرك صدري صدورهم الصدور صدور الله")
ONE_FA = norm("یکی")
IS = W("است بوده بود هستند میباشد باشد میباشند")
ONE_AFTER = W("واحد واحدة واحدا الواحد الواحدة")
PART = W("ابواب باب بابا فصول فصل فصلا اجزاء جزء جزو اقسام")
SKIN = norm("جلد")
A_FA = norm("یک")
FROM_FA = norm("از")
BEFORE_AFTER = W("قبل بعد")
BEFORE_AFTER_FA = W("پیش پس")
NOW_THEN = W("و اما")
RATHER = W("بل بلکه")

CALLS = W("يا ايها ايتها ياايها")
OH = norm("ای")
DIVINE = W("الله الهي الهية الالهي الالهية رباني ربانية سماوي سماوية السماوي "
           "السماوية السماء ابراهيم موسى داود عيسى نوح آدم شيث ادريس الانبياء "
           "النبيين المرسلين الاولين مطهرة مكرمة المطهرة المكرمة ربك ربكم ربي "
           "ربه ربهم المنزلة منزلة مقدسة المقدسة")
FORMER = W("الاولى اولى القبل قبل الاوائل السابقة سابقه")
FOUR = W("الاربعة الاربع")
SCRIPTURE = W("التوراة توراة تورات التورات الانجيل انجيل الزبور زبور الزبر زبر "
              "الفرقان فرقان القرآن قرآن")
JUDGED = norm("احكمت")
DETAILED = norm("فصلت")
ITS_VERSES = norm("آياته")
NOT_AR = norm("لا")
DOUBT = norm("ريب")
FIGURE = W("المحفوظ محفوظ مبين المبين مسطور المسطور مكنون المكنون الوجود وجود "
           "الامكان امكان القلب قلب القلوب قلوب الاعمال اعمال الكون الاكوان "
           "الابداع الانشاء دل عالم العالم روزگار ایام")
PEOPLE_OF = W("اهل ام وام")
YA_HA = norm("ية")
NOT_TITLE = set(W("الهية سماوية ثانية ثمانية عالية باقية فانية جارية ماضية وافية "
                  "كافية شافية سامية تالية آتية وعليه فعليه واليه فاليه ولديه"))
NOT_TITLE |= {AL + w for w in NOT_TITLE}

WITH_OTHER = {"same", "alike", "differ", "comment", "volume", "order", "rather", "naming"}
WITHIN_PAIR = {"same", "alike", "differ", "comment", "volume", "order"}
COMPOSITION = {"parts", "compose", "naming"}

CORE = ("counted_classes", "defined_against", "titled_against")
SECOND = ("paired", "composed")
READING = CORE + SECOND
REST = ("pointed", "titled", "plain", "plural_general", "scripture",
        "fixed_phrase", "vocative")
LABELS = READING + REST


# ------------------------------------------------------------ describing a noun

def numeral_ending(n, j):
    """(value, first word) for a number word that ends at j, else (0, j + 1)."""
    word = peel(n[j], CARD, AND) if j >= 0 else None
    if not word:
        return 0, j + 1
    if word in TEN and j > 0:
        unit = peel(n[j - 1], TEEN, AND)
        if unit:
            return 10 + TEEN[unit], j - 1
    return CARD[word], j


def demonstrative(n, words, j, article, name, number):
    """This or that at j, or an empty string."""
    if j < 0:
        return ""
    found = peel(n[j], THIS_AR)
    if found:
        fits = found in (THIS_M if GENDER[name] == "m" and number != "pl" else THIS_F)
        return found if article or fits else ""
    if article:
        return ""
    written = letters(words[j])
    if n[j] in THAT_PERSIAN and "آ" in written:
        return norm("آن")
    found = peel(n[j], THIS_PERSIAN)
    if found and "أ" not in written:      # not the Arabic "where?"
        return found
    return ""


def describe(k, n, words, p, lang):
    """What the words right beside the noun say about it."""
    name, number, head, article, tail, fused, _ = p[k]

    def at(j):
        return n[j] if 0 <= j < len(n) else ""

    f = {"noun": name, "number": number, "dem": "", "count": 0, "ordinal": False,
         "another": False, "wrote": False, "title": "", "kind": "", "start": k}
    if number == "dual" or fused == "two":
        f["count"] = 2
    elif head == "" and not fused:
        value, first = numeral_ending(n, k - 1)
        if value:
            f["count"], f["start"] = value, first
    if article and number == "pl" and at(k + 1)[:2] == AL and at(k + 1)[2:] in CARD:
        f["count"] = CARD[at(k + 1)[2:]]

    free = not fused and head in ("", AL)
    if fused == "this":
        f["dem"] = THIS_FA
    elif free:
        f["dem"] = demonstrative(n, words, f["start"] - 1, article, name, number)
        if f["dem"]:
            f["start"] -= 1
    if not f["dem"] and tail and at(k + 1) in AFTER_NOUN:
        f["dem"] = at(k + 1)

    spots = [k + 1]
    if article and at(k + 1)[:2] == AL:
        spots.append(k + 2)
    for j in spots:
        word = at(j)
        if article:
            if word[:2] != AL:
                continue
            word = word[2:]
        if number == "sg" and not tail and word in ORDINALS:
            # "uli" + article is "possessors of", not "first"
            if not (word == FIRST_F and not article and at(j + 1)[:2] == AL):
                f["ordinal"] = True
        if word in OTHER and tail in ("", PRONOUNS[0]):
            f["another"] = True

    if free:
        j = f["start"] - 1
        if peel(at(j), WROTE) or (at(j) in GIVEN and peel(at(j - 1), WROTE)):
            f["wrote"] = True

    after, second = at(k + 1), at(k + 2)
    if (number == "sg" and not tail and GENDER[name] == "f" and after.endswith(YA_HA)
            and after not in NOT_TITLE and article == (after[:2] == AL)
            and len(after) >= (7 if article else 5)):
        f["title"] = after

    before = at(f["start"] - 1)
    if before in CALLS or (lang == "fa" and before == OH):
        f["kind"] = "vocative"
    elif (after in DIVINE
          or (number == "pl" and after in FORMER)
          or (name == "kitab" and number == "pl" and article and after in FOUR)
          or JUDGED in (after, second)
          or (after == DETAILED and second == ITS_VERSES)
          or (f["dem"] == THAT and after == NOT_AR and second == DOUBT)
          or (not f["dem"] and any(peel(at(j), SCRIPTURE)
                                   for j in (k - 2, k - 1, k + 1, k + 2)))):
        f["kind"] = "scripture"
    elif not f["dem"] and (after in FIGURE or (article and peel(before, PEOPLE_OF))):
        f["kind"] = "fixed_phrase"
    return f


def cues(n, p, f, k, other):
    """Relation and composition cues near the noun, or between it and another."""
    low, high = f["start"] - NEAR, k + NEAR
    if other is not None:
        low, high = min(low, other), max(high, other)
    low, high = max(low, 0), min(high, len(n) - 1)
    found = set()
    for j in range(low, high + 1):
        word = n[j]
        nxt = n[j + 1] if j + 1 < len(n) else ""
        for name, table in SINGLE.items():
            hit = peel(word, table)
            if hit and not (hit in OPENED and nxt in BREAST):
                found.add(name)
        if word == ONE_FA and nxt in IS:
            found.add("same")
        if word in ONE_AFTER and j > 0 and p[j - 1]:
            found.add("same")
        if word in PART and (numeral_ending(n, j - 1)[0] or nxt in CARD):
            found.add("parts")
        if word == SKIN and j > 0 and (n[j - 1] == A_FA or numeral_ending(n, j - 1)[0]):
            found.add("volume")
    j = f["start"] - 1
    if j >= 1 and n[j] == FROM_FA:
        if n[j - 1] in BEFORE_AFTER or n[j - 1] in BEFORE_AFTER_FA:
            found.add("order")
    elif j >= 0 and n[j] in BEFORE_AFTER and not (j > 0 and n[j - 1] in NOW_THEN):
        found.add("order")
    if other is not None and abs(other - k) <= 8:
        if any(n[j] in RATHER for j in range(min(k, other) + 1, max(k, other))):
            found.add("rather")
    return found


def classify(k, n, p, info):
    """(label, index of the other document noun or None, cues)."""
    f = info[k]
    if f["kind"]:
        return f["kind"], None, set()
    mates = sorted((abs(j - k), j) for j, g in info.items()
                   if g["noun"] != f["noun"] and not g["kind"] and abs(j - k) <= PARTNER)
    other = mates[0][1] if mates else None
    close = cues(n, p, f, k, None)
    wide = cues(n, p, f, k, other) if other is not None else close
    if f["count"] >= 2:
        for _, j in mates:
            if info[j]["count"] >= 2:
                return "counted_classes", j, wide
    pair = f["count"] >= 2 or f["ordinal"] or f["another"]
    if f["dem"] or f["wrote"] or pair:
        if other is not None and wide & WITH_OTHER:
            return "defined_against", other, wide
        if pair and close & WITHIN_PAIR:
            return "defined_against", None, close
        if pair:
            return "paired", other, wide
        if f["wrote"] or close & COMPOSITION:
            return "composed", other, close
        return "pointed", other, close
    if f["title"]:
        if other is not None and wide & WITH_OTHER:
            return "titled_against", other, wide
        return "titled", other, close
    return ("plural_general" if f["number"] == "pl" else "plain"), other, close


def study(words, lang, dropped=None):
    """Read one paragraph. None if it holds no document noun."""
    cells = [look(w) for w in words]
    if not any(c[1] for c in cells):
        return None
    n = [c[0] for c in cells]
    p = [None] * len(cells)
    for j, (_, noun) in enumerate(cells):
        if noun is None:
            continue
        if noun[6] and not (noun[2] == "" and numeral_ending(n, j - 1)[0]):
            if dropped is not None:
                dropped[noun[0]] += 1
            continue
        p[j] = noun
    info = {k: describe(k, n, words, p, lang) for k in range(len(p)) if p[k]}
    found = []
    for k in info:
        label, other, seen = classify(k, n, p, info)
        found.append((k, info[k], label, other, sorted(seen)))
    return n, p, found


# ------------------------------------------------------------ self-check

# Short sentences written for this check, not quoted from either author. A few use
# stock phrases that also occur in the Qur'an, such as "the former scriptures".
CHECKS = (
    ("ar", "sahifa", "هذه الصحيفة شرح لذلك الكتاب", "defined_against"),
    ("ar", "sahifa", "الصحف الاولى", "scripture"),
    ("ar", "sahifa", "كتبت اربعة كتب وعشر صحائف", "counted_classes"),
    ("fa", "risala", "آن دو رساله یکی است", "defined_against"),
    ("fa", "sahifa", "نه کتاب بلکه این صحیفه", "defined_against"),
    ("fa", "sahifa", "بعد از این صحیفه لوح دیگر نوشته شد", "defined_against"),
    ("ar", "sahifa", "صحيفتي هذه وذلك الكتاب واحد", "defined_against"),
    ("fa", "sahifa", "صحیفه ثانیه در هفت باب است", "paired"),
    ("ar", "risala", "وقد جعلت هذه الرسالة على خمسة ابواب", "composed"),
    ("ar", "sahifa", "هٰذِهِ الصَّحِيفَةُ", "pointed"),
    ("ar", "kitab", "هذا كتاب من لدنا", "pointed"),
    ("ar", "lawh", "وشرح صدره بهذا اللوح والكتاب", "pointed"),
    ("fa", "kitab", "اینکتاب مختصر است", "pointed"),
    ("ar", "sahifa", "الصحيفة البحرية مختصرة", "titled"),
    ("ar", "kitab", "أين كتاب العلم", "plain"),
    ("ar", "kitab", "هذا كتاب الله", "scripture"),
    ("ar", "kitab", "يا اهل الكتاب", "fixed_phrase"),
    ("ar", "waraqa", "ايتها الورقة اسمعي", "vocative"),
    ("ar", "kitab", "كتابة الحروف", None),
    ("ar", "kitab", "ثم كتب اليه", None),
)


def self_check():
    failed = []
    for number, (lang, noun, sentence, wanted) in enumerate(CHECKS, 1):
        result = study(sentence.split(), lang)
        got = None
        if result:
            for _, f, label, _, _ in result[2]:
                if f["noun"] == noun:
                    got = label
                    break
        if got != wanted:
            failed.append({"sentence": number, "wanted": wanted, "got": got})
    return {"sentences": len(CHECKS), "failed": failed, "spelling_clashes": CLASHES}


# ------------------------------------------------------------ input

def load_records(path):
    out = {}
    with open(path, encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            pin = (row.get("pin") or "").strip()
            if pin:
                out[pin] = ((row.get("family") or pin).strip(), (row.get("panel") or "").strip(),
                            (row.get("lang") or "-").strip(), int(row.get("split") or 0))
    return out


def paragraphs(path, tally):
    with open(path, encoding="utf-8-sig") as handle:
        for line in handle:
            cells = line.rstrip("\r\n").split("\t")
            while cells and not cells[-1].strip():
                cells.pop()
            if len(cells) < 3:
                continue
            try:
                number = int(cells[1])
            except ValueError:
                tally["unreadable_rows"] += 1
                continue
            yield cells[0].strip(), number, cells[2:]


def cross_check(raw, records, held, totals, seen):
    """Compare the census with the separately normalised copy of the corpus."""
    index, table = raw / "forms-index.tsv", raw / "records.tsv"
    if not (index.exists() and table.exists()):
        return {"status": "not_available"}
    wanted = set()
    with open(index, encoding="utf-8-sig") as handle:
        for line in handle:
            cells = line.rstrip("\r\n").split("\t")
            if len(cells) >= 3:
                noun = FORMS.get(norm(cells[2]))
                if noun and noun[0] == "sahifa":
                    wanted.add(cells[0].strip())
    out = Counter()
    with open(table, encoding="utf-8-sig") as handle:
        for line in handle:
            cells = line.split()
            if not cells:
                continue
            try:
                pin, count = cells[0], int(cells[4])
                total = int(cells[4 + count]) if count else 0
            except (IndexError, ValueError):
                out["unparsed_records"] += 1
                continue
            if pin not in records or records[pin][0] in held:
                out["records_not_compared"] += 1
                continue
            ids = cells[5 + count:]
            if len(ids) == total + 1 and ids[0] == str(total):
                ids = ids[1:]
            if len(ids) != total:
                out["unparsed_records"] += 1
                continue
            here = sum(1 for i in ids if i in wanted)
            out["records_compared"] += 1
            out["sahifa_in_index_copy"] += here
            out["sahifa_in_written_copy"] += seen.get(pin, 0)
            out["records_with_different_length"] += total != totals.get(pin, 0)
            out["records_with_different_sahifa_count"] += here != seen.get(pin, 0)
    result = {"status": "compared"}
    result.update(sorted(out.items()))
    return result


# ------------------------------------------------------------ passages and packets

def order_key(tag, h):
    text = "|".join((SEED, tag, h["pin"], str(h["par"]), str(h["word"]), h["noun"]))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def group_passages(hits):
    """Hits on one noun that share a run of words count as one passage."""
    parent = list(range(len(hits)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    owners = defaultdict(list)
    for i, h in enumerate(hits):
        run = h["near"]
        for a in range(len(run) - SHARED + 1):
            owners[(h["noun"],) + run[a:a + SHARED]].append(i)
    for members in owners.values():
        if len({hits[i]["family"] for i in members}) > FORMULA:
            continue
        for i in members[1:]:
            a, b = find(members[0]), find(i)
            if a != b:
                parent[max(a, b)] = min(a, b)
    groups = defaultdict(list)
    for i, h in enumerate(hits):
        groups[find(i)].append(h)
    for number, root in enumerate(sorted(groups), 1):
        known = any(h["known"] == "family" for h in groups[root])
        for h in groups[root]:
            h["passage"] = "P%05d" % number
            if known and h["known"] == "no":
                h["known"] = "parallel"
    return [groups[root] for root in sorted(groups)]


def masked(words, p, low, high, k):
    names, out = {p[k][0]: "A"}, []
    for j in range(low, high):
        noun = p[j]
        if not noun:
            out.append(words[j])
            continue
        name, number, head, _, tail, fused, _ = noun
        if name not in names:
            names[name] = "ABCDEFGHIJ"[len(names)]
        mark = names[name] + ("*" if j == k else "")
        mark += {"sg": "", "dual": ":2", "pl": ":+"}[number]
        lead = {"": "", "this": "این ", "two": "دو "}[fused]
        out.append(head + lead + "⟦" + mark + "⟧" + tail)
    return ("… " if low else "") + " ".join(out) + (" …" if high < len(words) else "")


def side(h):
    """Arabic agreement shows gender, so Arabic items are matched on it."""
    return "fa" if h["lang"] == "fa" else "ar-" + GENDER[h["noun"]]


def level(h):
    return 0 if h["label"] in CORE else 1


def build_packet(pool, prefix):
    ours = sorted((h for h in pool if h["noun"] == "sahifa"),
                  key=lambda h: (level(h), order_key("pick", h)))
    left_out = max(0, len(ours) - CAP)
    ours = ours[:CAP]
    places = {(h["pin"], h["par"]) for h in ours}
    others = sorted((h for h in pool if h["noun"] != "sahifa" and not h["beside_sahifa"]
                     and (h["pin"], h["par"]) not in places),
                    key=lambda h: order_key("pick", h))
    tests = (
        lambda a, b: a["panel"] == b["panel"] and a["label"] == b["label"],
        lambda a, b: a["label"] == b["label"],
        lambda a, b: level(a) == level(b),
    )
    used, items, closeness = set(), [], Counter()
    for pair, h in enumerate(ours, 1):
        choice = None
        for step, test in enumerate(tests, 1):
            for i, other in enumerate(others):
                if i not in used and side(h) == side(other) and test(h, other):
                    choice = (i, step)
                    break
            if choice:
                break
        if choice:
            used.add(choice[0])
            closeness["match_%d" % choice[1]] += 1
            items.append((h, choice[1], pair))
            items.append((others[choice[0]], choice[1], pair))
        else:
            closeness["unmatched"] += 1
            items.append((h, 0, pair))
    items.sort(key=lambda row: order_key("show", row[0]))
    contexts, key = [], []
    for number, (h, step, pair) in enumerate(items, 1):
        item = "%s%03d" % (prefix, number)
        contexts.append((item, h["lang"], h["masked"]))
        key.append((item, pair, h["noun"], h["label"], step, h["panel"], h["pin"], h["family"],
                    h["split"], h["par"], h["word"], h["partner"] or "-",
                    h["partner_word"] or "-", ",".join(h["cues"]) or "-", h["passage"],
                    "yes" if h["short"] else "no", h["text"]))
    scored = 2 * sum(v for name, v in closeness.items() if name != "unmatched")
    summary = {"items": len(items), "sahifa_items": len(ours), "sahifa_left_out": left_out,
               "matching": dict(sorted(closeness.items())), "items_scored_for_guess": scored,
               "least_correct_for_5_percent": pass_mark(scored)}
    return contexts, key, summary


# ------------------------------------------------------------ small statistics

def pass_mark(n):
    """Smallest score that fair guessing reaches at most 5% of the time."""
    tail, mark = 0, None
    for c in range(n, -1, -1):
        tail += comb(n, c)
        if tail * 20 > 2 ** n:
            break
        mark = c
    return mark


def exact_p(a, b):
    """Two-sided exact test on families where the two nouns disagree."""
    n = a + b
    if n == 0:
        return None
    low = sum(comb(n, i) for i in range(min(a, b) + 1))
    return round(min(1.0, 2 * low / 2 ** n), 4)


def write_tsv(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\t".join(header) + "\n")
        for row in rows:
            handle.write("\t".join(str(x) for x in row) + "\n")


# ------------------------------------------------------------ main

def main():
    if len(sys.argv) != 3:
        sys.exit("usage: python3 -B locate.py RAW OUT")
    raw, out = Path(sys.argv[1]), Path(sys.argv[2])
    private = out / "private"
    private.mkdir(parents=True, exist_ok=True)

    checks = self_check()
    records = load_records(raw / "records.csv")
    known = {records[pin][0] for pin in KNOWN if pin in records} | KNOWN
    held = {records[pin][0] for pin in HELD if pin in records} | HELD

    tally, dropped = Counter(), Counter()
    totals, sahifa_seen = Counter(), Counter()
    census, census_families = defaultdict(Counter), defaultdict(set)
    spellings, titles, title_families = Counter(), Counter(), defaultdict(set)
    naming = defaultdict(set)
    draws = defaultdict(dict)
    rows, reading = [], []
    unlisted = set()

    for pin, par, words in paragraphs(raw / "forms.tsv", tally):
        if pin not in records:
            unlisted.add(pin)
            continue
        family, panel, lang, split = records[pin]
        if family in held:
            tally["paragraphs_held_back"] += 1
            continue
        tally["paragraphs"] += 1
        tally["words"] += len(words)
        offset = totals[pin]
        totals[pin] += len(words)
        result = study(words, lang, dropped)
        if result is None:
            continue
        n, p, found = result
        for k, f, label, other, seen in found:
            noun = f["noun"]
            cell = census[(noun, panel, lang)]
            cell["tokens"] += 1
            if noun == "sahifa":
                sahifa_seen[pin] += 1
                spellings[(panel, n[k])] += 1
            is_known = family in known
            h = {"noun": noun, "label": label, "pin": pin, "family": family, "panel": panel,
                 "lang": lang, "split": split, "par": par, "word": k + 1,
                 "place": offset + k + 1, "number": f["number"], "count": f["count"],
                 "ordinal": f["ordinal"], "another": f["another"], "cues": seen,
                 "partner": p[other][0] if other is not None else "",
                 "partner_word": other + 1 if other is not None else 0,
                 "short": len(words) <= SHORT, "passage": "-",
                 "known": "family" if is_known else "no"}
            if is_known:
                cell["known_family"] += 1
            else:
                specific = not f["kind"] and bool(
                    f["dem"] or f["wrote"] or f["count"] >= 2 or f["ordinal"] or f["another"])
                census_families[(noun, panel, lang)].add(family)
                cell[f["number"]] += 1
                cell[label] += 1
                itself = (f["dem"] in SELF and f["number"] == "sg" and not f["count"]
                          and not f["kind"])
                if itself:
                    cell["this"] += 1
                    naming[("anywhere", panel, noun)].add(family)
                    if h["place"] <= OPENING:
                        cell["this_at_opening"] += 1
                        naming[("opening", panel, noun)].add(family)
                if f["title"] and not f["kind"]:
                    titles[(noun, panel, f["title"])] += 1
                    title_families[(noun, panel, f["title"])].add(family)
                if f["number"] == "sg":
                    mine = (order_key("draw", h), specific)
                    current = draws[(panel, family)].get(noun)
                    if current is None or mine < current:
                        draws[(panel, family)][noun] = mine
            if label in READING:
                low, high = max(0, k - WINDOW), min(len(words), k + WINDOW + 1)
                h["masked"] = masked(words, p, low, high, k)
                h["text"] = " ".join(words[low:high])
                h["near"] = tuple(w for w in n[max(0, k - 12):k + 13] if w)
                h["beside_sahifa"] = any(p[j] and p[j][0] == "sahifa"
                                         for j in range(low, high))
                reading.append(h)
            if label in READING or noun == "sahifa":
                rows.append(h)

    groups = group_passages(reading)

    # Passages by noun, author and label, without the known notice or its parallels.
    counts = defaultdict(lambda: (set(), set()))
    hit_counts = Counter()
    for h in reading:
        if h["known"] == "no":
            cell = (h["noun"], h["panel"], h["label"])
            hit_counts[cell] += 1
            counts[cell][0].add(h["family"])
            counts[cell][1].add(h["passage"])
    panels = ("BB", "BH", "AB")
    write_tsv(out / "passages.tsv", ("noun", "panel", "label", "hits", "families", "passages"),
              [(noun, panel, label, hit_counts[(noun, panel, label)],
                len(counts[(noun, panel, label)][0]), len(counts[(noun, panel, label)][1]))
               for noun in NOUNS for panel in panels for label in READING
               if hit_counts[(noun, panel, label)]])

    features = ("sg", "dual", "pl", "this", "this_at_opening") + LABELS
    write_tsv(out / "census.tsv",
              ("noun", "panel", "lang", "tokens", "known_family", "families") + features,
              [(noun, panel, lang, cell["tokens"], cell["known_family"],
                len(census_families[(noun, panel, lang)])) + tuple(cell[x] for x in features)
               for (noun, panel, lang), cell in sorted(census.items())])
    write_tsv(out / "sahifa_forms.tsv", ("panel", "normalised_form", "tokens"),
              [(panel, form, c) for (panel, form), c in
               sorted(spellings.items(), key=lambda x: (x[0][0], -x[1], x[0][1]))])
    write_tsv(out / "coordinates.tsv",
              ("noun", "label", "pin", "family", "panel", "lang", "split", "paragraph", "word",
               "place_in_record", "number", "count", "ordinal", "another", "other_noun",
               "other_word", "cues", "passage", "known", "short_paragraph"),
              [(h["noun"], h["label"], h["pin"], h["family"], h["panel"], h["lang"], h["split"],
                h["par"], h["word"], h["place"], h["number"], h["count"], int(h["ordinal"]),
                int(h["another"]), h["partner"] or "-", h["partner_word"] or "-",
                ",".join(h["cues"]) or "-", h["passage"], h["known"], int(h["short"]))
               for h in rows])
    write_tsv(private / "titles.tsv", ("noun", "panel", "following_word", "hits", "families"),
              [key + (c, len(title_families[key])) for key, c in
               sorted(titles.items(), key=lambda x: (x[0][0], x[0][1], -x[1], x[0][2]))])

    # Texts that say "this sahifa", and what else they say "this" of.
    together, co_rows = [], []
    for scope in ("opening", "anywhere"):
        for panel in ("BB", "BH"):
            mine = naming[(scope, panel, "sahifa")]
            for noun in NOUNS:
                if noun == "sahifa":
                    continue
                theirs = naming[(scope, panel, noun)]
                together.append({"scope": scope, "panel": panel, "other": noun,
                                 "sahifa_only": len(mine - theirs), "both": len(mine & theirs),
                                 "other_only": len(theirs - mine)})
            for family in sorted(mine):
                co_rows.append((scope, panel, family, ",".join(
                    noun for noun in NOUNS
                    if noun != "sahifa" and family in naming[(scope, panel, noun)]) or "-"))
    write_tsv(out / "self_names.tsv", ("scope", "panel", "family", "other_self_names"), co_rows)

    # One singular use of each noun per family, drawn by hash, so chances are equal.
    draw_results = []
    for panel in ("BB", "BH"):
        for noun in NOUNS:
            if noun == "sahifa":
                continue
            cell = Counter()
            for (where, _), drawn in draws.items():
                if where == panel and "sahifa" in drawn and noun in drawn:
                    cell[(drawn["sahifa"][1], drawn[noun][1])] += 1
            a, b = cell[(True, False)], cell[(False, True)]
            draw_results.append({
                "panel": panel, "other": noun, "primary": noun == "risala",
                "families_with_both_nouns": sum(cell.values()), "both_specific": cell[(True, True)],
                "only_sahifa_specific": a, "only_other_specific": b,
                "neither": cell[(False, False)], "exact_p_unadjusted": exact_p(a, b)})

    # One representative per passage. A passage is reserved only if all of it is.
    main_pool, later_pool = [], []
    for group in groups:
        if group[0]["known"] != "no":
            continue
        usable = [h for h in group if h["panel"] in ("BB", "BH")]
        if not usable:
            continue
        chosen = min(usable, key=lambda h: (level(h), order_key("rep", h)))
        reserved = all(h["split"] == RESERVED_SPLIT for h in group)
        (later_pool if reserved else main_pool).append(chosen)
    packets = {}
    key_header = ("item", "pair", "noun", "label", "match", "panel", "pin", "family", "split",
                  "paragraph", "word", "other_noun", "other_word", "cues", "passage",
                  "short_paragraph", "text")
    for title, pool, prefix, stem in (("first", main_pool, "R", ""),
                                      ("reserved", later_pool, "V", "reserved_")):
        contexts, key, packets[title] = build_packet(pool, prefix)
        write_tsv(private / (stem + "contexts.tsv"), ("item", "language", "text"), contexts)
        write_tsv(private / (stem + "key.tsv"), key_header, key)

    # The known notice must be recovered, or an empty result says little.
    notice = [h for h in rows if h["pin"] in KNOWN and h["noun"] == "sahifa"]
    good = [h for h in notice if h["label"] in CORE]
    if not any(pin in totals for pin in KNOWN):
        calibration = "record_absent"
    elif any(h["par"] == 6 for h in good):
        calibration = "recovered"
    elif good:
        calibration = "recovered_in_another_paragraph"
    else:
        calibration = "missed"

    ours = {label: {panel: len(counts[("sahifa", panel, label)][1]) for panel in panels}
            for label in READING}
    core = sum(ours[label][panel] for label in CORE for panel in ("BB", "BH"))
    second = sum(ours[label][panel] for label in SECOND for panel in ("BB", "BH"))
    if checks["failed"]:
        outcome = "self_check_failed"
    elif not calibration.startswith("recovered"):
        outcome = "not_calibrated"
    elif core:
        outcome = "candidates_need_reading"
    elif second:
        outcome = "only_numbered_or_composed_contexts"
    else:
        outcome = "no_candidate_under_these_rules"

    results = {
        "outcome": outcome,
        "note": "Counts of labels made from nearby words. Nothing here has been read.",
        "self_check": checks,
        "calibration": {"status": calibration, "hits": [
            {"pin": h["pin"], "paragraph": h["par"], "word": h["word"], "label": h["label"],
             "cues": h["cues"]} for h in notice]},
        "input": {"records_listed": len(records), "records_with_text": len(totals),
                  "pins_not_listed": len(unlisted), "paragraphs": tally["paragraphs"],
                  "words": tally["words"], "unreadable_rows": tally["unreadable_rows"],
                  "paragraphs_held_back": tally["paragraphs_held_back"],
                  "ambiguous_spellings_left_out": dict(sorted(dropped.items()))},
        "cross_check": cross_check(raw, records, held, totals, sahifa_seen),
        "sahifa_tokens": {panel: sum(c["tokens"] for (noun, where, _), c in census.items()
                                     if noun == "sahifa" and where == panel) for panel in panels},
        "sahifa_passages": ours,
        "self_names": together,
        "one_draw_per_family": draw_results,
        "packets": packets,
        "settings": {"seed": SEED, "known": sorted(KNOWN), "held": sorted(HELD),
                     "reserved_split": RESERVED_SPLIT, "near": NEAR, "partner": PARTNER,
                     "window": WINDOW, "opening": OPENING, "shared": SHARED,
                     "formula": FORMULA, "cap": CAP, "short": SHORT},
    }
    with open(out / "results.json", "w", encoding="utf-8", newline="\n") as handle:
        json.dump(results, handle, ensure_ascii=False, indent=1)
        handle.write("\n")
    print(outcome)


if __name__ == "__main__":
    main()
