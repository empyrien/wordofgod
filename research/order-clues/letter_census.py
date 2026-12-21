"""Which and how many letters occur around explicit alphabet statements?"""

import re, sys
from collections import Counter, defaultdict
from itertools import groupby
from number_lookup import write
from epistle_openings import letters
from verbs import rows

ABJD = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
ALIF = "ابتثجحخدذرزسشصضطظعغفقكلمنهوي"
assert len(set(ABJD)) == len(ABJD) == 28 and set(ALIF) == set(ABJD)
FOLD = str.maketrans("ةئؤى", "هيوي")
LAB = "قل الحروف ثمانية وعشرين من عند الله العزيز العيزوز قل ركبها الله بشان حبيب كل عنها عاجزون قل ذلك تنزيل من لدنه يشهد بانه هو المقتدر القيدور هو الذي ينزل ما يشاء بامره اقرب من ان يقول له كن فيكون قل هو القادر علي ما يشاء لا اله الا هو المعيلم السبوح هو الذي قد احاط فضله كل شيء".split()
UNITS = {
    22: "اثن(?:ين|ان|تي|تين|تان)|ثاني[ةه]|دو",
    28: "ثمان(?:ي[ةه]?|[يه]|[ةه])?|هشت",
    29: "تسع[ةه]?|نه",
}
COUNTS = {
    q: re.compile(
        r"(?:و|ف|ب|ال|بال|وب|وال)?(?:"
        + a
        + r")(?:و(?:ال)?عشر[يو]ن)|(?:و|ب|به|و?در)?بيست(?:و)?"
        + r"(?:"
        + a
        + r")"
    )
    for q, a in UNITS.items()
}
WORD = re.compile(r"(?:حروف|احرف|الفبا|الفباء|^حرف|الحرف|احراف)")
COMPOSE = re.compile(
    r"(?:تركيب|ركب|تاليف|تالف|تئليف|تءليف|نظم|تدوين|ترتيب|مرتبت|ترتب|چيد|پيوست|مرتب|ترتيل|مؤلف|مولف|ترکيب)"
)
TOKEN = re.compile(r"(?:حروف|احرف|الفبا|^حرف|الحرف|كلمات|كلمه|كلمة|الفاظ)")


def nums(w):
    for i, t in enumerate(w):
        if not any(k in t for k in ("ثمان", "اثن", "تسع", "بيست", "ثاني")):
            continue
        for m in (1, 2, 3):
            if i + m > len(w):
                continue
            u = "".join(w[i : i + m])
            for n, patt in COUNTS.items():
                if patt.fullmatch(u):
                    yield i, i + m, n


def distinct(t, hamza=False):
    return "".join(
        dict.fromkeys(a for a in t.translate(FOLD) if a in (ABJD + "ء" if hamza else ABJD))
    )


def short(w):
    s = "".join(w)
    chars = distinct(s)
    initial = distinct("".join(t[0] for t in w))
    final = distinct("".join(t[-1] for t in w))
    return dict(
        n=len(w),
        letters=len(s),
        different=len(chars),
        additional_hamza=len(distinct(s, True)),
        miss="".join(u for u in ABJD if u not in chars),
        initials=len(initial),
        finals=len(final),
        order=chars if len(chars) == 28 else None,
        alphabet=chars == ALIF,
        abjad=chars == ABJD,
    )


def windows(w):
    return {str(n): dict(first=short(w[:n]), last=short(w[-n:])) for n in (19, 28, 95)}


def parts(w):
    start = 1 + w.index("وعشرين")
    action = 1 + next(i for i, t in enumerate(w) if "ركب" in t)
    end = 1 + w.index("عاجزون")
    out = {
        "clause": w[:end],
        "after_number": w[start:end],
        "after_action": w[action:end],
        "paragraph": w,
    }
    for key, i in [("say", 0), ("number", start), ("action", action), ("end", end)]:
        out[key + "_next28"] = w[i : i + 28]
        out[key + "_rest"] = w[i:]
    return {k: short(q) for k, q in out.items()}


def last_new(w):
    seq = [set(t.translate(FOLD)).intersection(ABJD) for t in w]
    if len(set.union(*seq)) != 28:
        return None
    n = len(seq)
    c = Counter()
    end = 0
    waits = []
    for i in range(n):
        while len(c) < 28:
            c.update(seq[end % n])
            end += 1
        waits.append(end - i)
        for t in seq[i]:
            c[t] -= 1
            if c[t] == 0:
                del c[t]
    return dict(
        actual=waits[0],
        words_left=n - waits[0],
        n=n,
        exact=waits.count(n),
        near=sum(d >= n - 5 for d in waits),
        ge=sum(v >= waits[0] for v in waits),
        delay=sum(waits) / n,
    )


def main(paths):
    documents = letters(paths)
    series = {}
    for i, r in documents.items():
        w = r["body"]
        series[i] = dict(
            header=short(r["words"]),
            body=short(w),
            both=short(r["words"] + w),
            windows=windows(w),
            last_new=last_new(w),
        )
    detail = {}
    overall = defaultdict(Counter)
    missing = defaultdict(Counter)
    statements = []
    construction = []
    for k, stream in groupby(rows(*paths), key=lambda r: r[1]):
        content = []
        for _, _, n, w in stream:
            if not w:
                continue
            content.extend(w)
            if k == documents[11]["id"] and n == 7:
                detail["PI"] = parts(w)
                detail["Labib_wording"] = parts(LAB)
                body = list(documents[11]["body"])
                j = body.index("بثانية") - 2
                assert tuple(body[j : j + len(w)]) == w
                detail["with_print_in_body"] = short(body[:j] + LAB + body[j + len(w) :])
            line = " ".join(w)
            if not TOKEN.search(line):
                continue
            if WORD.search(line) and ("عشر" in line or "بيست" in line):
                for a, b, p in nums(w):
                    cue = [
                        i for i in range(max(0, a - 8), min(len(w), b + 8)) if WORD.search(w[i])
                    ]
                    if not cue:
                        continue
                    loc = min(cue, key=lambda x: abs(x - a))
                    statements.append(
                        dict(
                            k=k,
                            p=n,
                            at=a + 1,
                            n=p,
                            phrase=w[a:b],
                            letters=w[loc],
                            before=short(w[max(0, min(a, loc) - 28) : min(a, loc)]),
                            after=short(w[max(b, loc + 1) : max(b, loc + 1) + 28]),
                            first=short(w[:28]),
                            last=short(w[-28:]),
                            whole=short(w),
                        )
                    )
            if COMPOSE.search(line):
                names = [i for i, t in enumerate(w) if TOKEN.search(t)]
                for j, t in enumerate(w):
                    if not COMPOSE.search(t):
                        continue
                    if not names:
                        continue
                    loc = min(names, key=lambda x: abs(x - j))
                    if abs(loc - j) > 12:
                        continue
                    construction.append(
                        dict(k=k, p=n, at=j + 1, verb=t, cue=w[loc], offset=loc - j)
                    )
        s = set("".join(content).translate(FOLD))
        q = "".join(a for a in ABJD if a not in s)
        overall[k[:2]][len(q)] += 1
        missing[k[:2]].update(q)
    return dict(
        clause=detail,
        series=series,
        rest=overall,
        missed_letters=missing,
        statements=statements,
        construction=construction,
    )


if __name__ == "__main__":
    write(main(sys.argv[1:4]), sys.argv[4])
