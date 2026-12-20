"""Fixed predecessors and leave-entire-paragraph-out comparison for opponents."""

from collections import defaultdict, Counter
import csv
import sys
from pathlib import Path
from names import dump, write, HERE
from lines import DEF
from sources import works

FOCAL = {"BH00283", "BH00459"}
TARGETS = {"BH11130", "BH00500"}
WHOLE = ("الناعقين", "المشركين", "الظالمين")
CLAUSE = ("نعاق", "جنود", "سطوة")
ENDS = {
    ("الظالمين", 1): "عوي",
    ("الظالمين", 3): "سطوة",
    ("الغافلين", 1): "صفوف",
    ("الغافلين", 3): "نعاق",
}


def study(folder):
    locs = defaultdict(list)
    with (HERE / "negative-triples.csv").open() as f:
        for row in csv.DictReader(f):
            if row["panel"] != "BH":
                continue
            idx = [tuple(map(int, q.split("."))) for q in row["at"].split()]
            locs[row["id"], idx[0][0]].append((idx, tuple(row["terms"].split())))
    assert sum(map(len, locs.values())) == 12
    words = {t: Counter() for t in ("الظالمين", "الغافلين", "المشركين", "الناعقين")}
    tests, segments = [], []
    for x in works(Path(folder)):
        if x.author != "BH":
            continue
        w = x.w
        pos = {}
        for i, t in enumerate(w):
            p, j = x.at[i]
            if (x.key, p) in locs:
                pos[p, j] = i
            elif (
                j > 1 and t.endswith("ين") and (m := DEF.fullmatch(t)) and (z := "ال" + m[1]) in words
            ):
                words[z][w[i - 1]] += 1
        for name, p in locs:
            if name != x.key:
                continue
            for idx, terms in locs[name, p]:
                ii = [pos[a] for a in idx]
                assert all("ال" + DEF.fullmatch(w[i])[1] == t for i, t in zip(ii, terms))
                before = [w[i - 1] for i in ii]
                left = " ".join(w[max(pos[p, 1], ii[0] - 5) : ii[0] - 1]).split()
                extension = int(
                    any(t == "ولا" or left[h : h + 2] == ["و", "لا"] for h, t in enumerate(left))
                )
                right = [w[q] for q in range(ii[-1] + 1, min(len(w), ii[-1] + 7)) if x.at[q][0] == p]
                after = int(right[:2] == ["و", "لا"] or right[:1] == ["ولا"])
                text = " ".join(w[ii[0] - 1 : ii[-1] + 1])
                segments.append(
                    (name, p, x.refs(ii), " ".join(terms), " ".join(before), extension, after, text)
                )
                if name in FOCAL:
                    continue
                for k, (i, t) in enumerate(zip(ii, terms), 1):
                    if (t, k) in ENDS:
                        tests.append(("ends", name, x.loc(i), k, t, ENDS[t, k], w[i - 1], text))
                    if name in TARGETS and terms == WHOLE:
                        tests.append(("three", name, x.loc(i), k, t, CLAUSE[k - 1], w[i - 1], text))
    ids = {s: i + 1 for i, s in enumerate(sorted(set(a[-1] for a in segments)))}
    result = defaultdict(Counter)
    scores = []
    for g, name, at, k, t, expected, actual, text in tests:
        d = words[t]
        top = min(d, key=lambda w: (-d[w], w))
        scores.append(
            (
                g,
                name,
                at,
                k,
                t,
                expected,
                actual,
                int(actual == expected),
                d[expected],
                sum(d.values()),
                top,
                d[top],
                int(top == actual),
                ids[text],
            )
        )
        score = result[g]
        score["attempted"] += 1
        score["correct"] += actual == expected
        score["modal_correct"] += top == actual
    for g in result:
        groups = defaultdict(list)
        for a in scores:
            if a[0] == g:
                groups[a[-1]].append(a[7])
        result[g]["complete"] = sum(all(d) for d in groups.values())
        result[g]["distinct"] = len(groups)
    write(
        "opponent-clauses.csv",
        "id paragraph at terms modifiers extends_left extends_right clause_id",
        [a[:-1] + (ids[a[-1]],) for a in segments],
    )
    write(
        "opponent-forecasts.csv",
        "test id at slot term expected observed hit prior_count total mode mode_count mode_hit clause_id",
        scores,
    )
    write(
        "opponent-controls.csv",
        "term before count",
        [(t, z, n) for t, v in words.items() for z, n in v.items()],
    )
    dump("opponent-slots.json", result)


if __name__ == "__main__":
    study(sys.argv[1])
