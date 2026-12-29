#!/usr/bin/env python3
"""Survey the Bab's originals for explicit directions to a reader.

Usage: python3 -B study.py RAW OUT

Reads   RAW/records.csv and RAW/forms.tsv
Writes  OUT/results.json            counts only
        OUT/coordinates.tsv         positions and labels, no source prose
        OUT/private/contexts.tsv    short written contexts for close reading

The labels sort passages for reading. They do not decide what a passage means.
The rules are explained in survey.md. Python 3.9 standard library only.
"""
import csv
import hashlib
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

NEAR = 8          # a text noun must stand this close to the verb
WIDE = 15         # a place or a link must stand this close to the verb
FRAME_MIN = 10    # blocks (of 19) that must share a word for it to be "frame"
SUMMARY = "BB00016"
LONGER = "BB00003"
CALIBRATION = (4927, 4928)            # reciting a verse suited to a purpose
NAMED = {                             # passages cited in the supplied notes
    "BB00003": (4927, 4928, 5376, 5377),
    "BB00373": (7, 8, 9),
}
CAPS = {
    "reader_rule": 200, "located_reading": 80, "linked_reading": 80,
    "worked_example": 60, "recitation": 40, "looking": 40, "writing": 40,
    "citation": 40, "known_quotation": 20, "set_aside": 20,
}
READING_TIERS = ("reader_rule", "located_reading", "linked_reading",
                 "recitation", "known_quotation")

# ---------------------------------------------------------------- spelling

FOLD = str.maketrans({
    "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا",
    "ى": "ي", "ی": "ي", "ې": "ي", "ئ": "ي",
    "ؤ": "و", "ک": "ك", "ڪ": "ك",
    "ة": "ه", "ۃ": "ه", "ۀ": "ه", "ہ": "ه",
    "ۂ": "ه", "ھ": "ه", "ە": "ه",
})
LATIN = re.compile(r"[A-Za-z]")


@lru_cache(maxsize=None)
def letters(token):
    """Letters only. Vowel signs, digits and punctuation go; hamzas stay."""
    text = unicodedata.normalize("NFKC", token)
    return "".join(c for c in text if unicodedata.category(c) == "Lo")


@lru_cache(maxsize=None)
def norm(token):
    """Search spelling. A free-standing hamza is kept, so read! differs from affirm."""
    return letters(token).translate(FOLD)


def vocab(text):
    return frozenset(norm(w) for w in text.split())


# -------------------------------------------------------------- vocabulary
# Fixed before any run. Every list passes through norm(), like the sources.

AND_SO = norm("وف")
BY_FOR_AS = norm("بلك")
THE = norm("ال")
FOR_THE = norm("لل")

PERSIAN_CUES = vocab("""
    بخوان بخوانيد بخواند بخوانند بخواني
    بنگر بنگريد بشمار بشماريد بشمارد ببين ببينيد بياب بيابيد بگير بگيريد
    بنويس بنويسيد بنويسد بنويسند نوشتن نوشته نويسد نويسند مينويسد مينويسند
    كتابت استنساخ تحرير""")

# Matched as written, or after one leading "and"/"so" if four letters remain.
VERBS = {
    "read": vocab("""
        اقرأ اقرء اقرؤا اقرءوا اقرأوا اقرؤوا اقرئوا اقرئي
        اقرأه اقرئه اقرءه اقرأها اقرئها اقرءها اقرؤه اقرؤها
        ليقرأ ليقرء ليقرئن ليقرءن ليقرأن ليقرؤن ليقرؤا ليقرءوا ليقرئوا
        لتقرأ لتقرء لتقرئن لتقرءن لتقرأن لتقرؤن لتقرؤا لتقرءوا لتقرئوا
        اتل واتل فاتل اتلوا اتله اتلها اتلوه اتلوها
        ليتل ليتلون ليتلن ليتلوا لتتل لتتلو لتتلون لتتلن لتتلوا
        رتل ورتل فرتل رتلوا
        بخوان بخوانيد بخواند بخوانند بخواني"""),
    "readverb": vocab("""
        تقرأ تقرء تقرؤن تقرءون تقرئون تقرؤا تقرءوا تقرئوا
        يقرأ يقرء يقرؤن يقرءون يقرئون يقرؤا يقرءوا يقرئوا يقرئ
        قرأ قرء قرأت قرئت تتلو يتلو تتلون يتلون تتلوا يتلوا يتلي تتلي
        خواند خوانده ميخواند ميخوانند ميخوانيد ميخواني"""),
    "readnoun": vocab("تلاوت قرائت قراءت تلاوة قرائة قراءة خواندن"),
    "look": vocab("""
        انظر انظروا لينظر لينظرن لتنظرن لتنظرون ارجع ارجعوا
        احسب احسبوا لتحسبن احص احصوا اعدد استخرج استخرجوا ابحث
        لاحظ لاحظوا لتلاحظن خذ وخذ فخذ خذوا
        بنگر بنگريد بشمار بشماريد بشمارد ببين ببينيد بياب بيابيد بگير بگيريد"""),
    "looknoun": vocab("نظر ملاحظه رجوع مراجعه حساب استخراج"),
    "light": vocab("""
        كن كنيد كند كنند نما نمائيد نماييد نمايد نمايند فرما فرمائيد
        شود گردد بايد"""),
    "write": vocab("""
        اكتب اكتبوا ليكتب ليكتبن ليكتبون لتكتبن لتكتبون
        استنسخ استنسخوا انقش انقشوا لتنقشن
        بنويس بنويسيد بنويسد بنويسند"""),
    "writeplain": vocab("""
        يكتب تكتب يكتبون تكتبون يكتبن تكتبن ينقش
        نوشتن نوشته نويسد نويسند مينويسد مينويسند كتابت استنساخ تحرير"""),
    "cite": vocab("""
        كما وكما قال وقال فقال قوله ذكرنا ذكرت فصلنا بينا مذكور المذكور
        چنانچه چنانكه نازل"""),
    "example": vocab("مثلا مثال المثال نمونه"),
}

# Matched after optional and/so, by/for/as, and the article.
NOUNS = {
    "text": vocab("""
        ايه ايات سوره سور باب ابواب حرف حروف احرف كلمه كلمات كتاب اسم اسماء اسما
        دعاء دعا ادعيه سطر سطور صفحه لوح الواح صحيفه صحف بيان خطبه زياره زيارت
        مناجات قران انجيل توريه تورات تفسير هيكل هياكل دائره دوائر جدول"""),
    "gate": vocab("باب ابواب"),
    "book": vocab("كتاب"),
    "word": vocab("حرف حروف كلمه لفظ لفظه"),
    "ord": vocab("""
        اول اولي ثاني ثانيه ثالث ثالثه رابع رابعه خامس خامسه سادس سادسه
        سابع سابعه ثامن ثامنه تاسع تاسعه عاشر عاشره حادي حاديه اخر اخير
        دوم دويم سوم سيم سيوم چهارم پنجم ششم هفتم هشتم نهم دهم يازدهم دوازدهم
        سيزدهم چهاردهم پانزدهم شانزدهم هفدهم هجدهم هيجدهم نوزدهم بيستم"""),
    "link": vocab("""
        مطابق مطابقه مطابقا يطابق طبق موافق يوافق مقابل يقابل ازاء ازاي نظير
        مناسب يناسب مناسبه مناسبت
        فهرست مجمل مجملا اجمال ملخص مختصر خلاصه مفصل مفصلا تفصيل"""),
    "sign": vocab("رمز رموز مرموز اشاره اشارت مفتاح مفاتيح"),
    "repeat": vocab("""
        مره مرات مرتبه دفعه دفعات كره عدد يوم يوما ليله ليل نهار صباح جمعه شهر
        صلوه صلاه نماز روز شب"""),
    "purpose": vocab("اردت اردتم تريد تريدون اراد يريد خواهي خواهيد حاجه حاجت"),
    "spell": vocab("""
        همزه مهمله معجمه منقوطه اعراب اعرابه تشديد مشدده تنوين رسم ممدوده مقصوره"""),
    "three": vocab("ثالث ثالثه ثلثه ثلاثه ثلاث ثلث سوم سيم سيوم سه"),
    "eleven": vocab("يازده يازدهم حاديعشر احدعشر"),
    "one": vocab("حادي حاديه احد احدي"),
}

MUST = vocab("بايد ببايد")
OBLIGE = vocab("""
    كتب وكتب فرض وفرض يجب ويجب وجب ووجب ينبغي وينبغي امر امرتم امرنا اذن
    عليك عليكم عليه""")
CONDITION = vocab("""
    من ومن فمن اذا واذا فاذا لو ولو كلما وكلما متي اگر هر هرگاه هركس هركه""")
NEGATIVE = vocab("لا ولا فلا لم ولم لن ولن ما وما")
TEN = vocab("عشر عشره العشر العشره والعشر والعشره وعشر وعشره")
NAMES = vocab("الاسماء اسماء الاسما")
AN, ANNAHU, KANA = norm("ان"), norm("انه"), norm("كان")
PARTICLES = vocab("ان انه وان وانه فان فانه")
SAY, GOD, ABOVE = norm("قل"), norm("الله"), norm("فوق")

# Words after the verb that mark a familiar Qur'anic sentence
# (96:1, 96:3, 17:14, 73:20, 73:4, 18:27 and 29:45, 26:69 etc., 69:19, 19:12, 2:63).
QUOTES = [tuple(norm(w) for w in phrase.split()) for phrase in (
    "باسم ربك", "بسم ربك", "وربك الاكرم", "كتابك كفي", "ما تيسر",
    "القران ترتيلا", "ما اوحي", "عليهم نبا", "كتابيه", "الكتاب بقوه",
    "ما اتيناكم")]

DIRECT = frozenset(("read", "look", "write"))
CUES = DIRECT | {"readverb", "readnoun", "looknoun", "writeplain", "spell"}
MARKS = frozenset(("cite", "example"))
CUE_WORDS = frozenset().union(*VERBS.values())

# Invented sentences. They test the labels and are not quotations.
SELF_CHECK = [
    ("فاقرأ الآية الثالثة من الكتاب المطابقة لهذا الاسم", "reader_rule"),
    ("بايد آیه سوم را بخواند", "located_reading"),
    ("اقرأ هذه الآية تسع عشرة مرة", "recitation"),
    ("إذا أردت شيئا فاقرأ آية من الكتاب", "recitation"),
    ("اكتب الحرف الأول من الاسم", "writing"),
    ("كما ذكرنا في الباب الثالث", "citation"),
    ("مثلا الحرف الثالث من الكلمة", "worked_example"),
    ("اقرأ باسم ربك الذي خلق", "known_quotation"),
    ("أقرأ الآية الثالثة", "set_aside"),
]


def stems(word):
    out = {word}
    if len(word) > 3 and word[0] in AND_SO:
        out.add(word[1:])
    for s in list(out):
        if len(s) > 3 and s[0] in BY_FOR_AS:
            out.add(s[1:])
    for s in list(out):
        if len(s) > 4 and s[:2] in (THE, FOR_THE):
            out.add(s[2:])
    return out


@lru_cache(maxsize=None)
def labels(word):
    if not word:
        return frozenset()
    verb = {word}
    if len(word) > 4 and word[0] in AND_SO:
        verb.add(word[1:])
    noun = stems(word)
    found = {name for name, words in VERBS.items() if verb & words}
    found |= {name for name, words in NOUNS.items() if noun & words}
    return frozenset(found)


# ----------------------------------------------------------------- reading

def editorial(raw):
    """Mark words with Latin letters or inside closed square brackets."""
    marked = [bool(LATIN.search(t)) for t in raw]
    start = None
    for i, token in enumerate(raw):
        for ch in token:
            if ch == "[" and start is None:
                start = i
            elif ch == "]" and start is not None:
                for k in range(start, i + 1):
                    marked[k] = True
                start = None
    return marked


def around(i, reach, size):
    return [k for k in range(max(0, i - reach), min(size, i + reach + 1)) if k != i]


def nearest(i, positions, reach):
    offsets = [p - i for p in positions if p != i and abs(p - i) <= reach]
    return min(offsets, key=lambda d: (abs(d), d)) if offsets else None


def located(labs):
    """Text nouns with an ordinal within two words, except gate headings."""
    found = []
    for j, lab in enumerate(labs):
        if "text" not in lab or (j <= 1 and "gate" in lab):
            continue
        if any("ord" in labs[k] for k in around(j, 2, len(labs))):
            found.append(j)
    return found


def modal(i, n):
    """Obligation or condition governing an ordinary verb of reading."""
    if i and n[i - 1] in NEGATIVE:
        return None
    before = n[max(0, i - 6):i]
    if any(w in MUST for w in before):
        return "obligation"
    if i and n[i - 1] == AN and any(w in OBLIGE for w in before):
        return "obligation"
    if any(w in CONDITION for w in n[max(0, i - 2):i]):
        return "conditional"
    return None


def hamza_first(token):
    """True for a written first person such as 'I read'."""
    s = letters(token)
    if len(s) > 1 and s[0] in AND_SO:
        s = s[1:]
    return s[:1] == "أ"


def base(word):
    if len(word) > 4 and word[0] in AND_SO and word not in CUE_WORDS:
        return word[1:]
    return word


def scan(raw):
    """Label the passages of one paragraph. Returns hits, side counts, n, labs."""
    mask = editorial(raw)
    n = ["" if m else norm(t) for t, m in zip(raw, mask)]
    labs = [labels(w) for w in n]
    size = len(n)
    extra = Counter()
    for token, m in zip(raw, mask):
        if m:
            extra["editorial_words"] += 1
            if labels(norm(token)) & DIRECT:
                extra["cues_inside_editorial_words"] += 1
    hits = []
    if not any(lab & (CUES | MARKS) for lab in labs):
        return hits, extra, n, labs

    text = [j for j, lab in enumerate(labs) if "text" in lab]
    link = [j for j, lab in enumerate(labs) if "link" in lab]
    place = located(labs)

    def add(i, tier, form, t, p, k):
        span = range(max(0, i - WIDE), min(size, i + WIDE + 1))
        seen = set()
        for s in span:
            seen |= labs[s]
        flags = [f for f in ("sign", "repeat", "purpose", "example") if f in seen]
        if any(labs[s] & {"write", "writeplain"} for s in around(i, 5, size)):
            flags.append("writing_near")
        if any("book" in labs[s] and s + 1 < size and n[s + 1] in NAMES for s in span):
            flags.append("names_book")
        cue = base(n[i])
        if cue in PERSIAN_CUES or form == "light":
            key = tuple(n[max(0, i - 4):i]) + (cue,)
        else:
            key = (cue,) + tuple(n[i + 1:i + 5])
        hits.append({
            "word": i + 1, "tier": tier, "form": form, "cue": cue,
            "text": t, "place": p, "link": k, "flags": flags, "key": key,
            "window": tuple(n[max(0, i - 8):i + 13]),
            "context": " ".join(raw[max(0, i - 12):i] + ["⟦" + raw[i] + "⟧"]
                                + raw[i + 1:i + 21]),
        })

    cues = []
    for i, lab in enumerate(labs):
        if not lab & CUES:
            continue
        if lab & DIRECT:
            kind = "read" if "read" in lab else "look" if "look" in lab else "write"
            form = "direct"
        elif "readverb" in lab:
            kind, form = "read", modal(i, n)
            if form is None:
                extra["reading_verbs_without_direction"] += 1
                continue
        elif lab & {"readnoun", "looknoun"}:
            kind, form = ("read" if "readnoun" in lab else "look"), "light"
            if not any("light" in labs[k] for k in range(i + 1, min(size, i + 3))):
                extra["reading_or_looking_nouns_without_direction"] += 1
                continue
        elif "writeplain" in lab:
            kind, form = "write", "plain"
        else:
            kind, form = "write", "spelling"
            if not any("word" in labs[k] for k in around(i, 4, size)):
                continue
        cues.append((i, kind, form))

    for i, kind, form in cues:
        t = nearest(i, text, NEAR)
        p = nearest(i, place, WIDE)
        k = nearest(i, link, WIDE)
        tail = tuple(n[i + 1:i + 4])
        if kind != "write" and form == "direct" and any(tail[:len(q)] == q for q in QUOTES):
            tier = "known_quotation"
        elif t is None:
            if kind != "write":
                extra["directions_without_text_noun"] += 1
            continue
        elif form == "direct" and hamza_first(raw[i]):
            tier = "set_aside"
        elif kind == "write":
            tier = "writing"
        elif p is not None and k is not None:
            tier = "reader_rule"
        elif p is not None:
            tier = "located_reading"
        elif k is not None:
            tier = "linked_reading"
        else:
            tier = "recitation" if kind == "read" else "looking"
        add(i, tier, form, t, p, k)

    busy = [i for i, _, _ in cues]
    last = -99
    for i, lab in enumerate(labs):
        if not lab & MARKS or i - last <= 5:
            continue
        if any(abs(i - b) <= WIDE for b in busy):
            continue
        if "cite" in lab:
            after = [p - i for p in place if 0 < p - i <= NEAR]
            if after:
                add(i, "citation", "marker", after[0], after[0], nearest(i, link, WIDE))
                last = i
        else:
            t = nearest(i, text, NEAR)
            p = nearest(i, place, WIDE)
            k = nearest(i, link, WIDE)
            if t is not None and (p is not None or k is not None):
                add(i, "worked_example", "marker", t, p, k)
                last = i
    return hits, extra, n, labs


def special(raw, n, labs):
    """Two narrow searches suggested by the pattern at positions 3 and 11."""
    size = len(n)
    out = []
    eleven = [i for i in range(size) if "eleven" in labs[i]
              or ("one" in labs[i] and i + 1 < size and n[i + 1] in TEN)]
    if eleven:
        three = [i for i in range(size) if "three" in labs[i]
                 and not (i + 1 < size and n[i + 1] in TEN)]
        pairs = [(min(a, b), max(a, b)) for a in eleven for b in three
                 if a != b and abs(a - b) <= WIDE]
        for low, high in sorted(pairs):
            if any("text" in labs[k] for k in range(max(0, low - 5), min(size, high + 6))):
                out.append(("three_with_eleven", low))
                break
    for i in range(size - 1):
        if ("word" in labs[i] and n[i + 1] in (AN, ANNAHU)
                and not letters(raw[i + 1]).startswith("آ")):
            out.append(("particle_named", i))
    return out


# ------------------------------------------------- the frame of the Summary

def address(paragraph):
    """Unit and gate of a Summary paragraph, by the rule in README.md."""
    unit, gate = divmod(paragraph - 46, 20)
    return (unit + 1, gate) if 0 <= unit < 19 and gate else None


def ending(n):
    """Particle before the last 'kana' that has at least three words after it."""
    for i in range(len(n) - 4, 0, -1):
        if n[i] == KANA:
            p = n[i - 1]
            if len(p) > 2 and p[0] in AND_SO and p[1:] in (AN, ANNAHU):
                p = p[1:]
            return i - 1, {AN: "an", ANNAHU: "annahu"}.get(p, "other")
    return None, "none"


def frame_features(n):
    words = [w for w in n if w and w not in PARTICLES]
    return set(words) | set(zip(words, words[1:]))


def template(verses):
    """Can a verse's place in the block be told without looking at the particle?"""
    result = {"verses": len(verses)}
    normal = {a: [norm(t) for t in raw] for a, raw in verses.items()}
    opening = sum(n[:2] == [SAY, GOD] and ABOVE in n[2:6] for n in normal.values())
    result["openings_recognized"] = opening
    if len(verses) != 361 or opening < 355:
        result["status"] = "not_tested"
        return result

    readings, written = {}, Counter()
    for a, n in sorted(normal.items()):
        at, reading = ending(n)
        readings[a] = reading
        if reading == "an":
            written[verses[a][at]] += 1
    focus = [a for a in normal if a[1] in (3, 11)]
    result["endings"] = dict(sorted(Counter(readings.values()).items()))
    result["an_by_gate"] = {g: sum(readings[(u, g)] == "an" for u in range(1, 20))
                            for g in range(1, 20)}
    result["an_at_3_and_11"] = sum(readings[a] == "an" for a in focus)
    result["an_elsewhere"] = sum(r == "an" for r in readings.values()) - result["an_at_3_and_11"]
    result["written_forms_of_an"] = dict(sorted(written.items()))

    feats = {a: frame_features(n) for a, n in normal.items()}
    counts = {g: Counter() for g in range(1, 20)}
    for (_, g), f in feats.items():
        counts[g].update(f)

    own, own_focus, ties, moved = 0, 0, 0, []
    for (u, g), verse in sorted(feats.items()):
        scores = {}
        for h in range(1, 20):
            left_out = feats[(u, h)]
            frame = {f for f, c in counts[h].items() if c - (f in left_out) >= FRAME_MIN}
            scores[h] = len(verse & frame) / len(verse | frame) if frame else 0.0
        best = max(scores.values())
        winners = [h for h in scores if scores[h] == best]
        if best > 0 and winners == [g]:
            own += 1
            own_focus += g in (3, 11)
        elif len(winners) > 1:
            ties += 1
        else:
            moved.append([u, g, winners[0]])
    result["placed_at_own_gate"] = own
    result["placed_at_own_gate_3_and_11"] = own_focus
    result["placement_ties"] = ties
    result["placed_at_another_gate_count"] = len(moved)
    result["placed_at_another_gate_first_60"] = moved[:60]

    frames = {g: {f for f, c in counts[g].items() if c >= FRAME_MIN} for g in counts}
    result["frame_features_found_at_one_gate_only"] = {
        g: len(frames[g] - set().union(*(frames[h] for h in frames if h != g)))
        for g in frames}
    others = set().union(*(frames[h] for h in frames if h not in (3, 11)))
    result["frame_features_shared_only_by_3_and_11"] = len((frames[3] & frames[11]) - others)

    if result["an_at_3_and_11"] < 36 or result["an_elsewhere"] > 2:
        result["status"] = "pattern_not_reproduced"
    elif own >= 181 and own_focus >= 19:
        result["status"] = "position_specific_frame"
    else:
        result["status"] = "frame_does_not_identify_position"
    return result


# ------------------------------------------------------------------ output

def stable(hit):
    text = "{}:{}:{}".format(hit["pin"], hit["paragraph"], hit["word"])
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def pick(hits, cap):
    """One passage per formula, taking families in turn, in a fixed hashed order."""
    first = {}
    for h in hits:
        first.setdefault(h["formula"], h)
    families = defaultdict(list)
    for h in first.values():
        families[h["family"]].append(h)
    order = []
    for items in families.values():
        items.sort(key=stable)
        order.extend((k, stable(h), h) for k, h in enumerate(items))
    order.sort(key=lambda row: row[:2])
    return [row[2] for row in order[:cap]], len(first)


def tier_counts(hits):
    out = {}
    for tier in CAPS:
        mine = [h for h in hits if h["tier"] == tier]
        sizes = Counter(h["formula"] for h in mine)
        spread = defaultdict(set)
        for h in mine:
            spread[h["formula"]].add(h["family"])
        out[tier] = {
            "passages": len(mine),
            "paragraphs": len({(h["pin"], h["paragraph"]) for h in mine}),
            "distinct_formulas": len(sizes),
            "formulas_used_more_than_once": sum(c > 1 for c in sizes.values()),
            "formulas_in_two_or_more_families": sum(len(s) > 1 for s in spread.values()),
            "largest_formula": max(sizes.values(), default=0),
            "families": len({h["family"] for h in mine}),
            "by_form": dict(sorted(Counter(h["form"] for h in mine).items())),
        }
    return out


def load_records(path):
    need = {"pin", "family", "panel", "lang", "words"}
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not need <= set(reader.fieldnames or ()):
            sys.exit("records.csv lacks columns: " + ", ".join(
                sorted(need - set(reader.fieldnames or ()))))
        return {r["pin"]: r for r in reader if r["panel"] == "BB"}


def main(raw_dir, out_dir):
    records = load_records(raw_dir / "records.csv")
    if not records:
        sys.exit("records.csv has no rows in panel BB")

    check = []
    for sentence, expected in SELF_CHECK:
        found = scan(sentence.split())[0]
        check.append([expected, found[0]["tier"] if found else "none"])
    check_ok = all(a == b for a, b in check)

    hits, extra, specials = [], Counter(), []
    words, malformed = Counter(), 0
    verses, summary_other, named = {}, [], []
    with open(raw_dir / "forms.tsv", encoding="utf-8-sig", newline="\n") as f:
        for line in f:
            pin, _, rest = line.rstrip("\r\n").partition("\t")
            if pin not in records:
                continue
            cells = rest.split("\t")
            if not re.fullmatch(r"[0-9]+", cells[0].strip()):
                malformed += 1
                continue
            paragraph, raw = int(cells[0]), cells[1:]
            while raw and not raw[-1].strip():
                raw.pop()
            if not raw:
                continue
            words[pin] += len(raw)
            where = {"pin": pin, "family": records[pin]["family"],
                     "lang": records[pin]["lang"], "paragraph": paragraph}
            found, side, n, labs = scan(raw)
            extra.update(side)
            for h in found:
                h.update(where)
                hits.append(h)
            for name, i in special(raw, n, labs):
                specials.append(dict(
                    where, word=i + 1, tier=name, form="", flags=[],
                    key=tuple(n[i:i + 5]),
                    context=" ".join(raw[max(0, i - 8):i + 22])))
            if pin == SUMMARY:
                if address(paragraph):
                    verses[address(paragraph)] = raw
                else:
                    summary_other.append((paragraph, len(raw), " ".join(raw[:30])))
            if paragraph in NAMED.get(pin, ()):
                named.append((pin, paragraph, len(raw), " ".join(raw[:80])))

    def place(h):
        return h["family"], h["pin"], h["paragraph"], h["word"]

    hits.sort(key=place)
    specials.sort(key=place)
    numbers = {}
    for h in hits + specials:
        h["formula"] = numbers.setdefault((h["tier"] in CAPS, h["key"]), len(numbers) + 1)
    spread, repeats = defaultdict(set), Counter()
    for h in hits + specials:
        spread[h["formula"]].add(h["family"])
        repeats[h["formula"]] += 1

    # Five consecutive words shared with a listed passage of another family.
    runs = defaultdict(set)
    for h in hits:
        w = h["window"]
        h["runs"] = [w[i:i + 5] for i in range(len(w) - 4) if all(w[i:i + 5])]
        for run in h["runs"]:
            runs[run].add(h["family"])
    for h in hits:
        h["shared"] = max((len(runs[r]) for r in h["runs"]), default=1)

    calibration = [h for h in hits if h["pin"] == LONGER
                   and h["paragraph"] in CALIBRATION and h["tier"] in READING_TIERS]
    present = sum(pin == LONGER and p in CALIBRATION for pin, p, _, _ in named)
    in_summary = [h for h in hits if h["pin"] == SUMMARY]
    rules = [h for h in hits if h["tier"] == "reader_rule"]
    if not check_ok:
        outcome = "self_check_failed"
    elif not calibration:
        outcome = "not_calibrated"
    elif rules or specials:
        outcome = "candidates_need_reading"
    else:
        outcome = "no_candidate_under_these_rules"

    # Private contexts.
    header = ["section", "pin", "paragraph", "word", "tier", "form", "flags", "formula",
              "formula_passages", "formula_families", "families_sharing_five_words",
              "text", "reader_level", "reader_note"]
    rows = []

    def hit_row(section, h):
        rows.append([section, h["pin"], h["paragraph"], h["word"], h["tier"], h["form"],
                     " ".join(h["flags"]), h["formula"], repeats[h["formula"]],
                     len(spread[h["formula"]]), h.get("shared", ""), h["context"], "", ""])

    def text_row(section, pin, paragraph, length, text):
        rows.append([section, pin, paragraph, 1, "", "", "words={}".format(length),
                     "", "", "", "", text, "", ""])

    for pin, paragraph, length, text in named:
        text_row("named_in_notes", pin, paragraph, length, text)
    for h in in_summary[:100]:
        hit_row("summary_passages", h)
    for paragraph, length, text in summary_other[:150]:
        text_row("summary_outside_the_361_verses", SUMMARY, paragraph, length, text)
    for u in (1, 10, 19):
        for g in (2, 3, 4, 10, 11, 12):
            if (u, g) in verses:
                raw = verses[(u, g)]
                rows.append(["summary_endings", SUMMARY, 46 + 20 * (u - 1) + g,
                             max(1, len(raw) - 13), "", "", "unit={} gate={}".format(u, g),
                             "", "", "", "", " ".join(raw[-14:]), "", ""])
    shown = {}
    for name in ("three_with_eleven", "particle_named"):
        chosen, total = pick([h for h in specials if h["tier"] == name], 60)
        shown[name] = {"formulas": total, "listed": len(chosen)}
        for h in chosen:
            hit_row(name, h)
    for tier, cap in CAPS.items():
        chosen, total = pick([h for h in hits if h["tier"] == tier], cap)
        shown[tier] = {"formulas": total, "listed": len(chosen)}
        for h in chosen:
            hit_row(tier, h)

    results = {
        "summary": {
            "outcome": outcome,
            "meaning": "Labels select passages for reading. No label is a finding of warrant.",
            "reader_rule_formulas_to_read": shown["reader_rule"]["formulas"],
            "summary_frame": None,
        },
        "input": {
            "bab_records": len(records),
            "bab_records_with_text": len(words),
            "families_with_text": len({records[p]["family"] for p in words}),
            "words": sum(words.values()),
            "records_matching_stated_word_count": sum(
                (records[p]["words"] or "").strip() == str(c) for p, c in words.items()),
            "malformed_rows": malformed,
        },
        "self_check": {"passed": check_ok, "expected_and_found": check},
        "calibration": {
            "paragraphs": ["{} {}".format(LONGER, p) for p in CALIBRATION],
            "paragraphs_present": present,
            "reading_passages_found": len(calibration),
        },
        "survey": tier_counts(hits),
        "in_the_longer_work": dict(sorted(Counter(
            h["tier"] for h in hits if h["pin"] == LONGER).items())),
        "in_the_summary": {
            "inside_the_361_verses": sum(address(h["paragraph"]) is not None
                                         for h in in_summary),
            "outside_them": sum(address(h["paragraph"]) is None for h in in_summary),
            "paragraphs_outside_them": len(summary_other),
        },
        "narrow_searches": {
            name: {"passages": sum(h["tier"] == name for h in specials),
                   "families": len({h["family"] for h in specials if h["tier"] == name})}
            for name in ("three_with_eleven", "particle_named")},
        "side_counts": dict(sorted(extra.items())),
        "contexts_listed": shown,
        "summary_frame": template(verses),
    }
    results["summary"]["summary_frame"] = results["summary_frame"]["status"]

    private = out_dir / "private"
    private.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=1)
        f.write("\n")
    with open(out_dir / "coordinates.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["tier", "pin", "family", "lang", "paragraph", "word", "form", "flags",
                    "text_offset", "place_offset", "link_offset", "formula",
                    "formula_passages", "formula_families", "families_sharing_five_words"])
        tiers = list(CAPS) + ["three_with_eleven", "particle_named"]
        for h in sorted(hits + specials, key=lambda h: (tiers.index(h["tier"]),) + place(h)):
            offsets = ["" if h.get(k) is None else h[k] for k in ("text", "place", "link")]
            w.writerow([h["tier"], h["pin"], h["family"], h["lang"], h["paragraph"],
                        h["word"], h["form"], " ".join(h["flags"])] + offsets
                       + [h["formula"], repeats[h["formula"]], len(spread[h["formula"]]),
                          h.get("shared", "")])
    with open(private / "contexts.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    print(json.dumps(results["summary"], ensure_ascii=False))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: python3 -B study.py RAW OUT")
    main(Path(sys.argv[1]), Path(sys.argv[2]))
