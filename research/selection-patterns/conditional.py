"""A window-table comparison that holds both adjacent word-pair tables fixed.

Within each work and normalized middle word, assign a random permutation of the
right neighbors to the left-neighbor slots. Never assume that triples with the same
measurement are different trials. A replicate covers the entire search.
"""

import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import groupby
from math import lcm
from pathlib import Path
from random import Random

from blind import results
from patterns import LABELS, batches, codes, paragraphs, words
from edits import pairs
from sample_texts import table, write

N = 999
SEED = 280619


def combination(pool):
    """Exact integer weights for per-edit -> per-target -> equally weighted means."""
    group = defaultdict(list)
    for target, primary, others in pool:
        if others:
            group[target].append((primary, others))
    coeff = defaultdict(Fraction)
    for edits in group.values():
        unit = Fraction(1, len(edits) * len(group))
        for first, others in edits:
            coeff[first] += unit
            for k in others:
                coeff[k] -= unit / len(others)
    scale = lcm(*(v.denominator for v in coeff.values()))
    weights = {k: int(v * scale) for k, v in coeff.items() if v}
    assert sum(weights.values()) == 0
    return weights, scale


def strata(raw, wanted):
    mids = {k[1] for k in wanted}
    for _, chunk in groupby(paragraphs(raw, words(raw)), key=lambda r: r[0]):
        groups = defaultdict(list)
        for _, _, _, _, w, abc in chunk:
            for i in range(1, len(abc) - 1):
                if abc[i] in mids:
                    groups[w[i]].append((abc[i - 1], abc[i + 1], abc[i]))
        for group in groups.values():
            yield group[0][2], [(x, y) for x, y, m in group]


def design(items, wanted):
    """Remove impossible or mandatory occurrences before the random draws.

    If l left slots need one value and r right slots carry another, at least
    l+r-n of the pair must meet. One obligatory occurrence anywhere makes
    a coverage indicator constant. A sample without replacement on the
    remaining relevant slots has exactly the permutation marginal required.
    """
    right_possible = defaultdict(set)
    for u, m, v in wanted:
        right_possible[m, u].add(v)
    must = set()
    seen = set()
    parts = []
    for m, rows in items:
        left = Counter()
        right = Counter()
        for x, y in rows:
            left[x] += 1
            right[y] += 1
            if (x, m, y) in wanted:
                seen.add((x, m, y))
        edges = []
        for x in left:
            for y in sorted(right_possible.get((m, x), set()).intersection(right)):
                if left[x] + right[y] > len(rows):
                    must.add((x, m, y))
                else:
                    edges.append((x, m, y))
        if edges:
            parts.append((left, right, edges))
    assert must <= seen
    jobs = []
    for left, right, edges in parts:
        links = defaultdict(dict)
        for k in edges:
            a, _, b = k
            if k not in must:
                links[a][b] = k
        if not links:
            continue
        inverse = defaultdict(dict)
        for x, r in links.items():
            for y, t in r.items():
                inverse[y][x] = t
        if sum(right[y] for y in inverse) < sum(left[x] for x in links):
            left, right, links = right, left, inverse
        specs = tuple(links[x] for x in sorted(links) for _ in range(left[x]))
        jobs.append((specs, tuple(right.elements())))
    return must, jobs, seen


def draw(base, jobs, rng):
    successes = base.copy()
    for maps, right in jobs:
        for lookup, value in zip(maps, rng.sample(right, len(maps))):
            k = lookup.get(value)
            if k is not None:
                successes.add(k)
    return successes


def hit_score(hits, weights):
    return sum(weights.get(k, 0) for k in hits)


def run(raw, out):
    pool = []
    known = {codes(pairs(r["pattern"])) for r in table(out, "measures") if int(r["hits"])}
    marks = {r["id"]: r for r in table(out, "targets")}
    grade = {k: v for s in LABELS for k, v in results(out, s).items()}
    for t, item, primary, other, orders in batches(out)[0]:
        if grade[item, "edit"]["pass"] and orders:
            pool.append((t, primary, orders))
    rows = []
    specs = []
    for label, subset in [("joint", pool)] + [
        (s, [r for r in pool if marks[r[0]][var] == s])
        for var in ("set", "lang")
        for s in sorted({marks[t][var] for t in marks})
    ]:
        if not subset:
            continue
        w, d = combination(subset)
        observed = hit_score(known, w)
        specs.append((label, subset, w, d, observed))
    wanted = set().union(*(set(w) for _, _, w, _, _ in specs))
    must, jobs, seen = design(strata(raw, wanted), wanted)
    assert seen == known.intersection(wanted)
    print(
        "Weighted specifications, mandatory, permutable strata, slots",
        len(wanted),
        len(must),
        len(jobs),
        sum(len(k) for k, r in jobs),
        flush=True,
    )
    rng = Random(SEED)
    all_scores = []
    for j in range(N):
        selection = draw(must, jobs, rng)
        all_scores.append([j + 1, *[hit_score(selection, w) for _, _, w, _, _ in specs]])
    write(out, "order-draws", "draw " + " ".join(row[0] for row in specs), all_scores)
    for i, (label, subset, w, d, observed) in enumerate(specs, 1):
        scores = [row[i] for row in all_scores]
        above = sum(x > observed for x in scores)
        ties = scores.count(observed)
        rows.append(
            [
                label,
                len({r[0] for r in subset}),
                len(subset),
                len(w),
                len(set(w) & must),
                d,
                observed,
                observed / d,
                sum(scores) / (N * d),
                above,
                ties,
                N,
                (1 + above + ties) / (1 + N),
            ]
        )
    write(
        out,
        "order-test",
        "sample targets approvals weighted mandatory scale statistic difference "
        "null_mean above ties draws plus_one",
        rows,
    )
    for r in rows:
        print(r)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
