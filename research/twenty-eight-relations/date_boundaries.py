"""Check original word positions when only the paragraph breaks differ."""

from collections import Counter, defaultdict
from itertools import groupby, combinations
from pathlib import Path
import sys
from dates import NUMBERS, SIXTYNINE, dates
from sources import works, commentary, pack
from forecast import brl
from names import dump
from return_dates import BRL, SEEDS, VALUES, paragraphs

FIRST = {
    p + t
    for p in ("", "و", "ف")
    for t in "اول اولا اولها الاول الاولي بدء البداء ابتدا البداية البدايه ازل".split()
}
CONTROL = {9, 60, 69, 80, 200}
LOCATIONS = [*SEEDS, (BRL, 2337)]


def units(collection, volumes):
    for x in works(collection):
        if x.author in ("BB", "BH"):
            yield x.author, x
    for k, group in groupby(commentary.make(collection), key=lambda a: a[0]):
        yield "AB", pack(k, ((n, s) for k, n, s in group))
    for x in brl(volumes):
        for n, group in groupby(enumerate(x.at), key=lambda it: it[1][0]):
            yield "BRL", pack(x.key, [(n, " ".join(x.w[i] for i, _ in group))])


def scan(collection, volumes):
    texts = {f"{k}.{n}": w for p, k, n, w in paragraphs(collection, volumes) if (k, n) in LOCATIONS}
    anchors = defaultdict(list)
    for key, w in texts.items():
        for i in range(len(w) - 7):
            anchors[tuple(w[i : i + 8])].append((key, i))
    starts = {k[0] for k in anchors}
    matches = []
    sizes = defaultdict(Counter)
    totals = defaultdict(Counter)
    cases = []
    tests = []
    for p, x in units(collection, volumes):
        w = x.w
        if not w:
            continue
        sizes[p]["records_or_paragraphs"] += 1
        sizes[p]["positions"] += len(w)
        nums = []
        for i, t in enumerate(w):
            value = 69 if t in SIXTYNINE else NUMBERS.get(t)
            if value in CONTROL:
                nums.append((i, value))
            if p == "BRL" or t not in starts:
                continue
            for key, a in anchors.get(tuple(w[i : i + 8]), []):
                s = texts[key]
                if a and i and s[a - 1] == w[i - 1]:
                    continue
                n = 8
                while a + n < len(s) and i + n < len(w) and s[a + n] == w[i + n]:
                    n += 1
                matches.append([key, a + 1, a + n, x.key, x.loc(i), x.loc(i + n - 1), n])
        actual = [(i, v) for i, v in nums if v in VALUES]
        for i, ((a, v), (b, u)) in enumerate(zip(actual, actual[1:])):
            if {v, u} != {9, 80} or b - a > 150:
                continue
            j, y = actual[i + 2] if i + 2 < len(actual) else (len(w), None)
            end = min(j, b + 151)
            cues = [k for k in range(b + 1, end) if w[k] in FIRST]
            outcome = y if j <= b + 150 else None
            tests.append(
                dict(
                    panel=p,
                    key=x.key,
                    start=x.loc(a),
                    second=x.loc(b),
                    order=[v, u],
                    cues=x.refs(cues),
                    words=" ".join(w[k] for k in cues),
                    next=outcome,
                    last=x.loc(j) if outcome else None,
                    covered=min(len(w) - b - 1, 150),
                    hit=outcome == 60,
                )
            )
        if len(set(v for i, v in nums)) < 3:
            continue
        years = set(b for a, b, v in dates(w) if v in CONTROL)
        for selected in combinations(sorted(CONTROL), 3):
            subset = set(selected)
            z = [(i, v) for i, v in nums if v in subset]
            for idx in range(len(z) - 2):
                trio = z[idx : idx + 3]
                at, seq = zip(*trio)
                width = at[-1] - at[0]
                if set(seq) != subset or width > 300:
                    continue
                for gap in (40, 150, 300):
                    if width <= gap:
                        totals[p]["-".join(map(str, selected)) + f" / {gap}"] += 1
                if subset == VALUES:
                    cases.append(
                        dict(
                            panel=p,
                            key=x.key,
                            order=seq,
                            width=width,
                            at=x.refs(at),
                            forms=[w[j] for j in at],
                            year_label=[j in years for j in at],
                            first=x.refs([i for i in range(at[0], at[-1]) if w[i] in FIRST]),
                        )
                    )
    dump(
        "date-boundaries.json",
        dict(
            panels=sizes,
            sets=totals,
            windows=cases,
            pairs=tests,
            lengths={k: len(w) for k, w in texts.items()},
            matches=sorted(matches),
        ),
    )


if __name__ == "__main__":
    scan(*map(Path, sys.argv[1:]))
