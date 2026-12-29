"""Follow the four explicit queries before considering alternatives.
python3 -B four_given.py RAW OLDER OUT PRIVATE
"""

import csv
import re
import sys
from bisect import bisect_right
from collections import Counter
from hashlib import sha256
from itertools import groupby, permutations
from pathlib import Path

from numeral_advice import alphabet, records, write

FOUR = ["هو علي", "علي هو", "باب ظاهر هو علي", "علي ظاهر هو باب"]
KEY = "BB00067"
A = "علي"
M = "محمد"
OLD = "محمد علي فاطمه حسن حسين علي محمد جعفر موسي علي محمد علي حسن محمد".split()
PANELS = ("BB", "BH", "AB", "SA", "SK")


def books(raw, older):
    _, t = alphabet(raw)
    for p, f, l, b, x in records(raw, PANELS[:3]):
        yield p, f, l, [t[y] for y in x], lambda j: bisect_right(b, j) + 1
    for p, rows in groupby((s.split() for s in older.open()), lambda a: a[0]):
        xs = [(int(i), s) for _, i, *t in rows for s in t]
        yield p, p, "-", [s for i, s in xs], lambda j: xs[j][0]


def qry(w):
    for j, x in enumerate(w):
        if x == "محتجبة":
            for i in range(max(j - 10, 0), min(len(w), j + 11)):
                if w[i] in ("الثلاثة", "الخمسة"):
                    yield ("one" if w[i] == "الثلاثة" else "control"), min(i, j), max(i, j)
        if x in ("سبعة", "سبع", "اربعة", "اربع"):
            a, y, z = (
                ("two", "كلمات", "مفيدة") if x.startswith("س") else ("four", "الفات", "الايقغ")
            )
            if w[j + 1 : j + 2] == [y]:
                for i in range(max(0, j - 10), min(len(w), j + 12)):
                    if w[i] == z:
                        yield a, min(i, j), max(i, j + 1)
        if x in ("باب", "علي") and " ".join(w[j : j + 4]) in FOUR[2:]:
            yield "three", j, j + 3


def context(w):
    for j, x in enumerate(w):
        if "ايقغ" in x or "ايقع" in x:
            yield "circle", j, j
        if "بداي" in x or "بدء" in x:
            for i in range(max(0, j - 10), min(len(w), j + 11)):
                if "نهاي" in w[i] or "ختم" in w[i]:
                    yield "ends", min(j, i), max(j, i)
        if re.search("ثلا?ث[هة]", x):
            yield "three-in-context", j, j


def explore(w, ref, p):
    for n, i, j in context(w):
        if n == "circle" or p == KEY and 18 <= ref(i) <= 28:
            yield n, i, j


def census(raw, older, out, priv):
    totals = Counter()
    sizes = Counter()
    assertions = Counter()
    refrows = []
    public = []
    look = []
    for p, f, l, w, ref in books(raw, older):
        a = p[:2]
        sizes[a] += 1
        totals[a, "words"] += len(w)
        for n, i, j in list(qry(w)) + list(explore(w, ref, p)):
            pt, pq = ref(i), ref(j)
            totals[a, n] += 1
            if p == KEY and pt == pq == 18:
                assertions[n] += 1
            near = " ".join(w[max(0, i - 20) : j + 21])
            public.append([p, f, l, pt, pq, n, i + 1, j + 1, sha256(near.encode()).hexdigest()])
            look.append([p, pt, n, i + 1, near])
    assert [assertions[k] for k in ("one", "two", "three", "four", "control")] == [1, 1, 2, 1, 0]
    for a in PANELS:
        refrows.append(
            [
                a,
                sizes[a],
                *[
                    totals[a, n]
                    for n in (
                        "words",
                        "one",
                        "two",
                        "three",
                        "four",
                        "control",
                        "circle",
                        "ends",
                        "three-in-context",
                    )
                ],
            ]
        )
    write(
        out, "given-hits", "work family lang paragraph through cue start end context_sha256", public
    )
    write(
        out,
        "given-counts",
        "panel records tokens one two three four control circles local_ends local_three",
        refrows,
    )
    write(priv, "given-review", "work paragraph cue start text", look)


def assignments(out):
    table = list(csv.DictReader((Path(__file__).parent / "data/fourteen-print.csv").open()))
    first = list(dict.fromkeys(OLD))
    rest = [n for j, n in enumerate(OLD) if n in OLD[:j]]
    a = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
    v = {c: (i % 9 + 1) * 10 ** (i // 9) for i, c in enumerate(a)}

    def val(x):
        return sum(v[c] for c in x.replace(" ", ""))

    nn = [val(r["sign"]) for r in table]
    lit = [r["person"].split()[0] for r in table]
    lit[-1] = lit[-1].removeprefix("ال")
    assert lit == first + rest
    places = [1, 10, 100, 1000]
    lines = []
    cross = []
    for k, roster in [
        ("print", lit),
        ("devotion", OLD),
        ("repeats-first", rest + first),
        ("other-end", lit[:12] + lit[12:][::-1]),
    ]:
        for p in places:
            g = [j for j, n in enumerate(nn) if n // p % 10]
            lines.append(
                (
                    k,
                    p,
                    len(g),
                    sum(roster[j] == A for j in g),
                    sum(roster[j] == M for j in g),
                    " ".join(str(j + 1) for j in g),
                    " ".join(roster[j] for j in g),
                )
            )
        for j, txt in [("first", roster[:7]), ("last", roster[7:])]:
            lines.append([k, j, len(txt), txt.count(A), txt.count(M), "", " ".join(txt)])
    twelve = OLD[1:2] + OLD[3:]
    assert len(twelve) == 12 and twelve.count(A) == 4 and twelve.count(M) == 3
    for b in (A, M):
        cross.append(("Imams", b, " ".join(str(j + 1) for j, s in enumerate(twelve) if s == b)))
    write(out, "given-groups", "order column size Ali Muhammad positions names", lines)
    write(
        out,
        "given-expressions",
        "position expression words written_alifs abjad begins ends",
        [
            (j, t, len(t.split()), t.count("ا"), val(t), t.split()[0], t.split()[-1])
            for j, t in enumerate(FOUR, 1)
        ],
    )
    write(out, "given-twelve", "label name positions", cross[:2])
    result = []
    for tag, lo, hi in [("free", 0, 14), ("fixed-first", 7, 14)]:
        # Count distinct sequences with the observed name multiplicities.
        import math

        def multinomial(xs):
            return math.factorial(len(xs)) // math.prod(
                math.factorial(n) for n in Counter(xs).values()
            )

        gs = [j for j in range(lo, hi) if nn[j] % 10]
        x = lit[lo:hi]
        pairs = sum(1 for _ in permutations(range(4)))
        other = [t for t in x if t != A]
        result.append(
            (tag, multinomial(x), math.comb(len(gs), x.count(A)) * multinomial(other), pairs)
        )
    write(out, "given-ambiguity", "choice all_names all_Ali_on_units phrase_assignments", result)


def run(raw, older, out, priv):
    for d in (out, priv):
        d.mkdir(exist_ok=True, parents=True)
    assignments(out)
    census(raw, older, out, priv)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
