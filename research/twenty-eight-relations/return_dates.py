"""The two known paragraphs, normalized concordance, and any further examples."""

from collections import Counter, defaultdict
from itertools import groupby, chain
from pathlib import Path
import sys
from names import dump
from dates import NUMBERS, dates
from sources import works, commentary
from forecast import brl

VALUES = {60, 9, 80}
BRL = "additional-tablets-bahaullah"
SEEDS = {("BH00227", 7): [41, 47, 56], (BRL, 6491): [109, 156, 298]}
MARKS = {
    "secret": {"سر", "السر", "وسر", "والسر"},
    "line": {"سطر", "السطر", "وسطر", "والسطر"},
    "veil": {"ستر", "الستر", "وستر", "والستر"},
}
MARKS["first_time"] = {
    p + "اول " + t for p in ("", "و", "ب", "ف", "ل", "ال", "في", "بال") for t in ("مره", "مرة")
}
MARKS["eleven_years"] = {
    "يازد" + "ه سنه",
    "يازده سال",
    "احد عشر عاما",
    "احدي عشره سنه",
    "احدي عشرة سنة",
    "احدي عشره سنة",
    "احدي عشرة سنه",
}


def paragraphs(collection, volumes, abridged=False):
    for x in chain(works(collection), brl(volumes)):
        if abridged and not any(x.key == k for k, n in SEEDS):
            continue
        if x.key[:2] in ("BB", "BH") or x.key[0].islower():
            tag = x.key[:2] if x.key[:2] in ("BB", "BH") else "BRL"
            for n, group in groupby(enumerate(x.at), key=lambda it: it[1][0]):
                if not abridged or (x.key, n) in SEEDS:
                    yield tag, x.key, n, [x.w[i] for i, _ in group]
    if not abridged:
        for k, n, s in commentary.make(collection):
            yield "AB", k, n, s.split()


def markers(w):
    match = {}
    for kind, toks in MARKS.items():
        if kind in ("first_time", "eleven_years"):
            match[kind] = [i + 1 for i in range(len(w) - 1) if " ".join(w[i : i + 2]) in toks]
        else:
            match[kind] = [i + 1 for i, t in enumerate(w) if t in toks]
    return match


def main(collection, volumes):
    known = {}
    needles = defaultdict(dict)
    for _, k, n, w in paragraphs(collection, volumes, True):
        for j in SEEDS[k, n]:
            assert NUMBERS[w[j - 1]] in VALUES
            known[k, n] = tuple(w)
            needles[w[j - 8]][tuple(w[j - 8 : j])] = f"{k}.{n}.{j - 7}"
        if k == BRL:
            (t,) = markers(w)["first_time"]
            needles[w[t - 1]][tuple(w[t - 1 : t + 7])] = f"{k}.{n}.{t}"
    assert known.keys() == SEEDS.keys()
    assert sum(map(len, needles.values())) == 7
    matches = defaultdict(list)
    summaries = defaultdict(Counter)
    cases = []
    for p, k, n, w in paragraphs(collection, volumes):
        counts = summaries[p]
        counts["paragraphs"] += 1
        numbers = []
        for i, t in enumerate(w):
            if t in needles:
                seq = tuple(w[i : i + 8])
                if seq in needles[t]:
                    matches[needles[t][seq]].append((k, n, i + 1))
            if NUMBERS.get(t) in VALUES:
                numbers.append((i, NUMBERS[t]))
        if {v for i, v in numbers} != VALUES:
            continue
        counts["contains_three"] += 1
        features = markers(w)
        year = [(a + 1, v) for a, b, v in dates(w) if v in VALUES and b == a + 1]
        checks = {}
        for label, arr in (("year", year), ("two_years", numbers), ("any", numbers)):
            hits = []
            for i in range(len(arr) - 2):
                triples = arr[i : i + 3]
                if {v for j, v in triples} != VALUES:
                    continue
                if label == "two_years" and any(t not in year for t in triples[:2]):
                    continue
                seq = [v for j, v in triples]
                pos = [j + 1 for j, v in triples]
                first = any(2 <= pos[-1] - j <= 5 for j in features["first_time"])
                forecast = [9, 80, 60] if first else [60, 9, 80]
                hits.append(
                    dict(
                        positions=pos,
                        actual=seq,
                        forecast=forecast,
                        correct=seq == forecast,
                        constant=seq == [60, 9, 80],
                    )
                )
            if hits:
                counts[label] += 1
            checks[label] = hits
        cases.append(
            dict(
                panel=p,
                key=k,
                paragraph=n,
                previous=(k, n) in SEEDS,
                year_positions=[(i + 1, v) for i, v in year],
                number_positions=[(i + 1, v, w[i]) for i, v in numbers],
                features=features,
                tests=checks,
            )
        )
    dump(
        "return-dates.json",
        dict(counts=summaries, parallels={k: sorted(v) for k, v in matches.items()}, cases=cases),
    )


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
