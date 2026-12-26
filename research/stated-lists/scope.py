#!/usr/bin/env python3
"""Count numbered lists in the original texts and mark those with another typed version.

Usage: python3 -B scope.py RAW OUT

The rule is described in plan.md. In short: a stated number from 3 to 19, followed in
the same paragraph by at least two ordinals (first, second ...) in rising order.
The script counts places and gives coordinates. It does not compare the versions of a
passage, and it never supplies a word that is not in the text.

Only OUT/private/reader.txt contains source text.
Offline, Python 3.9 standard library only.
"""

import csv
import hashlib
import json
import os
import sys
import unicodedata
from array import array
from bisect import bisect_left
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

# ---------------------------------------------------------------- fixed settings

LOW, HIGH = 3, 19            # stated numbers that are considered
NUMBER_TO_LABEL = 60         # most words between the number and the first ordinal
LABEL_TO_LABEL = 250         # most words between one ordinal and the next
LOOK_AHEAD = 3               # later paragraphs searched for a label that seems absent
LARGEST_GAP = 3              # larger gaps are recorded and not scored
FLANK = 40                   # words on each side used to find another version
RUN = 6                      # length of the word runs compared there
COPY_RUN = 8                 # a shared run this long counts as repeating a named passage
MARGIN = 1                   # paragraphs beside a named passage that are also set aside
RESERVED_SPLIT = "4"         # families kept for a later test
AUTHORS = ("BB", "BH")       # panels that can enter the shortlist
PER_FAMILY = 2
PER_STATUS = 20
SHOW_BEFORE, SHOW_AFTER = 40, 80
SEED = "numbered-lists-1"

# Passages named in assessment.md with a catalogue number: record, first, last paragraph.
# BH00132 is named at 7, 35 and 37. The whole stretch is set aside.
NAMED = (
    ("BB00001", 341, 341),
    ("BH00164", 15, 16),
    ("BH00415", 19, 19),
    ("BH01252", 4, 5),
    ("BH00051", 52, 52),
    ("BH00020", 22, 27),
    ("BH00132", 7, 37),
)

# Named in assessment.md without a catalogue number in this folder. Not guessed here.
UNPLACED = (
    "Aqdas paragraph 29 (assessment.md:19)",
    "Series 158, the name supplied between Muhammad and Hasan (assessment.md:58)",
    "Series 249, the name in slot 13 (assessment.md:58)",
    "Series 272, the nineteenth name (assessment.md:58)",
)

INPUTS = ("records.csv", "forms.tsv", "records.tsv")

STAGES = (
    ("records", "Records in the catalogue table"),
    ("texts", "Records with original words"),
    ("paragraphs", "Paragraphs with words"),
    ("words", "Words"),
    ("numbers", "Stated numbers from 3 to 19"),
    ("number_paragraphs", "Paragraphs with such a number"),
    ("ordinal_paragraphs", "Those that also have two different ordinals"),
    ("lists", "Numbered lists found by the rule"),
    ("set_aside", "Lists set aside because of the assessment"),
    ("passages", "Distinct passages left after merging versions"),
    ("complete", "Passages: every ordinal present"),
    ("short", "Passages: one to three ordinals absent"),
    ("short_inside", "Short: a later ordinal is present"),
    ("short_end", "Short: the last ordinals are absent"),
    ("larger gap", "Passages: more than three absent, not scored"),
    ("longer than stated", "Passages: more ordinals than stated"),
    ("unclear", "Passages: absent ordinal occurs elsewhere nearby"),
    ("short_capped", "Short, at most two from a family"),
    ("short_family", "Short, family has another record"),
    ("short_version", "Short, another version matches on both sides"),
    ("short_version_capped", "Short with a version, at most two from a family"),
    ("short_version_open", "The same, outside the reserved families"),
    ("shown_short", "Shortlisted: short"),
    ("shown_complete", "Shortlisted: complete"),
)


def halt(message):
    raise SystemExit("scope.py: " + message)


# ---------------------------------------------------------------- spelling

LETTERS = str.maketrans({
    "ٱ": "ا",                                              # alif wasla
    "ى": "ي", "ی": "ي",                          # forms of ya
    "ک": "ك",                                              # Persian kaf
    "ة": "ه", "ۃ": "ه", "ہ": "ه",      # forms of ha
    "ھ": "ه", "ە": "ه",
})


def normal(word):
    """Search spelling: no vowel signs, hamza seats, joiners or outer punctuation."""
    text = unicodedata.normalize("NFKD", word)
    text = "".join(c for c in text
                   if c != "ـ" and unicodedata.category(c) not in ("Mn", "Me", "Cf"))
    text = text.translate(LETTERS)
    first, last = 0, len(text)
    while first < last and unicodedata.category(text[first])[0] in "PSZ":
        first += 1
    while last > first and unicodedata.category(text[last - 1])[0] in "PSZ":
        last -= 1
    return text[first:last]


def table(rows):
    return {normal(word): value for value, words in rows.items() for word in words.split()}


AR_NUMBERS = table({
    3: "ثلاث ثلاثة ثلثة", 4: "أربع أربعة", 5: "خمس خمسة", 6: "ستة", 7: "سبع سبعة",
    8: "ثمان ثماني ثمانية ثمنية", 9: "تسع تسعة", 10: "عشرة",
})
FA_NUMBERS = table({
    3: "سه", 4: "چهار", 5: "پنج", 6: "شش", 7: "هفت", 8: "هشت", 11: "یازده", 12: "دوازده",
    13: "سیزده", 14: "چهارده", 15: "پانزده", 16: "شانزده", 17: "هفده", 18: "هجده هیجده",
    19: "نوزده",
})
FOLD = normal("گانه")
FA_NUMBERS.update({word + FOLD: value for word, value in list(FA_NUMBERS.items())})
FA_NUMBERS.update({normal("نه") + FOLD: 9, normal("ده") + FOLD: 10})

# First part of 11 to 19. Forms that are doubtful alone are safe before "ten".
TEEN_UNITS = {word: value for word, value in AR_NUMBERS.items() if value < 10}
TEEN_UNITS.update(table({1: "أحد إحدى", 2: "اثنا اثني اثنتا اثنتي", 3: "ثلث", 6: "ست"}))
TEN = {normal("عشر"), normal("عشرة")}

# Common words with the same spelling as a number. Counted under these labels, never used.
AMBIGUOUS = {
    normal("ثلث"): "thulth (a third, or three)",
    normal("ست"): "sitt (six, or a form of 'is')",
    normal("عشر"): "ashr alone (ten, or a tenth)",
    normal("نه"): "nuh (nine, or not)",
    normal("ده"): "dah (ten, village, or give)",
    normal("بسته"): "basta (closed, or by six)",
}
# Used, but flagged because the same letters can mean a fraction or another word.
DOUBTFUL = {normal(word) for word in "خمس سبع تسع ثلثة".split()}

AR_LARGE = {normal(word) for word in (
    "عشرون عشرين ثلاثون ثلاثين ثلثون ثلثين أربعون أربعين خمسون خمسين ستون ستين سبعون سبعين "
    "ثمانون ثمانين تسعون تسعين مائة مئة مائتان مائتين مائتي ألف ألفا ألفان ألفين آلاف ألوف"
).split()}
FA_LARGE = {normal(word) for word in (
    "بیست سی چهل پنجاه شصت هفتاد هشتاد نود صد دویست سیصد هزار هزاران"
).split()}

AR_ORDINALS, ORDINAL_TEENS = {normal("ثان"): 2}, table({1: "حادي حادية"})
for _value, _word in enumerate(
        "أول ثاني ثالث رابع خامس سادس سابع ثامن تاسع عاشر".split(), 1):
    _base = normal(_word)
    for _ending in ("", "ا", "ها", "هم") + (("ه",) if _value > 1 else ()):
        AR_ORDINALS[_base + _ending] = _value
    if 1 < _value < 10:
        ORDINAL_TEENS[_base] = ORDINAL_TEENS[_base + "ه"] = _value
FIRST_FEMININE = normal("أولى")      # accepted only with the article
FA_ORDINALS = table({
    2: "دوم دویم", 3: "سوم سیم سیوم", 4: "چهارم", 5: "پنجم", 6: "ششم", 7: "هفتم",
    8: "هشتم", 9: "نهم", 10: "دهم", 11: "یازدهم", 12: "دوازدهم", 13: "سیزدهم",
    14: "چهاردهم", 15: "پانزدهم", 16: "شانزدهم", 17: "هفدهم", 18: "هجدهم هیجدهم",
    19: "نوزدهم",
})

UNIT, GATE, FROM = normal("واحد"), normal("باب"), normal("من")
# An ordinal straight after one of these is an address, a month or a title.
ADDRESS = {UNIT, normal("ربيع"), normal("جمادى"), normal("نقطة")}


@lru_cache(maxsize=1 << 16)
def bases(word):
    """The word itself, then without attached particles, then without the article."""
    stems = [word]
    if len(word) > 2 and word[0] in "وف":
        stems.append(word[1:])
    for stem in list(stems):
        if len(stem) > 2 and stem[0] in "بلك":
            stems.append(stem[1:])
    found = [(stem, False) for stem in stems]
    found += [(stem[2:], True) for stem in stems
              if len(stem) > 3 and stem[:2] in ("ال", "لل")]
    return tuple(found)


def stems_of(word):
    return [stem for stem, _ in bases(word)]


def light(word):
    """Persian forms lose only an attached 'and': other letters would make false numbers."""
    return (word, word[1:]) if len(word) > 2 and word[0] == "و" else (word,)


def digit_value(word):
    digits = [unicodedata.decimal(c, None) for c in word]
    if not digits or None in digits:
        return None
    return int("".join(map(str, digits))) if len(digits) < 7 else 10 ** 6


def is_large(word):
    return (any(stem in AR_LARGE for stem in stems_of(word))
            or any(stem in FA_LARGE for stem in light(word)))


# ---------------------------------------------------------------- the rule

def at(words, i):
    return words[i] if 0 <= i < len(words) else ""


def in_larger_number(words, i, length):
    """True for the 3 in 23, 103, 300 and so on."""
    after, second = at(words, i + length), at(words, i + length + 1)
    if is_large(after):
        return True
    if after[:1] == "و" and any(stem in TEN for stem in stems_of(after)):
        return True
    if after == "و" and (is_large(second) or any(s in TEN for s in stems_of(second))):
        return True
    before, earlier = at(words, i - 1), at(words, i - 2)
    if words[i][:1] == "و" and is_large(before):
        return True
    return before == "و" and is_large(earlier)


def is_tail(words, i):
    """True for the second word of 11 to 19, which must not be read as a separate ten."""
    return words[i] in TEN and any(stem in TEEN_UNITS or stem in ORDINAL_TEENS
                                   for stem in stems_of(at(words, i - 1)))


def number_at(words, i):
    """(value, length, form) of a stated number from LOW to HIGH, or None."""
    word = words[i]
    if is_tail(words, i):
        return None
    value = digit_value(word)
    if value is not None:                       # a digit that opens a paragraph numbers it
        return (value, 1, "digits") if i > 0 and LOW <= value <= HIGH else None
    stems, length, form = stems_of(word), 1, "word"
    if at(words, i + 1) in TEN:
        value = next((10 + TEEN_UNITS[s] for s in stems if s in TEEN_UNITS), None)
        length = 2
    if value is None:
        length = 1
        if any(stem in AMBIGUOUS for stem in light(word)):
            return None
        for stem in stems:
            if stem in AR_NUMBERS:
                value = AR_NUMBERS[stem]
                form = "word, doubtful" if stem in DOUBTFUL else "word"
                break
    if value is None:
        value = next((FA_NUMBERS[s] for s in light(word) if s in FA_NUMBERS), None)
    if value is None or in_larger_number(words, i, length):
        return None
    return value, length, form


def ordinal_at(words, i):
    """(value, length, is_address) of an ordinal, or None."""
    word, value, length = words[i], None, 1
    pairs = bases(word)
    if at(words, i + 1) in TEN:
        value = next((10 + ORDINAL_TEENS[s] for s, _ in pairs if s in ORDINAL_TEENS), None)
        length = 2 if value is not None else 1
    if value is None:
        for stem, article in pairs:
            if stem in AR_ORDINALS:
                value = AR_ORDINALS[stem]
                break
            if article and stem == FIRST_FEMININE:
                value = 1
                break
    if value is None:
        value = next((FA_ORDINALS[s] for s in light(word) if s in FA_ORDINALS), None)
    if value is None or in_larger_number(words, i, length):
        return None
    before = stems_of(at(words, i - 1))
    address = any(stem in ADDRESS for stem in before)
    if GATE in before and at(words, i + length) == FROM:
        address = address or UNIT in stems_of(at(words, i + length + 1))
    return value, length, address


def kind(word):
    """Non-zero if the word could open a number or an ordinal, or is an ambiguous form."""
    if not word:
        return 0
    if digit_value(word) is not None or word in AMBIGUOUS:
        return 1
    for stem in stems_of(word):
        if (stem in AR_NUMBERS or stem in TEEN_UNITS or stem in AR_ORDINALS
                or stem in ORDINAL_TEENS or stem == FIRST_FEMININE):
            return 1
    return int(any(stem in FA_NUMBERS or stem in FA_ORDINALS for stem in light(word)))


def marks(words, hits):
    """Numbers and ordinals of one paragraph (positions from 0) and what was not used."""
    numbers, ordinals, unused = [], [], Counter()
    for i in hits:
        number = number_at(words, i)
        if number:
            numbers.append((i,) + number)
            continue
        ordinal = ordinal_at(words, i)
        if ordinal:
            if ordinal[2]:
                unused["ordinal in a heading, date or title"] += 1
            else:
                ordinals.append((i, ordinal[0], ordinal[1]))
            continue
        if words[i] in AMBIGUOUS and not is_tail(words, i):
            unused[AMBIGUOUS[words[i]]] += 1
    return numbers, ordinals, unused


def lists_in(numbers, ordinals, later):
    """Apply the rule to one paragraph. `later` holds ordinals of the next paragraphs."""
    starts = [number[0] for number in numbers]

    def nearest(position):
        k = bisect_left(starts, position) - 1
        if k < 0:
            return None
        end = numbers[k][0] + numbers[k][2] - 1
        return k if position - end <= NUMBER_TO_LABEL else None

    found, used, i = [], set(), 0
    while i < len(ordinals):
        here = nearest(ordinals[i][0])
        if ordinals[i][1] > 2 or here is None or here in used:
            i += 1
            continue
        total = numbers[here][1]
        labels, last, beyond = [ordinals[i]], i, False
        for j in range(i + 1, len(ordinals)):
            position, value, _ = ordinals[j]
            highest = labels[-1][1]
            if position - labels[-1][0] > LABEL_TO_LABEL:
                break
            if value == 1 and nearest(position) not in (None, here):
                break                           # another list opens with its own number
            if highest == total and value == total + 1:
                beyond = True
                break
            if highest < value <= total:
                labels.append(ordinals[j])
                last = j
        if len(labels) < 2:
            i += 1
            continue
        used.add(here)
        i = last + 1

        places = {label[0] for label in labels}
        values = [label[1] for label in labels]
        elsewhere = set(later) | {value for position, value, _ in ordinals
                                  if position > numbers[here][0] and position not in places}
        # A list may open without the word "first". That alone is not treated as a gap.
        absent = [value for value in range(2, total + 1) if value not in values]
        if beyond:
            status = "longer than stated"
        elif not absent:
            status = "complete"
        elif elsewhere & set(absent):
            status = "unclear"
        elif len(absent) > LARGEST_GAP:
            status = "larger gap"
        else:
            status = "short"
        gap = ""
        if status == "short":
            gap = "inside" if absent[0] < values[-1] else "end"
        found.append({"number": numbers[here], "labels": labels, "absent": absent,
                      "status": status, "gap": gap, "first_unlabelled": 1 not in values})
    return found


# Invented sentences. Expected: stated number, its word, words of the ordinals, status.
CHECKS = (
    ("للمرفأ أربعة حراس: الأول يفتح الباب والثاني يوقد المصباح والرابع يغلق الدفتر",
     [(4, 2, [4, 7, 10], "short")]),
    ("این باغ چهار در دارد اول سبز دوم سفید سیم زرد چهارم آبی",
     [(4, 3, [6, 8, 10, 12], "complete")]),
    ("المصابيح ۳ الأول أحمر والثاني أزرق والثالث أخضر", [(3, 2, [3, 5, 7], "complete")]),
    ("للدار تسعة عشر بابا الأول كبير والثاني صغير", [(19, 2, [5, 7], "larger gap")]),
    ("للدار ثلاث عشرة غرفة الأولى كبيرة والثانية صغيرة", [(13, 2, [5, 7], "larger gap")]),
    ("بیست و سه چراغ اول روشن و دوم خاموش", []),
    ("للكتاب خمسة فصول الباب الثاني من الواحد الثالث", []),
    ("حملت أدوات البستان الخمس الدلو والحبل والسلة والمصباح", []),
)


def self_check():
    for number, (sentence, expected) in enumerate(CHECKS, 1):
        words = [normal(word) for word in sentence.split()]
        numbers, ordinals, _ = marks(words, range(len(words)))
        result = [(item["number"][1], item["number"][0] + 1,
                   [label[0] + 1 for label in item["labels"]], item["status"])
                  for item in lists_in(numbers, ordinals, ())]
        if result != expected:
            halt("built-in check %d failed; nothing was read or written" % number)


# ---------------------------------------------------------------- reading RAW

class Text:
    """One record: paragraph numbers, where each starts, and a word id per position."""
    __slots__ = ("numbers", "starts", "words")

    def __init__(self):
        self.numbers, self.starts, self.words = [], [], array("I")

    def bounds(self, k):
        end = self.starts[k + 1] if k + 1 < len(self.starts) else len(self.words)
        return self.starts[k], end


def read_catalogue(path):
    rows = {}
    with open(path, encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not {"pin", "family", "panel", "lang", "split"} <= set(reader.fieldnames or ()):
            halt("records.csv does not have the expected header")
        for row in reader:
            if row["pin"] in rows:
                halt("records.csv lists a record twice")
            rows[row["pin"]] = row
    return rows


def read_forms(path, catalogue):
    ids, forms, texts, notes = {}, [], {}, Counter()
    with open(path, encoding="utf-8-sig") as handle:
        for line in handle:
            cells = line.rstrip("\r\n").split("\t")
            words = cells[2:]
            while words and not words[-1].strip():
                words.pop()
            if not words:
                notes["rows without words, ignored"] += 1
                continue
            pin = cells[0]
            if pin not in catalogue:
                notes["rows of records absent from records.csv, not used"] += 1
                continue
            number = int(cells[1]) if cells[1].isdecimal() else 0
            previous = texts[pin].numbers[-1] if pin in texts else 0
            if number <= previous:
                notes["rows with an unusable paragraph number, not used"] += 1
                continue
            if not all(word.strip() for word in words):
                notes["rows with an empty cell between words, position kept"] += 1
            text = texts.setdefault(pin, Text())
            text.numbers.append(number)
            text.starts.append(len(text.words))
            for word in words:
                if word not in ids:
                    ids[word] = len(forms)
                    forms.append(word)
                text.words.append(ids[word])
    return texts, forms, notes


def check_layout(path, texts):
    """Compare paragraph ends in records.tsv with forms.tsv. Reported, never repaired."""
    result = {}
    with open(path, encoding="utf-8-sig") as handle:
        for line in handle:
            cells = line.split()
            if not cells:
                continue
            pin = cells[0]
            try:
                count = int(cells[4])
                ends = [int(cell) for cell in cells[5:5 + count]]
                total = int(cells[5 + count])
            except (IndexError, ValueError):
                result[pin] = "unreadable"
                continue
            if len(cells) != 6 + count + total:
                result[pin] = "unreadable"
                continue
            if pin not in texts:
                result[pin] = "no words in forms.tsv"
                continue
            numbers, filled, previous = [], [], 0
            for number, end in enumerate(ends, 1):
                if end > previous:
                    numbers.append(number)
                    filled.append(end)
                    previous = end
            text = texts[pin]
            if filled != text.starts[1:] + [len(text.words)]:
                result[pin] = "word counts differ"
            elif numbers != text.numbers:
                result[pin] = "paragraph numbers differ"
            else:
                result[pin] = "agrees"
    return result


# ---------------------------------------------------------------- exclusions and versions

def named_runs(texts, spelling):
    """Word runs of the passages named in the assessment, and any that are not in RAW."""
    runs, not_found = set(), []
    for pin, first, last in NAMED:
        present = set()
        if pin in texts:
            text = texts[pin]
            for k, number in enumerate(text.numbers):
                if first <= number <= last:
                    present.add(number)
                    start, end = text.bounds(k)
                    words = [spelling[r] for r in text.words[start:end]]
                    runs.update(tuple(words[q:q + COPY_RUN])
                                for q in range(len(words) - COPY_RUN + 1))
        gone = [n for n in range(first, last + 1) if n not in present]
        if gone:
            not_found.append({"record": pin, "paragraphs": gone})
    return runs, not_found


def exclusion(place, texts, spelling, runs):
    for pin, first, last in NAMED:
        if place["pin"] == pin:
            if first <= place["paragraph"] <= last:
                return "named passage"
            if first - MARGIN <= place["paragraph"] <= last + MARGIN:
                return "beside a named passage"
    text = texts[place["pin"]]
    start, end = text.bounds(place["index"])
    words = [spelling[r] for r in text.words[start:end]]
    if any(tuple(words[q:q + COPY_RUN]) in runs for q in range(len(words) - COPY_RUN + 1)):
        return "shares eight words with a named passage"
    return ""


def windows(words, start, end):
    start, end = max(0, start), min(len(words), end)
    return [(q, tuple(words[q:q + RUN])) for q in range(start, end - RUN + 1)]


def find_versions(places, pins, texts, spelling):
    """Look for the same surroundings in the other records of one family.

    Only words before the number and after the last ordinal are used. Whether the list
    itself differs between versions is deliberately not examined.
    """
    plain = {pin: [spelling[r] for r in texts[pin].words] for pin in pins}
    needed = set()
    for place in places:
        words = plain[place["pin"]]
        place["front"] = windows(words, place["from"] - FLANK, place["from"])
        place["back"] = windows(words, place["to"], place["to"] + FLANK)
        needed.update(run for _, run in place["front"] + place["back"])
        place["others"] = len(pins) - 1
        place["version"] = "none found" if len(pins) > 1 else "no other record"
        place["version_records"] = []
    if len(pins) < 2:
        return
    where = {}
    for pin in pins:
        words, seen = plain[pin], {}
        for q in range(len(words) - RUN + 1):
            run = tuple(words[q:q + RUN])
            if run in needed:
                seen[run] = -1 if run in seen else q        # -1: occurs more than once
        where[pin] = seen
    for place in places:
        own = where[place["pin"]]
        for pin in pins:
            if pin == place["pin"]:
                continue
            other = where[pin]
            front, back = (
                [(q, other[run]) for q, run in place[side]
                 if own.get(run, -1) >= 0 and other.get(run, -1) >= 0]
                for side in ("front", "back"))
            if any(0 < b[1] - f[1] <= 3 * (b[0] - f[0]) + 200 for f in front for b in back):
                place["version"] = "both sides"
                place["version_records"].append(pin)
            elif (front or back) and place["version"] == "none found":
                place["version"] = "one side only"


def merge(places):
    """Group the places of one family that share a word run beside the list."""
    parent = list(range(len(places)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    first = {}
    for i, place in enumerate(places):
        for _, run in place["front"] + place["back"]:
            if run in first:
                parent[root(i)] = root(first[run])
            else:
                first[run] = i
    groups = defaultdict(list)
    for i, place in enumerate(places):
        groups[root(i)].append(place)
    return list(groups.values())


def digest(place, purpose):
    """A fixed order that does not depend on the content or on random numbers."""
    key = "|".join((SEED, purpose, place["pin"], str(place["paragraph"]),
                    str(place["number_token"])))
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


def rank(place):
    return ({"short": 0, "complete": 1}.get(place["status"], 2),
            place["version"] != "both sides", place["gap"] != "inside",
            digest(place, "rank"))


def capped(places):
    kept, seen = [], Counter()
    for place in places:
        if seen[place["family"]] < PER_FAMILY:
            seen[place["family"]] += 1
            kept.append(place)
    return kept


# ---------------------------------------------------------------- output

COORDINATES = (
    "place", "code", "passage", "pin", "family", "panel", "lang", "split", "paragraph",
    "number_token", "number_words", "stated", "number_form", "label_tokens", "labels",
    "status", "absent", "gap", "first_unlabelled", "excluded", "layout", "others",
    "version", "version_records", "shown_first", "shown_last",
)

READER_NOTE = """\
Excerpts for a first inspection
This file contains source text. Keep it on this machine.

Please work alone. For each excerpt, write in a separate sheet:
1. The word number of the word that says how many things are listed, or "none".
2. What kind of thing is counted.
3. The first and last word number of each thing listed, in order.
4. Whether the list runs on past the excerpt, and any word you cannot read.
Do not correct, complete or reorder the text.
Each line holds up to ten words. The figure at its left is the number of its first word.
"""


def file_hash(path):
    value = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            value.update(block)
    return value.hexdigest()


def write_csv(path, header, rows):
    with open(path, "x", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)


def cell(value):
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, list):
        return ";".join(map(str, value))
    return value


def write_reader(path, chosen, texts, forms):
    handle = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(handle, "w", encoding="utf-8") as out:
        out.write(READER_NOTE)
        for place in chosen:
            text = texts[place["pin"]]
            start, end = text.bounds(place["index"])
            first, last = place["shown_first"], place["shown_last"]
            words = [forms[r] for r in text.words[start + first - 1:start + last]]
            out.write("\n%s  (%d words; begins inside a paragraph: %s; ends inside: %s)\n" % (
                place["code"], len(words), "yes" if first > 1 else "no",
                "yes" if last < end - start else "no"))
            for q in range(0, len(words), 10):
                out.write("%4d | %s\n" % (q + 1, " ".join(words[q:q + 10])))


# ---------------------------------------------------------------- main

def main(arguments):
    if len(arguments) != 2:
        halt("usage: python3 -B scope.py RAW OUT")
    self_check()
    raw, out = (Path(argument).resolve() for argument in arguments)
    for name in INPUTS:
        if not (raw / name).is_file():
            halt("RAW has no " + name)
    if out == raw or raw in out.parents:
        halt("OUT must be outside RAW")
    private = out / "private"
    targets = {name: out / name for name in
               ("funnel.csv", "coordinates.csv", "shortlist.csv", "summary.json")}
    targets["reader"] = private / "reader.txt"
    if any(path.exists() for path in targets.values()):
        halt("OUT already holds results; choose a new folder")

    catalogue = read_catalogue(raw / "records.csv")
    texts, forms, notes = read_forms(raw / "forms.tsv", catalogue)
    if not texts:
        halt("no paragraph in forms.tsv could be used")
    layout = check_layout(raw / "records.tsv", texts)

    # Search spelling of every distinct written form, as an id.
    ids, normals, spelling, kinds = {}, [], array("I"), bytearray()
    for form in forms:
        word = normal(form)
        if word not in ids:
            ids[word] = len(normals)
            normals.append(word)
        spelling.append(ids[word])
        kinds.append(kind(word))

    count = {key: Counter() for key, _ in STAGES}
    panels = {pin: row["panel"] if row["panel"] in ("BB", "BH", "AB") else "other"
              for pin, row in catalogue.items()}
    count["records"].update(panels.values())

    # Step 1: numbers, ordinals and lists.
    unused, places = Counter(), []
    for pin, text in texts.items():
        row, panel, found = catalogue[pin], panels[pin], []
        count["texts"][panel] += 1
        count["paragraphs"][panel] += len(text.numbers)
        count["words"][panel] += len(text.words)
        for k in range(len(text.numbers)):
            start, end = text.bounds(k)
            part = text.words[start:end]
            hits = [i for i, r in enumerate(part) if kinds[r]]
            numbers, ordinals = [], []
            if hits:
                words = [normals[spelling[r]] for r in part]
                numbers, ordinals, extra = marks(words, hits)
                unused.update(extra)
            found.append((numbers, ordinals))
            if numbers:
                count["numbers"][panel] += len(numbers)
                count["number_paragraphs"][panel] += 1
                if len({value for _, value, _ in ordinals}) > 1:
                    count["ordinal_paragraphs"][panel] += 1
        for k, (numbers, ordinals) in enumerate(found):
            if not numbers or len(ordinals) < 2:
                continue
            later = {value for _, following in found[k + 1:k + 1 + LOOK_AHEAD]
                     for _, value, _ in following}
            start, end = text.bounds(k)
            for item in lists_in(numbers, ordinals, later):
                position, stated, length, form = item["number"]
                closing = item["labels"][-1][0] + item["labels"][-1][2]
                places.append({
                    "pin": pin, "family": row["family"], "panel": panel,
                    "lang": row["lang"], "split": row["split"],
                    "paragraph": text.numbers[k], "index": k,
                    "number_token": position + 1, "number_words": length,
                    "stated": stated, "number_form": form,
                    "label_tokens": [label[0] + 1 for label in item["labels"]],
                    "labels": [label[1] for label in item["labels"]],
                    "status": item["status"], "absent": item["absent"], "gap": item["gap"],
                    "first_unlabelled": item["first_unlabelled"],
                    "layout": layout.get(pin, "not in records.tsv"),
                    "from": start + position, "to": start + closing,
                    "shown_first": max(0, position - SHOW_BEFORE) + 1,
                    "shown_last": min(end - start, closing + SHOW_AFTER),
                    "code": "",
                })
                count["lists"][panel] += 1

    # Step 2: exclusions, other versions, and one entry per passage.
    runs, not_found = named_runs(texts, spelling)
    records_of, places_of = defaultdict(list), defaultdict(list)
    for pin in texts:
        records_of[catalogue[pin]["family"]].append(pin)
    for place in places:
        place["excluded"] = exclusion(place, texts, spelling, runs)
        places_of[place["family"]].append(place)
    passages, groups = [], 0
    for family in sorted(places_of):
        find_versions(places_of[family], sorted(records_of[family]), texts, spelling)
        for group in merge(places_of[family]):
            groups += 1
            reason = next((p["excluded"] for p in group if p["excluded"]), "")
            for place in group:
                place["passage"] = "L%05d" % groups
                if reason:
                    place["excluded"] = place["excluded"] or "version of an excluded place"
                    count["set_aside"][place["panel"]] += 1
            if not reason:
                passages.append(min(group, key=rank))

    # Step 3: the funnel and the shortlist.
    passages.sort(key=rank)
    short = [place for place in passages if place["status"] == "short"]
    matched = [place for place in short if place["version"] == "both sides"]
    available = [place for place in passages
                 if place["panel"] in AUTHORS and place["split"] != RESERVED_SPLIT
                 and place["status"] in ("short", "complete")]
    chosen, taken = [], Counter()
    for place in available:
        if taken[place["family"]] < PER_FAMILY and taken[place["status"], ""] < PER_STATUS:
            taken[place["family"]] += 1
            taken[place["status"], ""] += 1
            chosen.append(place)
    chosen.sort(key=lambda place: digest(place, "show"))
    for number, place in enumerate(chosen, 1):
        place["code"] = "E%02d" % number

    for key, group in (
            ("passages", passages), ("short_capped", capped(short)),
            ("short_inside", [p for p in short if p["gap"] == "inside"]),
            ("short_end", [p for p in short if p["gap"] == "end"]),
            ("short_family", [p for p in short if p["others"]]),
            ("short_version", matched), ("short_version_capped", capped(matched)),
            ("short_version_open",
             [p for p in capped(matched) if p["split"] != RESERVED_SPLIT]),
            ("shown_short", [p for p in chosen if p["status"] == "short"]),
            ("shown_complete", [p for p in chosen if p["status"] == "complete"])):
        count[key].update(place["panel"] for place in group)
    for place in passages:
        count[place["status"]][place["panel"]] += 1

    # Step 4: files.
    private.mkdir(mode=0o700, parents=True, exist_ok=True)
    os.chmod(str(private), 0o700)
    funnel = []
    for key, label in STAGES:
        row = [count[key][panel] for panel in ("BB", "BH", "AB", "other")]
        funnel.append([label] + row + [row[0] + row[1]])
    header = ["stage", "BB", "BH", "AB", "other", "BB and BH"]
    write_csv(targets["funnel.csv"], header, funnel)

    places.sort(key=lambda p: (p["pin"], p["paragraph"], p["number_token"]))
    for number, place in enumerate(places, 1):
        place["place"] = "P%05d" % number
    write_csv(targets["coordinates.csv"], COORDINATES,
              ([cell(place[name]) for name in COORDINATES] for place in places))
    write_csv(targets["shortlist.csv"], ("code", "lang", "words_shown"),
              ((p["code"], p["lang"], p["shown_last"] - p["shown_first"] + 1)
               for p in chosen))
    write_reader(targets["reader"], chosen, texts, forms)

    summary = {
        "settings": {
            "numbers": [LOW, HIGH], "number_to_label": NUMBER_TO_LABEL,
            "label_to_label": LABEL_TO_LABEL, "look_ahead_paragraphs": LOOK_AHEAD,
            "largest_scored_gap": LARGEST_GAP, "flank": FLANK, "run": RUN,
            "copy_run": COPY_RUN, "margin": MARGIN, "reserved_split": RESERVED_SPLIT,
            "per_family": PER_FAMILY, "per_status": PER_STATUS, "seed": SEED,
        },
        "sha256": {name: file_hash(raw / name) for name in INPUTS},
        "script_sha256": file_hash(Path(__file__).resolve()),
        "input_notes": dict(notes),
        "layout_check": dict(Counter(layout.values())),
        "words_not_used": dict(unused),
        "excluded_passages": [list(item) for item in NAMED],
        "excluded_passages_not_found_in_raw": not_found,
        "exclusions_without_coordinates": list(UNPLACED),
        "excluded_places_by_reason": dict(Counter(
            place["excluded"] for place in places if place["excluded"])),
        "funnel": {row[0]: dict(zip(header[1:], row[1:])) for row in funnel},
    }
    with open(targets["summary.json"], "x", encoding="utf-8") as handle:
        json.dump(summary, handle, ensure_ascii=False, indent=2)
        handle.write("\n")

    for row in [header] + funnel:
        print("%-52s" % row[0] + "".join("%10s" % value for value in row[1:]))
    if not_found:
        print("Some excluded passages were not found in RAW. See summary.json.")
    print("%d exclusions have no coordinates. Check them by hand." % len(UNPLACED))


if __name__ == "__main__":
    main(sys.argv[1:])
