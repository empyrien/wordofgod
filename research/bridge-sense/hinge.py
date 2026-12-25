#!/usr/bin/env python3
"""python3 -B hinge.py RAW OUT

Builds reading cards that test joins made at a word with two meanings.
See pivot.md. Python 3.9, standard library, offline. Reads RAW/records.csv and
RAW/forms.tsv, writes only inside OUT. Every word on a card is copied from a
source passage. If too few matched words are found, no cards are written and
supply.tsv says what was missing for each word.
"""
import csv
import gc
import hashlib
import json
import math
import statistics
import sys
import unicodedata
from collections import Counter, defaultdict, namedtuple
from pathlib import Path
from types import SimpleNamespace

SALT = "hinge-1"
CARD_SPLITS = {"0", "2", "4"}   # splits 1 and 3 are left for a replication
AUTHORS = ("BH", "BB")          # 'Abdu'l-Baha counts as "elsewhere", supplies no cards
REACH = 10                      # source words checked on each side of the bridge
SHOWN = 16                      # words on a whole card besides the bridge
CUTS = (6, 7, 8, 9, 10)         # words shown before the bridge
NEAR = 4                        # a cue stands within this many words of the bridge
MIN_FAMILIES = 3                # families in which cue and bridge stand that close
MIN_LIFT = 4.0                  # and how many times more often than by chance
FACTOR = 2.0                    # largest frequency ratio, bridge to control
RUN = 5                         # no run of this length may occur in another family
CAP = 120                       # halves kept per written form, side and meaning
MOST, LEAST = 16, 12            # counted words per language: wanted, required

# Language | written forms | meaning: cue words | meaning: cue words ...
# Compiled from general knowledge of the two languages, not from the collection.
# Arabic forms are also tried with an attached "and". The starred line is the
# word that prompted the study. It is read but never counted.
AMBIGUOUS = """
ar | الفلك فلك | sphere: الشمس القمر النجوم الكواكب السماء الافلاك يسبحون يدور | ark: البحر السفينة نوح ركب اركبوا الحمراء المشحون الامواج
ar | البر | land: البحر الجبال | righteousness: التقوى الاحسان المعروف الخير
ar | الذكر | remembrance: الثناء البيان الفكر التسبيح الشكر | male: الانثى الاناث
ar | الانس انس | mankind: الجن الملائكة | intimacy: القدس الوداد المحبة بساط مجلس محفل
ar | الجنان جنان | gardens: الجنة الرضوان الفردوس الحور | heart: اللسان الاركان القلب القلوب
ar | القدم | pre-eternity: جمال سلطان مالك الازل الحدوث الحادث | foot: الراس اليد الرجل زلت ثبت موضع
ar | الروح روح | spirit: القدس الامين الجسد الجسم | ease: الريحان
ar | العلم علم | knowledge: الحكمة العرفان الجهل العلماء العمل | banner: الراية الرايات نصب منصوب مرفوع
ar | النفس نفس | self: الهوى الامارة المطمئنة | breath: الانفاس النفحات نسيم هبوب
ar | الملك ملك | dominion: الملكوت الجبروت | king: القدوس العادل الملوك الرعية | angel: الملائكة المقرب جبريل
ar | الخلق | creation: الامر السموات الارض الخالق | character: حسن الاخلاق الادب
ar | العين عين | eye: البصر الاذن الدموع بكت السمع | spring: الماء السلسبيل التسنيم الحيوان الكافور
ar | الدين | religion: الدنيا الاسلام المذهب الاديان الايمان | debt: القرض الديون المديون الدراهم
ar | السنة سنة | slumber: النوم | year: الشهر الشهور اشهر | practice: الكتاب الفريضة
ar | الصور صور | trumpet: نفخ ينفخ النفخ الصيحة الناقور | images: الاشكال الهياكل المصور التماثيل الاجسام
ar | المعين معين | flowing: الماء الكوثر السلسبيل | helper: الناصر النصير الحافظ المغيث
ar | الاحد | the One: الواحد الصمد الفرد | Sunday: يوم الاثنين السبت
ar | الحر | heat: البرد الشتاء الصيف | free: العبد الاحرار المملوك
ar | الاجل | appointed term: الموت المسمى المحتوم مسمى | most glorious: الاعظم الاعز الاكرم الاعلى
ar | الكرم | bounty: الجود الفضل الاحسان العطاء | vineyard: العنب الحارس الثمر الاشجار
ar | الحسن | the name Hasan: الحسين الزكي | beauty: الجمال البهاء الوجه
ar | الحب | love: الود العشق المودة القلب | grain: النوى السنبل الزرع الشعير
ar | المنزل منزل | dwelling: البيت المسكن الدار | revealer: الايات الكتاب البينات
ar | الحلم | forbearance: الصبر الوقار العلم | dream: النوم المنام الرؤيا
ar | القدر | decree: القضاء | worth: المنزلة الشان الرتبة
ar | النحل | sects: الملل الاديان | bees: العسل اوحى
ar | السلم | peace: الحرب الصلح | ladder: الدرجات المعراج الصعود
ar | الحجة حجة | proof: البرهان البالغة الدليل | the month: ذي ذو المحرم
ar | الامة | nation: الامم الملة الرسول | handmaid: العبد عبد الاماء
fa | گل | flower: بلبل خار گلشن گلستان بوستان سنبل ریحان | clay: آب خاک طین
fa | سر | secret: اسرار مکنون مخزون مستور باطن غیب | head: پا پای تن بدن گردن دست
fa | عالم | world: آدم امم اهل امکان وجود عوالم | scholar: جاهل عارف فاضل علما علماء زاهد
fa | دور | far: نزدیک مهجور | cycle: کور اکوار ادوار
fa | کور | blind: کر بینا نابینا چشم | cycle: دور اکوار ادوار
fa | شکر | thanks: حمد ثنا نعمت سپاس شاکر | sugar: شهد شیرین قند طوطی تلخ
fa | روح | spirit: جسد جسم بدن قدس قالب | ease: ریحان
fa | قدم | step: راه ثابت گذار گذارد نهاد بردار پا | pre-eternity: جمال سلطان مالک ازل حدوث حادث
fa | ملک | dominion: ملکوت جبروت | king: عادل سلطان ملوک پادشاه رعیت | angel: ملائکه فلک مقرب
fa | فلک | sphere: ماه شمس قمر نجوم افلاک آسمان ملک | ark: سفینه بحر دریا نوح کشتی حمراء
fa | خلق | creation: خدا خالق سموات حق | character: خوش اخلاق خوی نیکو حسن
fa | نفس | self: هوی هوا اماره شیطان | breath: انفاس نسیم دم آه
fa | علم | knowledge: حکمت عرفان جهل معرفت علما | banner: رایت رایات برافراخت مرتفع بلند
fa | قوت | strength: قدرت ضعف اقتدار | sustenance: غذا نان رزق معیشت
fa | سحر | dawn: شب صبح شام نسیم صبا | magic: ساحر سحره معجزه موسی عصا
fa | مهر | love: وفا محبت کین | sun: ماه سپهر آسمان | seal: ختم خاتم مکتوب پاکت
fa | شیر | milk: عسل مادر پستان لبن طفل | lion: گرگ روباه صید بیشه آهو بره
fa | طور | Sinai: سینا موسی مکلم سدره کلیم | manner: این همین
fa | دین | religion: مذهب آیین ایمان دنیا ادیان | debt: قرض ادا ادای دیون مدیون
fa | ذکر | mention: ثنا ثنای بیان فکر | male: انثی اناث
fa | جنان | gardens: رضوان فردوس حور جنت | heart: لسان قلب دل زبان
fa | دار | abode: دنیا آخرت فنا بقا سلام | gallows: حلاج منصور آویختند زدند
fa | منزل | dwelling: مسکن بیت مأوی وارد | revealed: آیات کتاب
fa | معین | helper: ناصر نصیر یاور | flowing: ماء کوثر سلسبیل | fixed: وقت مقدار مدت
fa | قدر | decree: قضا قضای | worth: منزلت شأن مقدار قیمت
fa | جد | effort: جهد کوشش سعی | grandfather: پدر مادر
fa | صور | trumpet: نفخه نفخ | images: اشکال هیاکل
fa | انس | intimacy: قدس مجلس محفل الفت | mankind: جن
fa | حسن | beauty: جمال | the name Hasan: حسین علی
fa | محرم | the month: صفر عاشورا | confidant: راز اسرار حرم
fa | ماه | moon: خورشید آفتاب ستاره | month: سال روز
fa | روان | spirit: جان تن | flowing: آب جوی نهر اشک
fa | بار | load: گران دوش سنگین | fruit: شجر درخت برگ ثمر | time: یک دیگر چند
*fa | هوا | desire: نفس هوس شهوت غرور حرص | air: طیر طیور پرواز مرغ ابر زمین
"""

# Nouns taken to have one usual meaning. The half-card readers check this.
CONTROLS = {
    "ar": """شمس قمر سماء ارض بحر نار نور ليل نهار شجرة ثمرة لوح قلم سجن مدينة
        كتاب رسول نبي موت حياة عدل فضل رحمة قدرة عظمة حكمة محبة عرفان ايمان كوثر
        فردوس نعمة بلاء صبر صلاة صوم جبل حديد سيف طير نسيم عرش كرسي سلطنة قيامة
        شيطان عبد صراط ميزان برهان حزب قوم كلمة بشارة سفينة كوكب مصباح سراج لؤلؤ
        كنز فقير كأس رحيق قميص حجاب افق ورقاء هيكل غفلة ضلال يقين ظلمة سموات قلوب
        آيات الواح انبياء نجوم اثمار اشجار انهار ابواب ملوك ملكوت جبروت تقوى علماء
        فقراء اغنياء نفوس وجوه""",
    "fa": """آفتاب آسمان زمین دریا کتاب قلم لوح شب روز درخت باغ خانه مدینه پدر مادر
        پسر دختر دوست دشمن چشم گوش دل جان دست آتش خاک نان راه سفر مرگ حیات موت محبت
        حکمت معرفت عرفان ایمان رحمت نعمت قدرت عظمت عزت ذلت غفلت نسیم شجر ثمر بحر شمس
        قمر نور ظلمت نار سجن وطن پادشاه فقیر مظلوم رسول نبی شیطان قیامت بهشت کوثر
        چراغ سراج مصباح آینه مرآت گوهر لؤلؤ حجاب پرده افق صبر حزن ناس قوم طیر بلبل
        صحرا جبل شمشیر دنیا آخرت وفا اعمال کلمه آرزو خوف امید""",
}

SAME_LETTER = {
    0x0643: 0x06A9,                                 # Arabic kaf to Persian kaf
    0x064A: 0x06CC, 0x0649: 0x06CC,                 # ya' and alif maqsura to Persian ya'
    0x0629: 0x0647, 0x06D5: 0x0647, 0x06C1: 0x0647, 0x06BE: 0x0647,   # forms of ha'
    0x0671: 0x0627,                                 # alif wasla to alif
}
TYPED_TWO_WAYS = ((chr(0x0643), chr(0x06A9)), (chr(0x064A), chr(0x06CC)))
VOWELS = set(map(chr, range(0x064B, 0x0653))) | {chr(0x0670)}
STOPS = set(".!?:;*") | {chr(0x061F), chr(0x061B), chr(0x06D4)}
NARROW = chr(0x200C)                                # the invisible Persian word divider
AND, THE = chr(0x0648), chr(0x0627) + chr(0x0644)

Word = namedtuple("Word", "lang home tokens senses seed")
Target = namedtuple("Target", "shape entry home")
Site = namedtuple("Site", "digest family author row at token written sense cue band")
Block = namedtuple("Block", "lang number entry seed cut x y")


# ---------------------------------------------------------------- spelling

def fold(token):
    """Letters only, with hamza seats, vowel signs and typing variants removed."""
    plain = unicodedata.normalize("NFKD", token)
    return "".join(c for c in plain if unicodedata.category(c) == "Lo").translate(SAME_LETTER)


def shown(token):
    """The written token without punctuation or digits. Marks and hamzas stay."""
    return "".join(c for c in token
                   if unicodedata.category(c)[0] in "LM" or c == NARROW).strip(NARROW)


PREFIXES = tuple(fold(p) for p in "وبال فبال وال فال بال كال ولل فلل لل ال".split())
WHOLE = {fold(w) for w in "وجود واحد وجه وافق".split()}   # here the first letter is not "and"
LISTED = set()
BARE = {"ar": {}, "fa": {}}
PERSIAN_LETTERS = set("پچژگ")
PERSIAN = {fold(w) for w in """که را از است در این شد شود شده بود نمود نموده هر اگر تا می
    نمی باشد گردد گردید کرد فرمود فرموده""".split()}
NOT_ARABIC = {fold(w) for w in "که را از است نمود نموده می نمی باشد فرموده".split()}
EXPOSED = {fold(w) for w in "کبر طائر".split()}      # the join that prompted the study


def unarticled(word):
    for prefix in PREFIXES:
        if word.startswith(prefix) and len(word) - len(prefix) >= 3:
            return word[len(prefix):]
    return word


def bare(word, lang):
    """The word without article, and in Arabic without "and" before a listed word."""
    out = BARE[lang].get(word)
    if out is None:
        out = unarticled(word)
        if (out == word and lang == "ar" and word[:1] == AND
                and word not in WHOLE and word[1:] in LISTED):
            out = word[1:]
        BARE[lang][word] = out
    return out


def language(lang, words):
    letters = any(PERSIAN_LETTERS & set(w) for w in words)
    if lang == "fa":
        return letters or any(w in PERSIAN for w in words)
    return not letters and not any(w in NOT_ARABIC for w in words)


def mixed_typing(words):
    text = "".join(words)
    return any(one in text and two in text for one, two in TYPED_TWO_WAYS)


def pointed(words):
    return sum(c in VOWELS for w in words for c in w) > 0.5 * len(words)


def digest(*parts):
    return hashlib.sha256("\t".join([SALT, *map(str, parts)]).encode("utf-8")).hexdigest()


# ---------------------------------------------------------------- word lists

def lexicon():
    words, clashes = [], []
    targets, cues = {"ar": {}, "fa": {}}, {"ar": {}, "fa": {}}
    for line in AMBIGUOUS.strip().splitlines():
        lang, forms, *parts = [p.strip() for p in line.split("|")]
        seed, lang = lang.startswith("*"), lang.strip("* ")
        forms = [fold(f) for f in forms.split()]
        entry, home, tokens, senses = len(words), unarticled(forms[0]), [], []
        for form in forms:
            for lead in (("", AND) if lang == "ar" else ("",)):
                token = lead + form
                if token in targets[lang]:
                    clashes.append(token)
                    continue
                targets[lang][token] = Target((lead, form.startswith(THE)), entry, home)
                tokens.append(token)
        for number, part in enumerate(parts):
            name, _, listed = part.partition(":")
            senses.append(name.strip())
            for cue in listed.split():
                cues[lang].setdefault(unarticled(fold(cue)), set()).add((entry, number))
        words.append(Word(lang, home, tokens, senses, seed))
    for lang, text in CONTROLS.items():
        for base in map(fold, text.split()):
            for article in (("", THE) if lang == "ar" else ("",)):
                for lead in (("", AND) if lang == "ar" else ("",)):
                    token = lead + article + base
                    if token in targets[lang]:
                        clashes.append(token)
                        continue
                    targets[lang][token] = Target((lead, bool(article)), None, base)
    LISTED.update(cues["ar"])
    LISTED.update(t.home for t in targets["ar"].values())
    return SimpleNamespace(words=words, targets=targets, cues=cues, clashes=clashes)


def senses_in(L, lang, entry, neighbours):
    table = L.cues[lang]
    return {s for x in neighbours for e, s in table.get(x, ()) if e == entry}


# ---------------------------------------------------------------- input

class Row:
    __slots__ = ("family", "author", "lang", "split", "pin", "par", "raw", "folded", "bare")

    def __init__(self, info, pin, par, raw, folded):
        self.family, self.author, self.lang, self.split = info
        self.pin, self.par, self.raw, self.folded, self.bare = pin, par, raw, folded, None


def load(raw):
    records = {}
    with open(raw / "records.csv", encoding="utf-8-sig", newline="") as handle:
        for r in csv.DictReader(handle):
            pin = r["pin"].strip()
            info = [(r[c] or "").strip() for c in ("family", "panel", "lang", "split")]
            info[0] = info[0] or pin
            records[pin] = tuple(info)
    rows, same, folds, orphans = [], {}, {}, 0
    with open(raw / "forms.tsv", encoding="utf-8-sig", newline="\n") as handle:
        for line in handle:
            cells = line.rstrip("\r\n").split("\t")
            while len(cells) > 2 and not cells[-1].strip():
                cells.pop()
            if len(cells) < 3:
                continue
            pin = cells[0].strip()
            if pin not in records:
                orphans += 1
                continue
            tokens = [same.setdefault(t, t) for t in cells[2:]]
            for t in tokens:
                if t not in folds:
                    folds[t] = fold(t)
            rows.append(Row(records[pin], pin, cells[1].strip(), tokens,
                            [folds[t] for t in tokens]))
    rows.sort(key=lambda r: (r.family, r.pin))   # stable, keeps paragraph order
    return records, rows, orphans


def file_digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as handle:
        for piece in iter(lambda: handle.read(1 << 20), b""):
            h.update(piece)
    return h.hexdigest()


# ---------------------------------------------------------------- counts

def tally(rows, L):
    T = SimpleNamespace(
        words={"ar": Counter(), "fa": Counter()}, total=Counter(), fams=Counter(),
        near=Counter(), triple={}, sites=defaultdict(list),
        books=Counter(), left=Counter(), right=Counter())
    either = set(L.targets["ar"]) | set(L.targets["fa"])
    seen, size, lefts, rights = set(), Counter(), Counter(), Counter()

    def close_family():
        T.fams.update(seen)
        for lang, n in size.items():
            T.books[lang] += 1
        for key, n in lefts.items():
            T.left[key] += n / size[key[0]]
        for key, n in rights.items():
            T.right[key] += n / size[key[0]]
        for box in (seen, size, lefts, rights):
            box.clear()

    current = None
    for number, row in enumerate(rows):
        if row.family != current:
            close_family()
            current = row.family
        f, lang, b = row.folded, row.lang, None
        if row.author in AUTHORS and lang in L.targets:
            b = row.bare = [bare(w, lang) for w in f]
            T.words[lang].update(b)
            T.total[lang] += len(b)
            size[lang] += len(b)
            marks = set()
            for i, x in enumerate(b):
                hit = L.cues[lang].get(x)
                if hit:
                    for p in range(i, min(i + NEAR, len(b))):
                        for pair in hit:
                            marks.add((p, pair))
            for _, pair in marks:
                lefts[lang, pair] += 1
        for i, w in enumerate(f):
            if w not in either:
                continue
            before = f[i - 1] if i else ""
            after = f[i + 1] if i + 1 < len(f) else ""
            key = (before, w, after)
            T.triple[key] = row.family if T.triple.get(key, row.family) == row.family else "*"
            if b is None or w not in L.targets[lang]:
                continue
            T.sites[lang, w].append((number, i))
            seen.add(("has", lang, w))
            seen.add(("next", lang, w, "L", before))
            seen.add(("next", lang, w, "R", after))
            around = {"L": b[max(0, i - NEAR):i], "R": b[i + 1:i + 1 + NEAR]}
            for side, group in around.items():
                for x in group:
                    if x:
                        close = ("near", lang, w, side, x)
                        T.near[close] += 1
                        seen.add(close)
            entry = L.targets[lang][w].entry
            if entry is not None:
                one = senses_in(L, lang, entry, around["L"])
                two = senses_in(L, lang, entry, around["R"])
                for s in two:
                    rights[lang, (entry, s)] += 1
                if one and two and not one & two:
                    seen.add(("both", lang, entry))
    close_family()
    return T


def opportunities(T, L, entry):
    """Expected number, per million random joins between two families of one language,
    where a cue to one meaning precedes the join and the word follows it with a cue
    to another meaning. Every family has equal weight."""
    lang = L.words[entry].lang
    n = T.books[lang]
    if not n:
        return 0.0
    every = range(len(L.words[entry].senses))
    return 1e6 * sum(T.left[lang, (entry, s)] / n * T.right[lang, (entry, t)] / n
                     for s in every for t in every if s != t)


# ---------------------------------------------------------------- halves

def linked(T, lang, token, side, x):
    """Does x habitually stand near this written form, on this side?"""
    key = ("near", lang, token, side, x)
    if T.fams[key] < MIN_FAMILIES:
        return False
    chance = len(T.sites[lang, token]) * NEAR * T.words[lang][x] / T.total[lang]
    return T.near[key] >= MIN_LIFT * chance


def reading(T, L, lang, token, side, nearest):
    """(meaning, cue) shown by the neighbours, nearest first, or None."""
    entry = L.targets[lang][token].entry
    if entry is None:
        for x in nearest[:NEAR]:
            if len(x) >= 3 and linked(T, lang, token, side, x):
                return None, x
        return None
    if L.words[entry].seed and EXPOSED & set(nearest):
        return None
    found = senses_in(L, lang, entry, nearest)
    if len(found) != 1:
        return None
    sense = found.pop()
    for x in nearest[:NEAR]:
        if (entry, sense) in L.cues[lang].get(x, ()) and linked(T, lang, token, side, x):
            return sense, x
    return None


def content(T, lang, words):
    return {x for x in words if len(x) >= 3 and T.words[lang][x] * 1000 < T.total[lang]}


def band(families):
    return 0 if families <= 2 else 1 if families <= 9 else 2


def gather(T, L, rows, lang, token):
    """Usable left and right halves for one written form, one per family and meaning."""
    target, lefts, rights = L.targets[lang][token], {}, {}

    def keep(box, row, number, i, found, side, neighbour, written):
        site = Site(digest(row.pin, row.par, i), row.family, row.author, number, i, token,
                    written, found[0], found[1],
                    band(T.fams["next", lang, token, side, neighbour]))
        key = (row.family, found[0])
        if key not in box or site.digest < box[key].digest:
            box[key] = site

    for number, i in T.sites.get((lang, token), ()):
        row = rows[number]
        f, b, raw = row.folded, row.bare, row.raw
        if row.split not in CARD_SPLITS or i + REACH >= len(f):
            continue
        written = shown(raw[i])
        if VOWELS & set(written):
            continue
        after, after_b = f[i + 1:i + 1 + REACH], b[i + 1:i + 1 + REACH]
        if (not all(after) or target.home in after_b or not language(lang, after)
                or any(STOPS & set(t) for t in raw[i:i + NEAR])):
            continue
        found = reading(T, L, lang, token, "R", after_b)
        if found:
            keep(rights, row, number, i, found, "R", after[0], written)
        if i < REACH:
            continue
        before, before_b = f[i - REACH:i], b[i - REACH:i]
        if (not all(before) or target.home in before_b or not language(lang, before)
                or any(STOPS & set(t) for t in raw[i - NEAR:i])):
            continue
        found = reading(T, L, lang, token, "L", before_b[::-1])
        if not found:
            continue
        # The left half also appears on an intact card, so its own ending is checked.
        if target.entry is not None and senses_in(L, lang, target.entry, after_b) - {found[0]}:
            continue
        if T.triple[before[-1], token, after[0]] != row.family:
            continue
        if content(T, lang, before_b) & content(T, lang, after_b):
            continue
        one = [shown(t) for t in raw[i - REACH:i]]
        two = [shown(t) for t in raw[i + 1:i + 1 + REACH]]
        if mixed_typing(one + [written] + two) or pointed(one) != pointed(two):
            continue
        keep(lefts, row, number, i, found, "L", before[-1], written)

    def trim(box):
        out, count = [], Counter()
        for site in sorted(box.values()):
            if count[site.sense] < CAP:
                count[site.sense] += 1
                out.append(site)
        return out

    return trim(lefts), trim(rights)


def runs(words, start, stop):
    return [tuple(words[p:p + RUN]) for p in range(start, stop - RUN + 1)]


def drop_copies(rows, halves):
    """Keep halves whose every five-word run belongs to one family in the whole collection."""
    def of(site, left):
        start = site.at - REACH if left else site.at
        return runs(rows[site.row].folded, start, site.at + REACH + 1)

    owner = {}
    for lefts, rights in halves.values():
        for left, group in ((True, lefts), (False, rights)):
            for site in group:
                for run in of(site, left):
                    owner[run] = None
    for row in rows:
        f = row.folded
        for p in range(len(f) - RUN + 1):
            run = tuple(f[p:p + RUN])
            if run in owner:
                owner[run] = row.family if owner[run] in (None, row.family) else "*"
    return {key: tuple([s for s in group if all(owner[r] == s.family for r in of(s, left))]
                       for left, group in ((True, pair[0]), (False, pair[1])))
            for key, pair in halves.items()}


# ---------------------------------------------------------------- matching

def meets(T, rows, lang, a, b):
    """May the left half of a be read into the right half of b at their common word?"""
    one, two = rows[a.row], rows[b.row]
    if (one.folded[a.at - 1], a.token, two.folded[b.at + 1]) in T.triple:
        return False
    left = [shown(t) for t in one.raw[a.at - REACH:a.at]]
    right = [shown(t) for t in two.raw[b.at + 1:b.at + 1 + REACH]]
    if mixed_typing(left + [a.written] + right) or pointed(left) != pointed(right):
        return False
    return not (content(T, lang, one.bare[a.at - REACH:a.at])
                & content(T, lang, two.bare[b.at + 1:b.at + 1 + REACH]))


def pairs(T, rows, lang, lefts, rights, used, skip=(), want=None):
    for a in lefts:
        if a.family in used:
            continue
        for b in rights:
            key = (a.author, a.band, b.band)
            if key in skip or (want is not None and key != want):
                continue
            if (b.family in used or b.family == a.family or b.author != a.author
                    or b.written != a.written or b.cue == a.cue
                    or (a.sense is not None and a.sense == b.sense)):
                continue
            if meets(T, rows, lang, a, b):
                yield a, b


def control_for(T, L, rows, halves, lang, token, want, used, homes):
    shape, n = L.targets[lang][token].shape, T.fams["has", lang, token]
    options = []
    for other, t in L.targets[lang].items():
        m = T.fams["has", lang, other]
        if (t.entry is None and t.shape == shape and t.home not in homes
                and m and max(m, n) <= FACTOR * min(m, n)):
            options.append((abs(math.log(m / n)), other))
    for _, other in sorted(options):
        lefts, rights = halves[lang, other]
        for pair in pairs(T, rows, lang, lefts, rights, used, want=want):
            return pair
    return None


REASONS = ("no usable passages showing one meaning before the word and another after it",
           "such passages exist, but no pair passes the join checks",
           "joins exist, but no control of matched frequency and familiarity")


def build(T, L, rows, halves):
    used, homes, blocks, outcome, count = set(), set(), [], {}, Counter()
    order = sorted(range(len(L.words)), key=lambda e: (
        L.words[e].seed, digest("word", L.words[e].lang, L.words[e].home)))
    for e in order:
        word = L.words[e]
        lang = word.lang
        if not word.seed and count[lang] >= MOST:
            outcome[e] = "not needed"
            continue
        if word.home in homes:
            outcome[e] = "already used in the other language"
            continue
        level, block = 0, None
        for token in sorted(word.tokens, key=lambda t: digest("form", lang, t)):
            lefts, rights = halves[lang, token]
            if any(s != t for s in {a.sense for a in lefts} for t in {b.sense for b in rights}):
                level = max(level, 1)
            failed = set()
            for a, b in pairs(T, rows, lang, lefts, rights, used, skip=failed):
                level = 2
                want = (a.author, a.band, b.band)
                y = control_for(T, L, rows, halves, lang, token, want,
                                used | {a.family, b.family}, homes)
                if y is None:
                    failed.add(want)
                    continue
                cut = CUTS[int(digest("cut", lang, token)[:8], 16) % len(CUTS)]
                number = sum(k.lang == lang for k in blocks)
                block = Block(lang, number, e, word.seed, cut, (a, b), y)
                break
            if block:
                break
        if block is None:
            outcome[e] = REASONS[level]
            continue
        blocks.append(block)
        used.update(s.family for s in block.x + block.y)
        homes.update((word.home, L.targets[lang][block.y[0].token].home))
        outcome[e] = "used, not counted" if word.seed else "used"
        if not word.seed:
            count[lang] += 1
    return blocks, outcome, count


def verify(T, L, rows, blocks):
    """Repeat the main conditions on the final choice. Any failure stops the run."""
    def need(ok, what):
        if not ok:
            raise RuntimeError("final check failed: " + what)

    families = [s.family for k in blocks for s in k.x + k.y]
    need(len(families) == len(set(families)), "a family was used twice")
    homes = [L.targets[k.lang][p[0].token].home for k in blocks for p in (k.x, k.y)]
    need(len(homes) == len(set(homes)), "a word was used twice")
    for k in blocks:
        need(k.x[0].sense != k.x[1].sense, "one meaning on both sides")
        need([s.band for s in k.x] == [s.band for s in k.y], "familiarity differs")
        n, m = (T.fams["has", k.lang, p[0].token] for p in (k.x, k.y))
        need(max(n, m) <= FACTOR * min(n, m), "frequency differs")
        for a, b in (k.x, k.y):
            need(a.written == b.written, "the two sources write the word differently")
            for s in (a, b):
                row = rows[s.row]
                need(row.family == s.family and row.folded[s.at] == s.token, "position")
                need(row.split in CARD_SPLITS and row.lang == k.lang
                     and row.author == k.x[0].author, "source")
            need((rows[a.row].folded[a.at - 1], a.token, rows[b.row].folded[b.at + 1])
                 not in T.triple, "a join is a known phrase")
        for card in cards(rows, k):
            whole = card["deck"] in ("W1", "W2")
            need(not whole or len(card["words"]) == SHOWN + 1, "card length")
            need(all(card["words"]), "empty word")
            need(card["words"][card["bridge"] - 1] == card["written"], "bridge position")


# ---------------------------------------------------------------- cards

def cards(rows, k):
    cut, out = k.cut, []
    rest = SHOWN - cut

    def words(site, first, last):
        return [shown(t) for t in rows[site.row].raw[site.at + first:site.at + last]]

    def other_word(site, first, last):
        """A second word to ask about, so that the bridge does not stand out."""
        row = rows[site.row]
        offsets = list(range(first, last))
        long = [o for o in offsets if len(row.bare[site.at + o]) >= 4]
        return min(long or offsets, key=lambda o: digest("ask", row.pin, row.par, site.at + o))

    for arm, (a, b) in (("ambiguous", k.x), ("control", k.y)):
        left, own, new = words(a, -cut, 1), words(a, 1, rest + 1), words(b, 1, rest + 1)
        at = cut + 1
        ask_left = at + other_word(a, -cut, 0)
        ask_own, ask_new = other_word(a, 1, rest + 1), other_word(b, 1, rest + 1)
        first = (k.number % 2 == 0) == (arm == "ambiguous")
        joined, intact = ("W1", "W2") if first else ("W2", "W1")
        kind = "turn" if arm == "ambiguous" else "swap"
        for deck, name, text, ask, bridge, x, y in (
                (joined, kind, left + new, [ask_left, at, at + ask_new], at, a, b),
                (intact, "intact", left + own, [ask_left, at, at + ask_own], at, a, a),
                ("L", "left half", left, [ask_left, at], at, a, None),
                ("R", "right half", [b.written] + new, [1, 1 + ask_new], 1, None, b)):
            out.append({"deck": deck, "kind": name, "arm": arm, "words": text, "ask": ask,
                        "bridge": bridge, "left": x, "right": y, "written": a.written,
                        "block": k})
    return out


COMMON = """Work alone, in the order given, without searching for the text.
Some cards combine words from two passages. Never quote a card as scripture.
Cards were cut by counting words, so a phrase broken off at an edge is not a fault.
"""
WHOLE_CARD = COMMON + """
For each card:
Translation  Translate all the words literally.
Verdict      C  one connected statement, request or address runs through the card
             B  the parts read well, but a new sentence begins with no tie to the first
             N  it does not fit together (give the first word that does not fit)
             U  you cannot decide
Meanings     Say what each listed word means on this card. If it needs more than
             one meaning here, give them all.
Recognized   "no", or the likely source.
"""
HALF_CARD = COMMON + """
For each card:
Translation  Translate all the words literally.
Verdict      C  the words read together, apart from the cut edges
             N  they do not (give the first word that does not fit)
             U  you cannot decide
Meanings     Say what each listed word means on this card. If the card allows more
             than one meaning, give them all and put the likeliest first.
Recognized   "no", or the likely source.
"""


def write_decks(out, rows, L, T, blocks, langs):
    key = ["\t".join(("card", "arm", "kind", "counted", "word_number", "bridge", "bridge_position",
                      "expected_before", "expected_after", "cue_before", "cue_after",
                      "source_before", "source_after", "families_with_word"))]

    def place(site):
        return "" if site is None else "%s %s:%d" % (
            rows[site.row].pin, rows[site.row].par, site.at + 1)

    def meaning(site, k):
        if site is None:
            return ""
        return "single" if site.sense is None else L.words[k.entry].senses[site.sense]

    for lang in langs:
        made = [c for k in blocks if k.lang == lang for c in cards(rows, k)]
        for deck in ("W1", "W2", "L", "R"):
            group = sorted((c for c in made if c["deck"] == deck), key=lambda c: digest(
                "order", lang, deck, c["block"].number, c["arm"], c["kind"]))
            texts = []
            for i, c in enumerate(group, 1):
                name, k = "%s-%s-%02d" % (lang, deck, i), c["block"]
                asked = "   ".join("(%d) %s" % (p, c["words"][p - 1]) for p in c["ask"])
                texts.append("Card %s\n\n%s\n\nListed words: %s\nTranslation:\nVerdict:\n"
                             "Meanings:\nRecognized:\n" % (name, " ".join(c["words"]), asked))
                a, b = c["left"], c["right"]
                key.append("\t".join(map(str, (
                    name, c["arm"], c["kind"], "n" if k.seed else "y", k.number + 1, c["written"],
                    c["bridge"], meaning(a, k), meaning(b, k) if a is not b else "own ending",
                    a.cue if a else "", b.cue if b and b is not a else "", place(a), place(b),
                    T.fams["has", lang, (a or b).token]))))
            head = WHOLE_CARD if deck in ("W1", "W2") else HALF_CARD
            line = "\n" + "-" * 60 + "\n"
            for reader, order in (("a", texts), ("b", texts[::-1])):
                (out / ("%s-%s%s.txt" % (lang, deck, reader))).write_text(
                    head + line + line.join(order), encoding="utf-8")
    (out / "KEY.tsv").write_text("\n".join(key) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- exact chances

def at_least(n, k, p):
    return sum(math.comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(k, n + 1))


def solve(n, k, goal):
    low, high = 0.0, 1.0
    for _ in range(50):
        middle = (low + high) / 2
        if at_least(n, k, middle) < goal:
            low = middle
        else:
            high = middle
    return (low + high) / 2


def interval(n, k):
    """Exact two-sided 95% limits for k of n."""
    return (0.0 if k == 0 else solve(n, k, 0.025),
            1.0 if k == n else solve(n, k + 1, 0.975))


def sign_test(n, k):
    return min(1.0, 2 * at_least(n, max(k, n - k), 0.5))


def self_check():
    checks = (
        fold(chr(0x0623) + chr(0x064E) + chr(0x0628)) == chr(0x0627) + chr(0x0628),
        fold(chr(0x0626)) == fold(chr(0x064A)) == chr(0x06CC),
        fold("12.") == "",
        shown(chr(0x0628) + chr(0x060C)) == chr(0x0628),
        unarticled(fold("والبحر")) == fold("بحر"),
        unarticled(fold("الله")) == fold("الله"),
        runs(list("abcdefg"), 1, 7) == [tuple("bcdef"), tuple("cdefg")],
        sign_test(12, 10) < 0.05 < sign_test(12, 9),
        abs(interval(20, 0)[1] - 0.1684) < 0.001,
        abs(sum(interval(10, 5)) - 1) < 1e-6,
    )
    if not all(checks):
        raise RuntimeError("self-check %d failed" % (checks.index(False) + 1))


# ---------------------------------------------------------------- main

def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: python3 -B hinge.py RAW OUT")
    self_check()
    gc.disable()   # many small tuples, no reference cycles worth collecting
    raw, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)

    L = lexicon()
    records, rows, orphans = load(raw)
    T = tally(rows, L)
    halves = {(lang, token): gather(T, L, rows, lang, token)
              for lang in L.targets for token in L.targets[lang]}
    before = {key: Counter((side, s.sense) for side, group in zip("LR", pair) for s in group)
              for key, pair in halves.items()}
    halves = drop_copies(rows, halves)
    blocks, outcome, count = build(T, L, rows, halves)
    verify(T, L, rows, blocks)
    ready = [lang for lang in ("ar", "fa") if count[lang] >= LEAST]
    if ready:
        write_decks(out, rows, L, T, blocks, ready)

    supply = ["\t".join(("lang", "word", "counted", "meaning", "families_with_word",
                         "halves_before", "halves_after", "halves_before_no_copies",
                         "halves_after_no_copies", "families_with_both_cues_in_place",
                         "opportunities_per_million_joins", "outcome"))]
    for e, word in enumerate(L.words):
        for s, name in enumerate(word.senses):
            found, kept = Counter(), Counter()
            for token in word.tokens:
                found.update(before[word.lang, token])
                kept.update((side, site.sense) for side, group
                            in zip("LR", halves[word.lang, token]) for site in group)
            supply.append("\t".join(map(str, (
                word.lang, word.home, "n" if word.seed else "y", name,
                max([T.fams["has", word.lang, t] for t in word.tokens] or [0]),
                found["L", s], found["R", s], kept["L", s], kept["R", s],
                T.fams["both", word.lang, e], "%.4f" % opportunities(T, L, e), outcome[e]))))
    (out / "supply.tsv").write_text("\n".join(supply) + "\n", encoding="utf-8")

    table = ["n\tk\tlow_95\thigh_95\ttwo_sided_sign_p"]
    for n in range(1, 2 * MOST + 1):
        for k in range(n + 1):
            low, high = interval(n, k)
            table.append("%d\t%d\t%.4f\t%.4f\t%.4f" % (n, k, low, high, sign_test(n, k)))
    (out / "chances.tsv").write_text("\n".join(table) + "\n", encoding="utf-8")

    def middle(values):
        values = list(values)
        return statistics.median(values) if values else None

    balance = {}
    for lang in ready:
        chosen = [k for k in blocks if k.lang == lang and not k.seed]
        for arm in ("x", "y"):
            pair = [getattr(k, arm) for k in chosen]
            balance["%s %s" % (lang, "ambiguous" if arm == "x" else "control")] = {
                "words": len(pair),
                "median families with the word": middle(
                    T.fams["has", lang, a.token] for a, b in pair),
                "median families with the pair before": middle(
                    T.fams["next", lang, a.token, "L", rows[a.row].folded[a.at - 1]]
                    for a, b in pair),
                "median families with the pair after": middle(
                    T.fams["next", lang, b.token, "R", rows[b.row].folded[b.at + 1]]
                    for a, b in pair),
                "median families linking cue and word": middle(
                    T.fams["near", lang, s.token, side, s.cue]
                    for p in pair for side, s in zip("LR", p)),
                "joined cards from the Bab": sum(a.author == "BB" for a, b in pair),
            }
    report = {
        "status": "cards written: " + ", ".join(ready) if ready else "stopped: too few matched words",
        "counted_words": {lang: count[lang] for lang in ("ar", "fa")},
        "required_words_per_language": LEAST,
        "outcomes": {lang: dict(Counter(outcome[e] for e, w in enumerate(L.words)
                                        if w.lang == lang)) for lang in ("ar", "fa")},
        "opportunities_per_million_joins": {
            lang: round(sum(opportunities(T, L, e) for e, w in enumerate(L.words)
                            if w.lang == lang and not w.seed), 4) for lang in ("ar", "fa")},
        "balance": balance,
        "input": {"records": len(records), "paragraphs": len(rows),
                  "tokens": sum(len(r.raw) for r in rows),
                  "paragraphs_without_a_record": orphans,
                  "families_compared": {lang: T.books[lang] for lang in ("ar", "fa")},
                  "sha256": {name: file_digest(raw / name)
                             for name in ("records.csv", "forms.tsv")}},
        "settings": {"salt": SALT, "card_splits": sorted(CARD_SPLITS), "reach": REACH,
                     "shown": SHOWN, "cuts": CUTS, "near": NEAR, "min_families": MIN_FAMILIES,
                     "min_lift": MIN_LIFT, "frequency_factor": FACTOR, "run": RUN, "cap": CAP,
                     "most": MOST, "least": LEAST},
        "listed_forms_skipped_as_duplicates": L.clashes,
    }
    (out / "report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(report["status"], dict(report["counted_words"]))


if __name__ == "__main__":
    main()
