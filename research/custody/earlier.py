#!/usr/bin/env python3
"""Look for the earlier writing on keeping the Tablets mentioned in BH00383, paragraph 6.

    python3 -B earlier.py RAW OUT
    python3 -B earlier.py RAW OUT --show BH00383:6     (prints one paragraph, writes nothing)

Offline, Python 3.9 standard library only. OUT receives codes, coordinates and
catalogue details, never source wording. The rules are explained in custody.md.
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
from pathlib import Path

TARGET = "BH00383"
EXPECTED = {"rows": 11907, "Recipient": 9210, "Manuscripts": 10318, "Date": 8788, "Title": 379}
SEED = "custody-1"

# ---------------------------------------------------------------- spelling

TABLE = {0x064A: "\u06cc", 0x0649: "\u06cc", 0x0643: "\u06a9", 0x0629: "\u0647",
         0x06D5: "\u0647", 0x06C1: "\u0647", 0x06BE: "\u0647", 0x0671: "\u0627",
         0x0640: None, 0x0621: None}
READ_ALOUD = re.compile("^([\u0648\u0641]?)\u0627\u0642\u0631\u0621")  # iqra' with a bare final hamza


def norm(word):
    """Search spelling: no vowel signs or hamzas, one form each of ya, kaf and ha."""
    s = unicodedata.normalize("NFKD", word)
    s = "".join(c for c in s if unicodedata.category(c)[0] in "LN")
    s = READ_ALOUD.sub("\\1\u0627\u0642\u0631\u0627", s)
    return s.translate(TABLE)


def split_norm(token):
    """A written token can hold two words joined by a zero-width sign."""
    parts = (norm(p) for p in re.split("[\u200b\u200c\u200d\u00a0 ]", token))
    return tuple(p for p in parts if p)


def flatten(tokens):
    words, place = [], []
    for k, token in enumerate(tokens, 1):
        for w in split_norm(token):
            words.append(w)
            place.append(k)
    return words, place


def rx(pattern):
    return re.compile(pattern.translate(TABLE))


def plain(text):
    return {norm(w) for w in text.split()}


PREFIXES = [a + b + c for a in ("", "و", "ف") for b in ("", "ب", "ل", "ک") for c in ("", "ال")]
PREFIXES += ["لل", "ولل", "فلل"]
SUFFIXES = ["", "ی", "ه", "ها", "های", "ک", "کم", "هم", "نا", "را", "ش", "شان"]


def expand(text, suffixes=True):
    """Map each written form (common prefixes and endings) to its base word."""
    bases = [norm(w) for w in text.split()]
    table = {b: b for b in bases}
    for b in bases:
        for p in PREFIXES:
            for s in (SUFFIXES if suffixes else [""]):
                table.setdefault(p + b + norm(s), b)
    return table


# ---------------------------------------------------------------- word lists

CORE = expand("لوح الواح کتاب صحیفه صحف صحائف نوشتجات مکتوب مکاتیب رقعه رقاع دستخط "
              "مراسله مراسلات نامه توقیع تواقیع توقیعات خطوط زبر سوره جزوه مجموعه")
WIDE = expand("آیات آثار ورقه اوراق کلمات رساله رسائل عریضه عرایض")
WIDE.update(expand("کتب", suffixes=False))          # "books", but also "he wrote"
PLURAL = plain("الواح صحف صحائف نوشتجات مکاتیب رقاع مراسلات تواقیع توقیعات خطوط زبر "
               "آیات آثار اوراق کلمات رسائل عرایض کتب")
PEOPLE = expand("نفس نفوس انفس عباد عبد احبا احباب دوستان اولیا اصفیا بندگان مؤمنین خلق")
OBSERVE = expand("احکام حدود حکم وصیت وصایا اوامر نصایح عهد میثاق امر حقوق حرمت")
MATTER = norm("امر")

MEMORY = expand("قلب قلوب صدر صدور لسان ذهن خاطر تلاوت تلاوة اتل اتلوا اقرأ اقرأوا اقرؤا اقرئه "
                "تقرأ قرائت قرائة بخوان بخوانید بخوانند اطفال تعلیم مکتب درس الحان")
CUSTODY = expand("صندوق حرز خزانه خزائن امانت ودیعه سارق سارقین سارقان خائن خائنین خائنان اغیار "
                 "تلف ضایع مفقود سرقت مستور مخفی پنهان جلد مجلد یکجلد یکمجلد اشرار اعداء "
                 "افتد نیفتد بیفتد بیگانه جعبه")
PLACE = expand("محل مکان موضع مقر جای", suffixes=False)
HANDLING = {
    "gather": expand("جمع جلد مجلد یکجلد یکمجلد", suffixes=False),
    "copy": expand("سواد نسخه استنساخ بنویس بنویسید بنویسند", suffixes=False),
    "send": expand("ارسال بفرست بفرستید برسان برسانید", suffixes=False),
    "erase": expand("محو شستن شسته", suffixes=False),
    "hands": expand("دست ایدی"),
}

COMMAND_VERBS = plain("دارید بدارید دار بدار نمائید نما بنما بنمائید کنید کن بکن فرمائید فرما "
                      "بفرمائید گذارید بگذارید بگذار سازید")
OTHER_VERBS = plain("شود گردد نمایند کنند دارند بدارند فرمایند ماند بماند باشد دارد کند نماید داشته")
DUTY = plain("باید لازم واجب لابد ینبغی بایست البته علیک علیکم")
NEGATIVE = plain("نشد نماند نیست نبود ندارید ننمائید نکنید مکن مکنید نشود نگردد")
ARABIC_NOT = plain("لا لم لن")

COMMAND_FORM = rx("^[وف]?احفظ(?:وا|ه|ها|هم|ن|وه|وها|وهم)?$")
PRONOUN_FORM = rx("^[وف]?احفظو?(?:ه|ها)$")
NOUN_FORM = rx("^[وف]?[بلک]?(?:ال)?حفظ(?:ی|ا|ه|ها|ش|شان)?$")
NIGAH = plain("نگاه نگه")
NIGAH_JOINED = rx("^ب?(?:نگاه|نگه)دا(?:ر|شت)")
HOLD = rx("^(?:ب|می|ن|نمی)?دا(?:ر|شت)")
HIDE = plain("مستور مخفی پنهان ستر مکتوم")
HIDE_COMMAND = rx("^[وف]?استر(?:وا|وه|وها)$")
SELF_COMMAND = rx("^ب?(?:نگاه|نگه)دار(?:ید)?$|^بسپار(?:ید)?$|^[وف]?استر(?:وا|وه|وها)$")
GUARD = expand("صیانت صیانة مصون صونوا", suffixes=False)
FILE = expand("ضبط", suffixes=False)                # to file away, or to confiscate
ENTRUST = plain("بسپار بسپارید سپرده سپردند سپردم")
AGENT = plain("حافظ الحافظ حافظا")
DIVINE = plain("هو انه انک انت الله خیر نعم")

PRAYER = plain("اللهم ربنا اسألک اسئلک خدایا پروردگارا")
PRAYER_PAIRS = [[norm(a), norm(b)] for a, b in (("یا", "الهی"), ("ای", "رب"), ("یا", "رب"))]
THIS = plain("هذا هذه این ذلک تلک")

WRITE_NOUNS = plain("نوشته مرقوم ذکر ارسال معروض عرض نازل تحریر فرستاده مسطور سؤال استفسار اظهار")
DONE = plain("شد شده گردید گردیده گشت رفت یافت نمودیم کردیم")
YOU = plain("بودید داشتید فرمودید نمودید کردید اید")
THEY = plain("بودند داشتند فرمودند نمودند کردند")
WE_WROTE = plain("کتبنا کتبناه ارسلنا ارسلناه نزلنا انزلنا امرناک امرناکم وصیناک اوصیناک ذکرنا "
                 "اخبرناک القیناک نوشتیم فرستادیم نوشتم")
YOU_WROTE = plain("نوشتید نوشتهاید")
YOU_WROTE_ARABIC = plain("کتبت ارسلت سألت ذکرت")     # only after "what"
WHAT = plain("ما بما مما فیما")
EARLIER = plain("قبلا سابقا سابق کرارا مکررا مکرر بکرات ازقبل ازپیش پیشتر")
FROM = plain("از من")
QABL, PISH, AZ, BAR, RA = norm("قبل"), norm("پیش"), norm("از"), norm("بر"), norm("را")
AN, AN_RA, IN = norm("آن"), norm("آنرا"), norm("این")
AFTERWARD = plain("بعد بعده")
BEHALF = plain("الله ربک ربکم رب حق مظلوم جمیع کل خادم")   # "on behalf of", not "earlier"
SPEAKER = plain("عبد مظلوم خادم فانی غلام عباد")

SERVANT = plain("خادم الخادم")
HAYDAR = expand("حیدر حیدرعلی", suffixes=False)
ALI = norm("علی")
ROOT = rx("حفظ|حافظ|حفاظ|محفوظ|نگاه|نگه")
AZBAR = norm("ازبر")
BY_HEART = {BAR, AZBAR}

ANCHOR = rx("ازقبلدرحفظ(?:ال)?الواحبه?انجنابنوشتهشد")
ANCHOR_TAIL = rx("انچهکهتکرارذکرلازمن")
GATHER = rx("بایددریکجلدجمعشود")

OPEN_SENSES = ("safeguard_likely", "open", "both_possible")


# ---------------------------------------------------------------- reading one place

def nearest(words, i, table, reach):
    best = None
    for j in range(max(0, i - reach), min(len(words), i + reach + 1)):
        if j != i and words[j] in table and (best is None or abs(j - i) < abs(best - i)):
            best = j
    return best


def trigger(words, i):
    """Name the kind of 'keeping' word at position i, or return ''."""
    w, after = words[i], words[i + 1:i + 3]
    previous = words[i - 1] if i else ""
    if ROOT.search(w):
        if "محفوظ" in w:
            return "kept"
        if "حافظ" in w or "حفاظ" in w:
            return "" if w in AGENT and previous in DIVINE else "guard"
        if "حفظ" in w:
            if COMMAND_FORM.match(w):
                return "command_form"
            return "noun" if NOUN_FORM.match(w) else "verb"
        if NIGAH_JOINED.match(w):
            return "keep_persian"
        if w in NIGAH and any(HOLD.match(x) for x in after):
            return "keep_persian"
        return ""                                   # "look", not "keep"
    if w in GUARD:
        return "guard"
    if w in FILE:
        return "file_or_seize"
    if HIDE_COMMAND.match(w):
        return "hide"
    if w in HIDE:
        return "hide" if any(x in COMMAND_VERBS or x in OTHER_VERBS for x in after) else ""
    if w in ENTRUST:
        return "entrust"
    if w == AZBAR:
        return "by_heart"
    if w == BAR and previous == AZ and after:
        if after[0] in COMMAND_VERBS or after[0].startswith(norm("بخوان")):
            return "by_heart"
    return ""


def has_pronoun(words, i):
    before = words[max(0, i - 3):i]
    pair = any(before[k:k + 2] == [AN, RA] for k in range(len(before)))
    return bool(PRONOUN_FORM.match(words[i])) or AN_RA in before or pair


def earlier_cue(words, lo, hi):
    for j in range(lo, hi):
        w, previous = words[j], words[j - 1] if j else ""
        if w in EARLIER or (w == PISH and previous == AZ):
            return True
        if w == QABL and previous in FROM:
            after = words[j + 1:j + 4]
            if after and after[0] in BEHALF:
                continue
            if len(after) > 1 and after[0] == IN and after[1] in SPEAKER:
                continue
            if any(x in AFTERWARD for x in after):  # "before and after"
                continue
            return True
    return False


def correspondence(words, i):
    """Who is said to have written? The nearest cue within 20 words."""
    lo, hi = max(0, i - 20), min(len(words), i + 21)
    best = {}
    for j in range(lo, hi):
        w, label = words[j], ""
        if w in WE_WROTE:
            label = "from_here"
        elif w in YOU_WROTE or (w in YOU_WROTE_ARABIC and j and words[j - 1] in WHAT):
            label = "you_wrote"
        elif w in WRITE_NOUNS:
            for x in words[j + 1:j + 4]:
                label = ("from_here" if x in DONE else "you_wrote" if x in YOU
                         else "they_wrote" if x in THEY else "")
                if label:
                    break
        if label and abs(j - i) < best.get(label, 99):
            best[label] = abs(j - i)
    if not best:
        return "none"
    label = min(sorted(best), key=lambda k: best[k])
    if label == "from_here" and earlier_cue(words, lo, hi):
        return "earlier_from_here"
    return label


def read_hit(words, i):
    code = trigger(words, i)
    if not code:
        return None
    obj, kind = nearest(words, i, CORE, 6), "core"
    if obj is None:
        obj, kind = nearest(words, i, WIDE, 6), "wide"
    if obj is None and has_pronoun(words, i):
        obj, kind = nearest(words, i, CORE, 15), "pronoun"
    if obj is None:
        return None

    before, after = words[max(0, i - 8):i], words[i + 1:i + 4]
    close = before + words[i + 1:i + 9]
    beside = words[max(0, i - 1):i] + words[i + 1:i + 2]
    place = any(w in PLACE for w in beside)
    memory = any(w in MEMORY for w in close)
    custody = place or code in ("hide", "entrust") or any(w in CUSTODY for w in close)
    held = any(w in COMMAND_VERBS or w in OTHER_VERBS for w in after)
    prayer = (any(w in PRAYER for w in before)
              or any(before[k:k + 2] in PRAYER_PAIRS for k in range(len(before))))
    gap = abs(obj - i)
    people, rule = nearest(words, i, PEOPLE, 6), nearest(words, i, OBSERVE, 6)
    head = OBSERVE.get(words[obj - 1]) if obj else None

    if code == "by_heart":
        sense = "memorize_likely"
    elif (code == "kept" and not held and not place
          and any(w in CORE or w in WIDE for w in words[max(0, i - 4):i]) and RA not in beside):
        sense = "preserved_tablet"
    elif prayer and code == "command_form":
        sense = "prayer"
    elif people is not None and abs(people - i) < gap:
        sense = "people"
    elif (rule is not None and abs(rule - i) < gap) or (head and head != MATTER):
        sense = "observe"
    elif memory and custody:
        sense = "both_possible"
    elif memory:
        sense = "memorize_likely"
    elif custody:
        sense = "safeguard_likely"
    else:
        sense = "open"

    if (code == "command_form" or SELF_COMMAND.match(words[i])
            or any(w in COMMAND_VERBS for w in after)):
        mood = "command"
    elif any(w in DUTY for w in words[max(0, i - 6):i + 7]):
        mood = "duty"
    else:
        mood = "mention"
    negated = any(w in NEGATIVE for w in after) or bool(i and words[i - 1] in ARABIC_NOT)

    base = CORE.get(words[obj]) or WIDE.get(words[obj])
    pointed = any(w in THIS for w in words[max(0, obj - 2):obj])
    many = base in PLURAL
    scope = ("these" if many else "this_one") if pointed else ("plural" if many else "single")
    around = words[max(0, i - 15):i + 16]
    handling = [k for k in HANDLING if any(w in HANDLING[k] for w in around)]
    return {"code": code, "sense": sense, "mood": mood, "negated": "yes" if negated else "no",
            "object": kind, "object_offset": obj - i, "scope": scope,
            "correspondence": correspondence(words, i), "handling": ",".join(handling),
            "instruction": "yes" if (sense in OPEN_SENSES and mood != "mention"
                                     and not negated) else "no"}


# ---------------------------------------------------------------- catalogue

TAG = re.compile(r"<[^>]*>")
YEAR = re.compile(r"(?<!\d)(1[2389]\d\d)(?!\d)(?:\s*[-\u2013/]\s*(\d\d)(?!\d))?")
CODEX = re.compile(r"([A-Za-z]\w{2,})\s*[#:.]\s*0*(\d+)")
TITLES = set("mirza haji hajji aqa mulla siyyid sayyid shaykh jinab ibn bin the son daughter wife "
             "known called and from his her khan bey ustad karbilai mashhadi".split())


def clean(text):
    return " ".join(html.unescape(TAG.sub(" ", text or "")).split())


def years(text):
    """Return (first, last) Christian years as a range, or None."""
    t = clean(text)
    common, hijri = [], []
    for m in YEAR.finditer(t):
        y = int(m.group(1))
        if 1255 <= y <= 1345:
            first = int(y * 0.970224 + 621.5774)
            hijri += [first, first + 1]
        elif 1840 <= y <= 1925:
            common.append(y)
            if m.group(2) and int(m.group(2)) > 12:   # 1873-77, but not 1882-05
                common.append(y // 100 * 100 + int(m.group(2)))
    found = common or hijri
    if not found:
        return None
    lo, hi = min(found), max(found)
    if re.search(r"\b(c|ca|circa|approx|about|around)\b", t, re.I):
        lo, hi = lo - 2, hi + 2
    if re.search(r"\b(before|by|prior|until)\b|<", t, re.I):
        lo = 1800
    if re.search(r"\b(after|since|later)\b|>", t, re.I):
        hi = 2000
    return lo, hi


def relation(a, b):
    """Is range a wholly earlier or later than range b?"""
    if a is None or b is None:
        return "undated"
    if a[1] < b[0]:
        return "earlier"
    return "later" if a[0] > b[1] else "overlaps"


def fold(name):
    s = unicodedata.normalize("NFKD", name)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").lower()
    s = re.sub("['`\u02bb\u02bc\u02be\u02bf\u2018\u2019]", "", s)
    return " ".join(re.sub(r"[\W_]+", " ", s).split())


def recipient_keys(raw):
    parts = re.split(r"[;|\n]|<br\s*/?>", raw or "")
    return sorted({k for k in (fold(clean(p)) for p in parts) if k})


def name_set(key):
    return {t for t in key.split() if len(t) >= 3 and t not in TITLES}


def compare_names(keys, target_keys):
    if not keys:
        return "blank"
    if set(keys) & set(target_keys):
        return "same"
    for a in keys:
        for b in target_keys:
            x, y = name_set(a), name_set(b)
            if len(x & y) >= 2 and (x <= y or y <= x):
                return "similar"
    return "other"


def codices(raw):
    found = defaultdict(set)
    for name, number in CODEX.findall(clean(raw)):
        found[name].add(int(number))
    return found


def shared_codices(a, b):
    """Same named codex, with the smallest gap between the first locators."""
    out = []
    for name in sorted(set(a) & set(b)):
        out.append("%s~%d" % (name, min(abs(x - y) for x in a[name] for y in b[name])))
    return " ".join(out)


# ---------------------------------------------------------------- files

def scan(raw):
    with open(raw / "forms.tsv", encoding="utf-8-sig") as f:
        for line in f:
            parts = line.rstrip("\r\n").split("\t")
            if len(parts) >= 3 and any(parts[2:]):
                yield parts[0], int(parts[1]), parts[2:]


def load_csv(path):
    csv.field_size_limit(2 ** 31 - 1)
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_tsv(path, columns, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(columns)
        for r in rows:
            w.writerow([r.get(c, "") for c in columns])


def digest(*parts):
    return hashlib.sha256("|".join(str(p) for p in parts).encode("utf-8")).hexdigest()


def find_phrase(words, pattern):
    """Match across word divisions. Returns first and last word positions."""
    m = pattern.search("".join(words))
    if not m:
        return None
    start = end = pos = 0
    for k, w in enumerate(words):
        if pos <= m.start() < pos + len(w):
            start = k
        if pos < m.end() <= pos + len(w):
            end = k
        pos += len(w)
    return start, end


def eight_grams(words):
    return {" ".join(words[k:k + 8]) for k in range(len(words) - 7)}


def flag(w):
    if (ROOT.search(w) or w in GUARD or w in FILE or w in HIDE or w in ENTRUST
            or w in BY_HEART or HIDE_COMMAND.match(w)):
        return 1
    if w in SERVANT:
        return 2
    return 3 if w in HAYDAR else 0


def is_haydar_ali(words, j):
    return (words[j].endswith(norm("حیدرعلی")) or words[j + 1:j + 2] == [ALI]
            or words[j + 1:j + 3] == [QABL, ALI])


# ---------------------------------------------------------------- invented examples

EXAMPLES = [
    ("این الواح را در محل محفوظ بگذارید",
     {"code": "kept", "sense": "safeguard_likely", "mood": "command", "scope": "these"}),
    ("فی لوح عز محفوظ", {"sense": "preserved_tablet"}),
    ("احفظ هذا الکتاب ثم اقرأه",
     {"code": "command_form", "sense": "memorize_likely", "scope": "this_one"}),
    ("یا الهی احفظ عبادک", None),
    ("اللهم احفظ احباءک بکتابک", {"sense": "prayer"}),
    ("حفظ نفوس لازم و الواح", {"sense": "people"}),
    ("احکام کتاب را حفظ نمائید", {"sense": "observe"}),
    ("از قبل در حفظ کتاب بشما نوشته شد",
     {"code": "noun", "sense": "open", "mood": "mention", "correspondence": "earlier_from_here"}),
    ("اینکه در باره حفظ الواح مرقوم داشتید", {"mood": "mention", "correspondence": "you_wrote"}),
    ("نوشتجات را نگاه دارید", {"code": "keep_persian", "mood": "command", "scope": "plural"}),
    ("نوشتجات را نگاه کنید", None),
    ("مکتوب را از بر بخوانید", {"code": "by_heart", "sense": "memorize_likely"}),
]


def self_check():
    bad = []
    for n, (text, want) in enumerate(EXAMPLES, 1):
        words, _ = flatten(text.split())
        got = next((h for h in (read_hit(words, i) for i in range(len(words))) if h), None)
        if (got is None) != (want is None):
            bad.append("example %d: %s" % (n, "missed" if got is None else "false hit"))
        elif want:
            bad += ["example %d: %s is %s" % (n, k, got[k]) for k in want if got[k] != want[k]]
    checks = [
        ("years range", years("1873-77"), (1873, 1877)),
        ("years month", years("1882-05-19"), (1882, 1882)),
        ("years hijri", years("1299"), (1881, 1882)),
        ("years about", years("ca. 1885"), (1883, 1887)),
        ("years blank", years(""), None),
        ("name", recipient_keys("\u1e24ay\u1e0dar-\u2018Al\u00ed"), ["haydar ali"]),
        ("codex", {k: sorted(v) for k, v in codices(
            '<a href="x">INBA98:174.06-176.13</a>, BLIB_Or11097#065').items()},
         {"INBA98": [174], "BLIB_Or11097": [65]}),
        ("codex folio", sorted(codices("Berlin3655.116r-117v, NLAI_BH1.171x")),
         ["Berlin3655", "NLAI_BH1"]),
    ]
    bad += ["%s: %r" % (name, got) for name, got, want in checks if got != want]
    return bad


# ---------------------------------------------------------------- main

ASSUMES = {
    "A": "catalogue recipient; catalogue dates",
    "B": "catalogue recipient; that it is earlier",
    "C": "that it is the same person; that it is earlier unless dated so",
    "D": "that the unrecorded recipient is this person; that it is earlier unless dated so",
}


def level(who, when, named):
    if when == "later":
        return "X" if who == "same" else "-"
    if who == "same":
        return "A" if when == "earlier" else "B"
    if who == "similar" or (who == "blank" and named):
        return "C"
    return "D" if who == "blank" else "-"


def show(raw, where):
    sys.stdout.reconfigure(encoding="utf-8")
    pin, _, par = where.partition(":")
    for p, n, tokens in scan(raw):
        if p == pin and n == int(par):
            print(" ".join("%s[%d]" % (t, k) for k, t in enumerate(tokens, 1)))
            return
    print("not found: " + where)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--show", metavar="PIN:PARAGRAPH")
    args = ap.parse_args()
    if args.show:
        show(args.raw, args.show)
        return
    args.out.mkdir(parents=True, exist_ok=True)
    failures = self_check()

    # Catalogue and record list
    catalog, seen = {}, Counter()
    for row in load_csv(args.raw / "catalog.csv"):
        pin = (row.get("PIN") or "").strip()
        catalog[pin] = row
        if pin.startswith("BH"):
            seen["rows"] += 1
            for c in EXPECTED:
                if c != "rows" and (row.get(c) or "").strip():
                    seen[c] += 1
    records = {r["pin"]: r for r in load_csv(args.raw / "records.csv")}
    meta = {}
    for pin, r in records.items():
        row = catalog.get(pin) or catalog.get(r["family"]) or {}
        dates, source = years(row.get("Date")), "date"
        if dates is None:
            dates, source = years(row.get("Period")), "period"
        meta[pin] = {"family": r["family"], "panel": r["panel"], "lang": r["lang"],
                     "words": int(r["words"] or 0), "keys": recipient_keys(row.get("Recipient")),
                     "recipient": clean(row.get("Recipient")), "dates": dates,
                     "date_source": source if dates else "", "codices": codices(row.get("Manuscripts"))}

    # The sentence in BH00383
    own = {p for p, m in meta.items() if p == TARGET or m["family"] == TARGET}
    paragraphs = []
    for pin, par, tokens in scan(args.raw):
        if pin in own:
            paragraphs.append((pin != TARGET, pin, par) + flatten(tokens))
    paragraphs.sort(key=lambda p: p[:3])
    anchor, known = None, set()
    for _, pin, par, words, place in paragraphs:
        span = find_phrase(words, ANCHOR)
        if span:
            gather = find_phrase(words, GATHER)
            anchor = {"pin": pin, "paragraph": par, "first_word": place[span[0]],
                      "last_word": place[span[1]], "ending_found": bool(find_phrase(words, ANCHOR_TAIL)),
                      "gather_words": [place[gather[0]], place[gather[1]]] if gather else None,
                      "words_between": span[0] - gather[1] - 1 if gather else None}
            known = eight_grams(words[max(0, span[0] - 30):span[1] + 31])
            break
    empty = {"keys": [], "recipient": "", "dates": None, "date_source": "", "codices": {}}
    target = meta.get(TARGET) or (meta[sorted(own)[0]] if own else empty)
    for m in meta.values():
        m["who"] = compare_names(m["keys"], target["keys"])
        m["when"] = relation(m["dates"], target["dates"])

    # Every place in the corpus
    hits, servants, named, cache = [], set(), set(), {}
    for pin, par, tokens in scan(args.raw):
        words, place, hot, haydar = [], [], [], []
        for k, token in enumerate(tokens, 1):
            item = cache.get(token)
            if item is None:
                item = cache[token] = tuple((w, flag(w)) for w in split_norm(token))
            for w, kind in item:
                if kind == 1:
                    hot.append(len(words))
                elif kind == 2:
                    servants.add(pin)
                elif kind == 3:
                    haydar.append(len(words))
                words.append(w)
                place.append(k)
        if any(is_haydar_ali(words, j) for j in haydar):
            named.add(pin)
        if pin not in meta:
            continue
        for i in hot:
            h = read_hit(words, i)
            if h:
                h.update(pin=pin, paragraph=par, word=place[i],
                         wording=digest(" ".join(words[max(0, i - 3):i + 4]))[:10],
                         copy="yes" if eight_grams(words[max(0, i - 8):i + 9]) & known else "no")
                hits.append(h)
    for h in hits:
        m = meta[h["pin"]]
        lo, hi = m["dates"] or ("", "")
        lev = level(m["who"], m["when"], h["pin"] in named)
        if m["panel"] != "BH" or m["family"] == TARGET or h["copy"] == "yes":
            lev = "-"
        h.update(family=m["family"], panel=m["panel"], lang=m["lang"], recipient=m["recipient"],
                 who=m["who"], when=m["when"], date_from=lo, date_to=hi,
                 date_source=m["date_source"], servant="yes" if h["pin"] in servants else "no",
                 level=lev, assumes=ASSUMES.get(lev, ""),
                 shared_codices=shared_codices(m["codices"], target["codices"]))

    # How the rule reads the sentence itself, and anything else in BH00383
    anchor_reading, inside = None, []
    for h in hits:
        if h["family"] != TARGET:
            continue
        if (anchor and h["pin"] == anchor["pin"] and h["paragraph"] == anchor["paragraph"]
                and anchor["first_word"] <= h["word"] <= anchor["last_word"]):
            if anchor_reading is None:
                anchor_reading = {k: h[k] for k in ("word", "code", "sense", "mood", "scope",
                                                    "correspondence", "handling")}
        else:
            inside.append("%s:%d:%d %s %s" % (h["pin"], h["paragraph"], h["word"], h["sense"], h["mood"]))

    order = {"A": 0, "B": 1, "C": 2, "D": 3, "X": 4}
    leads = [h for h in hits if h["level"] in order and h["instruction"] == "yes"]
    leads.sort(key=lambda h: (order[h["level"]], h["pin"], h["paragraph"], h["word"]))
    mentions = [h for h in hits if h["level"] in ("A", "B") and h["instruction"] == "no"
                and h["sense"] in OPEN_SENSES]

    # Comparison 1: recipients with a similar amount of surviving text
    pool_words, pool_hit = Counter(), set()
    for m in meta.values():
        if m["panel"] == "BH" and m["family"] != TARGET:
            for k in m["keys"]:
                pool_words[k] += m["words"]
    for h in hits:
        if h["panel"] == "BH" and h["instruction"] == "yes" and h["family"] != TARGET and h["copy"] == "no":
            pool_hit.update(meta[h["pin"]]["keys"])
    size = sum(pool_words[k] for k in target["keys"])
    peers = [k for k in pool_words if k not in target["keys"] and size / 2 <= pool_words[k] <= size * 2]
    peers = peers if size else []
    comparison = {"words_to_this_recipient": size, "similar_recipients": len(peers),
                  "of_these_with_an_instruction": sum(k in pool_hit for k in peers),
                  "enough": len(peers) >= 10}

    # Comparison 2: other places that say this subject was written about earlier
    by_key = defaultdict(set)
    for h in hits:
        if h["panel"] == "BH" and h["instruction"] == "yes":
            for k in meta[h["pin"]]["keys"]:
                by_key[k].add(h["pin"])
    units, skipped, backrefs = {}, 0, []
    for h in hits:
        if (h["panel"] != "BH" or h["family"] == TARGET or h["copy"] == "yes"
                or h["sense"] not in OPEN_SENSES or h["correspondence"] != "earlier_from_here"):
            continue
        m = meta[h["pin"]]
        usable = bool(m["keys"] and m["dates"])
        found = {"earlier": False, "later": False}
        for k in m["keys"]:
            for other in by_key[k]:
                rel = relation(meta[other]["dates"], m["dates"])
                if meta[other]["family"] != h["family"] and rel in found:
                    found[rel] = True
        backrefs.append(dict(h, usable="yes" if usable else "no",
                             earlier_found="yes" if found["earlier"] else "no",
                             later_found="yes" if found["later"] else "no"))
        if usable:
            old = units.get(h["family"], (False, False))
            units[h["family"]] = (old[0] or found["earlier"], old[1] or found["later"])
        else:
            skipped += 1
    calibration = {"tablets": len(units), "with_earlier_instruction": sum(u[0] for u in units.values()),
                   "with_later_instruction": sum(u[1] for u in units.values()),
                   "places_without_recipient_or_date": skipped, "enough": len(units) >= 10}

    # Directions of correspondence
    groups = defaultdict(list)
    for h in hits:
        if h["copy"] == "no" and h["family"] != TARGET:
            group = h["panel"] + ("_servant" if h["servant"] == "yes" and h["panel"] == "BH" else "")
            groups[(group, h["correspondence"])].append(h)
    senses = ["safeguard_likely", "both_possible", "memorize_likely", "open", "preserved_tablet",
              "prayer", "people", "observe"]
    dir_columns = (["group", "correspondence", "places", "families", "wordings", "instructions"]
                   + senses + ["these", "this_one", "plural", "single"] + list(HANDLING))
    dir_rows = []
    for (group, direction), rows in sorted(groups.items()):
        out = {"group": group, "correspondence": direction, "places": len(rows),
               "families": len({h["family"] for h in rows}),
               "wordings": len({h["wording"] for h in rows}),
               "instructions": sum(h["instruction"] == "yes" for h in rows)}
        for s in senses:
            out[s] = sum(h["sense"] == s for h in rows)
        kept = [h for h in rows if h["instruction"] == "yes"]     # features of instructions only
        for s in ("these", "this_one", "plural", "single"):
            out[s] = sum(h["scope"] == s for h in kept)
        for s in HANDLING:
            out[s] = sum(s in h["handling"].split(",") for h in kept)
        dir_rows.append(out)
    panel_words = Counter()
    for m in meta.values():
        panel_words[m["panel"]] += m["words"]
    by_panel = {}
    for panel in sorted(panel_words):
        rows = [h for h in hits if h["panel"] == panel and h["instruction"] == "yes"]
        by_panel[panel] = {"instructions": len(rows), "families": len({h["family"] for h in rows}),
                           "wordings": len({h["wording"] for h in rows}),
                           "per_100000_words": round(1e5 * len(rows) / max(1, panel_words[panel]), 2)}

    # Every record to the same or a similarly named person, including those with nothing
    counts, others = Counter(), Counter()
    for h in hits:
        (counts if h["instruction"] == "yes" else others)[h["pin"]] += 1
    pool = []
    for pin, m in sorted(meta.items()):
        if m["who"] in ("same", "similar") and m["family"] != TARGET:
            lo, hi = m["dates"] or ("", "")
            pool.append({"pin": pin, "panel": m["panel"], "recipient": m["recipient"], "who": m["who"],
                         "when": m["when"], "date_from": lo, "date_to": hi,
                         "date_source": m["date_source"], "words": m["words"],
                         "instructions": counts[pin], "other_places": others[pin],
                         "servant": "yes" if pin in servants else "no",
                         "shared_codices": shared_codices(m["codices"], target["codices"])})

    # Shuffled reading list: leads mixed with instructions to other people
    def key(h, label):
        return digest(SEED, label, h["pin"], h["paragraph"], h["word"])
    chosen = sorted((h for h in leads if h["level"] in ("A", "B", "C")),
                    key=lambda h: (order[h["level"]], key(h, "pick")))[:20]
    rest = sorted((h for h in hits if h["panel"] == "BH" and h["level"] == "-" and h["who"] == "other"
                   and h["instruction"] == "yes" and h["copy"] == "no" and h["family"] != TARGET),
                  key=lambda h: key(h, "pick"))[:len(chosen) or 20]
    packet = [{"item": n, "pin": h["pin"], "paragraph": h["paragraph"],
               "from_word": max(1, h["word"] - 25), "to_word": h["word"] + 25}
              for n, h in enumerate(sorted(chosen + rest, key=lambda h: key(h, "order")), 1)]

    columns = ["pin", "paragraph", "word", "family", "panel", "lang", "level", "instruction", "code",
               "sense", "mood", "negated", "object", "object_offset", "scope", "correspondence",
               "handling", "servant", "recipient", "who", "when", "date_from", "date_to",
               "date_source", "shared_codices", "wording", "copy"]
    write_tsv(args.out / "candidates.tsv", ["level"] + [c for c in columns if c != "level"] + ["assumes"],
              leads + mentions)
    write_tsv(args.out / "census.tsv", columns, hits)
    write_tsv(args.out / "backrefs.tsv", columns + ["usable", "earlier_found", "later_found"], backrefs)
    write_tsv(args.out / "directions.tsv", dir_columns, dir_rows)
    write_tsv(args.out / "same_recipient.tsv",
              ["pin", "panel", "recipient", "who", "when", "date_from", "date_to", "date_source",
               "words", "instructions", "other_places", "servant", "shared_codices"], pool)
    write_tsv(args.out / "reading.tsv",
              ["item", "pin", "paragraph", "from_word", "to_word", "keep_or_memorize",
               "who_speaks", "who_is_told", "what_is_to_be_kept", "notes"], packet)

    levels = {x: [h for h in leads if h["level"] == x] for x in order}
    if failures:
        outcome = "self_check_failed"
    elif not own:
        outcome = "target_missing"
    elif not anchor:
        outcome = "sentence_not_found"
    elif not anchor_reading or anchor_reading["correspondence"] != "earlier_from_here":
        outcome = "sentence_misread"
    elif not target["keys"]:
        outcome = "recipient_unknown"
    elif levels["A"]:
        outcome = "earlier_candidates_to_read"
    elif levels["B"]:
        outcome = "undated_candidates_to_read"
    elif levels["C"]:
        outcome = "uncertain_person_only"
    else:
        outcome = "none_found_under_these_rules"
    results = {
        "outcome": outcome,
        "self_check_failures": failures,
        "inputs": {c: {"expected": n, "found": seen[c]} for c, n in EXPECTED.items()},
        "target": {"recipient": target["recipient"], "recipient_keys": target["keys"],
                   "dates": target["dates"], "date_source": target["date_source"],
                   "codices": sorted(target["codices"]), "names_haydar_ali": bool(own & named),
                   "servant_in_text": bool(own & servants)},
        "sentence": anchor,
        "sentence_reading": anchor_reading,
        "elsewhere_in_target": inside,
        "records_to_same_recipient": dict(Counter(
            "%s_%s" % (p["panel"], p["when"]) for p in pool if p["who"] == "same")),
        "levels": {x: {"places": len(v), "wordings": len({h["wording"] for h in v}),
                       "first_40": ["%s:%d:%d" % (h["pin"], h["paragraph"], h["word"]) for h in v[:40]]}
                   for x, v in levels.items()},
        "similar_recipients": comparison,
        "other_back_references": calibration,
        "instructions_by_panel": by_panel,
    }
    with open(args.out / "results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(outcome)


if __name__ == "__main__":
    main()
