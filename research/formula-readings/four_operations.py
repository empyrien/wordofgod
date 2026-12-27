"""Check letter spelling, rank and grammar separately. Publish no long excerpts.
python3 -B four_operations.py RAW QURAN SIMPLE OUT PRIVATE
"""

import re
import sys
from bisect import bisect_right
from collections import Counter
from hashlib import sha256
from pathlib import Path

from moon_limits import source
from numeral_advice import alphabet, records, write

PANEL = ("BB", "BH", "AB")
P = r"(?:[وف]?(?:[بك]?(?:ال)?|لل))"
NAMES = "الف باء جيم دال هاء واو زاي حاء طاء ياء كاف لام ميم نون سين عين فاء صاد قاف راء شين تاء ثاء خاء ذال ضاد ظاء غين".split()
ABC = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
AB = {s: (i % 9 + 1) * 10 ** (i // 9) for i, s in enumerate(ABC)}
AB["ء"] = 1
NAME = dict(zip(ABC, NAMES, strict=True))
THREE = [(s, 1) for s in [2, 3, 10, 11, 12, 14, 15, 26, 28, 29, 30, 31, 32]] + [(42, 2)]
OPS = ("ترقي", "تنزل", "ترفع", "تساوي")
TECH = re.compile(P + "(" + "|".join(OPS) + ")(?:ه|ها|ات|ي|شان|اتش|ان|اتكم|ا|ك|ت)?")
PLAIN = re.compile(P + "(" + "|".join(OPS) + ")")
LETTER = re.compile(P + "(" + "|".join(NAMES) + ")")
TARGET = re.compile(P + "(لام|كاف)")
RANK = re.compile(
    P
    + r"(?:مقام|مرتب[هةت]|مراتب|رتب[هة]|مقامات|منازل|مئات|الاف|احاد|عشرات|عشره|عشرة|مائة|مئه|مايه|الوف|درج[هة]|درجات|ارتقا|هندسه|هندسة|اربعه|اربع|اربعة|دهگان|صدگان|هزارگان|يكان|عشرين|عشرون|ثلثين|ثلاثين|ثلثون|ثلاثون)"
)
COUNT = re.compile(
    P
    + r"(?:حرف|حروف|حرفات|حروفات|عدد|اعداد|عد[هةت]|رقم|رقوم|ارقام|رقومات|استنطاق|ابجد|اعداد|نقاط|حساب|هندس[ةه]|اشكال|شمار|نمره|تعداد)(?:ي|ه|ها|كم|ك|ان|اش|ش|يها|ات|اتها)?"
)
MEASURE = re.compile(
    P
    + r"(?:نقط[ةهت]|هندس[هة]|خطوط|احاد|عشرات|مئات|الوف|رقم|لفظ|احرف|اعداد|عدد|جمع|حساب|تشطير|ضرب|طرح|نقص|استنطاق|تبسيط|تضعيف|جفر|قسمة|مقدار|بالا|فرود|قسمت)(?:ها|ه|ي|هم|ك|ات|ته|ش)?"
)
ANT = re.compile(r"(?:اربع|رابع|چهار|مقام|رتب|مراتب|اول|اخر|نخست|پايان)")
CAND = re.compile(
    P
    + r"(?:ثلاث|ثلث|اثن|ثني|اثني|عشر|عشرين|ثلاثين|ثلاثون|ثلثين|ثلثون|اثنت|ثنت|تثليث|ثالث|الثاني|دو|سه|بيست|سي).*"
)


def h(s):
    return sha256(s.encode()).hexdigest()


def ab(s):
    return sum(AB[x] for x in s)


def quran(js, txt, o):
    gp = []
    letters = []
    assert len(ABC) == len(set(ABC)) == 28
    for enc, verses in source(js, txt).items():
        for s, i in THREE:
            v = verses[s, i][0]
            assert len(v) == 3
            name = NAME[v[1]]
            gp.append(
                [
                    enc,
                    s,
                    i,
                    v,
                    v[1],
                    name,
                    ab(v),
                    ab(name),
                    int(Counter(v) == Counter(name)),
                    int(v == name),
                ]
            )
        group = Counter(x[3] for x in gp if x[0] == enc)
        assert group == {"الم": 6, "الر": 5, "طسم": 2, "عسق": 1}
        for ch in "لك":
            k = 0
            for i in (1, 2, 3):
                for j, w in enumerate(verses[108, i], 1):
                    for ix, t in enumerate(w):
                        if t == ch:
                            k += 1
                            letters.append(
                                [
                                    enc,
                                    108,
                                    i,
                                    j,
                                    ix + 1,
                                    k,
                                    ch,
                                    NAME[ch],
                                    AB[ch],
                                    AB[ch] // 10,
                                    len(NAME[ch]),
                                ]
                            )
            assert k == 4
    write(
        o,
        "four-letters",
        "encoding sura verse opening middle name input_value name_value same_letters exact_order",
        gp,
    )
    write(
        o,
        "four-kawthar",
        "encoding sura verse token letter instance target name value tens_digit written_length",
        letters,
    )


def run(raw, js, txt, o, d):
    o.mkdir(exist_ok=True, parents=True)
    d.mkdir(exist_ok=True, parents=True)
    quran(js, txt, o)
    _, v = alphabet(raw)
    ids = lambda pat: {i for i, w in enumerate(v) if pat.fullmatch(w)}
    ops = {i: m.group(1) for i, w in enumerate(v) if (m := TECH.fullmatch(w))}
    strict = ids(PLAIN)
    target = ids(TARGET)
    marks = {
        "rank": ids(RANK),
        "letter": ids(LETTER),
        "count": ids(COUNT),
        "operation": ids(MEASURE),
    }
    assert set(ops.values()) == set(OPS)
    out = []
    prior = []
    kaw = []
    private = []
    check = []

    def addtext(code, p, para, s):
        private.append([code, p, para, s])
        return h(s)

    for p, f, lang, ends, word in records(raw, PANEL):
        para = lambda i: bisect_right(ends, i) + 1
        if p == "BB00007":
            for i, t in enumerate(word):
                if t not in target:
                    continue
                a = max(0, i - 40)
                b = i + 41
                s = " ".join(v[x] for x in word[a:b])
                code = f"K{i + 1}"
                q = addtext(code, p, para(i), s)
                num = sorted(set(v[x] for x in word[a:b] if CAND.fullmatch(v[x])))
                kaw.append([code, p, para(i), i + 1, v[t], len(num), q])
        if p == "BH00020":
            for i, t in enumerate(word[: ends[54]]):
                hits = ANT.findall(v[t])
                if not hits:
                    continue
                s = " ".join(v[x] for x in word[max(0, i - 12) : i + 13])
                q = addtext(f"A{i + 1}", p, para(i), s)
                prior.append([p, para(i), i + 1, v[t], " ".join(hits), q])
        occ = [j for j, u in enumerate(word) if u in ops]
        for m, i in enumerate(occ):
            for j in occ[m + 1 :]:
                if j - i > 40:
                    break
                x, y = word[i], word[j]
                if ops[x] == ops[y]:
                    continue
                span = word[max(0, i - 40) : j + 41]
                tags = (
                    " ".join(k for k, group in marks.items() if any(t in group for t in span))
                    or "-"
                )
                s = " ".join(v[t] for t in span)
                code = h(f"{p}-{i + 1}-{j + 1}")[:12]
                q = addtext(code, p, para(i), s)
                local = tuple(ops[t] for t in word[i : j + 1] if t in ops)
                out.append(
                    [
                        code,
                        p,
                        f,
                        lang,
                        para(i),
                        i + 1,
                        para(j),
                        j + 1,
                        ops[x],
                        ops[y],
                        j - i,
                        int(x in strict and y in strict),
                        len(set(local)),
                        int(local == OPS),
                        tags,
                        q,
                    ]
                )
                if p == "BH00020" and para(i) == 56 and len(set(local)) == 4:
                    check.append(code)
    assert check
    write(
        o,
        "four-neighbors",
        "code work family language paragraph_a start paragraph_b end op_a op_b distance strict terms exact_four cues sha256",
        out,
    )
    write(o, "four-antecedents", "work paragraph position form term sha256", prior)
    write(o, "four-mentions", "code work paragraph word form possible_numbers sha256", kaw)
    write(d, "four-question", "code work paragraph text", private)
    print(
        "pairs",
        len(out),
        "works",
        len({r[1] for r in out}),
        Counter((r[1][:2], r[11], r[12]) for r in out),
    )
    print(
        "with any tag",
        sum(x[-2] != "-" for x in out),
        "term combinations",
        Counter((x[8], x[9]) for x in out),
    )
    print("antecedents", len(prior), Counter(t[4] for t in prior))
    print("kawthar", len(kaw))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
