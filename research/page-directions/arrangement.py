#!/usr/bin/env python3
"""Census of directions to place two or more pieces of writing at named places.

Usage: python3 -B arrangement.py RAW OUT

Reads RAW/records.csv and RAW/forms.tsv, and RAW/records.tsv for a count check.
Writes OUT/results.json, OUT/candidates.tsv, OUT/private/contexts.tsv and
OUT/private/key.tsv. Rules, limits and reading instructions: material.md.

Labels are search results. They do not establish what a passage means.
Python 3.9 standard library only. No network, subprocesses or random numbers.
"""

import csv
import hashlib
import json
import math
import re
import sys
import unicodedata
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path

VERSION = "arrangement-1"
BEFORE, AFTER = 20, 40      # words searched on either side of a verb
PAIR = 6                    # a text noun must stand this close to its place
REACH = 15                  # "around it" needs a surface or place this close
MIN_WORDS = 200             # shortest record used in the displaced comparison
MAX_CONTEXTS = 60
MAIN = ("BB", "BH")

# ---------------------------------------------------------------- spelling

SAME = str.maketrans({
    "أ": "ا", "إ": "ا", "آ": "ا",
    "ٱ": "ا",                                         # alif forms
    "ى": "ي", "ی": "ي", "ې": "ي",
    "ئ": "ي",                                         # ya forms
    "ؤ": "و",                                         # waw + hamza
    "ک": "ك", "ڪ": "ك",                     # kaf forms
    "ة": "ه", "ۀ": "ه", "ە": "ه",
    "ہ": "ه", "ھ": "ه", "ۃ": "ه",
    "ۂ": "ه",                                         # ha forms
})
DROPPED = {"ـ", "ء", "ۥ", "ۦ"}
FOLDED = {}
LATIN = re.compile("[A-Za-z]")


def fold(word):
    """Search spelling. Marks, bare hamza and joiners are removed."""
    value = FOLDED.get(word)
    if value is None:
        text = unicodedata.normalize("NFKC", word).translate(SAME)
        value = "".join(c for c in text if c.isalpha() and c not in DROPPED)
        FOLDED[word] = value
    return value


def listed(text):
    return [fold(w) for w in text.split()]


def hamza_first(word):
    """True for forms such as 'aktubu' written with hamza, probably 'I write'."""
    letters = [c for c in unicodedata.normalize("NFKC", word) if c.isalpha()]
    if len(letters) > 1 and letters[0] in ("و", "ف"):
        letters = letters[1:]
    return bool(letters) and letters[0] == "أ"


# --------------------------------------------------------------- word lists
# From general Arabic and Persian grammar, fixed before any corpus was seen.

JOIN = ("", fold("و"), fold("ف"))
OPEN = ("", fold("ب"), fold("ل"), fold("ك"))
DEFINITE = (fold("ال"), fold("بال"), fold("لل"), fold("كال"))
ENDINGS = (fold("ه"), fold("ها"), fold("هم"), fold("هما"))
HA, TA, BA, AL = fold("ه"), fold("ت"), fold("ب"), fold("ال")


ROOT_HA = {fold("وجه")}         # final ha belongs to the root here


def with_ending(base, end):
    if base.endswith(HA) and base not in ROOT_HA:
        base = base[:-1] + TA
    return base + end


def nouns(text, endings=True):
    out = set()
    for base in listed(text):
        for join in JOIN:
            for lead in OPEN + DEFINITE:
                out.add(join + lead + base)
            if endings:
                for lead in OPEN:
                    for end in ENDINGS:
                        out.add(join + lead + with_ending(base, end))
    return out


UNITS = nouns("آية آيات آيتين اسم اسماء اسماي اسمين حرف حروف احرف حرفين "
              "كلمة كلمات كلمتين سورة سور سطر سطور اسطر سطرين دعاء ادعية "
              "رقم ارقام اعداد نام نامها عبارت فقره فقرات طلسم")
UNITS |= set(listed("بسم وبسم فبسم"))

RING = nouns("خاتم", endings=False)
SURFACES = nouns("ورق اوراق ورقة صفحة صفحات كاغذ قرطاس فص نگين عقيق دائرة "
                 "دوائر مربع مثلث مخمس مسدس جدول هيكل هياكل شكل اشكال "
                 "انگشتر كفن") | RING | set(listed("رق الرق"))
PROPHETS = set(listed("النبيين الانبياء انبياء انبياي الرسل رسل المرسلين "
                      "النبوة"))
WORKS = nouns("لوح الواح كتاب صحيفة صحف نسخه مكتوب نامه رقعه عريضه مصحف "
              "دفتر رساله توقيع")
UNITS -= WORKS                  # Persian "letter" can look like "his name"
BOOKS = set(listed("كتب الكتب كتبهم"))

LINES = nouns("سطر خط صفحة خانه", endings=False)
ROWS = set(listed("السطور السطرين الاسطر سطور سطرين اسطر"))
BETWEEN = set(listed("بين وبين مابين ميان"))
ORDINALS = {fold(k): n for n, group in {
    1: "اول اولى", 2: "ثاني ثانية دوم دويم", 3: "ثالث ثالثة سوم سيم",
    4: "رابع رابعة چهارم", 5: "خامس خامسة پنجم", 6: "سادس سادسة ششم",
    7: "سابع سابعة هفتم"}.items() for k in group.split()}

# strong: names a place on a page by itself.
# weak:   needs a surface, work or text noun after it, or a nearby antecedent.
# strict: common outside this subject. Needs a preposition and a surface.
PLACES = {}


def add_places(name, strength, text):
    for base in listed(text):
        for join in JOIN:
            for lead in ("", OPEN[1], OPEN[2]):
                PLACES.setdefault(join + lead + base,
                                  (name, strength, "", lead == BA))
                for end in ENDINGS:
                    PLACES.setdefault(join + lead + with_ending(base, end),
                                      (name, strength, "ending", lead == BA))
            for lead in DEFINITE[:3]:
                PLACES.setdefault(join + lead + base,
                                  (name, strength, "article",
                                   lead.startswith(BA)))


add_places("margin", "strong", "هامش هوامش حاشية حواشي")
add_places("centre", "weak", "وسط مركز ميان")
add_places("around", "weak", "حول اطراف جوانب پيرامون")
add_places("around", "strict", "دور گرد محيط")
add_places("inside", "weak", "داخل درون اندرون جوف")
add_places("inside", "strict", "باطن")
add_places("outside", "weak", "خارج بيرون")
add_places("outside", "strict", "ظاهر")
add_places("above", "weak", "فوق بالا بالاي")
add_places("above", "strict", "اعلى صدر راس")
add_places("below", "weak", "تحت اسفل زير پايين")
add_places("below", "strict", "ذيل")
add_places("right", "weak", "يمين راست")
add_places("right", "strict", "ايمن")
add_places("left", "weak", "يسار شمال چپ")
add_places("left", "strict", "ايسر")
add_places("front", "strict", "وجه رو روي")
add_places("back", "weak", "پشت خلف وراء")
add_places("back", "strict", "ظهر")
add_places("opposite", "weak", "مقابل مقابله تلقاء حذاء محاذي قبال برابر")
add_places("side", "weak", "جانب طرف")
add_places("corner", "weak", "زاوية زوايا گوشه اضلاع ضلع")
add_places("turned", "weak", "معكوس معكوسا منكوس منكوسا مقلوب مقلوبا "
                             "وارونه واژگون")
add_places("start", "strict", "اول ابتداء بداية")
add_places("end", "strict", "آخر انتهاء نهاية")

LEAD = set(listed("في وفي ففي على وعلى فعلى در ودر بر وبر از به الى"))
THAT = set(listed("آن اين آنها"))
LINK = THAT | set(listed("كل هر هذا هذه ذلك تلك دو چهار"))
COUNTS = set(listed("مرة مرات مرتين مرتبه مراتب دفعه دفعات بار كرات عدد "
                    "بعدد"))
THEN = set(listed("ثم بعد بعده بعدها سپس آنگاه"))
FIGURATIVE = nouns("قلب قلوب فؤاد افئدة صدور روح ارواح عرش محفوظ قضاء قدر "
                   "امكان وجود سدره فردوس جنة سماء سموات سماوات مشية ولاية "
                   "توحيد انسان عالم ظهور")
FIGURATIVE |= set(listed("قلبك قلبي قلوبكم فؤادك صدرك"))

DIRECT, COMPOUND, LICENSED = {}, {}, {}


def add_verbs(table, kind, forms, joins=JOIN):
    for form in forms:
        for join in joins:
            table.setdefault(join + fold(form), kind)


ENDS = ("", "ه", "ها", "وا", "وه", "وها", "ن", "نه", "نها")
for stem in ("كتب", "نقش", "رسم", "رقم"):
    add_verbs(DIRECT, "write", ["ا" + stem + e for e in ENDS + ("ي",)])
    add_verbs(DIRECT, "write", [p + stem + e for p in ("لي", "لت")
                                for e in ENDS + ("ون",)])
for stem in ("كتب", "نقش", "رسم"):
    add_verbs(LICENSED, "write", [p + stem + e for p in ("ي", "ت")
                                  for e in ENDS[:7] + ("ون",)])
add_verbs(DIRECT, "write",
          "بنويس بنويسد بنويسند بنويسيد بنگار بنگارند بنگاريد".split())
add_verbs(LICENSED, "write", "نويسد نويسند نويسيد نوشت".split())
add_verbs(DIRECT, "place", (
    "ضع ضعه ضعها ضعوا ضعوه ضعوها ليضع ليضعوا ليضعن لتضع لتضعوا لتضعن "
    "اجعل اجعله اجعلها اجعلوا اجعلوه اجعلوها ليجعل ليجعلوا ليجعلن لتجعل "
    "لتجعلوا لتجعلن بگذار بگذارد بگذارند بگذاريد").split())
for word in listed("وضع وضعه وضعها وضعوا وضعوه وضعوها"):
    DIRECT.pop(word, None)          # "he placed", not "and place"
add_verbs(DIRECT, "act", (
    "اطو اطوه اطوها اطووا اقلب اقلبه اقلبها اقلبوا ادر ادره ادرها اقطع "
    "اقطعه اقطعوا امح امحه امحوا امحوه امحوها الصق الصقه علق علقه علقها "
    "علقوا اغسل اغسله اغسلوا اغسلوه ليمح ليمحوا ليمحن لتمحوا لتمحن ليطو "
    "ليطووا لتطووا ليقطع ليعلق ليعلقوا لتعلقوا بپيچ بپيچند بپيچيد بگردان "
    "بگردانند برگردان برگردانند بچسبان بچسبانند بياويز بياويزند بشوي "
    "بشويند بشوييد").split())
add_verbs(DIRECT, "read", (
    "اقرا اقراه اقراها اقروا اقروه اقروها اقراوا ليقرا ليقروا ليقران "
    "ليقرين لتقرا لتقروا لتقران لتقرين اتل اتلوا بخوان بخواند بخوانند "
    "بخوانيد").split())
add_verbs(LICENSED, "read",
          "يقرا تقرا يقروا تقروا يقرون تقرون خواند خوانند".split())
for kind, text in (
        ("write", "نوشته نقش منقوش مرقوم تحرير رسم مرسوم مكتوب كتابت ثبت حك"),
        ("place", "قرار وضع"),
        ("act", "محو قطع پاره خرق"),
        ("read", "تلاوت قرائت")):
    add_verbs(COMPOUND, kind, text.split(), JOIN[:2])

HAMZA_COMMANDS = set(listed("ادر ادره ادرها الصق الصقه"))
AUXILIARY = set(listed(
    "شود شوند گردد گردند نمايد نمايند نماييد نما كند كنند كنيد كن دهد "
    "دهند دهيد ده دارند داريد دار فرمايند فرماييد فرما"))
IF_WORDS = set(listed("من ومن فمن اذا واذا فاذا اگر واگر هرگاه"))
LICENCE = set(listed(
    "فرض وجب يجب ينبغي اذن اذنا امرنا امرتم امركم يأمركم اراد ارادوا اردت "
    "اردتم يريد شئت شئتم استطاع احب يحب بايد بايست لازم واجب"))
WISHES, THAT_ONE = fold("شاء"), fold("ان")
REPORT = {join + word for join in JOIN for word in listed(
    "كتب كتبت كتبنا كتبوا كتبه كتبها مكتوب مكتوبا مكتوبة منقوش منقوشا "
    "منقوشة مرقوم مرقوما مرسوم نقش نقشت نوشته نوشتند نوشت نوشتم نوشتيم "
    "مينويسد مينويسند المكتوب المنقوش المرقوم")}
TRIGGERS = set(DIRECT) | set(COMPOUND) | set(LICENSED) | REPORT

RANK = ("paired_places", "two_places", "page_action", "reported_places",
        "within_a_work", "one_place", "counted_writing", "plain_writing",
        "writing_only")
LISTED = RANK[:7]
PLACED = RANK[:3]

# Passages located in the supplied notes. "near" passages concern writing or
# signs. "contrast" passages compare persons to a ring and direct no writing.
ANCHORS = (
    ("BB00105", 13, "near", "a sign for a red Yemeni agate"),
    ("BB00032", 65, "near", "a repeating figure and a row of letters"),
    ("BB00461", 8, "near", "a first and a second verse"),
    ("BH11677", 6, "near", "nineteen repetitions"),
    ("BB00080", 15, "contrast", "ring comparison"),
    ("BB00275", 8, "contrast", "ring comparison with a verb of turning"),
)
QUOTAS = (("page_action", 6), ("reported_places", 6), ("one_place", 3),
          ("counted_writing", 3), ("within_a_work", 2))
MAIN_QUOTA = MAX_CONTEXTS - len(ANCHORS) - sum(q for _, q in QUOTAS)

# ------------------------------------------------------------------- texts


class Text:
    """One record as a flat list of written words with paragraph starts."""

    def __init__(self, paragraphs):
        self.words, self.starts, self.numbers = [], [], []
        for number, tokens in paragraphs:
            self.starts.append(len(self.words))
            self.numbers.append(number)
            self.words.extend(tokens)
        self.size = len(self.words)
        self.modern_by_slot = {}

    def at(self, i):
        return fold(self.words[i]) if 0 <= i < self.size else ""

    def slot(self, i):
        return bisect_right(self.starts, i) - 1

    def bounds(self, slot):
        last = slot + 1 >= len(self.starts)
        return self.starts[slot], self.size if last else self.starts[slot + 1]

    def coordinate(self, i):
        slot = self.slot(i)
        return self.numbers[slot], i - self.starts[slot] + 1

    def window(self, i):
        """Words near i, no further than the adjoining paragraphs."""
        slot = self.slot(i)
        low = self.bounds(max(0, slot - 1))[0]
        high = self.bounds(min(len(self.starts) - 1, slot + 1))[1]
        return max(low, i - BEFORE), min(high, i + AFTER + 1)

    def modern(self, lo, hi):
        """Words in closed square brackets or containing Latin letters."""
        out = set()
        for slot in range(self.slot(lo), self.slot(hi - 1) + 1):
            if slot not in self.modern_by_slot:
                found, opened = set(), None
                start, end = self.bounds(slot)
                for i in range(start, end):
                    word = self.words[i]
                    if "[" in word and opened is None:
                        opened = i
                    if "]" in word and opened is not None:
                        found.update(range(opened, i + 1))
                        opened = None
                    if LATIN.search(word):
                        found.add(i)
                self.modern_by_slot[slot] = found
            out |= self.modern_by_slot[slot]
        return out


# ------------------------------------------------------------------- rules


def licensed(text, i, lo):
    if i > lo and text.at(i - 1) in IF_WORDS:
        return True
    for j in range(max(lo, i - 6), i):
        word = text.at(j)
        if word in LICENCE:
            return True
        if word == WISHES and text.at(j + 1) == THAT_ONE:
            return True
    return False


def trigger(text, i):
    """Return (kind, mood) for the verb at i, or None."""
    word = text.at(i)
    kind = DIRECT.get(word)
    if kind:
        bare = word[1:] if len(word) > 3 and word[0] in JOIN[1:] else word
        if hamza_first(text.words[i]) and bare not in HAMZA_COMMANDS:
            return kind, "first_person"
        return kind, "direct"
    kind = COMPOUND.get(word)
    if kind and text.at(i + 1) in AUXILIARY:
        return kind, "compound"
    kind = LICENSED.get(word)
    if kind:
        if licensed(text, i, text.window(i)[0]):
            return kind, "licensed"
        return ("write", "report") if kind == "write" else None
    return ("write", "report") if word in REPORT else None


def ordinal(word):
    return ORDINALS.get(word[2:] if word.startswith(AL) else word)


def find_places(text, lo, hi, skip):
    """Return surface positions and places as (index, name, anchor, strong)."""
    surfaces = []
    for j in range(lo, hi):
        word = text.at(j)
        if j not in skip and word in SURFACES:
            if not (word in RING and text.at(j + 1) in PROPHETS):
                surfaces.append(j)
    spots = []
    for j in range(lo, hi):
        if j in skip:
            continue
        word = text.at(j)
        usable = j + 1 < hi and j + 1 not in skip
        after = text.at(j + 1) if usable else ""
        if word in LINES and ordinal(after):
            spots.append((j, "line_%d" % ordinal(after), j, True))
            continue
        if word in BETWEEN and after in ROWS:
            spots.append((j, "between_lines", j + 1, True))
            continue
        entry = PLACES.get(word)
        if entry is None:
            continue
        name, strength, bound, has_b = entry
        if strength == "strong":
            spots.append((j, name, None, True))
            continue
        if strength == "strict":
            if not has_b and not (j > lo and text.at(j - 1) in LEAD):
                continue
            if j + 1 in surfaces:
                spots.append((j, name, j + 1, False))
            elif bound == "ending" and any(0 < j - k <= 8 for k in surfaces):
                spots.append((j, name, None, False))
            continue
        anchor = None
        if not bound:
            if j + 1 in surfaces or after in WORKS or after in UNITS:
                anchor = j + 1
            elif after in LINK and j + 2 < hi and j + 2 not in skip:
                second = text.at(j + 2)
                if j + 2 in surfaces or second in WORKS:
                    anchor = j + 2
                elif second in UNITS and after not in THAT:
                    anchor = j + 2
        if anchor is not None:
            spots.append((j, name, anchor, False))
        elif bound or after in THAT:
            if (any(abs(k - j) <= REACH for k in surfaces)
                    or any(j - s[0] <= REACH for s in spots)):
                spots.append((j, name, None, False))
    return surfaces, spots


def is_firm(text, surfaces, spots):
    """A surface, a page term, or a place defined by another piece of text."""
    if surfaces:
        return True
    return any(strong or (anchor is not None and text.at(anchor) in UNITS)
               for _, _, anchor, strong in spots)


def has_two_places(text, i):
    """The measure used identically for every comparison."""
    lo, hi = text.window(i)
    surfaces, spots = find_places(text, lo, hi, text.modern(lo, hi))
    return len({s[1] for s in spots}) >= 2 and is_firm(text, surfaces, spots)


def pair_up(spots, units):
    """Give each place, in order, the nearest unused text noun."""
    free, pairs = list(units), []
    for index, name, _, _ in spots:
        near = [u for u in free if abs(u - index) <= PAIR]
        if near:
            unit = min(near, key=lambda u: (abs(u - index), u))
            free.remove(unit)
            pairs.append((unit, index, name))
    return pairs


def inspect(text, i, kind, mood):
    lo, hi = text.window(i)
    skip = text.modern(lo, hi)
    surfaces, spots = find_places(text, lo, hi, skip)
    anchors = {s[2] for s in spots if s[2] is not None}
    units = [j for j in range(lo, hi) if j != i and j not in skip
             and j not in anchors and text.at(j) in UNITS]
    names = {s[1] for s in spots}
    firm = is_firm(text, surfaces, spots)
    pairs = pair_up(spots, units)
    counted = any(text.at(j) in COUNTS and j not in skip
                  for j in range(max(lo, i - 10), min(hi, i + 16)))
    label = None
    if kind == "act":
        near = [j for j in range(max(lo, i - 4), min(hi, i + 5))
                if j != i and j not in skip
                and (j in surfaces or text.at(j) in WORKS
                     or text.at(j) in BOOKS)]
        label = "page_action" if near else None
    elif kind == "place" and not surfaces:
        label = None
    elif len(names) >= 2:
        if mood == "report":
            label = "reported_places" if firm else None
        elif not firm:
            label = "within_a_work"
        elif len({p[2] for p in pairs}) >= 2:
            label = "paired_places"
        else:
            label = "two_places"
    elif mood == "report" or kind == "place":
        label = None
    elif names:
        label = "one_place"
    elif counted:
        label = "counted_writing"
    elif units or surfaces:
        label = "plain_writing"
    else:
        label = "writing_only"
    marked = {s[0] for s in spots} | anchors
    metaphor = any(text.at(j + step) in FIGURATIVE
                   for j in marked for step in (1, 2))
    between = [s[0] for s in spots]
    then = bool(between) and any(
        text.at(j) in THEN for j in range(min(between), max(between)))
    home = text.slot(i)
    return {"label": label, "two": len(names) >= 2 and firm,
            "surfaces": surfaces, "spots": spots, "units": units,
            "pairs": pairs, "counted": counted, "metaphor": metaphor,
            "then": then,
            "crosses": any(text.slot(s[0]) != home for s in spots)}


# -------------------------------------------------------------- self-check
# Invented sentences. They show that the code follows its stated rules. They
# say nothing about how often real passages would be found or missed.

EXAMPLES = (
    ("Arabic, name in centre and verse around",
     "اكتب الاسم في وسط الدائرة والآية حولها", "paired_places"),
    ("Persian, verb last",
     "در وسط دایره اسم را بنویسند و در اطراف آن آیه را بنویسند",
     "paired_places"),
    ("numbered lines",
     "اكتب في السطر الأول حرف الألف وفي السطر الثاني حرف الباء",
     "paired_places"),
    ("above and below another text",
     "اكتب الاسم فوق الآية والحرف تحتها", "paired_places"),
    ("words quoted without a text noun",
     "ليكتب هو الله في وسط الخاتم وهو الحي فوقه", "two_places"),
    ("one place only", "اكتب الاسم في وسط الخاتم", "one_place"),
    ("count of repetitions", "اكتب هذا الاسم تسع عشرة مرة",
     "counted_writing"),
    ("tablet of the heart", "اكتب على لوح قلبك اسم ربك", "plain_writing"),
    ("engrave on a stone", "باید بر نگین نقش شود", "plain_writing"),
    ("places in a work", "اكتب في وسط الكتاب وتحت اللوح", "within_a_work"),
    ("report of a copyist", "كتب في حاشية الكتاب وفي وسط الصفحة",
     "reported_places"),
    ("fold the leaf", "اطو الورقة", "page_action"),
    ("outward and inward", "هو الظاهر فوق كل شيء والباطن دون كل شيء", None),
    ("ring comparison", "مثل خاتم في يدي أقلبه كيف أشاء", None),
    ("prescribed for you", "كتب عليكم الصيام", None),
)


def best_label(sentence):
    text = Text([(1, sentence.split())])
    labels = []
    for i in range(text.size):
        found = trigger(text, i)
        if found and found[1] != "first_person" and found[0] != "read":
            label = inspect(text, i, *found)["label"]
            if label:
                labels.append(label)
    return min(labels, key=RANK.index) if labels else None


def self_check():
    rows = []
    for name, sentence, expected in EXAMPLES:
        got = best_label(sentence)
        rows.append({"example": name, "expected": expected, "got": got,
                     "pass": got == expected})
    return rows


# ------------------------------------------------------------------- input


def load_meta(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return {row["pin"].strip(): row for row in csv.DictReader(handle)}


def load_forms(path):
    texts, pool = {}, {}
    with path.open(encoding="utf-8-sig") as handle:
        for line in handle:
            parts = line.rstrip("\r\n").split("\t")
            tokens = [pool.setdefault(t, t) for t in parts[2:] if t.strip()]
            if tokens:
                texts.setdefault(parts[0].strip(), []).append(
                    (int(parts[1]), tokens))
    return texts


def check_totals(path, texts):
    """Compare token totals with records.tsv. A mismatch is reported only."""
    tally = Counter()
    if not path.exists():
        return {"file_absent": 1}
    with path.open(encoding="utf-8-sig") as handle:
        for line in handle:
            head = line.split(None, 5)
            if not head:
                continue
            try:
                count = int(head[4])
                total = int(head[5].split(None, count + 1)[count])
            except (IndexError, ValueError):
                tally["unreadable_rows"] += 1
                continue
            have = sum(len(t) for _, t in texts.get(head[0], []))
            tally["same_total" if have == total else "different_total"] += 1
    return dict(tally)


def sha256(path):
    value = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            value.update(block)
    return value.hexdigest()


# ---------------------------------------------------------- output helpers


def digest(*parts):
    joined = "|".join([VERSION] + [str(p) for p in parts])
    return hashlib.sha256(joined.encode("utf-8")).hexdigest()


def write_tsv(path, header, rows):
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in [header] + rows:
            handle.write("\t".join(
                " ".join(str(cell).split()) for cell in row) + "\n")


def sign_test(a, b):
    """Exact two-sided test on families where only one arm has a hit."""
    n = a + b
    if n < 6:
        return None
    tail = sum(math.comb(n, k) for k in range(min(a, b) + 1))
    return min(1.0, 2 * tail / 2 ** n)


def choose(pool, quota, taken, seen):
    """One example per formula, with families taking turns in hashed order."""
    groups = defaultdict(list)
    for event in sorted(pool, key=lambda e: (
            e["metaphor"], -len(e["pairs"]), digest("event", e["pin"], e["i"]))):
        groups[event["family"]].append(event)
    order = sorted(groups, key=lambda f: digest("family", f))
    picked = []
    while len(picked) < quota and any(groups.values()):
        for family in order:
            while groups[family]:
                event = groups[family].pop(0)
                near = any(abs(event["i"] - k) <= AFTER
                           for k in taken[event["pin"]])
                if near or event["formula"] in seen:
                    continue
                picked.append(event)
                seen.add(event["formula"])
                taken[event["pin"]].append(event["i"])
                break
            if len(picked) == quota:
                break
    return picked


def context(text, i):
    starts, parts = set(text.starts), []
    lo, hi = max(0, i - 25), min(text.size, i + 46)
    for j in range(lo, hi):
        if j in starts and j > lo:
            parts.append("¶")
        parts.append(text.words[j])
    return " ".join(parts)


def words_at(text, indices):
    out = []
    for i in indices:
        paragraph, word = text.coordinate(i)
        out.append("%d:%d=%s" % (paragraph, word, text.words[i]))
    return " ".join(out)


# --------------------------------------------------------------- the census


def census(texts, meta):
    events = []
    labels = defaultdict(Counter)
    families = defaultdict(lambda: defaultdict(set))
    aside = defaultdict(Counter)
    arms = defaultdict(lambda: {"directions": 0, "hits": 0,
                                "families": set(), "hit_families": set()})
    observed, displaced = {}, {}
    unlisted_records = 0
    for pin, paragraphs in texts.items():
        row = meta.get(pin)
        if row is None:
            unlisted_records += 1
            continue
        panel, family = row["panel"].strip(), row["family"].strip()
        text = Text(paragraphs)
        previous, site = None, 0
        for i, written in enumerate(text.words):
            if fold(written) not in TRIGGERS:
                continue
            found = trigger(text, i)
            if found is None:
                continue
            kind, mood = found
            if mood == "first_person":
                aside[panel]["first_person_form"] += 1
                continue
            if i in text.modern(i, i + 1):
                aside[panel]["bracketed_or_latin"] += 1
                continue
            if kind == "read":
                hit = has_two_places(text, i)
                result = None
            else:
                result = inspect(text, i, kind, mood)
                hit = result["two"]
            if kind in ("read", "write") and mood != "report":
                arm = arms[(panel, kind)]
                arm["directions"] += 1
                arm["hits"] += hit
                arm["families"].add(family)
                if hit:
                    arm["hit_families"].add(family)
            if (kind == "write" and mood != "report" and panel in MAIN
                    and text.size >= MIN_WORDS):
                other = (i + text.size // 2) % text.size
                observed[family] = observed.get(family, False) or hit
                displaced[family] = (displaced.get(family, False)
                                     or has_two_places(text, other))
            if result is None or result["label"] is None:
                continue
            label = result["label"]
            labels[panel][label] += 1
            families[panel][label].add(family)
            if label not in LISTED:
                continue
            if previous is None or i - previous > AFTER:
                site += 1
            previous = i
            persian = row["lang"].strip() == "fa"
            nearby = range(i - 4, i) if persian else range(i + 1, i + 5)
            paragraph, word = text.coordinate(i)
            events.append({
                "pin": pin, "family": family, "panel": panel,
                "lang": row["lang"].strip(), "split": row["split"].strip(),
                "i": i, "paragraph": paragraph, "word": word,
                "site": "%s-%d" % (pin, site), "label": label, "kind": kind,
                "mood": mood, "verb": written, "pairs": result["pairs"],
                "place_names": " ".join(s[1] for s in result["spots"]),
                "place_words": words_at(text, [s[0] for s in result["spots"]]),
                "unit_words": words_at(text, result["units"]),
                "surface_words": words_at(text, result["surfaces"]),
                "counted": result["counted"], "then": result["then"],
                "metaphor": result["metaphor"], "crosses": result["crosses"],
                "formula": " ".join([fold(written)]
                                    + [text.at(j) for j in nearby]),
            })
    return (events, labels, families, aside, arms, observed, displaced,
            unlisted_records)


def check_anchors(texts, events):
    """Report what the rules find at passages the notes locate."""
    rows = []
    for pin, number, role, note in ANCHORS:
        row = {"pin": pin, "paragraph": number, "role": role, "note": note,
               "present": False, "labels": [], "centre": None}
        text = Text(texts[pin]) if pin in texts else None
        if text and number in text.numbers:
            start, end = text.bounds(text.numbers.index(number))
            verbs = [i for i in range(start, end)
                     if (trigger(text, i) or ("", ""))[0] == "write"]
            row.update(present=True, writing_words=len(verbs),
                       centre=verbs[0] if verbs else start)
            row["labels"] = sorted({e["label"] for e in events
                                    if e["pin"] == pin
                                    and e["paragraph"] == number})
        rows.append(row)
    engraved = False
    if "BB00105" in texts:
        text = Text(texts["BB00105"])
        for i in range(text.size):
            # One paragraph either way allows for a small change of numbering.
            if 12 <= text.coordinate(i)[0] <= 14:
                found = trigger(text, i)
                if found and found[0] == "write":
                    if inspect(text, i, *found)["surfaces"]:
                        engraved = True
                        break
    return rows, engraved


def main():
    if len(sys.argv) != 3:
        print("usage: python3 -B arrangement.py RAW OUT", file=sys.stderr)
        return 2
    raw, out = Path(sys.argv[1]), Path(sys.argv[2])
    private = out / "private"
    private.mkdir(parents=True, exist_ok=True)

    checks = self_check()
    meta = load_meta(raw / "records.csv")
    texts = load_forms(raw / "forms.tsv")
    totals = check_totals(raw / "records.tsv", texts)
    (events, labels, families, aside, arms, observed, displaced,
     unlisted_records) = census(texts, meta)
    anchors, engraved = check_anchors(texts, events)

    # Complete list of candidates, without connected source prose.
    repeats = Counter(e["formula"] for e in events)
    events.sort(key=lambda e: (RANK.index(e["label"]), e["pin"], e["i"]))
    yes = {True: "yes", False: ""}
    write_tsv(out / "candidates.tsv", [
        "pin", "family", "panel", "lang", "split", "paragraph", "word",
        "site", "label", "kind", "mood", "verb", "places", "place_words",
        "text_nouns", "surfaces", "pairs", "count_cue", "then_cue",
        "metaphor_cue", "place_in_other_paragraph", "same_formula"],
        [[e["pin"], e["family"], e["panel"], e["lang"], e["split"],
          e["paragraph"], e["word"], e["site"], e["label"], e["kind"],
          e["mood"], e["verb"], e["place_names"], e["place_words"],
          e["unit_words"], e["surface_words"], len(e["pairs"]),
          yes[e["counted"]], yes[e["then"]], yes[e["metaphor"]],
          yes[e["crosses"]], repeats[e["formula"]]] for e in events])

    # Blinded contexts. Known passages first, so that nothing overlaps them.
    taken, seen, chosen = defaultdict(list), set(), []
    for row in anchors:
        if row["present"]:
            taken[row["pin"]].append(row["centre"])
            chosen.append(("known_" + row["role"], row["pin"], row["centre"]))
    main_events = [e for e in events if e["panel"] in MAIN]
    left = MAIN_QUOTA
    for label in ("paired_places", "two_places"):
        picked = choose([e for e in main_events if e["label"] == label],
                        left, taken, seen)
        left -= len(picked)
        chosen += [(label, e["pin"], e["i"]) for e in picked]
    for label, quota in QUOTAS:
        picked = choose([e for e in main_events if e["label"] == label],
                        quota, taken, seen)
        chosen += [(label, e["pin"], e["i"]) for e in picked]
    chosen.sort(key=lambda c: digest("blind", c[1], c[2]))
    chosen = chosen[:MAX_CONTEXTS]
    blind, key = [], []
    for number, (group, pin, i) in enumerate(chosen, 1):
        text, name = Text(texts[pin]), "C%02d" % number
        paragraph, word = text.coordinate(i)
        blind.append([name, context(text, i), "", "", "", ""])
        key.append([name, group, pin, paragraph, word])
    write_tsv(private / "contexts.tsv",
              ["id", "text", "level", "units_and_places", "stated_order",
               "note"], blind)
    write_tsv(private / "key.tsv",
              ["id", "group", "pin", "paragraph", "word"], key)

    only_here = sum(observed[f] and not displaced[f] for f in observed)
    only_there = sum(displaced[f] and not observed[f] for f in observed)
    main_count = sum(e["label"] in ("paired_places", "two_places")
                     for e in main_events)
    unexpected = [r["pin"] for r in anchors if r["role"] == "contrast"
                  and set(r["labels"]) & set(PLACED)]
    if not texts or not meta or unlisted_records == len(texts):
        outcome = "input_problem"
    elif not all(c["pass"] for c in checks):
        outcome = "self_check_failed"
    elif not engraved:
        outcome = "not_calibrated"
    elif main_count:
        outcome = "candidates_need_reading"
    else:
        outcome = "no_candidate_under_these_rules"

    results = {
        "version": VERSION,
        "outcome": outcome,
        "note": "Labels are search results. Only a reading of the original "
                "can show that a passage directs placement.",
        "self_check": checks,
        "calibration": {
            "engraving_found_at_BB00105_12_to_14": engraved,
            "contrast_passages_labelled_as_placement": unexpected,
            "known_passages": [{k: v for k, v in r.items() if k != "centre"}
                               for r in anchors]},
        "labels": {panel: {label: {
            "occurrences": labels[panel][label],
            "families": len(families[panel][label])}
            for label in RANK} for panel in sorted(labels)},
        "candidate_sites_BB_BH": len({
            e["site"] for e in main_events
            if e["label"] in ("paired_places", "two_places")}),
        "set_aside": {p: dict(c) for p, c in sorted(aside.items())},
        "two_places_near_directions": {
            "%s_%s" % arm: {
                "directions": v["directions"], "with_two_places": v["hits"],
                "families": len(v["families"]),
                "families_with_two_places": len(v["hit_families"])}
            for arm, v in sorted(arms.items())},
        "displaced_window_test_BB_BH": {
            "unit": "main catalogue family",
            "families_compared": len(observed),
            "both": sum(observed[f] and displaced[f] for f in observed),
            "only_near_writing_direction": only_here,
            "only_in_displaced_window": only_there,
            "neither": sum(not observed[f] and not displaced[f]
                           for f in observed),
            "exact_two_sided_p": sign_test(only_here, only_there),
            "minimum_unequal_families": 6},
        "contexts": dict(Counter(group for group, _, _ in chosen)),
        "contexts_total": len(chosen),
        "input": {
            "records_with_text": len(texts), "records_in_csv": len(meta),
            "text_without_csv_row": unlisted_records,
            "words": sum(len(t) for p in texts.values() for _, t in p),
            "totals_against_records_tsv": totals,
            "sha256": {name: sha256(raw / name)
                       for name in ("records.csv", "forms.tsv")},
            "script_sha256": sha256(Path(__file__))},
    }
    with (out / "results.json").open("w", encoding="utf-8") as handle:
        json.dump(results, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    print("%s: %d contexts, %d listed candidates"
          % (outcome, len(chosen), len(events)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
