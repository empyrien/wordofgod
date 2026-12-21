"""Tests registered in radical-context-plan.md, with and without articles."""

from collections import Counter, defaultdict
from functools import lru_cache
import sys
from letter_census import ABJD
from number_lookup import write
from epistle_openings import ORDER
from verbs import rows

LETTERS = set(ABJD)
CFG = {"article": ("ال", ""), "plain": ("", ""), "ending": ("", "ا")}
STR = {
    "C": "01ي2",
    "A": "0ا12",
    "D": "01ا2",
    "T": "مت012",
    "M": "م012",
    "I": "م0ت12",
    "S": "مست012",
    "F": "0ي1و2",
}
BASIC = set("CAD")
EXTRA = set("TMIS")
SPECIAL = {ORDER[i - 1] for i in (4, 7)}
KNOWN = {ORDER[i - 1] for i in (1, 5, 11)}


def section(k):
    return (
        "seed" if k in SPECIAL else "related" if k in KNOWN else "rest15" if k in ORDER else k[:2]
    )


@lru_cache(30000)
def build(code, stem, form):
    a, b = CFG[code]
    return a + "".join(stem[int(x)] if x.isdigit() else x for x in STR[form]) + b


@lru_cache(200000)
def parse(w):
    if not 4 <= len(w) <= 8 or not set(w) <= LETTERS:
        return ()
    options = []
    for mode, (a, b) in CFG.items():
        if not w.startswith(a) or not w.endswith(b):
            continue
        part = w[len(a) : len(w) - len(b)]
        for form, pattern in STR.items():
            if len(part) != len(pattern):
                continue
            if all(x.isdigit() or x == v for x, v in zip(pattern, part)):
                stem = "".join(t for x, t in zip(pattern, part) if x.isdigit())
                assert build(mode, stem, form) == w
                options.append((mode, form, stem))
    return tuple(options)


def clean(t):
    return t[1:] if t.startswith("و") and len(t) >= 5 else t


def add(group, mode, code, s, pred, actual, ok):
    c = group[mode, code]
    c["n"] += 1
    c["right_shape"] += int(ok)
    c["exact"] += int(actual == pred)
    c["copy"] += int(actual == s)


def score(records):
    # Exact next-word frequency on this family of double cues, with test work held out.
    allwords = Counter()
    source = defaultdict(Counter)
    works = defaultdict(Counter)
    specific = defaultdict(Counter)

    def best(deduct, table):
        v = table - deduct
        if v:
            return min(v, key=lambda z: (-v[z], z))

    for k, j, p, code, x, y, g, terms, t in records:
        allwords[t] += 1
        source[terms][t] += 1
        works[k][t] += 1
        specific[k, terms][t] += 1
    res = Counter()
    details = []
    for k, j, p, code, x, y, g, terms, t in records:
        base = best(specific[k, terms], source[terms]) or best(works[k], allwords)
        preds = {form: build(code, g, form) for form in STR}
        f = preds["F"]
        res["n"] += 1
        res["copy"] += int(terms[-1] == t)
        res["frequency"] += int(base == t)
        res["frequency_available"] += int(bool(base))
        for key, val in preds.items():
            res[key] += int(val == t)
        if (code, "F") in [(m, h) for m, h, _ in parse(t)]:
            res["right_shape"] += 1
        if t == f:
            others = sum(a == terms for *_, a, z in records if z == f)
            details.append(
                dict(
                    k=k,
                    p=j,
                    position=p,
                    shapes=x + y,
                    words=terms,
                    next=t,
                    frequency=base,
                    prior_in_other_work=bool(source[terms][t] - specific[k, terms][t]),
                    instances=others,
                )
            )
    return dict(results=res, successes=details)


def run(paths, join):
    pairs = defaultdict(lambda: defaultdict(Counter))
    works = defaultdict(Counter)
    wins = defaultdict(Counter)
    trip = defaultdict(list)
    ties = Counter()
    for _, k, j, words in rows(*paths):
        part = section(k)
        w = tuple(clean(t) for t in words) if join else words
        analyses = [parse(t) for t in w]
        for i, v in enumerate(analyses):
            if not v:
                continue
            for mode, form, g in v:
                if i + 1 < len(w) and form in BASIC:
                    answer = w[i + 1]
                    f = build(mode, g, "F")
                    possible = any(a == mode and b == "F" for a, b, c in analyses[i + 1])
                    add(pairs[part], mode, form + "+", w[i], f, answer, possible)
                    if answer == f:
                        wins[part][(mode, form, w[i], f)] += 1
                        works[part][(mode, form, k, j, i + 1)] += 1
                if form == "F" and i:
                    for inverse in "CAD":
                        possible = any(a == mode and b == inverse for a, b, c in analyses[i - 1])
                        add(
                            pairs[part],
                            mode,
                            "-" + inverse,
                            w[i],
                            build(mode, g, inverse),
                            w[i - 1],
                            possible,
                        )
            if i + 2 >= len(w) or w[i] == w[i + 1]:
                continue
            forecasts = {}
            for mode, x, g in v:
                for m, y, h in analyses[i + 1]:
                    if g != h or m != mode:
                        continue
                    if not (x in BASIC and y in EXTRA or y in BASIC and x in EXTRA):
                        continue
                    row = (k, j, i + 1, mode, x, y, g, w[i : i + 2], w[i + 2])
                    forecasts.setdefault((mode, build(mode, g, "F")), []).append(row)
            if not forecasts:
                continue
            ties[str(len(forecasts)) + ".answers"] += 1
            for (mode, pred), opts in forecasts.items():
                ties[str(len(opts)) + ".analyses"] += 1
                # Count one occurrence per candidate answer in the combined test.
                trip[part, mode, "all"].append(opts[0])
                for r in opts:
                    trip[part, mode, r[4] + r[5]].append(r)
    out = {}
    for part, data in pairs.items():
        out[part] = dict(
            pairs={m + "." + f: v for (m, f), v in sorted(data.items())},
            simple=wins[part].most_common(55),
            examples=[r for r in works[part]][:65],
            triple={
                m + "." + c: score(rows_)
                for (p, m, c), rows_ in sorted(trip.items())
                if p == part
            },
        )
    return dict(groups=out, ambiguity=ties)


if __name__ == "__main__":
    write(
        dict(forms=STR, literal=run(sys.argv[1:4], False), allow_waw=run(sys.argv[1:4], True)),
        sys.argv[4],
    )
