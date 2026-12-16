"""Name counts around two passages. Candidate generation only, including
homographs such as the preposition 'ala and parts of longer numbers.
"""

from collections import defaultdict, Counter
from itertools import groupby
from pathlib import Path
import re, sys
from bisect import bisect_right
from stage import normalize
from number_words import H, both, either, all_original
from end_hints import ELEVEN
from positions import val
from number_lookup import write

HUNDRED = either(H, "صد", "يكصد", "يصد", "ميه", "مات")
NUM = {
    11: ELEVEN,
    110: both(HUNDRED, either("عشر[هةا]?", "ده")),
    111: both(HUNDRED, ELEVEN),
    130: both(HUNDRED, either("ثلا?ث[يو]ن", "سي")),
}
DIGIT = re.compile(r"\d+")
FORMS = {k: re.compile(v) for k, v in NUM.items()}
MARKERS = {
    "Ali_or_prep": r"(?<!\S)(?:[فوبكل]?(?:ال)?)?علي(?=\s|$)",
    "ala": r"اعلي(?=\s|$)",
    "kafi": "كافي(?= |$)",
    "number": r"عدد|عد[هةت]|مقدار|بالحساب|حساب|ابجد|شماره|بالكبير",
    "math": "احسب|اتمم|تمم|متمم|مكمل|جمع|اضف|اضاف|زد|زايد|زياد|واحد|الف|تمام|يضاف",
    "name": r"اسم\s*(?:ال)?(?:اعلي|علي)(?= |$)|علي\s*(?:عليه|ع\s|بن\s*ابي|ابن\s*ابي|العظيم)",
    "completions": "متمم|مكمل",
    "three": r"(?:ثلا?ث[هة]?|سه)\s*(?:ال)?الف(?:ات|[هة])?(?= |$)",
    "three_forms": r"الف\s*(?:ال)?اول.{0,240}الف\s*(?:ال)?ثاني.{0,240}الف\s*(?:ال)?ثالث",
    "coincidence": "مقام\\s*الهوي[هة]|هندس[هة]|ظهور\\s*الف|هندسه",
    "chosen": "اختار|اجتب[يا]|اصطف[يا]|انتخاب|برگزيد",
    "first": "اول(?:\\s*(?:ما|ال)?\\s*(?:اسم|اسما|اختار|اجتب[يا]))?",
    "say": r"(?<!\S)[وف]?قل(?=\s|$)",
    "invocation": r"بسم\s*الله\s*الرحم[ا]?ن\s*الرحيم|بسمل[هة]",
}
MARKS = {k: re.compile(r) for k, r in MARKERS.items()}


def scan(text):
    words = normalize(text).split()
    tight = "".join(words)
    starts = [0]
    for a in words:
        starts.append(starts[-1] + len(a))
    for m in DIGIT.finditer(text):
        if len(m[0]) < 10 and int(m[0]) in FORMS:
            yield int(m[0]), len(normalize(text[: m.start()]).split()), "digits"
    for q, regex in FORMS.items():
        for m in regex.finditer(tight):
            yield q, bisect_right(starts, m.start()) - 1, "letters"


def run(folder):
    for s, e in [
        ("مائة وعشرة", 110),
        ("مائة عشر", 110),
        ("صد و یازده", 111),
        ("مائة أحد عشر", 111),
        ("مائة و احدى عشر", 111),
        ("احد عشر و مائة", 111),
        ("صد و ده", 110),
        ("تساوی ۱۱", 11),
        ("قاف و لام ۱۳۰", 130),
    ]:
        assert e in {n for n, _, _ in scan(s)}, s
    counts = defaultdict(Counter)
    data = defaultdict(list)
    for k, rows in groupby(all_original(Path(folder)), key=lambda v: v[0]):
        au = k[:2]
        counts[au]["records"] += 1
        w = []
        coord = []
        numbers = []
        for _, i, raw in rows:
            u = normalize(raw)
            if DIGIT.search(raw) or any(
                s in u
                for s in (
                    "عشر",
                    "يازده",
                    "صد",
                    "مئ",
                    "مائ",
                    "ماي",
                    "ماة",
                    "ثلاثين",
                    "ثلاثون",
                    "ثلثين",
                    "ثلثون",
                )
            ):
                for q, j, how in scan(raw):
                    numbers.append((q, len(w) + j, i, j + 1, how))
            words = u.split()
            coord.extend((i, j + 1) for j in range(len(words)))
            w.extend(words)
        t = " ".join(w)
        locations = defaultdict(list)
        starts = [0]
        for a in w:
            starts.append(starts[-1] + 1 + len(a))
        for a, rg in MARKS.items():
            locations[a] = [bisect_right(starts, m.start()) - 1 for m in rg.finditer(t)]
        for q, z, i, j, how in numbers:
            counts[au]["n" + str(q)] += 1
            vals = {a: min([abs(p - z) for p in v], default=None) for a, v in locations.items()}
            feats = [a for a, b in vals.items() if b is not None and b <= 36]
            if (
                q in (110, 111)
                or "name" in feats
                or "ala" in feats
                and "kafi" in feats
                or "say" in feats
                and "invocation" in feats
                or "number" in feats
                and "Ali_or_prep" in feats
            ):
                data[str(q)].append([k, i, j, how, feats])
            if "name" in feats:
                counts[au]["near_name_" + str(q)] += 1
        for tag, primary, rest, rad in (
            ("complement", "completions", ["name", "number"], 75),
            ("parallel", "three", ["name"], 90),
            ("geometry", "three", ["coincidence"], 40),
            ("series", "three_forms", [], 0),
            ("chosen", "chosen", ["first", "name"], 30),
            ("pair", "kafi", ["ala", "number"], 120),
            ("say_invocation", "say", ["invocation", "ala", "number"], 120),
        ):
            for z in locations[primary]:
                if all(any(abs(p - z) <= rad for p in locations[s]) for s in rest):
                    data[tag].append([k, *coord[z]])
    return {
        "note": "Locations give inventory work, paragraph and normalized word. For a digit, the word field is the gap before a word or just after the paragraph. Names include homographs. Numeric expressions include substrings of longer expressions. For 110 and 111 retain every candidate, for 11 and 130 restrict by the listed words and proximity of 36. Other screens are exploratory. No agreement by proximity alone.",
        "values": {
            s: val(s.replace(" ", ""))
            for s in [
                "علي",
                "اعلي",
                "علي العظيم",
                "كافي",
                "الكافي",
                "الاعلي",
                "قل",
                "هو",
                "محمد",
                "الف",
                "ح",
                "بسم الله الرحمن الرحيم",
            ]
        },
        "counts": counts,
        "candidates": data,
    }


if __name__ == "__main__":
    write(run(sys.argv[1]), sys.argv[2])
