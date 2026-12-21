"""Locate potential independent signs. Letter forms are literal, not assumed names."""

import json, re, sys
from collections import Counter, defaultdict
from pathlib import Path
from stage import read
from predict import LETTER_NAMES, GLYPHS
from shapes import TRI, SQR
from gloss import THREE, NUMBER

LETTER_NAMES = [n for n in LETTER_NAMES if n != "زاي"]
assert len(LETTER_NAMES) == len(GLYPHS) == 28


def forms():
    spellings = defaultdict(set)
    for g, s in zip(GLYPHS, LETTER_NAMES):
        base = s.removesuffix("ء")
        spellings[g].add(g)
        for word in {s, base + "ي"} if s.endswith("ء") else {s}:
            for prefix in ["", "و", "ف", "ال", "وال", "فال", "بال", "لل", "ب"]:
                spellings[prefix + word].add(g)
    return spellings


NOUN = re.compile(r"حرف|حروف|كلم[هةت]|اسم|ترتيب|نقط[هة]|لفظ|احرف|استخراج|رمز|استنطاق|صوره|عدد")
LITERAL_FRUIT = re.compile(r"(?<!\w)[بوفكل]?(?:ال)?ثمر[هة]ٴ?(?!\w)")
INTERIOR = re.compile(r"وسط|اوساط|ميان|اواسط")
BEGIN = re.compile(r"الاول|اول[هما]|\bاول\b|ابتدا|نخست|صدر")
END = re.compile(r"الاخر|اخر[هما]|\bاخر\b|انتها|منتهي|خاتم|ذيل|اخير")
EVEN = re.compile(r"\b(?:ال)?(?:نزول|صعود|هبوط|عروج)\b|تنزل|ترقي|صاعد|نازل")
HIN_NAME = re.compile(
    r"حسين ?علي|حسين قبل علي|علي بعد حسين|حروف (?:ال)?حين|اسم (?:ال)?حين|لفظ (?:ال)?حين|حرف (?:ال)?حين"
)
GREATEST = re.compile(r"(?<!\w)(?:ال)?اسم(?:ك|ي)? (?:الله )?(?:ال)?اعظم\b")
MAIN_NAMES = re.compile(
    r"علي ?محمد|علي قبل (?:نبيل|محمد)|(?:نبيل|محمد) بعد علي|سبع[ةه]? (?:حرف|احرف)|حروف (?:ال)?سبع|(?:ال)?احرف (?:ال)?سبع|حسين ?علي|ولا[يئ][تةه] قبل|الولاي[هة] قبل"
)


def inspect(cache, proof=None):
    ls = forms()
    allrows = defaultdict(lambda: defaultdict(Counter))
    marked = defaultdict(list)
    tally = Counter()
    for k, i, t in read(cache):
        a = k[:2]
        tally[a] += 1
        w = t.split()
        observed = set()
        for u in w:
            observed.update(ls.get(u, ()))
        tri = bool(TRI.search(t))
        sq = bool(SQR.search(t))
        fruit = bool(LITERAL_FRUIT.search(t))
        for g in observed:
            c = allrows[a][g]
            c["any"] += 1
            c["fruit"] += int(fruit)
            c["tri"] += int(tri)
            c["sq"] += int(sq)
            c["both"] += int(tri and sq)
            c["both_fruit"] += int(tri and sq and fruit)

        def add(label, snip):
            marked[label].append([k, i])
            if proof:
                pr = snip if isinstance(snip, int) else snip.start()
                print(label, k, i, t[max(0, pr - 51) : pr + 89], file=proof)

        if "ث" in observed:
            key = next(u for u in w if "ث" in ls.get(u, ()))
            pos = (" " + t + " ").find(" " + key + " ")
            add("tha", pos)
            if fruit or tri or sq:
                add("tha_other", pos)
        if tri and sq and (m := EVEN.search(t)):
            add("direction", m)
        if (m := INTERIOR.search(t)) and BEGIN.search(t) and END.search(t) and NOUN.search(t):
            add("positions", m)
        if (m := GREATEST.search(t)) and MAIN_NAMES.search(t):
            add("greatest", m)
        if m := re.search(r"(?<!\w)[وفب]?بعد (?:ال)?حين\b", t):
            add("after", m)
            if HIN_NAME.search(t) or THREE.search(t) or NUMBER.search(t):
                add("time_name_number", m)
        if (
            "ظهور" in t
            and ("محتجب" in t or "مستور" in t or "مخفي" in t or "پنهان" in t)
            and (
                "الفات" in t
                or "اربعة الف" in t
                or "چهار الف" in t
                or "ايقغ" in t
                or "ثلاثه" in t
                or "سه كلمه" in t
                or "ثلثه" in t
                or "الثلاثة" in t
            )
        ):
            add("concealed", t.index("ظهور"))
    return dict(
        paragraphs=tally,
        letters={a: {g: dict(allrows[a][g]) for g in GLYPHS} for a in sorted(tally)},
        locations=marked,
    )


if __name__ == "__main__":
    proof = open(sys.argv[4], "w", encoding="utf8") if len(sys.argv) > 4 else None
    result = {
        role: inspect(cache, proof)
        for role, cache in zip(("primary", "commentary"), sys.argv[1:3])
    }
    Path(sys.argv[3]).write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
