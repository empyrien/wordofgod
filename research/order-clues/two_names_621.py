"""Test other identifications of 'the two names' independently of the 621 subtraction."""

from collections import Counter, defaultdict
from itertools import combinations_with_replacement
import re, sys
from positions import val
from circle_text import conjunctions
from stage import read
from number_lookup import write

IMAMS = "علي حسن حسين علي محمد جعفر موسي علي محمد علي حسن محمد".split()
PERSIAN_BAYAN = "محمد علي فاطمة حسن حسين".split()
LOCAL = "علي حسين محمد جعفر جواد حي الله".split()
EXTRA = LOCAL + "محمد رسول باب احد مميت ميت رب".split()
PAT = re.compile(r"(?:[وفبكل]|وب)?(?:ال)?اسم(?:ان|ين|اي|يهما|اهما|هما)")
DUAL = re.compile(r"(?:[وفبكل]|وب)?(?:ال)?جامع(?:ت)?[يا]ن")
SAME = re.compile(r"(?:[وفبكل]|وب)?(?:ال)?(?:اسم(?:ي|ا|ين|ان|اي|يهما|اهما|هما))")
LABEL = re.compile(r"(?:[وفبكل]|وب)?(?:ال)?(?:جامع(?:ت)?(?:[يا]ن)?|جمع(?:ا|وا|هما)?)")
NUM = re.compile(
    r"(?:دويست|مائت(?:ين|ان|ي|ا)|مات(?:ين|ان|ي|ا)|مايت(?:ين|ان|ي|ا))و(?:دو|اثن(?:ان|ين))|(?:اثن(?:ين|ان))و(?:مائت|مات|مايت)(?:ين|ان)"
)
TERM = {
    "Ali": re.compile("(?:[وبف]|وب)?علي"),
    "Muhammad": re.compile("(?:[وبف]|وب)?محمد"),
    "rabb": re.compile("(?:[وبف]|وب)?(?:ال)?رب"),
}


def refs(cache):
    heads = defaultdict(Counter)
    examples = defaultdict(list)
    for k, n, s in read(cache):
        if "اسم" not in s or k == "BB00007" and 842 <= n <= 857:
            continue
        w = conjunctions(s).split()
        focus = [
            i for i, x in enumerate(w) if "اسم" in x and (PAT.fullmatch(x) or SAME.fullmatch(x))
        ]
        if not focus:
            continue
        labels = [j for j, x in enumerate(w) if LABEL.fullmatch(x)]
        related = [j for j, x in enumerate(w) if DUAL.fullmatch(x)]
        for i in focus:
            x = w[i]
            sets = []
            if PAT.fullmatch(x):
                sets.append("dual_string")
            if any(0 < j - i <= 1 for j in related):
                sets.append("direct")
            if any(abs(i - j) <= 8 for j in related):
                sets.append("near_dual")
            if any(abs(i - j) <= 8 for j in labels) and PAT.fullmatch(x):
                sets.append("near_label")
            if any(abs(i - j) <= 8 for j in labels) and x.endswith(("اسمي", "اسما")):
                sets.append("possessive")
            if not sets:
                continue
            for tag in sets:
                table = heads[k[:2] + "." + tag]
                table["n"] += 1
                measures = {}
                for name, part in [("near", w[max(0, i - 50) : i + 51]), ("paragraph", w)]:
                    keys = [
                        nm for nm, patt in TERM.items() if any(patt.fullmatch(t) for t in part)
                    ]
                    if NUM.search("".join(part)):
                        keys.append("202")
                    for key in keys:
                        table[name + "." + key] += 1
                    if "Ali" in keys and "Muhammad" in keys:
                        table[name + ".both"] += 1
                    measures[name] = keys
                if (
                    tag in ("direct", "near_dual", "near_label")
                    or "Muhammad" in measures["paragraph"]
                    or "202" in measures["paragraph"]
                ):
                    examples[tag].append(
                        dict(
                            k=k,
                            p=n,
                            word=i + 1,
                            term=x,
                            labels=[w[j] for j in labels if abs(i - j) <= 8],
                            **measures,
                        )
                    )
    return dict(counts=heads, examples=examples)


def controls(target):
    d = {}
    for name, L in [
        ("imams", IMAMS),
        ("local", LOCAL),
        ("bayan_afterwards", PERSIAN_BAYAN),
        ("wider", EXTRA),
    ]:
        words = sorted(set(L))
        p = list(combinations_with_replacement(words, 2))
        hits = [(a, b) for a, b in p if val(a) + val(b) == target]
        d[name] = dict(words=words, n=len(p), hits=hits)
    return d


def score():
    first = val("كفوا") - val("هو")
    second = val("الابتر") - val("احد")
    assert first == 96 and second == 621
    table = []
    for life in ["حي", "الحي"]:
        for unit in [0, 1]:
            left = second - val(life) - val("ت") - unit
            table.append(
                dict(
                    name=life,
                    alif=unit,
                    rest=left,
                    candidates=controls(left),
                    discrepancy=left - val("علي") - val("محمد"),
                    epithets={
                        t: left - val(life) - val(t) for t in ("مميت", "المميت", "ميت", "الميت")
                    },
                )
            )
    return dict(
        second=second,
        first=first,
        terms={
            t: val(t)
            for t in "احد الابتر كفوا كفو هو محمد علي عليمحمد حي الحي الباء ب حسين جواد ت رب".split()
        },
        earlier=[[a, b, val(a) + val(b) + val("هو")] for a in ("علي",) for b in ("حي", "الحي")],
        surplus=[
            (p, val(p) - val("هو") - val("محمد") - 3) for p in ("كفوا", "كفو", "كفؤا", "كفءا")
        ],
        residuals=table,
    )


if __name__ == "__main__":
    write(dict(search=refs(sys.argv[1]), calculation=score()), sys.argv[2])
