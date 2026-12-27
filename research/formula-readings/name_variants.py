"""Name inventories and four spellings of one formula. The inventories
are editorial decisions, not the output of an Arabic parser.
python3 -B name_variants.py RAW OUTPUT PRIVATE
"""

import re
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path

from numeral_advice import alphabet, records, write
from opening_pair import plain
from stream import representatives

# Sources and grouping in nineteen.md. These are name labels, not transcriptions.
BASE = (
    "الله ربهم الرحمن",
    "المهيمن القيوم",
    "الله القاهر الظاهر الفرد الممتنع المتعالي القدوس",
    "الله الملك السلطان القادر العلام العزيز المحبوب",
)
OTHER = (
    "الله الرحمن رب_الكرسي_المنيع",
    "الله المهيمن القيوم",
    "الله الملك السلطان القاهر الظاهر الفرد الممتنع الله",
    "الله الحق العالم القائم القادر العزيز المحبوب",
)
# For comparison only, all occurrences of the proper name including the doxology.
Q59 = (
    "",
    "",
    "عالم_الغيب_والشهادة الرحمن الرحيم",
    "الملك القدوس السلام المؤمن المهيمن العزيز الجبار المتكبر",
    "الخالق البارئ المصور العزيز الحكيم",
)
CASES = [
    ("UCLA741", "انه", False),
    ("UCLA741-margin", "الله", False),
    ("INBA62", "انه", True),
    ("INBA96", "انه", True),
    ("INBA24", "الله", True),
]


def make_table(out):
    rows = []
    kinds = defaultdict(dict)
    for ms, intro, alive in CASES:
        more = ("الله " if intro == "الله" else "") + ("الحي " if alive else "")
        kinds[ms] = [x.split() for x in (BASE[0], more + BASE[1], *BASE[2:])]
    kinds["LOC-M5"] = [
        BASE[0].split(),
        "الحي القيوم المهيمن".split(),
        BASE[2].split(),
        BASE[3].split(),
    ]
    kinds["Arabic-Bayan"] = [x.split() for x in OTHER]
    kinds["Q59-21-24"] = [
        ["الله"],  # خشية الله in Q 59:21
        ["الله", *Q59[2].split()],
        ["الله", *Q59[3].split(), "الله"],
        ["الله", *Q59[4].split()],
    ]
    for ms, lines in kinds.items():
        for rule in (
            "all",
            "no_annexed",
            "no_allah",
            "no_doxology_allah",
            "no_repeated_names",
            "no_pronominal_annex",
        ):
            seen = set()
            result = []
            for i, section in enumerate(lines):
                n = 0
                for j, x in enumerate(section):
                    if (
                        (rule == "no_annexed" and (x.startswith("رب") or "_" in x))
                        or (rule == "no_allah" and x == "الله")
                        or (rule == "no_doxology_allah" and i == 2 and j > 0 and x == "الله")
                        or (rule == "no_repeated_names" and x in seen)
                        or (rule == "no_pronominal_annex" and x == "ربهم")
                    ):
                        continue
                    seen.add(x)
                    n += 1
                result.append(n)
            rows.append([ms, rule, *result, sum(result)])
    assert [r[-1] for r in rows if r[1] == "all"] == [19, 20, 20, 20, 21, 20, 21, 21]
    write(out, "names-rules", "witness rule one two three four total", rows)
    write(
        out,
        "names-inventory",
        "witness clause ordinal normalized_name",
        (
            [ms, k, j, x]
            for ms, z in kinds.items()
            for k, line in enumerate(z, 1)
            for j, x in enumerate(line, 1)
        ),
    )


# Spacing audit. A string match alone has no vote on which reading is original.
CORE = re.compile(r"لاالهالاهو(الح[يا])?المهيمنالقيوم")
GIVEN = {"انه": "indeed", "الله": "God"}


def find(x, pattern=CORE, order="المهيمن القيوم"):
    s = "".join(x)
    if order.replace(" ", "") not in s:
        return
    ends = []
    k = 0
    for w in x:
        k += len(w)
        ends.append(k)
    for m in pattern.finditer(s):
        a, b = m.span()
        intro = next((q for q in GIVEN if s.endswith(q, 0, a)), "")
        i = bisect_right(ends, a - len(intro))
        j = bisect_right(ends, b - 1)
        whole = (
            ([intro] if intro else [])
            + ["لا", "اله", "الا", "هو"]
            + ([m[1]] if m[1] else [])
            + order.split()
        )
        one = x[i : j + 1]
        if one and one[0] in ("و" + whole[0], "ف" + whole[0]):
            one = [one[0][1:], *one[1:]]
        yield i, j, GIVEN.get(intro, "other"), int(bool(m[1])), int(one == whole), a + 1


def test():
    for _, lead, longer in CASES:
        x = (lead + " لا اله الا هو " + ("الحي " if longer else "") + "المهيمن القيوم").split()
        for fold in (False, True):
            a = [*x[:2], "".join(x[2:4]), *x[4:]] if fold else x
            w = list(find(a))
            assert len(w) == 1 and w[0][2:5] == (GIVEN[lead], int(longer), int(not fold))
    assert list(find("الله لا اله الا هو الحي القيوم".split())) == []


def audit(rows, contexts, out):
    choices = []
    for n, (row, context) in enumerate(zip(rows, contexts, strict=True), 1):
        p, f, rep, para, i, j, intro, longer, exact, char = row
        if not p.startswith("BB") or p in {"BB00001", "BB00020"} or intro == "other":
            continue
        u = context[2]
        # The two exceptions are judgments shared by reviewers 912 and
        # 913, not inferred from relative formula frequencies.
        reason = (
            "governed"
            if u.endswith(("علي", "شهد الله"))
            else "testimony"
            if (p, i) == ("BB00005", 26122)
            else "predicate"
            if (p, i) == ("BB00005", 59816)
            else "both"
        )
        choices.append([n, p, f, para, i, intro, longer, exact, reason])
    assert len(choices) == 85 and Counter(x[-1] for x in choices) == dict(
        governed=49, both=34, predicate=1, testimony=1
    )
    write(
        out,
        "names-context",
        "row pin family paragraph first opening living token_match grammar",
        choices,
    )
    for keep in (0, 1):
        cells = defaultdict(set)
        for n, p, f, k, i, opening, lng, exact, reason in choices:
            if (exact or not keep) and reason == "both":
                cells[opening, lng].add(f)
        print("strict" if keep else "spaces tolerated", {k: sorted(v) for k, v in cells.items()})


def run(r, out, private):
    test()
    out.mkdir(parents=True, exist_ok=True)
    private.mkdir(parents=True, exist_ok=True)
    make_table(out)
    reps = representatives(r)
    _, v = alphabet(r)
    v = [plain(w) for w in v]
    rows = []
    contexts = []
    reverse = []
    opposite = re.compile(r"لاالهالاهو(الح[يا])?القيومالمهيمن")
    assert (
        len(list(find("انه لا اله الا هو الحي القيوم المهيمن".split(), opposite, "القيوم المهيمن")))
        == 1
    )
    for p, f, l, b, h in records(r, ("BB", "BH", "AB")):
        x = [v[t] for t in h]
        for i, j, intro, longer, exact, char in find(x, opposite, "القيوم المهيمن"):
            reverse.append([p, f, bisect_right(b, i) + 1, i + 1, j + 1, intro, longer, exact, char])
        for i, j, intro, longer, exact, char in find(x):
            rows.append(
                [
                    p,
                    f,
                    int(p in reps) if p[:2] != "AB" else "",
                    bisect_right(b, i) + 1,
                    i + 1,
                    j + 1,
                    intro,
                    longer,
                    exact,
                    char,
                ]
            )
            contexts.append(
                (
                    p,
                    i + 1,
                    " ".join(x[max(0, i - 10) : i]),
                    " ".join(x[i : j + 1]),
                    " ".join(x[j + 1 : j + 12]),
                )
            )
    write(
        out,
        "names-variants",
        "pin family representative paragraph first last opening living token_match formula_start_letter",
        rows,
    )
    audit(rows, contexts, out)
    write(
        out,
        "names-reversed",
        "pin family paragraph first last opening living token_match formula_start_letter",
        reverse,
    )
    write(private, "var_check", "pin first before text after", contexts)
    print(Counter((q[0][:2], q[6], q[7], q[8]) for q in rows))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
