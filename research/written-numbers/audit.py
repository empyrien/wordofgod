#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Source-semantics audit of the written-numbers study (see note.md).

Usage: python3 -B audit.py RAW OUT

RAW holds records.csv, records.tsv, forms.tsv and forms-index.tsv.
OUT must be absent or empty. Files written there:
  summary.json       counts only (its only Arabic/Persian is method vocabulary)
  cards.json         shuffled, numbered source contexts, no labels or locations
  continuation.json  the next words of each context, to be opened afterwards
  key.json           PRIVATE: card -> stratum, form, automatic label, source
  coordinates.json   PRIVATE: card -> location, no text

Python 3.9 standard library only. No network, no subprocesses, no randomness.
Main records only (pin == family). Every choice below was fixed before a run.
"""
import csv
import hashlib
import json
import re
import sys
import unicodedata
from bisect import bisect_right
from collections import Counter
from itertools import accumulate
from pathlib import Path

VERSION = "filterword-audit-v1"
RESERVED_SPLIT = "4"          # used by an earlier experiment: no cards from it
BEFORE, AFTER, MORE = 10, 8, 8  # words shown before/after target, then withheld
MIN_WINDOW = 8
OPEN, RUN, SHORT_RUN = 8, 14, 9  # plan.md thresholds: 8+6 and 6+3
TOP = 7                       # plan.md candidate cap
PANELS = ("BB", "BH", "AB")

# Given as code points so that no editor can alter an invisible character.
TATWEEL, SHADDA, HAMZA_ABOVE = chr(0x0640), chr(0x0651), chr(0x0654)
SPELLING = {chr(0x064A): chr(0x06CC), chr(0x0649): chr(0x06CC),  # yeh forms
            chr(0x0643): chr(0x06A9), chr(0x06D5): chr(0x0647)}  # kaf, heh

def light(word):
    """Search spelling used here for literals and for checking alignment."""
    out = []
    for ch in unicodedata.normalize("NFKD", word):
        if unicodedata.combining(ch) or ch == TATWEEL:
            continue
        if unicodedata.category(ch) == "Cf":
            continue
        out.append(SPELLING.get(ch, ch))
    return "".join(out)


def vocab(text):
    return frozenset(light(w) for w in text.split())


# ---------------------------------------------------------------- lexicon
# The 91 cardinals of method.json, unchanged.
NUMERALS = {
    1: "احد احدی واحد واحدة یک",
    2: "اثنان اثنتان اثنتین اثنین ثنتان ثنتین دو",
    3: "ثلاث ثلاثة سه",
    4: "اربع اربعة چار چهار",
    5: "خمس خمسة پنج",
    6: "ست ستة شش شیش",
    7: "سبع سبعة هفت",
    8: "ثمان ثمانی ثمانیة هشت",
    9: "تسع تسعة نه",
    10: "عشر عشرة ده",
    11: "یازده", 12: "دوازده", 13: "سیزده", 14: "چهارده", 15: "پانزده",
    16: "شانزده", 17: "هفده", 18: "هجده", 19: "نوزده",
    20: "بیست عشرون عشرین",
    30: "ثلاثون ثلاثین سی",
    40: "اربعون اربعین چهل",
    50: "خمسون خمسین پنجاه",
    60: "ستون ستین شصت",
    70: "سبعون سبعین هفتاد",
    80: "ثمانون ثمانین هشتاد",
    90: "تسعون تسعین نود",
    100: "صد ماءة مایة میة",
    200: "مایتان مایتین میتان میتین",
    300: "ثلاثمایة سیصد",
    400: "اربعمایة", 500: "خمسمایة", 600: "ستمایة",
    700: "سبعمایة", 800: "ثمانمایة", 900: "تسعمایة",
    1000: "الاف الف هزار",
}
CARD = {w: v for v, text in NUMERALS.items() for w in vocab(text)}

# method.json: homographs the study itself removes from its strict census.
LISTED = vocab("احد ده ست سه سی شش عشر نه واحد")
# Further forms with a common competing reading, added here (note.md section 4).
UNLISTED = vocab("الف الاف احدی صد ستون هزار میتان میتین مایة سبع خمس عشرة "
                 "اثنین یک واحدة")
CLEAR = frozenset(CARD) - LISTED - UNLISTED

PERSIAN_BASES = vocab("یک دو سه چار چهار پنج شش شیش هفت هشت نه ده یازده دوازده "
                      "سیزده چهارده پانزده شانزده هفده هجده نوزده بیست سی چهل "
                      "پنجاه شصت هفتاد هشتاد نود صد سیصد هزار")
PERSIAN_TEENS = vocab("یازده دوازده سیزده چهارده پانزده شانزده هفده هجده نوزده")
PERSIAN_WORDS = vocab("که از را است این در")
PERSIAN_LETTERS = frozenset("پچژگ")

# Cardinal spellings the frozen lexicon cannot detect.
OMITTED = {
    "part_of_twelve": vocab("اثنا اثنی اثنتا اثنتی"),
    "accusative": vocab("احدا واحدا ثلاثا ثلثا اربعا خمسا ستا سبعا ثمانیا تسعا "
                        "عشرا الفا"),
    "final_heh": vocab("واحده ثلاثه ثلثه اربعه خمسه سته سبعه ثمانیه تسعه عشره"),
    "older_spelling": vocab("ثلثة ثلثون ثمنیة ماة"),
    "persian_joined": vocab("دویست چهارصد پانصد ششصد هفتصد هشتصد نهصد یکصد "
                            "یکهزار دوهزار هیجده"),
}

# ---------------------------------------------------------------- context rules
WAW = "و"
TEN_SUFFIX = vocab("عشر عشرة")
TIMES = vocab("مرة مرات مرتبة مرتبه دفعة دفعه کرة کرات بار نوبت")
TEXT_UNITS = vocab("حرف حرفا حروف کلمة کلمه کلمات ایة ایه ایات سورة سوره سور "
                   "سطر سطور بیت")
COUNTED = TIMES | TEXT_UNITS | vocab(
    "سنة سنه سنین عام اعوام یوم یوما ایام لیلة لیله لیال لیالی شهر شهرا اشهر "
    "شهور ساعة ساعت نفس نفسا نفر رجل رجلا رجال باب بابا ابواب رکعة رکعه رکعات "
    "مثقال مثقالا سال روز شب ماه قسم تومان فرسخ منزل")
NEGATORS = vocab("لا لم لن لیس هیچ")
LETTER_NAMES = vocab("باء تاء ثاء جیم حاء خاء دال ذال راء سین شین صاد ضاد طاء "
                     "ظاء غین فاء قاف کاف لام میم هاء یاء همزة همزه")
LETTER_WORD = vocab("حرف")
ALAST_NEXT = vocab("بربکم")
NOT_ONLY = vocab("تنها")
COUNT_VERBS = vocab("احسب احسبوا احسبن احص احصوا بشمار بشمارید بشمارد بشمارند "
                    "بشمر شمارد شمارند")
RECITE_VERBS = vocab(
    "اقرء اقرا اقرءوا اقروا تقرء تقرا تقرءون تقرءن یقرء یقرا یقرءون یقرءن لیقرء "
    "لیقرءن تقول تقولن یقول یقولن لیقولن لیقل اذکر اذکروا یذکر تذکر لیذکرن "
    "بخوان بخوانید بخواند بخوانند تلاوت بگو بگوید بگویند بگویید")

AHAD, IHDA, NAH, ALIF, SITT, SAD = (
    light(w) for w in ("احد", "احدی", "نه", "الف", "ست", "صد"))
ONE_AFTER_NOUN = vocab("واحد واحدة")

# ---------------------------------------------------------------- supplied results
# (value, letter-sum) of the first 14 sites of the seven fielded sources,
# recovered by hand from coordinates.json by subtracting successive positions.
FIELDED = {
    "AB00002": ([2, 1000, 9, 9, 9, 9, 9, 9, 9, 2, 9, 2, 5, 1000],
                [10, 213, 55, 55, 55, 55, 55, 55, 55, 10, 55, 10, 55, 213]),
    "BB00002": ([1, 1, 1, 1000, 1, 1, 10, 1, 10, 5, 10, 5, 1, 1],
                [13, 13, 13, 142, 19, 13, 570, 13, 570, 736, 570, 705, 13, 44]),
    "BB00003": ([1, 1, 4, 1, 1, 1, 1, 1, 1, 1, 1, 9, 10, 1000],
                [19, 50, 273, 13, 13, 13, 13, 13, 13, 19, 19, 535, 570, 111]),
    "BB00007": ([1, 1, 1, 1, 1, 1, 1, 1, 1, 6, 1000, 1, 1, 1],
                [13, 13, 13, 13, 13, 13, 13, 13, 13, 465, 111, 13, 13, 13]),
    "BB00008": ([1, 7, 7, 7, 1000, 10, 1000, 7, 1, 1, 4, 4, 1, 10],
                [19, 137, 174, 168, 111, 570, 142, 137, 30, 19, 278, 309, 24, 570]),
    "BB00016": ([1, 4, 20, 1, 1000, 1, 9, 1, 1, 1000, 1000, 1000, 1000, 4],
                [19, 309, 663, 50, 142, 50, 535, 50, 56, 142, 142, 142, 142, 278]),
    "BB00020": ([1, 1, 7, 1, 1, 1, 1, 1, 1, 1, 1, 1, 19, 1],
                [50, 19, 163, 13, 50, 50, 19, 50, 50, 50, 50, 19, 72, 19]),
}
PLANTS = frozenset(("BH04260", "BH06354", "BH06867", "BH06966"))
SEEN = frozenset(FIELDED) | PLANTS
SUPPLIED = {"eligible_records": 17983, "tape_tokens": 5299875,
            "numeral_tokens": 24081, "numeral_tokens_strict": 8855,
            "records_with_any_numeral": 6197, "records_with_14_or_more": 165,
            "records_with_9_or_more": 323}

# ---------------------------------------------------------------- card quotas
QUOTAS = (  # (stratum, ((panel, quota), ...)); drawn in this order
    ("LISTED", (("BB", 2), ("BH", 3), ("AB", 1))),
    ("UNLISTED", (("BB", 2), ("BH", 3), ("AB", 1))),
    ("CLEAR", (("BB", 2), ("BH", 3), ("AB", 1))),
    ("CUE_COUNT", (("BB", 3), ("BH", 2), ("AB", 1))),
    ("CUE_TIMES", (("BB", 2), ("BH", 1))),
    ("CONTROL_NUMBER", (("BB", 2), ("BH", 2), ("AB", 2))),
    ("CONTROL_NOT", (("BB", 2), ("BH", 2), ("AB", 2))),
)

ABJAD = dict(zip("ابجدهوزحطیکلمنسعفصقرشتثخذضظغ",
                 list(range(1, 10)) + list(range(10, 100, 10))
                 + list(range(100, 1100, 100))))
ABJAD.update({"پ": 2, "چ": 3, "ژ": 7, "گ": 20, "ة": 5})

QUESTIONS = [
    "Work alone. Give a short literal reading of the numbered words.",
    "What is the word numbered 'target' here? A: a quantity. B: part of a longer "
    "number (write the whole number). C: an order, date or label. D: 'one', "
    "'anyone' or 'single' with no counting. E: the name of a letter. F: another "
    "word (say which). G: cannot tell.",
    "If A or B, which word number names the thing being counted?",
    "Does the passage tell someone to count something, or to say or do something a "
    "stated number of times? If so give the word numbers of the verb, the number "
    "and the thing counted.",
    "Do you recognise the passage or a quotation in it?",
    "Record your answers before opening continuation.json, then say whether the "
    "extra words change any of them.",
]


# ---------------------------------------------------------------- functions
def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def strip_match(form, table):
    """Order fixed in method.json: raw, then w-, then al-, then w-al-."""
    if form in table:
        return form, "raw"
    if form[:1] == WAW and form[1:] in table:
        return form[1:], "w"
    if form[:2] == "ال" and form[2:] in table:
        return form[2:], "al"
    if form[:3] == "وال" and form[3:] in table:
        return form[3:], "wal"
    return None


def klass(base):
    return ("LISTED" if base in LISTED
            else "UNLISTED" if base in UNLISTED else "CLEAR")


def verb_in(form, table):
    return form in table or (form[:1] in (WAW, "ف") and form[1:] in table)


LONG_CLEAR = frozenset(w for w in CLEAR if len(w) >= 4)


def omitted_group(form):
    """Name the reason a probable cardinal is invisible to the frozen lexicon."""
    for name, table in OMITTED.items():
        if strip_match(form, table):
            return name
    if form[:1] in ("ب", "ل", "ک", "ف"):
        rest = form[1:]
        if (rest in LONG_CLEAR or (rest[:2] == "ال" and rest[2:] in LONG_CLEAR)
                or (form[:2] == "لل" and form[2:] in LONG_CLEAR)):
            return "other_prefix"
    return None


def magnitude(value):
    return 0 if value < 10 else 1 if value < 100 else 2 if value < 1000 else 3


def link_type(a, b, with_waw):
    va, vb = CARD[a["base"]], CARD[b["base"]]
    if with_waw:
        return "ADD" if magnitude(va) != magnitude(vb) else None
    if b["base"] in TEN_SUFFIX and b["route"] == "raw" and va <= 9:
        return "TEEN"
    if (vb == 1000 and 2 <= va < 1000) or (vb == 100 and 3 <= va <= 9):
        return "MULT"
    return None


def find_sites(norm, ends, numeral):
    sites = []
    for p, form in enumerate(norm):
        hit = numeral.get(form)
        if hit is None:
            continue
        k = bisect_right(ends, p)
        sites.append({"p": p, "form": form, "base": hit[0], "route": hit[1],
                      "para": k, "lo": ends[k - 1] if k else 0, "hi": ends[k]})
    return sites


def unit_after(s, norm):
    q = s["tail"] + 1
    if q >= s["hi"]:
        return ""
    hit = strip_match(norm[q], COUNTED)
    return hit[0] if hit and hit[1] in ("raw", "al") else ""


def context_evidence(s, norm):
    """N rules support a number, X rules support another word. Lower bounds."""
    ev, p, lo, hi, base = [], s["p"], s["lo"], s["hi"], s["base"]
    if s["linked"]:
        ev.append("N1_multiword_number")
    if unit_after(s, norm):
        ev.append("N2_counted_noun")
    elif base in ONE_AFTER_NOUN and s["route"] in ("raw", "al") and p > lo:
        hit = strip_match(norm[p - 1], COUNTED)
        if hit and hit[1] in ("raw", "al"):
            ev.append("N2_counted_noun")
    if base in (AHAD, IHDA) and s["route"] in ("raw", "w"):
        if any(verb_in(w, NEGATORS) for w in norm[max(lo, p - 5):p]):
            ev.append("X1_anyone_after_negator")
    if base == NAH and s["route"] in ("raw", "w"):
        near = norm[max(lo, p - 8):p] + norm[p + 1:min(hi, p + 9)]
        if any(w in (NAH, WAW + NAH) for w in near) or (
                p + 1 < hi and norm[p + 1] in NOT_ONLY):
            ev.append("X2_negation")
    if base == ALIF:
        near = [norm[q] for q in (p - 2, p - 1, p + 1, p + 2) if lo <= q < hi]
        if any(strip_match(w, LETTER_NAMES) for w in near) or (
                p > lo and strip_match(norm[p - 1], LETTER_WORD)):
            ev.append("X3_letter_alif")
    if (base == SITT and s["route"] in ("al", "wal")
            and p + 1 < hi and norm[p + 1] in ALAST_NEXT):
        ev.append("X4_am_I_not")
    return ev


def counting_cue(s, norm):
    """Search aid only: a hit is a passage to read, not an instruction."""
    around = norm[max(s["lo"], s["p"] - 10):min(s["hi"], s["tail"] + 11)]
    count = any(verb_in(w, COUNT_VERBS) for w in around)
    recite = any(verb_in(w, RECITE_VERBS) for w in around)
    unit = unit_after(s, norm)
    if unit in TIMES and (count or recite):
        return "TIMES"
    firm = klass(s["base"]) == "CLEAR" or any(e[0] == "N" for e in s["ev"])
    if firm and (count or (unit in TEXT_UNITS and recite)):
        return "COUNT"
    return ""


def annotate(sites, norm):
    for s in sites:
        s.update(links=[], linked=False, tail=s["p"], head=True)
    joined = []
    for a, b in zip(sites, sites[1:]):
        kind = None
        if a["para"] == b["para"]:
            gap = b["p"] - a["p"]
            if gap == 1:
                kind = link_type(a, b, b["route"] in ("w", "wal"))
            elif gap == 2 and norm[a["p"] + 1] == WAW:
                kind = link_type(a, b, True)
        joined.append(kind)
        if kind:
            a["links"].append(kind)
            b["links"].append(kind)
            b["head"] = False
            # Two ambiguous forms side by side do not vouch for each other,
            # except in the fixed pattern unit + 'ashar.
            if (kind == "TEEN" or klass(a["base"]) == "CLEAR"
                    or klass(b["base"]) == "CLEAR"):
                a["linked"] = b["linked"] = True
    for j in range(len(joined) - 1, -1, -1):
        if joined[j]:
            sites[j]["tail"] = sites[j + 1]["tail"]
    for s in sites:
        p, lo, hi = s["p"], s["lo"], s["hi"]
        s["ev"] = context_evidence(s, norm)
        s["cue"] = counting_cue(s, norm)
        s["next"] = norm[p + 1] if p + 1 < hi else ""
        near = norm[max(lo, p - 10):p] + norm[p + 1:min(hi, p + 11)]
        s["persian_near"] = any(w in PERSIAN_WORDS or PERSIAN_LETTERS & set(w)
                                for w in near)
        s["sig"] = sha("\x1f".join(norm[max(lo, p - 4):min(hi, p + 5)]))


def written_evidence(s):
    """Marks in the written form that the search spelling hides."""
    chars = unicodedata.normalize("NFD", s["written"])
    if s["base"] in (SAD, ALIF) and SHADDA in chars:
        return ["X5_doubled_letter_verb"]
    if s["base"] == SITT and s["route"] in ("al", "wal"):
        i = 0
        if chars[:1] == WAW:
            i = 1
            while i < len(chars) and unicodedata.combining(chars[i]):
                i += 1
        j = i + 1
        while j < len(chars) and unicodedata.combining(chars[j]):
            j += 1
        if HAMZA_ABOVE in chars[i:j]:
            return ["X4_am_I_not"]
    return []


def triage(ev):
    yes = any(e[0] == "N" for e in ev)
    no = any(e[0] == "X" for e in ev)
    return ("CONFLICT" if yes and no else "NUMBER" if yes
            else "NOT_NUMBER" if no else "UNDECIDED")


def is_number_control(s):
    if s["base"] in PERSIAN_TEENS:
        return True
    return (s["base"] in CLEAR and 3 <= CARD[s["base"]] <= 9
            and s["next"] in TEN_SUFFIX)


def is_not_control(s):
    return ((s["base"] == SITT and s["route"] in ("al", "wal")
             and s["next"] in ALAST_NEXT)
            or (s["base"] == NAH and s["next"] in NOT_ONLY))


def concentration(counts):
    counts = sorted((c for c in counts if c), reverse=True)
    total = sum(counts)
    if not total:
        return {"sites": 0, "records": 0}
    return {"sites": total, "records": len(counts),
            "share_top_1": round(counts[0] / total, 4),
            "share_top_7": round(sum(counts[:7]) / total, 4),
            "share_top_20": round(sum(counts[:20]) / total, 4),
            "effective_records": round(total * total
                                       / sum(c * c for c in counts), 1)}


def shares(counter):
    total = sum(counter.values())
    return {k: {"n": v, "share": round(v / total, 4)}
            for k, v in sorted(counter.items())}


def file_sha(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def dump(path, value):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(value, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")


def need(condition, message):
    if not condition:
        raise SystemExit("self-test failed: " + message)


def self_test():
    """Constructed strings only; nothing here is a source passage."""
    need(len(CARD) == 91, "lexicon size")
    need(LISTED <= set(CARD) and UNLISTED <= set(CARD), "class membership")
    need(not LISTED & UNLISTED, "classes overlap")
    need(strip_match(light("الست"), CARD) == (SITT, "al"), "al- route")
    need(strip_match(light("واحد"), CARD) == (light("واحد"), "raw"), "raw first")
    need(sum(ABJAD[c] for c in light("والعشرون")) == 663, "letter values")
    need(list(accumulate([3, 7])) == [3, 10], "plan.md example")
    need(all(len(a) == RUN and len(b) == RUN for a, b in FIELDED.values()),
         "fielded length")
    need(sum(q for _, row in QUOTAS for _, q in row) + len(FIELDED) <= 48,
         "card budget")
    for text, kind, value in (("تسعة عشر حرفا", "TEEN", True),
                              ("ثلاثة و عشرون یوما", "ADD", True),
                              ("دو هزار سال", "MULT", True),
                              ("نه الف", "MULT", False)):
        norm = [light(w) for w in text.split()]
        numeral = {w: strip_match(w, CARD) for w in norm if strip_match(w, CARD)}
        sites = find_sites(norm, [len(norm)], numeral)
        annotate(sites, norm)
        need(len(sites) == 2 and sites[0]["links"] == [kind], kind)
        need(sites[0]["linked"] is value, kind + " evidence")
    need(triage(["N1", "X1"]) == "CONFLICT", "conflict label")
    alast = WAW + chr(0x0623) + light("لست")
    need(light(alast) == light("والست"), "hamza folding")
    need(written_evidence({"base": SITT, "route": "wal", "written": alast})
         == ["X4_am_I_not"], "written hamza")
    need(written_evidence({"base": SITT, "route": "al",
                           "written": light("الست")}) == [], "plain alif")


# ---------------------------------------------------------------- main
def main(argv):
    if len(argv) != 3:
        raise SystemExit("usage: python3 -B audit.py RAW OUT")
    raw, out = Path(argv[1]), Path(argv[2])
    self_test()
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        raise SystemExit("OUT must be absent or empty")

    checks = Counter()
    digits = re.compile(r"\d")

    # -- records.csv
    meta = {}
    with open(raw / "records.csv", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            meta[row["pin"]] = row
    checks["csv_records"] = len(meta)

    # -- forms-index.tsv
    form_of, value_of_form = {}, {}
    with open(raw / "forms-index.tsv", encoding="utf-8") as f:
        for line in f:
            cells = line.rstrip("\r\n").split("\t")
            if len(cells) < 3:
                continue
            form_of[cells[0]] = cells[2]
            value_of_form[cells[2]] = int(cells[1])
    checks["index_forms"] = len(form_of)
    numeral, omitted, persian = {}, {}, set()
    for form in value_of_form:
        hit = strip_match(form, CARD)
        if hit:
            numeral[form] = hit
            if value_of_form[form] != sum(ABJAD.get(c, 0) for c in form):
                checks["numeral_forms_with_other_letter_value"] += 1
        else:
            group = omitted_group(form)
            if group:
                omitted[form] = group
        if form in PERSIAN_WORDS or PERSIAN_LETTERS & set(form):
            persian.add(form)
    checks["numeral_forms_in_index"] = len(numeral)

    # -- records.tsv: census and context rules
    recs = {}
    eligibility = Counter()       # (panel, lang, main|other, measure)
    unspecified = Counter()
    missed = Counter()            # (group, panel)
    with open(raw / "records.tsv", encoding="utf-8") as f:
        for line in f:
            cells = line.split()
            if not cells:
                continue
            checks["tsv_records"] += 1
            pin, family, lang, split, n = (cells[0], cells[1], cells[2],
                                           cells[3], int(cells[4]))
            row = meta.get(pin)
            if row is None:
                checks["tsv_pin_absent_from_csv"] += 1
                continue
            ends = [int(x) for x in cells[5:5 + n]]
            total = int(cells[5 + n])
            ids = cells[6 + n:]
            if (row["family"], row["lang"], row["split"]) != (family, lang, split):
                checks["csv_tsv_field_mismatch"] += 1
            if int(row["words"]) != total:
                checks["csv_tsv_word_count_mismatch"] += 1
            panel = row["panel"]
            role = "main" if pin == family else "other"
            eligibility[(panel, lang, role, "records")] += 1
            eligibility[(panel, lang, role, "tokens")] += total
            if role != "main":
                continue
            if (len(ids) != total or any(a > b for a, b in zip(ends, ends[1:]))
                    or (ends[-1] if ends else 0) != total):
                checks["main_records_with_bad_structure"] += 1
                continue
            norm = [form_of.get(i, "") for i in ids]
            checks["main_tokens_absent_from_index"] += norm.count("")
            if lang not in ("ar", "fa"):
                unspecified["records"] += 1
                unspecified["tokens"] += total
                unspecified["numeral_forms"] += sum(w in numeral for w in norm)
                continue
            sites = find_sites(norm, ends, numeral)
            annotate(sites, norm)
            for p, form in enumerate(norm):
                group = omitted.get(form)
                if group:
                    missed[(group, panel)] += 1
                    if (group == "part_of_twelve" and p + 1 < total
                            and norm[p + 1] in TEN_SUFFIX):
                        missed[("part_of_twelve_before_ten", panel)] += 1
            recs[pin] = {
                "panel": panel, "lang": lang, "split": split, "total": total,
                "ends": sorted({e for e in ends if e}), "sites": sites,
                "persian": sum(w in persian for w in norm), "aligned": False}
    checks["csv_pins_absent_from_tsv"] = (
        len(meta) - checks["tsv_records"] + checks["tsv_pin_absent_from_csv"])

    # -- forms.tsv: alignment, written forms and possible card windows
    progress = {}
    with open(raw / "forms.tsv", encoding="utf-8") as f:
        for line in f:
            cells = line.rstrip("\r\n").split("\t")
            rec = recs.get(cells[0])
            words = [w for w in cells[2:] if w]
            if rec is None or not words:
                continue
            hits = sum(1 for w in words if digits.search(w))
            if hits:
                checks["written_tokens_with_digits"] += hits
            state = progress.setdefault(cells[0], [0, 0, []])
            start, stop = state[0], state[0] + len(words)
            while (state[1] < len(rec["sites"])
                   and rec["sites"][state[1]]["p"] < stop):
                s = rec["sites"][state[1]]
                state[1] += 1
                t = s["p"] - start
                a, b = max(0, t - BEFORE), min(len(words), t + AFTER + 1)
                s.update(written=words[t], window=words[a:b],
                         more=words[b:b + MORE], target=t - a + 1,
                         form_para=cells[1], word=t + 1, first=a + 1,
                         agree=light(words[t]) == s["form"])
            state[0] = stop
            state[2].append(stop)
    for pin, rec in recs.items():
        state = progress.get(pin, [0, 0, []])
        rec["aligned"] = state[0] == rec["total"] and state[2] == rec["ends"]
        checks["aligned_records" if rec["aligned"] else "unaligned_records"] += 1
        for s in rec["sites"]:
            usable = rec["aligned"] and s.get("agree", False)
            s["usable"] = usable
            checks["sites_usable_for_cards" if usable
                   else "sites_not_usable_for_cards"] += 1
            if usable:
                s["ev"] = s["ev"] + [e for e in written_evidence(s)
                                     if e not in s["ev"]]
            s["label"] = triage(s["ev"])

    # -- agreement with the supplied files
    count = {pin: len(r["sites"]) for pin, r in recs.items()}
    tokens = sum(r["total"] for r in recs.values())
    all_sites = [(pin, r, s) for pin, r in recs.items() for s in r["sites"]]
    observed = {
        "eligible_records": len(recs), "tape_tokens": tokens,
        "numeral_tokens": len(all_sites),
        "numeral_tokens_strict": sum(s["base"] not in LISTED
                                     for _, _, s in all_sites),
        "records_with_any_numeral": sum(c > 0 for c in count.values()),
        "records_with_14_or_more": sum(c >= RUN for c in count.values()),
        "records_with_9_or_more": sum(c >= SHORT_RUN for c in count.values())}
    agreement = {k: {"supplied": v, "here": observed[k], "same": observed[k] == v}
                 for k, v in SUPPLIED.items()}
    agreement["strict_if_only_exact_surfaces_removed"] = sum(
        s["form"] not in LISTED for _, _, s in all_sites)
    decoded = {}
    for pin, (face, letters) in FIELDED.items():
        first = recs[pin]["sites"][:RUN] if pin in recs else []
        decoded[pin] = {
            "values_same": [CARD[s["base"]] for s in first] == face,
            "letter_sums_same": [value_of_form[s["form"]] for s in first] == letters,
            "classes": dict(Counter(klass(s["base"]) for s in first)),
            "labels": dict(Counter(s["label"] for s in first)),
            "in_multiword_number": sum(bool(s["links"]) for s in first)}

    # -- per form, class, panel
    per_form = {}
    by_class, by_label, language = Counter(), Counter(), Counter()
    evidence, links, cues = Counter(), Counter(), Counter()
    cue_records = {}
    signatures = {}
    for pin, rec, s in all_sites:
        base, panel, group = s["base"], rec["panel"], klass(s["base"])
        row = per_form.setdefault(base, {
            "value": CARD[base], "class": group, "sites": 0, "pins": set(),
            "panel": Counter(), "language_tag": Counter(), "route": Counter(),
            "label": Counter(), "in_multiword_number": 0})
        row["sites"] += 1
        row["pins"].add(pin)
        row["panel"][panel] += 1
        row["language_tag"][rec["lang"]] += 1
        row["route"][s["route"]] += 1
        row["label"][s["label"]] += 1
        row["in_multiword_number"] += bool(s["links"])
        by_class[(panel, group)] += 1
        by_label[(group, s["label"])] += 1
        if base in PERSIAN_BASES and not s["persian_near"]:
            language[(group, "persian_form_without_persian_nearby")] += 1
        for e in set(s["ev"]):
            evidence[e] += 1
        for kind in s["links"]:
            links[(panel, kind)] += 1  # each link is met from both ends
        if s["cue"] and s["head"]:
            cues[(panel, s["cue"])] += 1
            cue_records.setdefault((panel, s["cue"]), set()).add(pin)
        signatures.setdefault(group, []).append(s["sig"])
    for row in per_form.values():
        row["records"] = len(row.pop("pins"))
        for k in ("panel", "language_tag", "route", "label"):
            row[k] = dict(row[k])

    # -- dependence on a few long works
    def mix(selected):
        return shares(Counter(klass(s["base"]) for pin, _, s in all_sites
                              if pin in selected))

    by_count = sorted(recs, key=lambda p: (-count[p], sha(p)))
    top, rest = set(by_count[:TOP]), set(by_count[TOP:])
    top_tokens = sum(recs[p]["total"] for p in top)
    with_any = [p for p in recs if count[p]]
    record_mean = {
        g: round(sum(sum(klass(s["base"]) == g for s in recs[p]["sites"]) / count[p]
                     for p in with_any) / max(1, len(with_any)), 4)
        for g in ("LISTED", "UNLISTED", "CLEAR")}
    works = {
        "all": concentration(count.values()),
        "by_panel": {panel: concentration(c for p, c in count.items()
                                          if recs[p]["panel"] == panel)
                     for panel in PANELS},
        "by_split": {k: concentration(c for p, c in count.items()
                                      if recs[p]["split"] == k)
                     for k in sorted({r["split"] for r in recs.values()})},
        "sites_per_1000_tokens": {
            "top_7": round(1000 * sum(count[p] for p in top) / max(1, top_tokens), 3),
            "rest": round(1000 * sum(count[p] for p in rest)
                          / max(1, tokens - top_tokens), 3)},
        "class_mix_top_7": mix(top), "class_mix_rest": mix(rest),
        "class_mix_mean_over_records": record_mean,
        "repeated_contexts": {
            g: {"sites": len(v), "distinct_nine_word_contexts": len(set(v))}
            for g, v in signatures.items()}}

    def ranking(score, minimum=RUN, allowed=None):
        pool = [p for p in recs if score[p][0] >= minimum
                and (allowed is None or allowed(p))]
        chosen = sorted(pool, key=lambda p: (-score[p][1], sha(p)))[:TOP]
        return {"records_with_14_or_more": len(pool),
                "panels_of_first_7": dict(Counter(recs[p]["panel"] for p in chosen)),
                "shared_with_fielded_7": len(set(chosen) & set(FIELDED))}

    unlisted_count = {p: sum(s["base"] not in LISTED for s in r["sites"])
                      for p, r in recs.items()}
    clear_count = {p: sum(s["base"] in CLEAR for s in r["sites"])
                   for p, r in recs.items()}
    works["first_seven_under_other_rules"] = {
        "plan_rule_most_numerals": ranking({p: (c, c) for p, c in count.items()}),
        "without_plan_homographs": ranking(
            {p: (c, c) for p, c in unlisted_count.items()}),
        "clear_forms_only": ranking({p: (c, c) for p, c in clear_count.items()}),
        "numerals_per_token": ranking(
            {p: (c, c / max(1, recs[p]["total"])) for p, c in count.items()}),
        "plan_rule_outside_split_4": ranking(
            {p: (c, c) for p, c in count.items()},
            allowed=lambda p: recs[p]["split"] != RESERVED_SPLIT)}

    # -- dependence on catalogue order: only landings outside the source can move
    order = {}
    for length in (SHORT_RUN, RUN):
        tally = Counter()
        for pin, rec in recs.items():
            if count[pin] < length:
                continue
            first = rec["sites"][:length]
            face = list(accumulate(CARD[s["base"]] for s in first))
            letters = list(accumulate(value_of_form[s["form"]] for s in first))
            tally["records"] += 1
            for name, path in (("value", face), ("letter", letters)):
                outside = sum(x > rec["total"] for x in path)
                tally[name + "_path_stays_in_source"] += outside == 0
                tally[name + "_landings"] += length
                tally[name + "_landings_outside_source"] += outside
            if length == RUN:
                steps = [CARD[s["base"]] for s in first[:OPEN]]
                gaps = sum(v > 1 for v in steps[1:])
                tally["opening_with_fewer_than_two_gaps"] += gaps < 2
                tally["opening_is_first_eight_words_of_source"] += (
                    max(steps) == 1)
        order["first_%d_sites" % length] = dict(tally)

    # -- language tags
    density = {p: 1000 * r["persian"] / r["total"]
               for p, r in recs.items() if r["total"]}
    tags = Counter()
    for pin, d in density.items():
        lang = recs[pin]["lang"]
        tags[(lang, "records")] += 1
        if (lang == "ar") == (d >= 20):
            tags[(lang, "records_whose_words_suggest_the_other_tag")] += 1
            tags[(lang, "numeral_sites_in_those_records")] += count[pin]

    # -- cards
    chosen, used, used_sigs, drawn = [], set(), set(), {}

    def pick(stratum, pin, options):
        return min(options, key=lambda s: sha("%s/%s/%s/%d"
                                              % (VERSION, stratum, pin, s["p"])))

    for pin in sorted(FIELDED):
        rec = recs.get(pin)
        options = [s for s in rec["sites"][:RUN] if s["usable"]] if rec else []
        drawn["FIELDED|" + pin] = {"quota": 1, "drawn": int(bool(options)),
                                   "sites_available": len(options)}
        if options:
            s = pick("FIELDED", pin, options)
            chosen.append(("FIELDED", pin, s))
            used.add(pin)
            used_sigs.add(s["sig"])

    tests = {
        "LISTED": lambda s: s["base"] in LISTED,
        "UNLISTED": lambda s: s["base"] in UNLISTED,
        "CLEAR": lambda s: s["base"] in CLEAR,
        "CUE_COUNT": lambda s: s["cue"] == "COUNT" and s["head"],
        "CUE_TIMES": lambda s: s["cue"] == "TIMES" and s["head"],
        "CONTROL_NUMBER": is_number_control,
        "CONTROL_NOT": is_not_control}
    for stratum, quotas in QUOTAS:
        for panel, quota in quotas:
            pool = []
            for pin, rec in recs.items():
                if (rec["panel"] != panel or rec["split"] == RESERVED_SPLIT
                        or pin in SEEN or pin in used):
                    continue
                options = [s for s in rec["sites"] if s["usable"]
                           and len(s["window"]) >= MIN_WINDOW
                           and tests[stratum](s)]
                if options:
                    pool.append((sha("%s/%s/%s" % (VERSION, stratum, pin)),
                                 pin, options))
            pool.sort(key=lambda item: item[:2])
            got = 0
            for _, pin, options in pool:
                if got == quota:
                    break
                s = pick(stratum, pin, options)
                if s["sig"] in used_sigs:
                    continue
                chosen.append((stratum, pin, s))
                used.add(pin)
                used_sigs.add(s["sig"])
                got += 1
            drawn[stratum + "|" + panel] = {"quota": quota, "drawn": got,
                                            "records_available": len(pool)}
    chosen.sort(key=lambda c: sha("%s/card/%s/%d" % (VERSION, c[1], c[2]["p"])))

    cards, continuation, key, coordinates = [], [], {}, {}
    for number, (stratum, pin, s) in enumerate(chosen, 1):
        rec, size = recs[pin], len(s["window"])
        cards.append({"card": number, "target": s["target"],
                      "words": [[i, w] for i, w in enumerate(s["window"], 1)]})
        continuation.append({"card": number, "words": [
            [i, w] for i, w in enumerate(s["more"], size + 1)]})
        key[str(number)] = {
            "stratum": stratum, "control": stratum.startswith("CONTROL"),
            "pin": pin, "panel": rec["panel"], "language_tag": rec["lang"],
            "split": rec["split"], "base": s["base"], "route": s["route"],
            "value": CARD[s["base"]], "class": klass(s["base"]),
            "automatic_label": s["label"], "evidence": sorted(s["ev"]),
            "links": s["links"], "cue": s["cue"]}
        coordinates[str(number)] = {
            "pin": pin, "paragraph": s["form_para"], "word_in_paragraph": s["word"],
            "word_in_record": s["p"] + 1, "window_first_word": s["first"],
            "window_words": size, "continuation_words": len(s["more"])}

    # -- write
    main_tokens = sum(v for k, v in eligibility.items()
                      if k[2:] == ("main", "tokens"))
    every_token = sum(v for k, v in eligibility.items() if k[3] == "tokens")
    summary = {
        "version": VERSION, "python": sys.version.split()[0],
        "inputs_sha256": {name: file_sha(raw / name) for name in (
            "records.csv", "records.tsv", "forms.tsv", "forms-index.tsv")},
        "script_sha256": file_sha(__file__),
        "input_checks": dict(checks),
        "eligibility": {
            "by_panel_language_role": {"|".join(k): v
                                       for k, v in eligibility.items()},
            "all_tokens": every_token, "main_tokens": main_tokens,
            "eligible_tokens": tokens,
            "eligible_share_of_all_tokens": round(tokens / max(1, every_token), 4),
            "main_records_without_language": dict(unspecified),
            "language_tag_check": {"|".join(k): v for k, v in tags.items()}},
        "agreement_with_supplied_files": agreement,
        "fielded_sources_first_14_sites": decoded,
        "forms": per_form,
        "class_by_panel": {"|".join(k): v for k, v in by_class.items()},
        "automatic_label_by_class": {"|".join(k): v for k, v in by_label.items()},
        "evidence_rules_met": dict(evidence),
        "language_warnings": {"|".join(k): v for k, v in language.items()},
        "multiword_number_links": {"|".join(k): v // 2 for k, v in links.items()},
        "cardinal_spellings_not_detected": {"|".join(k): v
                                            for k, v in missed.items()},
        "counting_cues": {"|".join(k): {"passages": v,
                                        "records": len(cue_records[k])}
                          for k, v in cues.items()},
        "long_works": works, "catalogue_order": order,
        "cards": {"total": len(cards), "by_quota": drawn,
                  "controls": sum(v["control"] for v in key.values()),
                  "with_empty_continuation": sum(not c["words"]
                                                 for c in continuation)},
    }
    out.mkdir(parents=True, exist_ok=True)
    dump(out / "summary.json", summary)
    dump(out / "cards.json", {"questions": QUESTIONS, "cards": cards})
    dump(out / "continuation.json", {"open_after_first_answers": True,
                                     "cards": continuation})
    dump(out / "key.json", {"private": True, "cards": key})
    dump(out / "coordinates.json", {"private": True, "no_text": True,
                                    "cards": coordinates})
    print("wrote %d cards to %s" % (len(cards), out))


if __name__ == "__main__":
    main(sys.argv)
