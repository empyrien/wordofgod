"""Compare invocations, numerical explanations and the first appeal for forgiveness.
python3 -B research/formula-readings/one_name.py RAW OUT PRIVATE
"""

import re
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path

from highest import limit
from moon import value
from numeral_advice import alphabet, records, write
from two_limits import target

KEY = "BB00041"
A, S, D, C = "الواحد الاحد الفرد الصمد".split()
NAMES = ["الله", A, S, D, C]
INTRO = "بلي انك انت".split()
PRAYER = "استغفرك"


def local(o):
    rows = []
    for typ, pieces in [
        ("name", NAMES),
        ("chapter", ["قل", "هو", "الله", "احد", "الله", "الصمد"]),
        ("invocation", "بسم الله الرحمن الرحيم".split()),
        ("prose", INTRO + NAMES + ["بل", PRAYER]),
    ]:
        for i, u in enumerate(pieces):
            vs = [value(c) for c in u]
            rows.append(
                [
                    typ,
                    i + 1,
                    u,
                    value(u),
                    max(vs),
                    limit(pieces[: i + 1]),
                    "".join(c for c in u if value(c) > 90),
                    "".join(c for c in u if value(c) > 100),
                ]
            )
    write(o, "one-name-list", "section position word abjad maximum running over_sad over_qaf", rows)


CATS = {
    "magnitude": r"اعلي|اكبر|اكثر|اقل|ادني|اصغر|اعظم|فوق|تجاوز|يزد|حدود|ازيد|ارفع|بالا|برتر|بيشتر|كمتر|زياده|متجاوز",
    "numeric": r"عدد|اعداد|عد[ةه]|حساب|ابجد|قيم[ةه]|شماره|بشمار",
    "letter": r"حروف|حرف|احرف",
    "unit": r"سور[ةه]|سورتي|اسم|اسما|الاسمي|الايات|اي[هة]|دعاء|كتاب|لوح|الواح|صحيف[ةه]|خطبه|خطبة",
    "name": r"اسمي|اسما|اسم|الاسم",
}
ACCEPT = {
    "letter": "حرف احرف حروف",
    "unit": "سورة اسم اية دعاء كتاب لوح صلوة",
    "numeric": "عدد عدة اعداد حساب ابجد",
    "magnitude": "اعلي اكبر اكثر اقل ادني اصغر اعظم فوق ازيد ارفع",
}


def run(r, o, private):
    o.mkdir(exist_ok=True, parents=True)
    private.mkdir(exist_ok=True, parents=True)
    local(o)
    _, t = alphabet(r)
    search = {k: re.compile(v) for k, v in CATS.items()}
    words = {k: set() for k in CATS}
    for i, u in enumerate(t):
        for k, pat in search.items():
            if pat.search(u):
                words[k].add(i)
    txt = {k: set() for k in ACCEPT}
    for k, base in ACCEPT.items():
        pattern = re.compile("[وف]?[بلکك]?(?:ال)?(?:" + "|".join(base.split()) + ")")
        txt[k] = {i for i, u in enumerate(t) if pattern.fullmatch(u)}

    def prefix(x):
        return x[1:] if x.startswith("و") and x[1:] in NAMES else x

    data = defaultdict(Counter)
    by_family = defaultdict(set)
    sites = []
    ears = []
    after = []
    numbers = []
    missing = []
    quantity = []
    maxwords = set(words["magnitude"])
    for p, f, l, b, h in records(r, ("BB", "BH")):
        panel = p[:2]
        w = [t[i] for i in h]
        n = len(w)
        if not n:
            continue

        def par(i):
            return bisect_right(b, i) + 1

        # Only output positions for text deposited with the inventory.
        def surrounding(i, j=None):
            j = i if j is None else j
            return " ".join(w[max(0, i - 17) : min(j + 19, n)])

        def observe(kind, i, j):
            # Distance 1 means the immediately following word.
            hits = [k + 1 for k, v in enumerate(w[j : j + 10]) if v == PRAYER]
            broad = [
                k + 1 for k, v in enumerate(w[j : j + 10]) if re.fullmatch("[وف]?استغفر[ك]", v)
            ]
            full = any(v in words["numeric"] for v in h[j : j + 40])
            code = any(v in words["letter"] for v in h[j : j + 40])
            st = par(i)
            for scope in ("all",) if p == KEY else ("all", "other"):
                k = (panel, scope, kind)
                data[k].update(["n"])
                by_family[k].add(f)
                if hits:
                    data[k]["within"] += 1
                if broad:
                    data[k]["expanded"] += 1
                if full:
                    data[k]["numeric"] += 1
                if full and code:
                    data[k]["both"] += 1
                if full and code and broad:
                    data[k]["joined"] += 1
            if (
                kind in ("four", "reversed", "quote", "gap", "naming", "no_middle")
                or (broad and full)
                or (kind == D and full)
            ):
                sites.append(
                    [
                        panel,
                        p,
                        f,
                        st,
                        i + 1,
                        j,
                        kind,
                        hits[0] if hits else 0,
                        broad[0] if broad else 0,
                        int(full),
                        int(code),
                    ]
                )
                if full or broad or kind == "quote":
                    after.append((p, st, i + 1, kind, surrounding(i, j + 22)))

        for x, y in target(w):
            observe("quote", x, y)
        for i, u in enumerate(w):
            if u == PRAYER:
                observe("forgiveness", i, i + 1)
            if u in NAMES:
                observe(u, i, i + 1)
            if prefix(u) in NAMES:
                observe("prefix_" + prefix(u), i, i + 1)
            if prefix(u) == D:
                for j in range(max(0, i - 10), min(i + 11, n)):
                    if h[j] in words["numeric"]:
                        quantity.append([p, f, par(i), i + 1, j + 1, w[j]])
            if prefix(u) != A or w[i + 1 : i + 2] != [S]:
                continue
            observe("pair", i, i + 2)
            if w[i + 2 : i + 3] == [C]:
                observe("no_middle", i, i + 3)
            if i + 3 >= n:
                continue
            c, d = w[i + 2 : i + 4]
            if [c, d] == [C, D]:
                observe("reversed", i, i + 4)
            if d == C:
                observe("gap", i, i + 4)
                missing.append([panel, p, f, par(i), i + 1, c, int(c == D), int(w[i] == A)])
            if [c, d] == [D, C]:
                observe("four", i, i + 4)
                if u == A:
                    observe("bare_four", i, i + 4)
                if i > 0 and w[i - 1] == "الله":
                    observe("naming", i - 1, i + 4)
        # A magnitude token near a number term, a letter and a text unit.
        for i, x in enumerate(h):
            if x not in maxwords:
                continue
            lo = max(0, i - 20)
            hi = min(n, i + 21)
            z = h[lo:hi]
            if not all(any(v in words[k] for v in z) for k in ("letter", "numeric", "unit")):
                continue
            strong = all(any(v in txt[k] for v in z) for k in txt)
            char = any(v in txt["letter"] for v in z)
            dense = all(
                any(v in words[k] for v in h[max(i - 10, 0) : i + 11])
                for k in ("letter", "numeric", "unit")
            )
            numbers.append([p, f, par(i), i + 1, w[i], int(strong), int(char), int(dense)])
            ears.append([p, par(i), i + 1, int(strong), int(char), int(dense), " ".join(w[lo:hi])])
    scores = []
    for k, c in sorted(data.items()):
        record = [
            *k,
            c["n"],
            len(by_family[k]),
            *[c[t] for t in ("within", "expanded", "numeric", "both", "joined")],
        ]
        if k[1] == "all" and k[2] in ("gap", "four", "reversed", "quote", D, "forgiveness"):
            print(record)
        scores.append(record)
    write(
        o,
        "one-name-counts",
        "panel sample term n families within prefix number number_letter all_three",
        scores,
    )
    write(
        o,
        "one-name-sites",
        "panel work family paragraph start end type forgiveness prefixed number letter",
        sites,
    )
    write(o, "one-name-gaps", "panel work family paragraph start term match bare", missing)
    write(o, "one-name-number", "work family paragraph location cue token", quantity)
    write(
        o,
        "one-name-limits",
        "work family paragraph center comparator strict standalone_letter dense",
        numbers,
    )
    write(private, "one-name-places", "work paragraph start term window", after)
    write(
        private,
        "one-name-limit-places",
        "work paragraph center strict standalone_letter dense window",
        ears,
    )
    print("comparatives", len(ears), sum(r[3] for r in ears), "within 10", sum(r[5] for r in ears))
    print("insertions", Counter((a, x) for a, p, f, b, i, x, yes, bare in missing).most_common(12))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
