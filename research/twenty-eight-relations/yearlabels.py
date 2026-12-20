"""Classify the spelling before comparing it with the calendar. Retain all date candidates."""

from collections import Counter
from ast import parse, literal_eval
from pathlib import Path
import csv
import sys
from names import HERE, write, dump
from sources import works
from gates import SINGLE, SYMBOL
from tables import value

# Read the actual list used by the earlier study, without running its other loaders.
node = next(
    v
    for v in parse((HERE.parent / "alignments" / "joined.py").read_text()).body
    if getattr(v, "targets", None) and getattr(v.targets[0], "id", "") == "YEAR"
)
YEAR = literal_eval(node.value.func.value).split()
assert [value(w.replace("ء", "ا")) for w in YEAR] == list(range(1, 20))
KEEP = {w[2:] for w in SINGLE} | set(YEAR)
DICT = {w: value(w.replace("ء", "ا")) for w in KEEP}
DETERMINERS = (
    "",
    "ال",
    "و",
    "وال",
    "ف",
    "فال",
    "ب",
    "بال",
    "وب",
    "وبال",
    "ل",
    "لل",
    "ول",
    "ولل",
    "ك",
    "كال",
)
SIGNS = {
    p + t: (t, 1 if p not in ("", "ال") else 0) for p in reversed(DETERMINERS) for t in sorted(KEEP)
}
CUES = {
    p + t: k
    for k, terms in {
        "year": "سنه سنة سنه سنين سنوات عام سال سالهاي سالها سالی سالي",
        "day": "يوم ايام روز روزهاي روزها",
        "count": "عدد اعداد حساب شمار شماره عددا بعدد",
        "month": "شهر اشهر ماه شهور",
        "unit": "واحد وحدات",
        "letters": "حروف حرف",
    }.items()
    for t in terms.split()
    for p in DETERMINERS
}
QUAL = {
    "اسم",
    "الاسم",
    "باسم",
    "لاسم",
    "نام",
    "النام",
    "هذا",
    "هذه",
    "من",
    "في",
    "در",
    "از",
    "به",
    "باسماء",
    "هو",
    "هوالذي",
}
QUAL_NAME = {"اسم", "الاسم", "نام", "لاسم", "باسم"}


def compare():
    h = list(csv.DictReader((HERE / "gate-heads.csv").open()))
    z = []
    for r in h:
        term = r["text"]
        n = int(r["slot"])
        g = r["kind"]
        symbol = SYMBOL.get(term, term[2:] if g == "name" else "")
        original = int(r["primary"])
        new = original + (5 * term.count("ء") if g in ["name", "sum"] else 0)
        z.append(
            (
                int(r["unit"]),
                n,
                g,
                term,
                original,
                YEAR[n - 1],
                symbol,
                int(symbol == YEAR[n - 1]),
                new,
                int(new == n),
            )
        )
    write("year-heads.csv", "unit slot kind text amount year stem same six fits6", z)
    return {
        g: dict(
            n=len(a),
            same=sum(r[7] for r in a),
            ordinary=sum(r[1] == r[4] for r in a),
            six=sum(r[-1] for r in a),
            rescued=sum(r[1] != r[4] and r[-1] for r in a),
        )
        for g in sorted({r[2] for r in z})
        if (a := [v for v in z if v[2] == g])
    }


def scan(x, rows, dates, strings):
    w = x.w
    found = []
    for i, t in enumerate(w):
        if t not in CUES:
            continue
        cue = CUES[t]
        for j in range(max(0, i - 4), min(i + 5, len(w))):
            if j == i or w[j] not in SIGNS or x.at[i][0] != x.at[j][0]:
                continue
            u, p = SIGNS[w[j]]
            start, end = sorted([i, j])
            interior = w[start + 1 : end]
            exact = all(q in QUAL_NAME for q in interior)
            if cue != "year" and (j < i or not exact):
                continue
            if cue == "year" and not all(q in QUAL for q in interior) and abs(j - i) > 2:
                continue
            n = DICT[u]
            use = (
                "both"
                if u in YEAR and ("ال" + u in SINGLE or u in SYMBOL.values())
                else "calendar"
                if u in YEAR
                else "gate"
            )
            record = (
                x.key,
                x.loc(i),
                x.loc(j),
                cue,
                t,
                w[j],
                u,
                p,
                j - i,
                int(exact),
                use,
                n,
                " ".join(w[max(0, start - 6) : end + 7]),
            )
            rows.append(record)
            if cue == "year":
                dates.append(record)
            if j > i and exact and p == 0:
                found.append((i, j, cue, n, u))
    for p, (a, b, k, n, u) in enumerate(found):
        for c, d, other, m, v in found[p + 1 :]:
            if c - b > 150:
                break
            if k == other and u != v and c > b:
                strings.append(
                    (
                        x.key,
                        x.loc(a),
                        x.loc(c),
                        k,
                        u,
                        v,
                        n,
                        m,
                        m - n,
                        c - b,
                        int(x.at[a][0] == x.at[d][0]),
                    )
                )


def main(folder):
    rows, dates, strings = [], [], []
    for x in works(Path(folder)):
        if x.author in ("BB", "BH"):
            scan(x, rows, dates, strings)
    h = "work anchor sign sense cue term stem prefix gap narrow use number context"
    write("year-cues.csv.gz", h, rows)
    write("year-dates.csv", h, dates)
    write(
        "year-successive.csv", "work start end sense first second n1 n2 difference gap same_p", strings
    )
    dump(
        "year-labels.json",
        dict(
            table=compare(),
            dates={
                a: Counter(r[6] for r in dates if r[0][:2] == a and r[7] == 0 and r[8] > 0 and r[9])
                for a in ("BB", "BH")
            },
            strings={a: Counter(r[3] for r in strings if r[0][:2] == a) for a in ("BB", "BH")},
        ),
    )


if __name__ == "__main__":
    main(sys.argv[1])
