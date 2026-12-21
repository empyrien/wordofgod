"""Numbers and spelling in the Qā'im–Qayyūm question. No scanning of hidden word orders.
After known answers, exhaust all alternatives rather than treating the target as unique by definition.
"""

import sys
from pathlib import Path
from collections import Counter, defaultdict
from itertools import product
import re
from names import write, dump
from gates import SINGLE, measure, parse
from tables import value
from rectangle import ABC, abjad
from sources import works

HAM = "ءئؤ"
EX = {1, 6, 10}
LET = {abjad(i): c for i, c in enumerate(ABC)}
CONST = value("قيوم") - value("قام")
assert (value("قيوم"), value("قام"), CONST) == (156, 141, 15)


# Include a bare hamza and both seats. Arabic initial alif with hamza becomes alif
# in this corpus. Preserve the contrast between ئ and ي. No guessed double letters.
def shape(stem):
    if sum(c in HAM for c in stem) != 1:
        return None
    left = re.sub("[ءئؤ]", "", stem)
    if set(left) <= set(ABC):
        return value(left)
    return None


def both(letters, deposit):
    return [(x, y) for x, y in product(letters, repeat=2) if x + y + deposit == CONST]


def examine(lex):
    counts = Counter()
    for w, n in lex.items():
        for mode in ("article", "no_strip"):
            stem = w.removeprefix("ال") if mode == "article" else w
            if (a := shape(stem)) is not None:
                counts[mode, stem, a] += n
    return counts


def competitors(lex):
    rows = []
    report = {}
    for k, dist in lex.items():
        shapes = examine(dist)
        report[k] = {}
        for mode in ("article", "no_strip"):
            allstems = [(stem, a, n) for (how, stem, a), n in shapes.items() if how == mode]
            for stem, a, n in sorted(allstems):
                choices = both(sorted(EX), a)
                if not choices:
                    continue
                rows.append(
                    (
                        k,
                        mode,
                        stem,
                        a,
                        n,
                        " ".join(f"{x}+{y}" for x, y in choices),
                        int(a == 8),
                        int("ه" in stem),
                        int(stem.endswith("ء")),
                        int("ئ" in stem or "ؤ" in stem),
                    )
                )
            part = [s for s, a, n in allstems if a == 8]
            report[k][mode] = dict(
                hamza_types=len(allstems),
                fixed_eight=sorted(part),
                final=sorted(s for s in part if s.endswith("ء")),
                with_five=sorted(s for s in part if "ه" in s),
                all_three=sorted(s for s in part if s.endswith("ء") and "ه" in s),
            )
    write(
        "paired-hamza.csv",
        "panel terms stem fixed tokens possible_xy fits_both h_in_stem final seat",
        rows,
    )
    return report


def label_results():
    hits = defaultdict(list)
    for word in SINGLE:
        v = measure(parse([word]))["primary"]
        hits[v].append(word)
    return {n: hits[n] for n in (5, 9, 14, 15)}


def roots():
    # For each of the three readings of the middle sign, keep all complementary answers.
    return {
        str(x): dict(
            x=x,
            difference=CONST - x,
            answers_if_hamza=sorted(y for a, y in both(EX, 8) if a == x),
            answer_letter=LET.get(CONST - x),
        )
        for x in sorted(EX)
    }


def joined(w, lex):
    return (
        (w in lex)
        or (w[:1] in ("ب", "و", "ف", "ك", "ل") and w[1:] in lex)
        or (w.startswith("لل") and w[1:] in {s.removeprefix("ا") for s in lex})
    )


FIRST = {a + t for a in ("", "ال") for t in ("قائم", "قايم")}
SECOND = {"القيوم", "قيوم"}
MARK = "فرق|تفاوت|فاصل"
FORM = "خمسة عشر|خمس عشر|پانزده|پنجم عشر|خامس من بعد العشر|خامس عشر|خمسةعشر|خمسعشر"
M6 = "ست ستة سته الست الستة السته شش ششم السادس سادس ستا سادسا".split()
M9 = "تسع تسعة تسعه التسع التسعة التسعه نه نهم التاسع تاسع تسعا تاسعا".split()
M14 = "اربع عشر|اربعة عشر|اربعه عشر|چهارده|اربعةعشر|اربععشر"
M5 = "خمس خمسہ خمسة خمسه الخمسة الخمس پنج پنجم الخامس خامس خمسا خامسا".split()
WRITING = "همز|هندس|شكل|حساب|تحسب|عددا|عدد|اعداد"


def observed(x, observations, short, wide):
    if not any("قائم" in s or "قايم" in s for s in x.w):
        return
    seen = defaultdict(list)
    for i, t in enumerate(x.w):
        if joined(t, FIRST):
            seen["A"].append(i)
        if joined(t, SECOND):
            seen["B"].append(i)
        if re.search(MARK, t) and not ("فرقان" in t or "تفرق" in t or "مفرق" in t):
            seen["M"].append(i)
        if re.search("قائم|قايم", t):
            seen["looseA"].append(i)
        if "قيوم" in t:
            seen["looseB"].append(i)
    if not seen["looseB"] or not seen["M"]:
        return
    for a in seen["looseA"]:
        for b in seen["looseB"]:
            for m in seen["M"]:
                lo, h = sorted((a, b, m))[::2]
                if h - lo > 150:
                    continue
                q = x.w[max(0, lo - 40) : h + 41]
                scope = " ".join(q)
                plain = int(a in seen["A"] and b in seen["B"])
                key = (x.key, x.loc(a), x.loc(b), x.loc(m))
                row = key + (
                    h - lo,
                    plain,
                    int(x.at[lo][0] == x.at[h][0]),
                    "AB" if a < b else "BA",
                    *(int(any(t in vocab for t in q)) for vocab in (M5, M6, M9)),
                    int(bool(re.search(M14, scope))),
                    int(bool(re.search(FORM, scope))),
                    int(bool(re.search(WRITING, scope))),
                    int("همز" in scope),
                    int("هندس" in scope),
                )
                observations.append(row)
                if h - lo <= 40 and plain:
                    short.add(x.key)
                wide.add(x.key)


def main(folder):
    lex = {"BB": Counter(), "BH": Counter()}
    obs = []
    short = set()
    wide = set()
    for x in works(Path(folder)):
        if x.author not in lex:
            continue
        lex[x.author].update(x.w)
        observed(x, obs, short, wide)
    write(
        "named-difference.csv",
        "work qaim qayyum distinction span plain same_p order five six nine fourteen fifteen calculation hamza geometry",
        obs,
    )
    result = dict(
        names=[value("قام"), value("قيوم"), CONST, value("بها")],
        ordinary=both(sorted(EX), 8),
        letters=both(sorted(LET), 8),
        given_word=roots(),
        by_gate_name=label_results(),
        candidates=competitors(lex),
        short=sorted(short),
        broad=sorted(wide),
    )
    # Test individual letters in the name as answers separately from a complete term.
    result["one_letter_solutions"] = [
        (x, c) for x in sorted(EX) for c in "بها" if x + value(c) == CONST
    ]
    result["vary_sign_for_both"] = {
        q: {
            str(x): [s for s in SINGLE if (shape(s[2:]) or 0) + x == q and shape(s[2:]) is not None]
            for x in sorted(EX)
        }
        for q in (5, 9, 14)
    }
    dump("fifteen.json", result)


if __name__ == "__main__":
    main(*sys.argv[1:])
