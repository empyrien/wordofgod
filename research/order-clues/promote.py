"""Separate the two orders of decimal reduction and test specificity."""

import json, re, sys
from pathlib import Path
from itertools import product
from collections import Counter
from stage import read
from positions import COMPONENTS, screen, val


def digits(n):
    return sum(map(int, str(n)))


def numbers(s):
    n = val(s)
    return dict(
        word=s,
        value=n,
        digits=digits(n),
        letters=sum(digits(val(x)) for x in s),
        raised=10 * digits(n),
    )


def options():
    four = [x for x in COMPONENTS if len(x) == 4]
    three = [x for x in COMPONENTS if len(x) == 3]
    allpairs = []
    for a, b in product(four, three):
        if 10 * digits(val(a)) == val(b):
            allpairs.append(
                dict(
                    four=a,
                    three=b,
                    value=val(a),
                    digits=digits(val(a)),
                    raised=val(b),
                    forward=screen(b + " " + a),
                    backward=screen(a + " " + b),
                )
            )
    coupled = [
        (x["three"], x["four"], y["four"])
        for x, y in product(allpairs, repeat=2)
        if x["three"] == y["three"]
    ]
    out = {
        "pairs": allpairs,
        "total_candidates_each_direction": len(four) * len(three),
        "compatible": len(allpairs),
        "eleven": [p["four"] + " " + p["three"] for p in allpairs if p["digits"] == 11],
        "ali": [p["four"] for p in allpairs if p["three"] == "علي"],
        "four_letter_components": {s: val(s) for s in four if digits(val(s)) == 11},
        "chains": len(coupled),
        "chains_distinct": sum(a != b for _, a, b in coupled),
        "match_slots": [
            (s, a, b) for s, a, b in coupled if screen(s + a) == "عدم" and screen(b + s) == "حين"
        ],
        "match_totals": [
            (s, a, b) for s, a, b in coupled if val(s + a) == 202 and val(b + s) == 238
        ],
        "match_totals_slots": [
            (s, a, b)
            for s, a, b in coupled
            if val(s + a) == 202
            and val(b + s) == 238
            and screen(s + a) == "عدم"
            and screen(b + s) == "حين"
        ],
    }
    return out


TEN = r"(?:عشر[هة]?|ده)"
ELEVEN = r"(?:(?:احدي?|ي?ك) ?عشر[هة]?|يازده)"
HUNDRED = r"(?:مائ[هة]|ماي[هة]|مي[هة]|صد)"
NAME = re.compile(r"(?<!\w)(?:[وبلف]?(?:ال)?)(?:محمد|حسن|حسين|جعفر)\b")
MATH = re.compile("جمع|ترق|صعد|هندس|رقم|عدد|عد[هة]|يحسب|بيه|مراتب|شمار|ترفيع|تصعد|عروج")
TENS = re.compile(r"(?<!\w)[وبلف]?(?:ال)?(?:" + TEN + "|" + ELEVEN + r")\b")
HUNDS = re.compile(r"(?<!\w)[وبلف]?(?:ال)?" + HUNDRED + r"\b")
PROMOTION = re.compile(r"ترق|ترفيع|تصعد|يرتفع|يصعد")


def scan(cache, proof):
    words = Counter()
    data = {"same_paragraph": [], "possible_promotion": [], "name_with_ten_and_raising": []}
    for k, i, t in read(cache):
        words.update(w for w in t.split() if len(w) == 4)
        if not TENS.search(t):
            continue
        hasname = NAME.search(t)
        hundred = HUNDS.search(t)
        raising = PROMOTION.search(t)
        if (
            (hasname and hundred and MATH.search(t))
            or (hundred and raising)
            or (raising and hasname)
        ):
            if hasname and hundred and MATH.search(t):
                data["same_paragraph"].append([k, i])
            if hundred and raising:
                data["possible_promotion"].append([k, i])
            if hasname and raising:
                data["name_with_ten_and_raising"].append([k, i])
            if proof:
                m = raising or hundred
                print(k, i, t[max(0, m.start() - 79) : m.end() + 103], file=proof)
    eligible = {s: n for s, n in words.items() if val(s) > 0}
    eleven = {s: n for s, n in eligible.items() if digits(val(s)) == 11}
    return dict(
        components=options(),
        worked=[numbers(x) for x in ["علي", "محمد", "حسين", "حسن", "جعفر", "موسي"]],
        four_letters=dict(
            types=len(words),
            scorable=len(eligible),
            digit_sum_11=len(eleven),
            digit_sum_11_occurrences=sum(eleven.values()),
            top=sorted(eleven.items(), key=lambda z: (-z[1], z[0]))[:12],
        ),
        textual_candidates=data,
        one_deletion={
            s: [s[:i] + s[i + 1 :] for i in range(len(s))] for s in ["علي", "محمد", "حسين"]
        },
    )


if __name__ == "__main__":
    proof = open(sys.argv[3], "w", encoding="utf8") if len(sys.argv) > 3 else None
    Path(sys.argv[2]).write_text(
        json.dumps(scan(sys.argv[1], proof), indent=2, ensure_ascii=False) + "\n", encoding="utf8"
    )
