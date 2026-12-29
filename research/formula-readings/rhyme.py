"""Control the adjacent word and test a second Arabic epithet pair.
python3 -B rhyme.py RAW OLDER QURAN SIMPLE OUT PRIVATE
Requires mercy.py output in OUT. No training on the test family.
"""

import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import permutations
from math import comb
from pathlib import Path
from typing import NamedTuple

from invocations import tag
from mercy import ENDINGS, PILOT, exact, paths
from thirty import AUTHORS, FAST, KEY, corp, plain, rows, write

PAIRS = {"knowledge": ENDINGS, "forgiveness": {"ار": "الغفار", "ور": "الغفور"}}
INDEX = {y: t for t, g in PAIRS.items() for y in g.values()}


class Case(NamedTuple):
    work: str
    family: str
    paragraph: int
    at: int
    side: str
    bank: str
    truth: str
    neighbor: str
    near: str
    distance: int
    cue: str
    distance2: int
    digest: str


def cases(p, f, w, ref):
    for i, u in enumerate(w):
        name = plain(u)
        bank = INDEX.get(name)
        if not bank:
            continue
        ends = PAIRS[bank]
        for side, delta in [("before", -1), ("after", 1)]:
            ix = [i + delta * j for j in range(1, 7) if 0 <= i + delta * j < len(w)]
            nearest = plain(w[ix[0]]) if ix else ""
            texts = " ".join(w[x] for x in sorted(ix))
            pairs = [(w[j][-2:], abs(i - j)) for j in ix if len(w[j]) >= 4 and w[j][-2:] in ends]
            close, d = pairs[0] if pairs else ("", 0)
            cue, gap = next((q for q in pairs if q[1] >= 2), ("", 0))
            entry = Case(
                p, f, ref(i), i + 1, side, bank, name, nearest, close, d, cue, gap, tag(texts)
            )
            yield entry, [p, ref(i), i + 1, side, bank, name, texts]


def rank(a, b, c, d):
    # Probability generating coefficients of the upper left cell of one table.
    ways = comb(a + b + c + d, a + b)
    return ways, [
        (z, comb(a + c, z) * comb(b + d, a + b - z))
        for z in range(max(0, a - d), min(a + b, a + c) + 1)
    ]


def conditional(tables):
    """Exact one-sided conditional score. Strata may be uninformative."""
    support = 0
    active = 0
    denominator = 1
    distribution = {0: 1}
    value = 0
    for cells in tables:
        ways, coeff = rank(*cells)
        if len(coeff) < 2:
            continue
        active += 1
        support += sum(cells)
        denominator *= ways
        value += cells[0]
        new = Counter()
        for i, fi in distribution.items():
            for j, fj in coeff:
                new[i + j] += fi * fj
        distribution = new
    assert sum(distribution.values()) == denominator
    tail = sum(c for z, c in distribution.items() if z >= value)
    return active, support, f"{float(Fraction(tail, denominator)):.10g}" if active else ""


def cell(rows, bank):
    count = Counter((r.cue, r.truth[-2:]) for r in rows)
    return [count[i, j] for i in PAIRS[bank] for j in PAIRS[bank]]


def strata(c, bank, side, kind, detail):
    index = defaultdict(list)
    for r in c:
        index[r.neighbor].append(r)
    tables = []
    for word, values in sorted(index.items()):
        counts = cell(values, bank)
        a, b, d, e = counts
        detail.append(
            [bank, side, kind, word, len(values), *counts, a + e, max(a + d, b + e), exact(*counts)]
        )
        tables.append(counts)
    return [bank, side, kind, len(c), len(tables), *cell(c, bank), *conditional(tables)]


def votes(pop, target, key):
    sub = [
        r
        for r in pop
        if r.family != target.family and (key == "family" or r.digest != target.digest)
    ]
    basic = [r for r in sub if r.neighbor == target.neighbor]
    more = [r for r in basic if r.cue == target.cue]

    def choose(cell, fallback, lex):
        counts = Counter(r.truth for r in cell)
        if not counts:
            return fallback
        adv = max(counts.values())
        top = sorted(x for x, v in counts.items() if v == adv)
        return top[0] if lex or len(top) == 1 else fallback

    base = choose(basic, choose(sub, "", True), True)
    method = choose(more, base, False)
    return [
        base,
        method,
        len(sub),
        len(basic),
        len(more),
        int(base == target.truth),
        int(method == target.truth),
    ]


def score(pop, bank, side, typ, log):
    diff = Counter()
    changes = Counter()
    for r in pop:
        out = votes(pop, r, typ)
        a, b = out[-2:]
        diff[r.family] += b - a
        changes[a, b] += 1
        log.append(
            [bank, side, typ, r.work, r.family, r.paragraph, r.at, r.truth, r.neighbor, r.cue, *out]
        )
    return [
        bank,
        side,
        typ,
        len(pop),
        len(diff),
        changes[1, 0] + changes[1, 1],
        changes[0, 1] + changes[1, 1],
        changes[0, 1],
        changes[1, 0],
        sum(x > 0 for x in diff.values()),
        sum(x < 0 for x in diff.values()),
    ]


def ordinary(cases):
    result = []
    for bank, labels in PAIRS.items():
        for panel in AUTHORS + ["PI"]:
            for side in ["before", "after"]:
                allitems = [
                    x
                    for x in cases
                    if x.bank == bank
                    and x.side == side
                    and (x.work[:2] == panel or (panel == "PI" and x.work[:2] in AUTHORS[:3]))
                ]
                for unit in ["site", "context", "family"]:
                    kept = {}
                    for r in allitems:
                        if not r.near:
                            continue
                        k = {"site": (r.work, r.at), "context": r.digest, "family": r.family}[unit]
                        kept.setdefault(k, r._replace(cue=r.near))
                    a, b, c, d = cell(kept.values(), bank)
                    result.append(
                        [
                            bank,
                            panel,
                            side,
                            unit,
                            len(allitems),
                            len(kept),
                            a,
                            b,
                            c,
                            d,
                            a + d,
                            max(a + c, b + d),
                            exact(a, b, c, d),
                        ]
                    )
    return result


def analyze(out, samples):
    strata_rows = []
    table = []
    report = []
    logs = []
    for bank in PAIRS:
        for side in ["before", "after"]:
            panel = [
                r
                for r in samples
                if r.bank == bank and r.side == side and r.work.startswith("BH") and r.cue
            ]
            one = {}
            for r in panel:
                one.setdefault(r.family, r)
            for typ, keep in [("sites", panel), ("family", list(one.values()))]:
                table.append(strata(keep, bank, side, typ, strata_rows))
            for typ in ["family", "context"]:
                report.append(score(panel, bank, side, typ, logs))
    write(
        out,
        "rhyme-strata",
        "pair side unit neighbor n aa ab ba bb correct mode fisher",
        strata_rows,
    )
    write(out, "rhyme-exact", "pair side unit n strata aa ab ba bb changing variable tail", table)
    write(
        out,
        "rhyme-votes",
        "pair side exclude work family paragraph at truth neighbor cue baseline guess available same both old new",
        logs,
    )
    write(
        out,
        "rhyme-scores",
        "pair side exclude n families baseline guess gain loss better worse",
        report,
    )


def main(raw, older, quran, simple, out, priv):
    sample = []
    details = []
    hits = []
    for p, f, lang, w, ref in corp(raw, older, quran, simple):
        if p in (PILOT, KEY, FAST):
            continue
        for event, note in cases(p, f, w, ref):
            sample.append(event)
            details.append(note)
        if not p.startswith("BH"):
            continue
        for key, at in paths(w):
            if sorted(key) != list("123"):
                continue
            i, j = at[0], at[-1]
            span = " ".join(w[i : j + 1])
            hits.append(
                [
                    key,
                    p,
                    f,
                    ref(i),
                    i + 1,
                    j + 1,
                    tag(span),
                    w[i - 1] if i else "",
                    w[j + 1] if j + 1 < len(w) else "",
                ]
            )
    sample.sort()
    coarse = ordinary(sample)
    check = [list(r.values()) for r in rows(out, "mercy-rhyme")]
    assert [[str(v) for v in r[1:]] for r in coarse if r[0] == "knowledge"] == check
    write(
        out, "rhyme-general", "pair panel side unit total n aa ab ba bb correct mode fisher", coarse
    )
    write(
        out, "rhyme-other", " ".join(Case._fields), [r for r in sample if r.bank == "forgiveness"]
    )
    write(priv, "rhyme-references", "work paragraph at side pair name context", details)
    analyze(out, sample)
    write(
        out,
        "rhyme-three",
        "order work family paragraph first last digest before after",
        sorted(hits),
    )
    wide = []
    for q in permutations("123"):
        name = "".join(q)
        items = [r for r in hits if r[0] == name]
        wide.append([name, len(items), *(len(set(r[j] for r in items)) for j in (1, 2, 6, 7, 8))])
    write(out, "rhyme-orders", "order matches works families spans before after", wide)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
