"""Check the numbers and their use as dates near lines and near one-letter contrasts."""

from collections import Counter, defaultdict
import csv
from pathlib import Path
import re
import sys

from names import HERE, inputs, panel, write, dump
from lines import forms
from words import NOUN, short_pairs
from sources import inv
from orientation import edit
from amounts import VALUES, NUMS, FORMS

YEAR = {
    v
    for k in ("سنة", "سنه", "عام", "سال", "سنين", "سنوات", "عاما", "سالهاي", "سالها")
    for v, _ in forms(k)
}
EXTRA = {
    9: "تاسع تاسعة تاسعه نهم نهيم",
    60: "ستون ستين شصتم",
    80: "ثمانين ثمانون هشتادم",
    200: "ماتين ماتان ميتان ميتين مائتين مائتان مئتين مئتان",
}
NUMBERS = {
    s: n
    for n, ws in NUMS.items()
    for t in (ws + " " + EXTRA.get(n, "")).split()
    for s in (t, "ال" + t, "و" + t, "وال" + t, "ب" + t, "بال" + t)
}
# Words with conjunction prefixed are not by themselves unambiguous numbers.
SIXTYNINE = set("تسعوستين تسعوستون تسعةوستين تسعهوستين شصتونه".split())
CUES = {
    "count": re.compile("عدد|احسب|هندس|حساب|حسبة|حاصل|شمار|ابجد|جمل"),
    "difference": re.compile("فرق|تفاوت|زياد|افزود|ناقص|ينقص|يزيد"),
    "letter": re.compile("حرف|حروف|حرفا|نقط|هجا"),
    "turn": re.compile("عكس|قلب|اول|اخر|قدم|موخر|مؤخر"),
    "date": re.compile("ظهور|ظهر|ايام|ميقات|وعد|زمان|مهل|الاسم"),
}
NUMBERWORDS = {9, 60, 69, 80, 200}
NUM_PERSIAN = re.compile(r"\d+")
REGEX = re.compile("[.؟!۔؛\n]")


def digits(t):
    return [int(n) for n in NUM_PERSIAN.findall(t)]


def dates(w):
    for p, t in enumerate(w):
        if t not in YEAR:
            continue
        if p + 1 == len(w):
            continue
        a = w[p + 1]
        if a in SIXTYNINE:
            yield p, p + 1, 69
            continue
        first = NUMBERS.get(a)
        if first not in NUMBERWORDS:
            continue
        if first in (9, 60):
            j = p + 2
            if w[j : j + 1] == ["و"]:
                j += 1
            if (
                j < len(w)
                and {first, NUMBERS.get(w[j])} == {9, 60}
                and (j == p + 3 or w[j].startswith("و"))
            ):
                yield p, j, 69
                continue
        yield p, p + 1, first


def contexts(x, i, j, limit):
    if limit == "p":
        a, b = i, j
        while a and x.at[a - 1][0] == x.at[i][0]:
            a -= 1
        while b + 1 < len(x.w) and x.at[b + 1][0] == x.at[j][0]:
            b += 1
        return a, b + 1
    return max(0, i - limit), min(len(x.w), j + limit + 1)


def extract(x, i, j, limit, let, terms, dates_found, only_paragraph=False):
    w = x.w
    lo, hi = contexts(x, i, j, limit)
    if only_paragraph:
        lo2, hi2 = contexts(x, i, j, "p")
        lo, hi = max(lo, lo2), min(hi, hi2)
    ix = range(lo, hi)
    qty = [k for k in ix if w[k] in NUMBERS]
    date_keys = [(p, n) for p, _, n in dates_found if lo <= p < hi]
    own = [k for k in qty if NUMBERS[w[k]] == VALUES.get(let)]
    letter = [k for k in ix if w[k] == let or w[k] in FORMS and FORMS[w[k]][0] == let]
    numeric = " ".join(
        f"{x.loc(k)}={NUMBERS[w[k]]}" for k in qty if NUMBERS[w[k]] in NUMBERWORDS | {VALUES.get(let)}
    )
    locs = [k for k in ix if w[k] in YEAR]
    tags = " ".join(k for k, reg in CUES.items() if any(reg.search(w[u]) for u in ix))
    years = " ".join(f"{x.loc(p)}={n}" for p, n in date_keys)
    return (
        tags,
        years,
        x.refs(locs),
        x.refs(letter),
        x.refs(own),
        numeric,
        int(any(w[k] in terms for k in ix)),
        int(any(NUMBERS[w[k]] == 9 for k in qty)),
    )


def raw_checks(folder, targets):
    result = []
    for key, _, raw in inv.records(Path(folder)):
        if key not in targets:
            continue
        ps = inv.paragraphs(raw)
        for n, i, j, label in targets[key]:
            p = ps[n - 1]
            tokens = inv.normalize(p).split()
            if j > len(tokens):
                continue
            number_list = digits(p)
            units = [inv.normalize(z).split() for z in REGEX.split(p)]
            spans = False
            if [v for u in units for v in u] == tokens:
                starts = 0
                for u in units:
                    if starts < i <= j <= starts + len(u):
                        spans = True
                        break
                    starts += len(u)
            result.append(
                (
                    key,
                    n,
                    i,
                    j,
                    label,
                    len(units),
                    int(spans),
                    int(spans and any(NUMBERS.get(w) == 9 for w in u)),
                    " ".join(map(str, number_list)),
                )
            )
    return result


def analyses(args):
    focus = defaultdict(dict)
    for row in csv.DictReader((HERE / "insertions.csv").open()):
        if row["class"] == "all":
            focus[row["id"]][row["at"]] = row
    pairs, inserts, periods, series, neighbor, dual, early = [], [], [], [], [], [], []
    targets = defaultdict(set)
    collected = defaultdict(Counter)
    CHECK = {v for k in ("طاء", "طا", "ط") for v, _ in forms(k)}
    for x in inputs(args):
        w = x.w
        b = panel(x)
        c = collected[b]
        main = b in ("BB", "BH")
        years = list(dates(w))
        for p, j, n in years:
            c["year_" + str(n)] += 1
            periods.append(
                (
                    b,
                    x.key,
                    x.loc(p),
                    x.loc(j),
                    n,
                    " ".join(w[p : j + 1]),
                    int(x.at[p][0] == x.at[j][0]),
                )
            )
            if n == 60:
                for a, h, v in years:
                    if v not in (9, 69) or a <= j or a - j > 150:
                        continue
                    after = [
                        (k, NUMBERS[t])
                        for k, t in enumerate(w[h + 1 : h + 41], h + 1)
                        if NUMBERS.get(t) in (80, 200)
                    ]
                    series.append(
                        (
                            b,
                            x.key,
                            x.loc(p),
                            x.loc(a),
                            a - j,
                            v,
                            int(x.at[a][0] == x.at[p][0]),
                            " ".join(f"{x.loc(k)}={u}" for k, u in after),
                        )
                    )
        nouns = [i for i, t in enumerate(w) if t in NOUN]
        for i, j, u, v, n, m, da, db in short_pairs(w, nouns):
            if main and x.at[i][0] == x.at[j][0]:
                targets[x.key].add((*x.at[i], x.at[j][1], "pair"))
            for bound in (40, 150, "p"):
                pairs.append(
                    (
                        b,
                        x.key,
                        x.loc(i),
                        x.loc(j),
                        u,
                        n,
                        m,
                        j - i,
                        str(bound),
                        *extract(x, i, j, bound, "ط", CHECK, years),
                    )
                )
        for i in nouns:
            if NOUN[w[i]][1] == 2:
                dual.append((b, x.key, x.loc(i), w[i], *extract(x, i, i, 150, "ط", CHECK, years)))
        if not main:
            continue
        for i, t in enumerate(w):
            if (
                i
                and w[i + 1 : i + 2]
                and (gap := edit(t, w[i + 1]))
                and gap[3]
                and len(t) >= 2
                and len(w[i + 1]) >= 2
            ):
                longer = max((t, w[i + 1]), key=len)
                if len(longer) >= 3 and gap[0] in VALUES:
                    number = NUMBERS.get(w[i - 1])
                    if (
                        number
                        or w[i - 1] in ("من", "في", "علي", "و", "ثم", "عن")
                        and i >= 2
                        and NUMBERS.get(w[i - 2])
                    ):
                        k = i - 1 if number else i - 2
                        num = NUMBERS[w[k]]
                        early.append(
                            (
                                b,
                                x.key,
                                x.loc(i),
                                t,
                                w[i + 1],
                                gap[0],
                                x.loc(k),
                                w[k],
                                num,
                                i - k,
                                int(num == VALUES[gap[0]]),
                            )
                        )
            if x.key not in focus:
                continue
            if x.loc(i) not in focus[x.key]:
                continue
            entry = focus[x.key][x.loc(i)]
            let = entry["letter"]
            j = i + 2
            assert w[i : j + 1] == [entry["a"], "في", entry["b"]]
            if x.at[i][0] == x.at[j][0]:
                targets[x.key].add((*x.at[i], x.at[j][1], "insertion"))
            for bound in (40, 150, "p"):
                inserts.append(
                    (
                        b,
                        x.key,
                        x.loc(i),
                        w[i],
                        w[j],
                        let,
                        VALUES[let],
                        str(bound),
                        *extract(x, i, j, bound, let, CHECK, years),
                    )
                )
        for i, j, u, v, n, m, da, db in short_pairs(w, nouns):
            if j - i > 3:
                continue
            prev = [
                k for k in range(max(0, i - 40), i) if w[k] in NUMBERS and x.at[k][0] == x.at[i][0]
            ]
            neighbor.append(
                (
                    b,
                    x.key,
                    x.loc(i),
                    w[i],
                    w[j],
                    j - i,
                    " ".join(str(NUMBERS[w[k]]) for k in prev),
                    " ".join(str(i - k) for k in prev),
                )
            )
    assert len(inserts) == 3 * 31
    head = "flags years year_tokens named_letter letter_value numbers ta nine"
    write("dates.csv", "panel id at last year phrase same_paragraph", periods)
    write("dates-in-order.csv", "panel id sixty nine gap value same_paragraph next_40", series)
    write("pair-numbers.csv", "panel id start end first first_n second_n gap limit " + head, pairs)
    write("dual-numbers.csv", "panel id at word " + head, dual)
    write("insertion-numbers.csv", "panel id start first second added value limit " + head, inserts)
    write("preceding.csv", "panel id at first second gap before gaps", neighbor)
    write("neighbor-numbers.csv", "panel id at first second letter prior number n gap agrees", early)
    write(
        "raw-numbers.csv",
        "id paragraph first last test clauses same_clause nine digits",
        raw_checks(args[0], targets),
    )
    dump("dates.json", collected)


if __name__ == "__main__":
    analyses(sys.argv[1:])
