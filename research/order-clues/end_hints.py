"""Arabic and Persian reference checks for the 112 alignment. Candidate
lists need human interpretation. Digits, headings and numerical words can
include editorial material. Proximity by itself never confirms a reading."""

from collections import defaultdict, Counter
from pathlib import Path
from itertools import groupby
from bisect import bisect_right
import re, sys
from stage import normalize
from number_words import all_original, H, TH, P, NINE, either, cat, both, raw_digits
from number_lookup import write
from qadr import PATTERNS

ONE = either("ا?حد" + P, "ا?حدي", "واحد" + P, "يك")
SIXTY = either("ست[يو]ن", "ش[صس]ت")
THREE = either(TH + H, "سيصد", "سهصد")
ELEVEN = either(cat(ONE, "عشر" + P), "يازده")
NINETEEN = either(cat(NINE, "عشر" + P), "نوزده", "نوزدهم", "عشر" + P + r"وتسع" + P)
NAMES = {
    "n361": both(THREE, both(ONE, SIXTY)),
    "n311": both(THREE, ELEVEN),
    "n551": both(either("خمس" + P + H, "پانصد", "پنجصد"), both(ONE, either("خمس[يو]ن", "پنجاه"))),
    "n1002": both(either("الف", "هزار"), either("ا?ثن[اي]ن", "ا?ثنت[اي]ن", "دو")),
    "n451": both(either("اربع" + P + H, "چهارصد"), both(ONE, either("خمس[يو]ن", "پنجاه"))),
    "n470": both(either("اربع" + P + H, "چهارصد"), either("سبع[يو]ن", "هفتاد")),
    "n19": NINETEEN,
    "n111": both(either(H, "صد"), ELEVEN),
    "n130": both(either(H, "صد"), either("ثلا?ث[يو]ن", "سي")),
}
S = PATTERNS["112"]
STRONG = (
    S["title"]
    + "|"
    + S["first"]
    + "|"
    + S["rest"]
    + r"|(?:لم\s*يلد|لم\s*يولد|لم\s*يكو?ن\s*له\s*كفو[ا]?|له\s*كفو[ا]?\s*احد)"
)
FEAT = {
    "sura": STRONG,
    "q112": r"لم\s*يلد|لم\s*يولد|لم\s*يكو?ن\s*له\s*كفو[ا]?|له\s*كفو[ا]?\s*احد",
    "samad": "صمد",
    "exclusive": "الاخلص|اخلاص|الا?خلا?ص",
    "title": "كتاب\\s*(?:ال)?اسما|صحيف[هة]\\s*(?:ال)?اسما|باب\\s*(?:ال)?اخلص|الواحد\\s*الرابع",
    "words": "عدة|عدت|عده|عدد|ابجد|حساب|بالكبير|بالاوسط|حروف|احرف|شماره|حرف",
    "instruction": "استخرج|استخراج|اشار[ةه]|رمز|رتب|ترتيب|طابق|مطابق|ميزان|استنط[قک]",
    "all": r"(?:كل\s*شي[يئ]?\s*ء?|كل\s*شئ|كيل\s*شي|كليشيء)",
    "abstract": r"بقاء|باقي|باقيا|باقي[هة]|يبقي",
    "expression": r"باقي[اةه]?\s*بعد\s*(?:فنا[ءي]?\s*)?كل\s*ش[ئي]",
    "blessing": r"بسم\s*الله\s*الرحم[ا]?ن\s*الرح[ي]?م|بسمل[هة]|تسمي[هة]",
    "sufficient": r"كافي(?= |$)",
    "lofty": r"اعلي(?= |$)",
    "say": r"(?<!\S)[وف]?قل(?=\s|$)",
    "letter": r"احرف|حروف|حرف",
    "divine": r"سور[ةهت]|ايات|اي[هةت]\s",
}
REG = {k: re.compile(r) for k, r in FEAT.items()}
NUM = {k: re.compile(r) for k, r in NAMES.items()}
CHECKS = {
    "sura_361": ("sura", "n361"),
    "sura_311": ("sura", "n311"),
    "sura_19": ("sura", "n19"),
    "all_19_letters": ("all", "letter", "n19"),
    "math_with_all": ("sura", "all", "words"),
    "math_with_remaining": ("sura", "abstract", "words"),
    "explicit_expression": ("sura", "expression"),
    "abstract_quote": ("q112", "abstract"),
    "book_link": ("sura", "title"),
    "title_ikhlas": ("title", "exclusive", "words"),
    "ikhlas_q112": ("exclusive", "q112"),
    "book_instruction": ("title", "instruction", "divine"),
    "19_samad": ("n19", "samad"),
    "q112_samad": ("q112", "samad", "words"),
    "numerology_361": ("n361", "all"),
    "numerology_311": ("n311", "all"),
    "names": ("sufficient", "lofty", "words"),
    "lofty_invocation": ("say", "lofty", "blessing", "words"),
    "say_111": ("say", "n111", "words"),
    "say_130": ("say", "n130", "words"),
    "number_451": ("sura", "n451"),
    "number_470": ("sura", "n470"),
    "number_551": ("sura", "n551"),
    "number_1002": ("sura", "n1002"),
}


def minimum(lists):
    v = [(j, i) for i, a in enumerate(lists) for j in a]
    v.sort()
    left = 0
    count = Counter()
    best = None
    for j, i in v:
        count[i] += 1
        while len(count) == len(lists):
            start, ix = v[left]
            item = (j - start, start, j)
            if best is None or item < best:
                best = item
            count[ix] -= 1
            if not count[ix]:
                del count[ix]
            left += 1
    return best


def run(folder):
    examples = {
        361: ["ثلاثمائة وواحد وستون", "سيصد و شصت و يك"],
        311: ["ثلث مائة واحد عشر", "سیصد و یازده"],
        19: ["تسعة عشر", "نوزده"],
        111: ["مائة و احدى عشر", "صد و یازده"],
        470: ["اربعمائة وسبعون"],
        1002: ["الف و اثنين"],
    }
    for n, L in examples.items():
        for a in L:
            assert NUM["n" + str(n)].search(normalize(a).replace(" ", "")), (a, n)
    summary = defaultdict(Counter)
    hits = defaultdict(list)
    numeric = defaultdict(list)
    study = set()
    for k, group in groupby(all_original(Path(folder)), key=lambda v: v[0]):
        if k in study:
            raise AssertionError(k)
        study.add(k)
        data = list(group)
        paras = []
        w = []
        dig = defaultdict(list)
        for _, n, r in data:
            t = normalize(r).split()
            paras.extend((n, i + 1) for i in range(len(t)))
            if t:
                for d in raw_digits(r):
                    key = "n" + str(d)
                    if key not in NUM:
                        continue
                    # Use the first occurrence of each digit sequence in the
                    # paragraph, flagged as approximate after token folding.
                    z = next(
                        (
                            m.start()
                            for m in re.finditer(r"\d+", r)
                            if len(m[0]) < 10 and int(m[0]) == d
                        ),
                        0,
                    )
                    q = min(len(t) - 1, len(normalize(r[:z]).split()))
                    dig[key].append(len(w) + q)
            w.extend(t)
        if not w:
            continue
        t = " ".join(w)
        tight = t.replace(" ", "")
        starts = [0]
        for a in w:
            starts.append(starts[-1] + len(a))
        loc = defaultdict(list)
        for a, rg in NUM.items():
            for hit in rg.finditer(tight):
                loc[a].append(bisect_right(starts, hit.start()) - 1)
            if a != "n19":
                numeric[a].extend([k, *paras[i], "letters"] for i in loc[a])
                numeric[a].extend([k, *paras[i], "digits"] for i in dig[a])
            loc[a].extend(dig[a])
        spaces = [i + j for j, i in enumerate(starts)]
        for a, rg in REG.items():
            loc[a] = [bisect_right(spaces, m.start()) - 1 for m in rg.finditer(t)]
        au = k[:2]
        summary[au]["records"] += 1
        for a, vals in loc.items():
            if vals:
                summary[au][a] += 1
        for label, keys in CHECKS.items():
            if not all(loc[x] for x in keys):
                continue
            span, a, b = minimum([loc[x] for x in keys])
            if span <= 120:
                hits[label].append([k, span, paras[a], paras[b]])
    for v in hits.values():
        v.sort(key=lambda r: (r[1], r[0]))
    return {
        "note": "Mechanical candidates only. Shortest window per record containing the start of every expression, up to 120 normalized words even across paragraph breaks. Entries give work, distance and end coordinates as [paragraph,word]. Full numeric candidates include one entry per matched string and one approximate position per digit value per paragraph. Partial and longer numbers and editorial material can match. Coverage limited to normalized regular expressions and the local inventory. Nineteen-letter references require a manual check of their grammatical object.",
        "summary": summary,
        "checks": CHECKS,
        "candidates": dict(hits),
        "numbers": dict(numeric),
    }


if __name__ == "__main__":
    write(run(sys.argv[1]), sys.argv[2])
