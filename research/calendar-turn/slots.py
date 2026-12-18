"""Whole works, maximal runs, and all 816 alternative triples of positions."""

from collections import Counter, defaultdict
from itertools import combinations, groupby
from math import fsum
from fractions import Fraction
import sys
from forecast import (
    BY_WORD,
    KEY,
    M,
    WORD,
    UNIQUE,
    TURN,
    HERE,
    EXCLUDE,
    family,
    earlier,
    lines,
    prefixes,
    store,
)

FILE = HERE / "slots.json.gz"
SLOTS = tuple(range(1, 19))


def paths(a, j):
    m = M.get("ال" + WORD[a])
    c = BY_WORD.get(KEY[m % 19 + 1]) if m else None
    d = a + 19 if a + 19 in UNIQUE else None
    h = a + 1 if a % 19 and a + 1 in UNIQUE else None
    return dict(
        calendar=c,
        down=d,
        reverse=a - 19 if a - 19 in UNIQUE else None,
        right=h,
        position=d if j in TURN else c,
        month=d if m in TURN else c,
    )


def parse(source, pi):
    works = {}
    runs = defaultdict(list)
    known = set()
    for k, rows in groupby(source, key=lambda r: r[0]):
        if pi:
            keep = family(k) == k and k not in EXCLUDE
        else:
            keep = True
        hits = []
        for _, n, words in rows:
            x = prefixes(words)
            for yes, g in groupby(enumerate(x), lambda r: r[1][1] in BY_WORD):
                if not yes:
                    continue
                t = [(n, i, BY_WORD[w], j) for j, (i, w) in g]
                if len(hits) < 19:
                    hits += t[: 19 - len(hits)]
                if len(t) >= 4:
                    ids = tuple(a for _, _, a, _ in t)
                    known.add(ids)
                    if keep:
                        runs[ids].append((k, n, [i for _, i, _, _ in t]))
        if keep and len(hits) >= 4:
            assert k not in works
            works[k] = hits
    return works, runs, known


def score(records):
    panel = defaultdict(Counter)
    ex = defaultdict(list)
    n = 0
    for key, seq, ok in records:
        n += 1
        c = Counter(seq)
        expected = sum(v * c[a + 19] for a, v in c.items()) / (
            len(seq) * (len(seq) - 1)
        )
        for j, (a, b) in enumerate(zip(seq, seq[1:]), 1):
            if j > 18 or not ok[j - 1]:
                continue
            z = panel[j]
            z["n"] += 1
            z["expected"] += expected
            for variant, pred in paths(a, j).items():
                if pred:
                    z[variant + "-tries"] += 1
                    if pred == b:
                        z[variant] += 1
                        if variant == "down":
                            ex[j].append(key)
    triples = []
    for t in combinations(SLOTS, 3):
        if all(panel[j]["down-tries"] for j in t):
            v = sum(Fraction(panel[j]["down"], panel[j]["down-tries"]) for j in t)
            triples.append((t, v))
    base = dict(triples).get(TURN)

    def pool(slots):
        return {
            k: fsum(panel[j][k] for j in slots)
            if k == "expected"
            else sum(panel[j][k] for j in slots)
            for k in sorted(set().union(*(panel[j] for j in slots)))
        }

    return dict(
        samples=n,
        slots=panel,
        boundary=pool(TURN),
        others=pool(set(SLOTS) - set(TURN)),
        all=pool(SLOTS),
        down=ex,
        triples=len(triples),
        tied_or_above=sum(v >= base for t, v in triples) if base is not None else None,
    )


def whole(works, tag, adj):
    for k, s in works.items():
        if k[:2] != tag:
            continue
        adjacent = [
            not adj or (n == m and i + 1 == j)
            for (n, _, _, i), (m, _, _, j) in zip(s, s[1:])
        ]
        yield k, [a for _, _, a, _ in s], adjacent


def analyze(folder, old):
    works, orig, known = parse(earlier(old), True)
    _, recent, _ = parse(lines(folder), False)

    def split(sample, tag):
        return {
            s: r
            for s, h in sample.items()
            if (r := [p for p in h if tag == "inba" or p[0][:2] == tag])
        }

    result = {}
    for tag in ("BB", "BH", "inba"):
        rec = split(recent if tag == "inba" else orig, tag)
        if tag != "inba":
            for adj in [False, True]:
                result[tag + ("-adjacent" if adj else "-full")] = score(
                    whole(works, tag, adj)
                )
        result[tag + "-types"] = score(
            (idx, s, [True] * len(s)) for idx, s in enumerate(rec)
        )
        result[tag + "-unique"] = score(
            (idx, s, [True] * len(s))
            for idx, s in enumerate(rec)
            if len(set(s)) == len(s)
        )
        result[tag + "-occurrences"] = score(
            (p, s, [True] * len(s)) for s, hits in rec.items() for p in hits
        )
        if tag == "inba":
            result["inba-new"] = score(
                (idx, s, [True] * len(s)) for idx, s in enumerate(rec) if s not in known
            )
    assert [t[2] for t in works["BH00996"]][:6] == [28, 24, 12, 10, 29, 6]
    assert paths(6, 3)["position"] == 25 and paths(28, 2)["month"] == 6
    return dict(
        works=works,
        old=list(orig.items()),
        inba=[(s, loc, s in known) for s, loc in recent.items()],
        panels=result,
    )


if __name__ == "__main__":
    data = analyze(*sys.argv[1:3])
    store(FILE, data, "--save" in sys.argv)
    for label, d in data["panels"].items():
        print(
            label,
            d["samples"],
            *(
                str(t.get("down", 0)) + "/" + str(t.get("down-tries", 0))
                for t in (d["slots"][3], d["boundary"], d["others"])
            ),
            round(d["slots"][3].get("expected", 0), 2),
            d["tied_or_above"],
            d["triples"],
        )
