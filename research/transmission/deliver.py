#!/usr/bin/env python3
"""Census of passages where a writing is copied and moved, and a follow-up on BH00383.

    python3 -B deliver.py RAW OUT          run the census; OUT gets coordinates and counts only
    python3 -B deliver.py RAW OUT --read   print the blind packet to the terminal; saves nothing

Python 3.9, standard library, offline. The rules are explained in delivery.md.
All word lists and sample sentences were written before any corpus text was seen,
apart from the one sentence of BH00383 quoted in plan.md.
"""
import csv
import hashlib
import html
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

TARGET, TARGET_PAR = "BH00383", 6
NEAR = 12          # copying word to writing or movement; volume word to its partners
W_NEAR = 8         # movement word to writing or bearer
PLACE_NEAR = 15    # movement word to place
NAME_SPAN = 60     # between the two names of BH00383
APART = 15         # closer anchors in one paragraph are one passage
RUN, FORMULA = 6, 4  # shared six-word run; ignored if found in more than four families
TOP, FOLLOW, COMPARE, PER_FAMILY, SIDE = 30, 10, 10, 2, 30
SALT = "carrybooks-1:"
EXPECTED = {"rows": 11907, "Recipient": 9210, "Manuscripts": 10318, "Date": 8788, "Title": 379}

# ---------------------------------------------------------------- spelling

SAME = {"ی": "ي", "ى": "ي", "ک": "ك", "ة": "ه", "ە": "ه", "ہ": "ه", "ھ": "ه", "ٱ": "ا"}
DROP = {"ـ", "ء"}  # tatweel, free-standing hamza


def norm(text):
    """Search spelling: no marks, one form each of alif, ya, kaf and ha. Latin gives ''."""
    out = []
    for ch in unicodedata.normalize("NFKD", text):
        ch = SAME.get(ch, ch)
        if unicodedata.category(ch)[0] == "L" and ch not in DROP:
            if ord(ch) < 0x600:
                return ""
            out.append(ch)
    return "".join(out)


def words(text):
    return [w for w in (norm(x) for x in text.split()) if w]


PRE = ("", "و", "ف", "ب", "وب", "فب", "ل", "ول", "فل")
AND = ("", "و")


def expand(bases, suffixes=("",), article=True, prefixes=PRE):
    """Written form -> (base, attached prefix)."""
    table = {}
    for base in bases:
        for pre in prefixes:
            heads = [pre]
            if article:
                heads.append(pre + ("ل" if pre.endswith("ل") else "ال"))
            for head in heads:
                for suffix in suffixes:
                    table.setdefault(head + base + norm(suffix), (base, pre))
    return table


def digest(text):
    return hashlib.sha256((SALT + text).encode("utf-8")).hexdigest()[:16]


# ---------------------------------------------------------------- word lists

ENDINGS = ("", "ي", "ا", "اي", "ها", "هاي", "ه", "هم", "ش", "شان", "ك", "كم", "نا", "ين", "ان", "را")
TABLET = expand(words("لوح الواح كتاب كتب صحيفه صحف صحائف سوره سور زيارت زيارتنامه آيات "
                      "توقيع توقيعات رساله رسائل آثار مناجات دعا اوراق"), ENDINGS)
LETTER = expand(words("نامه مكتوب مكاتيب مكتوبات عريضه عرائض مراسله مراسلات دستخط"), ENDINGS)

SAWAD = expand(words("سواد"), ("", "ي", "ش", "ها", "هاي", "شان", "را"), False, AND)
SAWAD_ART = {"السواد", "والسواد", "بالسواد"}
SAWAD_NOT = set(words("الوجه وجه العين عين چشم اعظم الاعظم الليل ليل شب ديده بصر البصر القلب قلب"))
NUSKHA = expand(words("نسخه رونوشت"), ("", "اي", "ي", "ها", "هاي", "را"))
SURAT = expand(words("صورت صورة"), ("",), True, AND)
THIS = set(words("اين آن هذا هذه ذلك تلك"))

SEND = expand(words("ارسال ارسالي مرسول مرسوله روانه"), ("", "را"), True, ("", "و", "ب"))
CARRY = expand(words("حمل حملوا يحمل يحملون احمل"), ("",), False, ("", "و", "ف"))
BURD = expand(words("برد بردند بردم برديم برديد برده برده‌اند ببرند ببريد ببرد ببر ببرم "
                    "می‌برند می‌برد می‌برم برند نبردند نبرده"), ("",), False, AND)
AWURD = expand(words("آورد آوردند آوردم آورديم آورده آورده‌اند بياورند بياوريد بياور بياورد "
                     "می‌آورند می‌آورد نياورد نياوردند"), ("",), False, AND)
DELIVER = expand(words("ايصال"), ("",), True, ("", "و", "ب"))
ARRIVE = expand(words("رسيد رسيده رسيدند رسيده‌اند می‌رسد برسد رسد نرسيد نرسيده واصل وصول"), ("",), False, AND)
GO = expand(words("اذهب"), ("",), False, ("", "و", "ف"))
MOTION = {}
for _table, _kind in ((SEND, "send"), (CARRY, "carry"), (BURD, "carry"), (AWURD, "carry"),
                      (DELIVER, "deliver"), (ARRIVE, "arrive"), (GO, "go")):
    for _form in _table:
        MOTION.setdefault(_form, _kind)
IRSAL = re.compile("^[وف]?[لس]?[ايتن]رسل[اويتنهكم]{0,6}$")
FIRIST = re.compile("^و?(?:نمي|مي|ب|ن)?فرست(?:ادهاند|ادند|اديم|ادم|ادي|اده|اد|ند|يد|يم|م|د)?$")
RASAN = re.compile("^و?(?:نمي|مي|ب|ن)?رسان(?:يدهاند|دهاند|يدند|يده|يدم|دند|ده|ند|يد|يم|م|د)?$")
NOT_IRSAL = set(words("ارسلان"))
MESSENGERS = expand(words("رسل رسول انبيا نبي مرسلين رياح ارياح ريح نسيم نسائم"), ("", "ه", "ا", "نا", "هم", "ي"))
BURD_NOT = set(words("نام اسم پي بسر بهره پناه لذت فرمان فيض حظ بكار بپايان سبقت"))
AWURD_NOT = set(words("ايمان بجا بجاي جا عمل بعمل رو روي بدست هجوم وارد پديد فراهم"))
BEARER = expand(words("مصحوب حامل صحابت همراه همراهي قاصد"))

PAST = set(words("شد شده شدند گشت گشته گشتند گرديد گرديده نمود نموده نمودند نموديم نمودم داشت داشته داشتند "
                 "داشتم كرد كرده كردند كردم كرديم فرمود فرموده فرمودند رفت يافت برداشت برداشتند برداشته "
                 "گرفت گرفتند گرفته نوشت نوشتند نموده‌اند كرده‌اند داشته‌اند فرموده‌اند"))
NEG_PAST = set(words("نشد نشده نگشت نگرديد ننمود ننمودند ننموده نكرد نكردند نكرده نداشت نداشتند نگرفتند"))
WISH = set(words("شود گردد نمايد نمايند نمائيد نما نمايم دارند داريد دار دارد بدارند بداريد كنند كنيد كن كند "
                 "فرمايند فرمائيد فرما بردارند برداريد بردارد بگيرند بگيريد بنويسند بنويسيد"))
NEG_WISH = set(words("نشود نگردد ننمايند ننمائيد نكنند نكنيد ندارند مكنيد"))
SIMPLE_PAST = re.compile("^و?ن?(?:فرستاد|برد|اورد|ياورد|رساند|رسانيد|رسيد)")
SIMPLE_WISH = re.compile("^و?(?:ب(?:فرست|بر|ياور|رسان|رسد)|فرستند|برند|رسانند|رسد)")
SIMPLE_NOT = re.compile("^و?(?:نمي|ن)(?:فرست|برد|ياورد|رس)")
FUTURE = set(words("خواهد خواهند خواهم خواهيم"))
NOT_AR, THAT_AR = set(words("لم لن لا")), set(words("ان لان كي"))
MUST = norm("بايد")

FOR_WHOM = set(words("جناب لجناب بجناب باسم بنام مخصوص"))
NOT_WHOM = set(words("الله ربك ربنا ربي ربكم"))
TOLD = set(words("نوشته مرقوم معروض عرض مذكور ذكر اخبار خبر اظهار تحرير"))
TOLD_SELF = set(words("نوشتند نوشته‌اند گفتند اخبرني اخبرنا بلغني"))
THIRD = set(words("نمودند نموده نموده‌اند كردند كرده كرده‌اند داشتند داشته داشته‌اند بودند بود "
                  "فرمودند فرموده فرموده‌اند دادند داده داده‌اند"))
KHADIM = set(words("خادم الخادم"))

VOLUME = expand(words("جلد يكجلد جلدي جلدها مجلد مجلدي مجلدات يكمجلد مجموعه كتابچه"))
GATHER = set(expand(words("جمع جمع‌آوری ضم ضميمه منضم منضمه تجليد مجلد يكجا ملحق"), ("",), True, AND))
BIND = set(words("مجلد تجليد"))
DUAL = set(expand(words("دو ايندو آندو هردو كلاهما لوحين كتابين صحيفتين رسالتين"), ("",), True, AND))
NABIL, FADIL = expand(words("نبيل"), ("",), True), expand(words("فاضل"), ("",), True)
MUHAMMAD = expand(words("محمد"), ("",), False)
MUHAMMAD_ALI = expand(words("محمدعلي"), ("",), False)
AKBAR, QAINI = set(words("اكبر الاكبر")), set(words("قائني القائني قائن"))
BEFORE, ALI = norm("قبل"), norm("علي")

PLACE_LIST = (
    ("tehran", "طهران تهران"), ("khurasan", "خراسان"), ("isfahan", "اصفهان اصبهان"), ("shiraz", "شيراز"),
    ("yazd", "يزد"), ("kirman", "كرمان"), ("kashan", "كاشان"), ("qazvin", "قزوين"), ("tabriz", "تبريز"),
    ("azerbaijan", "آذربايجان"), ("zanjan", "زنجان"), ("hamadan", "همدان"), ("kirmanshah", "كرمانشاه"),
    ("rasht", "رشت"), ("gilan", "گيلان"), ("qum", "قم"), ("qain", "قائن قائنات"), ("birjand", "بيرجند"),
    ("bushruyih", "بشرويه"), ("tabas", "طبس"), ("turbat", "تربت"), ("nishapur", "نيشابور"),
    ("sabzivar", "سبزوار"), ("shahrud", "شاهرود"), ("mazandaran", "مازندران"), ("mashhad", "مشهد"),
    ("barfurush", "بارفروش"), ("fars", "فارس"), ("nayriz", "نيريز"), ("naraq", "نراق"),
    ("ardistan", "اردستان"), ("bushihr", "بوشهر ابوشهر"), ("baghdad", "بغداد"), ("iraq", "عراق"),
    ("mosul", "موصل"), ("kazimayn", "كاظمين"), ("karbala", "كربلا"), ("najaf", "نجف"),
    ("najaf_abad", "نجفاباد"), ("basra", "بصره"), ("edirne", "ادرنه"),
    ("istanbul", "اسلامبول استانبول قسطنطنيه"), ("akka", "عكا"), ("haifa", "حيفا"), ("beirut", "بيروت"),
    ("syria", "شام دمشق"), ("aleppo", "حلب"), ("egypt", "مصر"), ("cairo", "قاهره"),
    ("alexandria", "اسكندريه"), ("sudan", "سودان خرطوم"), ("india", "هند هندوستان"), ("bombay", "بمبئي"),
    ("ashgabat", "عشقاباد"), ("bukhara", "بخارا"), ("caucasus", "قفقاز بادكوبه"), ("mecca", "مكه"),
    ("hijaz", "حجاز"), ("maku", "ماكو"), ("chihriq", "چهريق"), ("generic", "اطراف اكناف بلاد بلدان مدن اقطار ممالك"),
)
DOUBTFUL = set(words("يزد قم فارس شام بصره موصل حلب مشهد تربت قاهره"))
PLACES = {}
for _ident, _bases in PLACE_LIST:
    for _form, (_base, _pre) in expand(words(_bases)).items():
        PLACES.setdefault(_form, (_ident, _pre, _base in DOUBTFUL))
LANDS = expand(words("ارض"), ("",), False)
# Only the five usual equations are used. Other letters keep a neutral label.
LETTER_LAND = {}
for _ident, _names in (("khurasan", "خا الخا خ"), ("tehran", "طا الطا ط"), ("isfahan", "صاد الصاد ص"),
                       ("yazd", "يا اليا"), ("edirne", "سر السر"), ("letter_kaf", "كاف الكاف ك"),
                       ("letter_qaf", "قاف القاف ق"), ("letter_shin", "شين الشين ش"), ("letter_ha", "الها"),
                       ("letter_ra", "الرا"), ("letter_ba", "البا"), ("letter_ta", "التا"),
                       ("letter_za", "زا الزا"), ("letter_mim", "ميم الميم م"), ("letter_fa", "فا الفا")):
    for _form in words(_names):
        LETTER_LAND[_form] = _ident
PLACE_CUE = set(words("در به از ارض مدينه اهل الي من في بسمت تا شهر"))
TO, FROM, AT = set(words("به الي بسمت بسوي بطرف نحو")), set(words("از من")), set(words("در في"))

# id, phrases, romanized key looked for in the catalogue's Title column
TITLES = (
    ("aqdas", ("كتاب اقدس",), "kitabiaqdas"),
    ("iqan", ("كتاب ايقان", "رساله ايقان"), "kitabiiqan"),
    ("badi", ("كتاب بديع",), "kitabibadi"),
    ("hidden_words", ("كلمات مكنونه", "كلمات مكنونات"), "maknun"),
    ("bayan", ("كتاب بيان", "بيان فارسي", "بيان عربي"), "bayan"),
    ("names", ("كتاب اسماء",), "kitabulasma"),
    ("qayyum", ("قيوم اسماء",), "qayyumulasma"),
    ("seven_proofs", ("دلائل سبعه",), "dalail"),
    ("sultan", ("لوح سلطان",), "lawhisultan"),
    ("rais", ("لوح رئيس", "سوره رئيس"), "rais"),
    ("haykal", ("سوره هيكل",), "haykal"),
    ("muluk", ("سوره ملوك",), "muluk"),
    ("burhan", ("لوح برهان",), "burhan"),
    ("hikmat", ("لوح حكمت", "لوح حكمة"), "hikmat"),
    ("dunya", ("لوح دنيا",), "dunya"),
    ("bisharat", ("لوح بشارات",), "bisharat"),
    ("ishraqat", ("لوح اشراقات", "كتاب اشراقات"), "ishraqat"),
    ("tajalliyat", ("لوح تجليات",), "tajalliyat"),
    ("tarazat", ("لوح طرازات",), "tarazat"),
    ("firdawsiyyih", ("كلمات فردوسيه",), "firdawsiy"),
    ("ahd", ("كتاب عهد", "كتاب عهدي"), "kitabiahd"),
    ("tibb", ("لوح طب",), "tibb"),
    ("nasir", ("لوح ناصر", "لوح نصير"), "nasir"),
    ("ghusn", ("سوره غصن",), "ghusn"),
    ("ashab", ("سوره اصحاب",), "ashab"),
    ("fuad", ("لوح فؤاد",), "fuad"),
    ("naqus", ("لوح ناقوس",), "naqus"),
    ("valleys", ("هفت وادي", "رساله سلوك"), "haftvadi"),
    ("ibn_dhib", ("لوح شيخ", "لوح ابن ذئب", "رساله ابن ذئب"), "dhib"),
)
FILL = set(words("مبارك مباركه مستطاب مقدس مقدسه منيع حضرت شريف"))
TITLE_FIRST = defaultdict(list)
for _ident, _phrases, _key in TITLES:
    for _phrase in _phrases:
        _toks = words(_phrase)
        _rest = tuple(frozenset((t, "ال" + t)) for t in _toks[1:])
        for _form in expand(_toks[:1]):
            TITLE_FIRST[_form].append((_ident, _rest))
TITLE_FIRST = dict(TITLE_FIRST)

F_W, F_C, F_M, F_P, F_L, F_T, F_V, F_N = (1 << k for k in range(8))
TIER = {"copied_and_moved": 0, "carried_named": 1, "copied": 2, "carried_other": 3}


# ---------------------------------------------------------------- reading a paragraph

def motion(t):
    if t in MOTION:
        return MOTION[t]
    if IRSAL.match(t) and t not in NOT_IRSAL:
        return "send"
    if FIRIST.match(t):
        return "send"
    return "deliver" if RASAN.match(t) else ""


def classify(form):
    t = "" if "[" in form or "]" in form else norm(form)
    if not t:
        return "", 0
    bits = 0
    if t in TABLET or t in LETTER:
        bits |= F_W
    if t in SAWAD or t in SAWAD_ART or t in NUSKHA or t in SURAT or "ستنس" in t:
        bits |= F_C
    if motion(t):
        bits |= F_M
    if t in PLACES:
        bits |= F_P
    if t in LANDS:
        bits |= F_L
    if t in TITLE_FIRST:
        bits |= F_T
    if t in VOLUME:
        bits |= F_V
    if t in NABIL or t in FADIL:
        bits |= F_N
    return t, bits


def nearest(positions, center, span):
    near = [(abs(p - center), p) for p in positions if p != center and abs(p - center) <= span]
    return min(near)[1] if near else None


def at(n, i):
    return n[i] if 0 <= i < len(n) else ""


def title_at(n, i):
    for ident, rest in TITLE_FIRST.get(n[i], ()):
        j, good = i + 1, True
        for choices in rest:
            if at(n, j) in FILL and at(n, j) not in choices:
                j += 1
            if at(n, j) not in choices:
                good = False
                break
            j += 1
        if good:
            return ident
    return ""


def copy_kind(n, i):
    """'copy', 'false' for a known false friend, or ''."""
    t, after = n[i], at(n, i + 1)
    if t in SAWAD_ART:
        return "false"
    if t in SAWAD:
        return "false" if after in SAWAD_NOT else "copy"
    if t in SURAT:
        return "copy" if after in TABLET or after in LETTER or after in THIS else ""
    return "copy"


def move_kind(n, i):
    t, kind, before, after = n[i], motion(n[i]), at(n, i - 1), n[i + 1:i + 3]
    if kind == "send" and any(x in MESSENGERS for x in after):
        return ""
    if t in BURD and before in BURD_NOT:
        return ""
    if t in AWURD and before in AWURD_NOT:
        return ""
    if t in GO and not (after and after[0] in TABLET and "ب" in TABLET[after[0]][1]):
        return ""
    return kind


def find_places(n, f):
    out = {}
    for i, bits in enumerate(f):
        before, after = at(n, i - 1), at(n, i + 1)
        if bits & F_L and after in LETTER_LAND:
            ident, pre = LETTER_LAND[after], LANDS[n[i]][1]
        elif bits & F_P:
            ident, pre, doubtful = PLACES[n[i]]
            if doubtful and "ب" not in pre and before not in PLACE_CUE:
                continue
            if after == "اباد":
                ident += "_abad"
        else:
            continue
        if "ب" in pre or "ل" in pre or before in TO:
            role = "to"
        elif before in FROM:
            role = "from"
        else:
            role = "at" if before in AT else "unclear"
        out[i] = (ident, role)
    return out


def mood(n, i):
    """('report' | 'direction' | 'present' | 'unclear', negated)"""
    t, before = n[i], at(n, i - 1)
    no = before in NOT_AR
    if t in GO:
        return "direction", no
    if IRSAL.match(t):
        bare = t.lstrip("وف")
        if bare.startswith(("ارسلنا", "ارسلت")):
            return "report", no
        if bare[0] == "ل" or (bare[0] in "يتن" and before in THAT_AR):
            return "direction", no
        return ("present" if bare[0] in "يتن" else "unclear"), no
    if t in BURD or t in AWURD or t in ARRIVE or FIRIST.match(t) or RASAN.match(t):
        no = no or bool(SIMPLE_NOT.match(t))
        if before in FUTURE:
            return "unclear", no
        if SIMPLE_WISH.match(t):
            return "direction", no
        if SIMPLE_PAST.match(t):
            return "report", no
    for j in range(i + 1, min(len(n), i + 6)):
        x = n[j]
        if x in PAST:
            return "report", no
        if x in NEG_PAST:
            return "report", True
        if n[j - 1] != "مي":
            if x in WISH:
                return "direction", no
            if x in NEG_WISH:
                return "direction", True
    if MUST in n[max(0, i - 8):i]:
        return "direction", no
    return "unclear", no


def identity(n, w, titles):
    close = [(abs(i - w), i, ident) for i, ident in titles.items() if abs(i - w) <= 3]
    if close:
        return "title", min(close)[2]
    if n[w] not in TABLET:
        return "letter", ""
    for j in range(w + 1, min(len(n), w + 4)):
        if n[j] in BEARER:
            break
        if n[j] in FOR_WHOM and at(n, j + 1) and at(n, j + 1) not in NOT_WHOM:
            return "addressee", "to-" + digest(" ".join(n[j + 1:j + 3]))[:10]
    if at(n, w - 1) in THIS or at(n, w + 1) in THIS:
        return "deictic", ""
    return "generic", ""


def third_party(n, lo, hi):
    for i in range(max(0, lo - 15), min(len(n), hi + 16)):
        if n[i] in TOLD_SELF:
            return True
        if n[i] in TOLD and any(x in THIRD for x in n[i + 1:i + 4]):
            return True
    return False


def runs_of(n, lo, hi):
    lo, hi = max(0, lo - RUN), min(len(n), hi + RUN + 1)
    return {digest(" ".join(n[i:i + RUN])) for i in range(lo, hi - RUN + 1) if all(n[i:i + RUN])}


def two_names(n):
    """Closest pair (Nabil-i-Akbar, Muhammad [before] 'Ali), or None."""
    first, second = [], []
    for i, t in enumerate(n):
        one, two = at(n, i + 1), at(n, i + 2)
        if (t in NABIL and (one in AKBAR or two in AKBAR)) or (t in FADIL and one in QAINI):
            first.append(i)
        elif t in MUHAMMAD_ALI or (t in MUHAMMAD and one == ALI):
            second.append(i)
        elif (t in MUHAMMAD or t in NABIL) and one == BEFORE and two == ALI:
            second.append(i)
    pairs = [(abs(a - b), a, b) for a in first for b in second if abs(a - b) <= NAME_SPAN]
    return min(pairs)[1:] if pairs else None


def thin(rows):
    """Keep the best row (already sorted) among anchors close together."""
    kept = []
    for row in rows:
        if all(abs(row["anchor"] - k["anchor"]) > APART for k in kept):
            kept.append(row)
    return kept


class Paragraph:
    def __init__(self, n, f):
        self.n, self.f = n, f
        self.titles = {}
        for i, bits in enumerate(f):
            if bits & F_T:
                ident = title_at(n, i)
                if ident:
                    self.titles[i] = ident
        self.writing = sorted({i for i, bits in enumerate(f) if bits & F_W} | set(self.titles))
        kinds = {i: copy_kind(n, i) for i, bits in enumerate(f) if bits & F_C}
        self.copies = [i for i, k in kinds.items() if k == "copy"]
        self.false = [i for i, k in kinds.items() if k == "false"]
        self.moves = {}
        for i, bits in enumerate(f):
            if bits & F_M:
                kind = move_kind(n, i)
                if kind:
                    self.moves[i] = kind
        self.places = find_places(n, f)
        self.bearers = [i for i, t in enumerate(n) if t in BEARER]

    def pick(self, center, span):
        """A titled writing first, then a Tablet word, then a letter word; nearest within each."""
        near = [(0 if i in self.titles else 1 if self.n[i] in TABLET else 2, abs(i - center), i)
                for i in self.writing if i != center and abs(i - center) <= span]
        return min(near)[2] if near else None

    def finish(self, row, used):
        used = [x for x in used if x is not None]
        row["lo"], row["hi"] = min(used), max(used)
        row["third_party"] = third_party(self.n, row["lo"], row["hi"])
        row["runs"] = runs_of(self.n, row["lo"], row["hi"])
        row["size"] = len(self.n)
        return row

    def describe(self, label, anchor, w, verb):
        kind, ident = identity(self.n, w, self.titles)
        p = nearest(self.places, verb, PLACE_NEAR)
        b = nearest(self.bearers, verb, W_NEAR)
        place, role = self.places.get(p, ("", ""))
        tense, negated = mood(self.n, verb)
        move = self.moves.get(verb, "")
        row = self.finish({"label": label, "anchor": anchor, "writing": kind, "writing_id": ident,
                           "place": place, "role": role, "move": move, "mood": tense, "negated": negated,
                           "bearer": b is not None}, (anchor, w, verb, p, b))
        row["score"] = ({"title": 3, "addressee": 2, "deictic": 1, "generic": 0, "letter": -2}[kind]
                        + (0 if not place else 1 if place == "generic" else 2)
                        + (role == "to") + (b is not None) + (tense == "report")
                        + row["third_party"] - (move == "arrive"))
        return row

    def census(self):
        """(kept passages, positions of ordinary dispatch used only for comparison)"""
        rows, plain = [], []
        for c in self.copies:
            w = self.pick(c, NEAR)
            if w is not None:
                m = nearest(self.moves, c, NEAR)
                rows.append(self.describe("copied" if m is None else "copied_and_moved",
                                          c, w, c if m is None else m))
        for m in self.moves:
            w = self.pick(m, W_NEAR)
            if w is None:
                continue
            kind = identity(self.n, w, self.titles)[0]
            placed = nearest(self.places, m, PLACE_NEAR) is not None
            borne = nearest(self.bearers, m, W_NEAR) is not None
            if placed and kind in ("title", "addressee"):
                rows.append(self.describe("carried_named", m, w, m))
            elif placed and kind != "letter" and (kind == "deictic" or borne):
                rows.append(self.describe("carried_other", m, w, m))
            else:
                plain.append(m)
        rows.sort(key=lambda r: (TIER[r["label"]], -r["score"], r["anchor"]))
        return thin(rows), plain

    def follow(self):
        """Possible echoes of 'these two epistles should be gathered in one volume'."""
        n, rows = self.n, []
        volumes = [i for i, bits in enumerate(self.f) if bits & F_V]
        pair = two_names(n) if any(bits & F_N for bits in self.f) else None

        def make(grade, reason, act, used, dual=False):
            tense, negated = mood(n, act)
            rows.append(self.finish({"grade": grade, "reason": reason, "anchor": act, "mood": tense,
                                     "negated": negated, "dual": dual, "names": pair is not None}, used))

        if volumes:
            gathers = [i for i, t in enumerate(n) if t in GATHER]
            duals = [i for i, t in enumerate(n) if t in DUAL]
            for v in volumes:
                g = nearest(gathers, v, NEAR)
                if g is None and n[v] in BIND and any(x in PAST or x in WISH for x in n[v + 1:v + 4]):
                    g = v
                w = nearest(self.writing, v, NEAR)
                if g is None or w is None:
                    continue
                d = nearest(duals, v, NEAR)
                make(3 if d is not None or pair else 2, "one_volume", g, (v, g, w, d), d is not None)
        if pair:
            lo, hi = min(pair) - NEAR, max(pair) + NEAR
            acts = [i for i in list(self.moves) + self.copies + volumes if lo <= i <= hi]
            if acts and any(lo <= w <= hi for w in self.writing):
                act = min(acts, key=lambda i: (abs(i - max(pair)), i))
                make(2, "both_names", act, (act,) + tuple(pair))
        for p, (ident, _role) in self.places.items():
            if ident == "khurasan":
                act = nearest(list(self.moves) + self.copies, p, PLACE_NEAR)
                w = nearest(self.writing, act, NEAR) if act is not None else None
                if w is not None:
                    make(1, "khurasan", act, (p, act, w))
        rows.sort(key=lambda r: (-r["grade"], r["anchor"]))
        return thin(rows)


# ---------------------------------------------------------------- invented sentences

# text, (label, writing id, place, mood, negated) or None, (grade, mood) or None
SAMPLES = (
    ("سواد لوح برهان مصحوب جناب حسین بارض خا ارسال شد",
     ("copied_and_moved", "burhan", "khurasan", "report", False), (1, "report")),
    ("سواد الوجه در دنیا و آخرت", None, None),
    ("باید از کتاب ایقان نسخه بردارند و به شیراز بفرستند",
     ("copied_and_moved", "iqan", "shiraz", "direction", False), None),
    ("انا ارسلنا الرسل بالآیات الی البلاد", None, None),
    ("کتاب اقدس را به طهران بردند", ("carried_named", "aqdas", "tehran", "report", False), None),
    ("نامه جناب حسن از ارض طا رسید", None, None),
    ("آن دو لوح در یک جلد جمع شد", None, (3, "report")),
    ("این دو رساله باید در یکجلد جمع شود", None, (3, "direction")),
    ("لوح حکمت نزد اوست", None, None),
    ("فاذهب بكتابي هذا الى ارض الخاء", ("carried_other", "", "khurasan", "direction", False), (1, "direction")),
    ("لوح برهان به طهران ارسال نشد", ("carried_named", "burhan", "tehran", "report", True), None),
    ("جناب نبیل اکبر و جناب محمد قبل علی آن الواح را به خراسان بردند",
     ("carried_other", "", "khurasan", "report", False), (2, "report")),
    ("نسخه کتاب بیان را استنساخ نمودند", ("copied", "bayan", "", "report", False), None),
)


def self_check():
    failed = []
    for number, (text, want, want_follow) in enumerate(SAMPLES, 1):
        pairs = [classify(w) for w in text.split()]
        para = Paragraph([p[0] for p in pairs], [p[1] for p in pairs])
        rows, _plain = para.census()
        got = tuple(rows[0][k] for k in ("label", "writing_id", "place", "mood", "negated")) if rows else None
        extra = para.follow()
        got_follow = (extra[0]["grade"], extra[0]["mood"]) if extra else None
        if got != want or got_follow != want_follow:
            failed.append({"sample": number, "census": got, "follow": got_follow})
    return failed


# ---------------------------------------------------------------- inputs

def load_records(path):
    out = {}
    with open(path, encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            out[row["pin"].strip()] = (row["family"].strip() or row["pin"].strip(),
                                       row["panel"].strip(), row["lang"].strip())
    return out


def plain_text(field):
    field = re.sub(r"(?i)<br\s*/?>", ", ", field or "")
    return " ".join(html.unescape(re.sub(r"<[^>]*>", "", field)).split())


def latin(text):
    return re.sub("[^a-z]", "", unicodedata.normalize("NFKD", text).lower())


def years(text):
    """(earliest, latest) CE year named in a Date field. Hijri years are converted roughly."""
    found = []
    for y in map(int, re.findall(r"(?<!\d)(1[2-9]\d\d)(?!\d)", text)):
        if 1800 <= y <= 1957:
            found += [y, y]
        elif 1215 <= y <= 1345:
            ce = int(y * 0.970225 + 621.57)
            found += [ce, ce + 1]
    return (min(found), max(found)) if found else None


def relation(target, other):
    if not target or not other:
        return "undated"
    if other[0] > target[1]:
        return "later"
    return "earlier" if other[1] < target[0] else "overlap"


LOC = r"(\d+)([rvabx]?)(?:\.(\d+))?(?:-(\d+)([rvabx]?)(?:\.(\d+))?)?"
ITEM = re.compile(r"^(.+)#(\d+)[a-z]?$")
COLON = re.compile(r"^(.+):" + LOC + "$")
DOTLINE = re.compile(r"^(.+?)\.(\d+)()\.(\d+)-(\d+)()\.(\d+)$")
DOT = re.compile(r"^(.+)\." + LOC + "$")


def locate(siglum):
    """Codex, unit, start and end of one manuscript entry, or None if the form is unfamiliar."""
    text = siglum.strip().replace("–", "-")
    m = ITEM.match(text)
    if m:
        spot = (int(m.group(2)), 0, 0)
        return {"codex": m.group(1), "unit": "item", "start": spot, "end": spot, "unsure": False}
    m = COLON.match(text) or DOTLINE.match(text) or DOT.match(text)
    if not m:
        return None
    codex, p1, s1, l1, p2, s2, l2 = m.groups()
    sides = (s1 or "") + (s2 or "")

    def spot_of(page, side, line):
        return int(page), 1 if side and side in "vb" else 0, int(line or 0)

    start = spot_of(p1, s1, l1)
    end = spot_of(p2, s2, l2) if p2 else None
    if end is not None and end[0] < start[0]:
        end = None
    unit = "folio" if any(c in "rvx" for c in sides) else "page"
    return {"codex": codex, "unit": unit, "start": start, "end": end, "unsure": "x" in sides}


def load_catalog(path):
    csv.field_size_limit(50000000)
    out, counts, unread = {}, Counter(), Counter()
    with open(path, encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        need = ("PIN", "Title", "Manuscripts", "Date", "Period", "Recipient", "Place")
        missing = [c for c in need if c not in (reader.fieldnames or [])]
        if missing:
            raise SystemExit("catalog.csv lacks columns: " + ", ".join(missing))
        for row in reader:
            pin = (row["PIN"] or "").strip()
            if not pin:
                continue
            if pin.startswith("BH"):
                counts["rows"] += 1
                for column in ("Recipient", "Manuscripts", "Date", "Title"):
                    counts[column] += bool((row[column] or "").strip())
            entries = []
            for siglum in re.split(r"[,;]", plain_text(row["Manuscripts"])):
                siglum = siglum.strip()
                if siglum:
                    place = locate(siglum)
                    if place:
                        place["siglum"] = siglum
                        entries.append(place)
                    else:
                        unread[siglum[:40]] += 1
            date = plain_text(row["Date"])
            out[pin] = {"title": plain_text(row["Title"]), "recipient": plain_text(row["Recipient"]),
                        "date": date, "years": years(date), "period": plain_text(row["Period"]),
                        "place": plain_text(row["Place"]), "entries": entries}
    return out, counts, unread


def paragraphs(path, tally=None):
    with open(path, encoding="utf-8-sig") as fh:
        for line in fh:
            parts = line.rstrip("\r\n").split("\t")
            if len(parts) < 3 or not any(parts[2:]):
                if tally is not None:
                    tally["empty_rows"] += 1
            elif not parts[1].isdigit():
                if tally is not None:
                    tally["malformed_rows"] += 1
            else:
                yield parts[0], int(parts[1]), parts[2:]


def check_lengths(path, lengths):
    """Compare paragraph lengths in forms.tsv with the cumulative endings in records.tsv."""
    tally = Counter()
    with open(path, encoding="utf-8-sig") as fh:
        for line in fh:
            parts = line.split()
            if not parts:
                continue
            try:
                ends = [int(x) for x in parts[5:5 + int(parts[4])]]
            except (IndexError, ValueError):
                tally["malformed"] += 1
                continue
            counts, last = {}, 0
            for k, end in enumerate(ends, 1):
                if end > last:
                    counts[k] = end - last
                last = end
            if parts[0] not in lengths:
                tally["absent_from_forms"] += 1
            else:
                tally["same" if counts == lengths[parts[0]] else "different"] += 1
    return dict(tally)


# ---------------------------------------------------------------- after the census

def cluster(rows):
    families = defaultdict(set)
    for row in rows:
        for run in row["runs"]:
            families[run].add(row["family"])
    parent, first = list(range(len(rows))), {}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for k, row in enumerate(rows):
        for run in sorted(row["runs"]):
            if len(families[run]) > FORMULA:
                continue
            if run in first:
                a, b = find(first[run]), find(k)
                if a != b:
                    parent[max(a, b)] = min(a, b)
            else:
                first[run] = k
    for k, row in enumerate(rows):
        row["cluster"] = find(k) + 1


def where(row):
    return "%s:%d:%d" % (row["pin"], row["paragraph"], row["anchor"] + 1)


def choose(rows, limit, clusters, spots, per_family=PER_FAMILY):
    """Take rows in the given order, one per shared wording and paragraph, few per family."""
    taken, load = [], Counter()
    for row in rows:
        if len(taken) == limit:
            break
        spot = (row["pin"], row["paragraph"])
        if row.get("cluster") in clusters or spot in spots or load[row["family"]] >= per_family:
            continue
        taken.append(row)
        load[row["family"]] += 1
        spots.add(spot)
        if row.get("cluster") is not None:
            clusters.add(row["cluster"])
    return taken


def yes(value):
    return "unknown" if value is None else "yes" if value else "no"


def witness_rows(hits, catalog):
    groups, tally, out = defaultdict(list), Counter(), []
    for h in hits:
        if h["writing_id"] and h["place"] not in ("", "generic") and not h["negated"]:
            groups[(h["writing_id"], h["place"])].append(h)
    for (writing, place), members in sorted(groups.items()):
        members.sort(key=lambda h: (-h["score"], digest(where(h))))
        if len(members) > 200:
            tally["groups_cut_to_200"] += 1
            members = members[:200]
        for i, x in enumerate(members):
            for y in members[i + 1:]:
                if x["pin"] == y["pin"] and x["paragraph"] == y["paragraph"]:
                    tally["same_paragraph"] += 1
                    continue
                if x["pin"] != y["pin"] and x["family"] == y["family"]:
                    tally["same_family"] += 1
                    continue
                if x["cluster"] == y["cluster"]:
                    tally["shared_wording"] += 1
                    continue
                voices = x["third_party"] != y["third_party"]
                people = apart = None
                if x["pin"] == y["pin"]:
                    scope, level = "within", "two_voices_possible" if voices else "same_voice"
                else:
                    a, b = catalog.get(x["pin"], {}), catalog.get(y["pin"], {})
                    if a.get("recipient") and b.get("recipient"):
                        people = latin(a["recipient"]) != latin(b["recipient"])
                    if a.get("entries") and b.get("entries"):
                        apart = not ({e["codex"] for e in a["entries"]} & {e["codex"] for e in b["entries"]})
                    titled = x["writing"] == y["writing"] == "title"
                    scope, level = "across", "stronger" if titled and people and apart else "partial"
                tally[scope + ":" + level] += 1
                out.append([scope, level, writing, place, x["pin"], x["paragraph"], x["lo"] + 1, x["hi"] + 1,
                            x["mood"], y["pin"], y["paragraph"], y["lo"] + 1, y["hi"] + 1, y["mood"],
                            yes(voices), yes(people), yes(apart)])
    return out, dict(tally)


def leaf(entry, spot):
    return 2 * spot[0] + spot[1] if entry["unit"] == "folio" else spot[0]


def join_status(x, y):
    if x["unit"] == "item":
        return "consecutive_items" if y["start"][0] - x["start"][0] == 1 else "gap"
    if x["start"] == y["start"]:
        return "tie"
    if x["end"] is None or x["unsure"] or y["unsure"] or x["unit"] != y["unit"]:
        return "possible"
    gap = leaf(y, y["start"]) - leaf(x, x["end"])
    return "strict" if 0 <= gap <= 1 else "overlap" if gap < 0 else "gap"


def shared_volumes(catalog):
    """The adjacency test frozen in plan.md, using catalogue entries only."""
    target = catalog.get(TARGET, {}).get("years")
    group, tally = {}, Counter()
    for pin, row in catalog.items():
        if not pin.startswith("BH"):
            continue
        who = latin(row["recipient"])
        if any(k in who for k in ("nabiliakbar", "nabilakbar", "fadiliqaini", "muhammadiqaini")):
            side = "A"
        elif any(k in who for k in ("muhammadali", "muhammadqablali", "muhammadqabliali")):
            side = "B"
        else:
            tally["nabil_only_listed_separately"] += "nabil" in who
            continue
        if relation(target, row["years"]) == "later":
            tally[side + "_excluded_as_later"] += 1
            continue
        group[pin] = side
        tally[side + "_candidates"] += 1
    shelves = defaultdict(list)
    for pin, row in catalog.items():
        for e in row["entries"]:
            shelves[(e["codex"], e["unit"] == "item")].append((e["start"], pin, e["siglum"], e))
    out, observed, expected, both = [], Counter(), 0.0, 0
    for (codex, _numbered), shelf in sorted(shelves.items()):
        shelf.sort(key=lambda s: s[:3])
        sides = Counter(group.get(s[1], "") for s in shelf)
        if sides["A"] and sides["B"]:
            both += 1
            expected += 2.0 * sides["A"] * sides["B"] / len(shelf)
        for s, t in zip(shelf, shelf[1:]):
            is_pair = {group.get(s[1]), group.get(t[1])} == {"A", "B"}
            beside = TARGET in (s[1], t[1]) and s[1] != t[1]
            if not is_pair and not beside:
                continue
            status = join_status(s[3], t[3])
            observed[status] += is_pair
            out.append(["candidate_pair" if is_pair else "beside_" + TARGET, codex, s[1], s[2][-40:],
                        group.get(s[1], ""), t[1], t[2][-40:], group.get(t[1], ""), status,
                        relation(target, catalog[s[1]]["years"]), relation(target, catalog[t[1]]["years"])])
    return out, {"candidates": dict(tally), "codices_with_both": both,
                 "index_neighbours_by_status": dict(observed),
                 "index_neighbours_expected_if_order_were_random": round(expected, 2)}


def table(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        for row in [header] + list(rows):
            fh.write("\t".join(re.sub(r"\s+", " ", str(x)) for x in row) + "\n")


# ---------------------------------------------------------------- running

def show(raw, out):
    """Print the packet without identifiers. Nothing is written."""
    wanted, text = defaultdict(list), {}
    with open(out / "packet.tsv", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            wanted[(row["pin"], int(row["paragraph"]))].append((int(row["item"]), int(row["from"]), int(row["to"])))
    for pin, par, forms in paragraphs(raw / "forms.tsv"):
        for item, lo, hi in wanted.get((pin, par), ()):
            text[item] = " ".join(forms[lo - 1:hi])
    sys.stdout.reconfigure(encoding="utf-8")
    for item in sorted(text):
        print("Item %d\n%s\n" % (item, text[item]))


def main(argv):
    if len(argv) not in (3, 4) or (len(argv) == 4 and argv[3] != "--read"):
        raise SystemExit("usage: deliver.py RAW OUT [--read]")
    raw, out = Path(argv[1]), Path(argv[2])
    if len(argv) == 4:
        return show(raw, out)
    for name in ("records.csv", "catalog.csv", "forms.tsv", "records.tsv"):
        if not (raw / name).is_file():
            raise SystemExit("missing input: " + name)
    if out.resolve() == raw.resolve() or raw.resolve() in out.resolve().parents:
        raise SystemExit("OUT must be outside RAW")
    out.mkdir(parents=True, exist_ok=True)

    failed = self_check()
    records = load_records(raw / "records.csv")
    catalog, counts, unread = load_catalog(raw / "catalog.csv")
    target_family = records.get(TARGET, (TARGET, "BH", "-"))[0]
    target_years = catalog.get(TARGET, {}).get("years")

    # The instruction itself: calibration, and the wording a later text might repeat.
    found, target_runs = [], set()
    for pin, par, forms in paragraphs(raw / "forms.tsv"):
        if pin != TARGET:
            continue
        pairs = [classify(w) for w in forms]
        n = [p[0] for p in pairs]
        for row in Paragraph(n, [p[1] for p in pairs]).follow():
            if row["grade"] == 3 and row["reason"] == "one_volume":
                found.append({"paragraph": par, "from": row["lo"] + 1, "to": row["hi"] + 1, "mood": row["mood"]})
                lo, hi = max(0, row["lo"] - RUN), min(len(n), row["hi"] + RUN + 1)
                target_runs |= {tuple(n[i:i + RUN]) for i in range(lo, hi - RUN + 1) if all(n[i:i + RUN])}
    run_heads = {run[0] for run in target_runs}

    cache, lengths, tally = {}, defaultdict(dict), Counter()
    hits, echoes, run_families = [], [], defaultdict(set)
    pools = {"ordinary_dispatch": [], "false_friend": []}
    for pin, par, forms in paragraphs(raw / "forms.tsv", tally):
        lengths[pin][par] = len(forms)
        tally["tokens"] += len(forms)
        record = records.get(pin)
        if record is None:
            tally["rows_without_record"] += 1
            continue
        family, panel, lang = record
        tally["paragraphs_" + panel] += 1
        n, f, seen = [], [], 0
        for form in forms:
            pair = cache.get(form)
            if pair is None:
                pair = cache[form] = classify(form)
            n.append(pair[0])
            f.append(pair[1])
            seen |= pair[1]
        base = {"pin": pin, "family": family, "panel": panel, "lang": lang, "paragraph": par}
        in_census = panel in ("BH", "BB")
        in_follow = panel in ("BH", "AB") and family != target_family
        acts = seen & (F_C | F_M)
        wrote = seen & (F_W | F_T)
        para = None
        if in_census and acts and (wrote or seen & F_C):
            para = Paragraph(n, f)
            rows, plain = para.census()
            clerk = any(t in KHADIM for t in n)
            for row in rows:
                row.update(base, clerk=clerk)
                hits.append(row)
            taken = [r["anchor"] for r in rows]
            for kind, spots in (("ordinary_dispatch", plain), ("false_friend", para.false)):
                spots = [i for i in spots if all(abs(i - a) > APART for a in taken)]
                tally[kind] += len(spots)
                if spots:
                    row = dict(base, anchor=min(spots), size=len(n), label=kind)
                    pools[kind].append((digest(where(row)), len(pools[kind]), row))
                    if len(pools[kind]) > 500:
                        pools[kind] = sorted(pools[kind], key=lambda p: p[:2])[:100]
        if in_follow:
            if seen & (F_V | F_N) or (panel == "BH" and acts and wrote):
                para = para or Paragraph(n, f)
                for row in para.follow():
                    if row["grade"] >= 2 or panel == "BH":
                        echoes.append(dict(row, **base))
            shared = [i for i, t in enumerate(n) if t in run_heads and tuple(n[i:i + RUN]) in target_runs]
            if shared:
                para = para or Paragraph(n, f)
                for i in shared:
                    run_families[tuple(n[i:i + RUN])].add(family)
                tense, negated = mood(n, shared[-1] + RUN - 1)
                row = para.finish({"grade": 2, "reason": "repeats_wording", "anchor": shared[0], "mood": tense,
                                   "negated": negated, "dual": False, "names": False},
                                  (shared[0], shared[-1] + RUN - 1))
                row["shared"] = [tuple(n[i:i + RUN]) for i in shared]
                echoes.append(dict(row, **base))
    echoes = [e for e in echoes if e["reason"] != "repeats_wording"
              or any(len(run_families[run]) <= FORMULA for run in e["shared"])]
    for e in echoes:
        e["date"] = relation(target_years, catalog.get(e["pin"], {}).get("years"))
        e["possible"] = (e["grade"] >= 2 and e["mood"] == "report" and not e["negated"] and e["date"] != "earlier")
    cluster(hits + echoes)

    # The packet: census first, then follow-up passages, then comparisons.
    clusters, spots = set(), set()
    ranked = sorted((h for h in hits if not h["negated"]),
                    key=lambda h: (TIER[h["label"]], -h["score"], digest(where(h))))
    top = choose(ranked, TOP, clusters, spots)
    later = sorted((e for e in echoes if e["grade"] >= 2 and not e["negated"]),
                   key=lambda e: (not e["possible"], -e["grade"], digest(where(e))))
    extra = choose(later, FOLLOW, clusters, spots)
    compare = []
    for kind in ("false_friend", "ordinary_dispatch"):
        limit = COMPARE // 2 if kind == "false_friend" else COMPARE - len(compare)
        compare += choose([p[2] for p in sorted(pools[kind], key=lambda p: p[:2])], limit, clusters, spots, 1)
    packet = []
    for name, rows in (("census", top), ("follow_up", extra), ("comparison", compare)):
        for rank, row in enumerate(rows, 1):
            packet.append((digest("packet:" + where(row)), name, rank, row))
    packet.sort(key=lambda p: p[:3])

    table(out / "packet.tsv", ["item", "pin", "paragraph", "from", "to"],
          [[k, r["pin"], r["paragraph"], max(1, r["anchor"] + 1 - SIDE), min(r["size"], r["anchor"] + 1 + SIDE)]
           for k, (_d, _g, _n, r) in enumerate(packet, 1)])
    table(out / "marks.tsv", ["item", "level_0_to_4", "two_writings_in_one_volume", "note"],
          [[k, "", "", ""] for k in range(1, len(packet) + 1)])
    table(out / "key.tsv", ["item", "group", "rank", "label", "pin", "paragraph", "word"],
          [[k, g, rank, r.get("label") or "%s_%d" % (r["reason"], r["grade"]), r["pin"], r["paragraph"], r["anchor"] + 1]
           for k, (_d, g, rank, r) in enumerate(packet, 1)])

    hits.sort(key=lambda h: (h["pin"], h["paragraph"], h["anchor"]))
    table(out / "coordinates.tsv",
          ["pin", "family", "panel", "lang", "paragraph", "from", "to", "word", "label", "writing", "writing_id",
           "place", "place_role", "movement", "mood", "negated", "bearer", "third_party_cue", "khadim_cue",
           "score", "context"],
          [[h["pin"], h["family"], h["panel"], h["lang"], h["paragraph"], h["lo"] + 1, h["hi"] + 1, h["anchor"] + 1,
            h["label"], h["writing"], h["writing_id"], h["place"], h["role"], h["move"], h["mood"], yes(h["negated"]),
            yes(h["bearer"]), yes(h["third_party"]), yes(h["clerk"]), h["score"], h["cluster"]] for h in hits])
    echoes.sort(key=lambda e: (not e["possible"], -e["grade"], e["pin"], e["paragraph"], e["anchor"]))
    table(out / "followup.tsv",
          ["pin", "family", "panel", "paragraph", "from", "to", "word", "grade", "reason", "possible_report", "mood",
           "negated", "two_writings", "both_names", "third_party_cue", "date_against_" + TARGET, "context"],
          [[e["pin"], e["family"], e["panel"], e["paragraph"], e["lo"] + 1, e["hi"] + 1, e["anchor"] + 1, e["grade"],
            e["reason"], yes(e["possible"]), e["mood"], yes(e["negated"]), yes(e["dual"]), yes(e["names"]),
            yes(e["third_party"]), e["date"], e["cluster"]] for e in echoes])
    pairs, pair_tally = witness_rows(hits, catalog)
    table(out / "witnesses.tsv",
          ["scope", "level", "writing_id", "place", "pin_1", "paragraph_1", "from_1", "to_1", "mood_1", "pin_2",
           "paragraph_2", "from_2", "to_2", "mood_2", "voices_differ", "recipients_differ", "no_shared_codex"], pairs)
    shelves, shelf_counts = shared_volumes(catalog)
    table(out / "volumes.tsv",
          ["kind", "codex", "pin_1", "entry_1", "group_1", "pin_2", "entry_2", "group_2", "status", "date_1", "date_2"],
          shelves)

    labels = defaultdict(dict)
    for (panel, label), count in sorted(Counter((h["panel"], h["label"]) for h in hits).items()):
        same = [h for h in hits if h["panel"] == panel and h["label"] == label]
        labels[panel][label] = {"passages": count, "contexts": len({h["cluster"] for h in same}),
                                "families": len({h["family"] for h in same})}
    named = {}
    for ident, _phrases, key in TITLES:
        same = [h for h in hits if h["writing_id"] == ident]
        pins = sorted(p for p, row in catalog.items() if p[:2] in ("BH", "BB") and key in latin(row["title"]))
        named[ident] = {"passages": len(same), "families": len({h["family"] for h in same}),
                        "catalogue_title_matches": len(pins), "first_matches": pins[:5]}
    possible = [e for e in echoes if e["possible"]]
    about = catalog.get(TARGET, {})
    if failed:
        census_status = follow_status = "self_check_failed"
    else:
        census_status = "candidates_need_reading" if top else "no_candidate_under_these_rules"
        follow_status = ("not_calibrated" if not found else
                         "candidates_need_reading" if possible else "no_candidate_under_these_rules")
    results = {
        "summary": {"census": census_status, "follow_up": follow_status,
                    "note": "Candidates are not findings until read. OUT holds coordinates and metadata only."},
        "self_check": {"samples": len(SAMPLES), "failed": failed},
        "calibration": {"instruction_found": found, "expected_paragraph": TARGET_PAR,
                        "at_expected_paragraph": any(x["paragraph"] == TARGET_PAR for x in found)},
        "inputs": {"records": len(records), "forms": dict(tally),
                   "paragraph_lengths_against_records_tsv": check_lengths(raw / "records.tsv", lengths),
                   "catalogue_expected": EXPECTED, "catalogue_found": {k: counts[k] for k in EXPECTED},
                   "manuscript_entries_unread": sum(unread.values()),
                   "manuscript_forms_unread": sorted(unread, key=lambda u: (-unread[u], u))[:20]},
        "census": {"by_panel": labels, "packet": dict(Counter(p[1] for p in packet)),
                   "top_by_label": dict(Counter(r["label"] for r in top)),
                   "top_families": len({r["family"] for r in top}), "named_writings": named},
        "witness_pairs": pair_tally,
        "follow_up": {"target": {"recipient": about.get("recipient", "")[:120], "date": about.get("date", "")[:60],
                                 "period": about.get("period", "")[:60], "place": about.get("place", "")[:60],
                                 "manuscripts_read": len(about.get("entries", []))},
                      "passages": {"%s_%s_grade%d" % key: count for key, count in sorted(
                          Counter((e["panel"], e["reason"], e["grade"]) for e in echoes).items())},
                      "possible_reports": len(possible),
                      "possible_report_contexts": len({e["cluster"] for e in possible}),
                      "volumes": shelf_counts},
    }
    with open(out / "results.json", "w", encoding="utf-8", newline="\n") as fh:
        json.dump(results, fh, indent=1, ensure_ascii=True)
        fh.write("\n")
    print("census: %s; follow-up: %s; packet: %d items" % (census_status, follow_status, len(packet)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
