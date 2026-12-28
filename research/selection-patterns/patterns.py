"""Look up all frozen six-number specifications in the same independent source.

A source word gives two numbers together. The whole scope is fixed by the
plans. Additional words at matched sites do not enter this code.
"""

import sys
from collections import Counter, defaultdict
from pathlib import Path

from edits import key, orbit, pairs
from sample_texts import firsts, paras, records, table, vocab, write

LABELS = ("openinga", "openingb")


def small(value):
    if value <= 0:
        return 0
    return 1 + (value - 1) % 9


def codes(steps):
    """The key is injective for the editor's intervals, including alternatives."""
    assert all(1 <= g <= 9 and 2 <= n <= 7 for g, n in steps)
    return tuple(g * 10 + n for g, n in steps)


def words(raw):
    forms, values = vocab(raw)
    return {i: (small(values[i]), len(t)) for i, t in forms.items()}


def shortcode(g, n):
    # 0 is a nonmatch, retained in the conditional permutations.
    return 10 * g + n if 1 <= g <= 9 and 2 <= n <= 7 else 0


def batches(out):
    choices = []
    all_specs = {}
    direct = set()
    for label in LABELS:
        for row in table(out, label + "-choices"):
            spec = pairs(row["edit"])
            cohort = orbit(spec)
            alt = pairs(row["comparison"])
            assert len(cohort) == int(row["orders"])
            assert not alt and len(cohort) == 1 or (alt != spec and alt in cohort)
            for u in cohort:
                v = codes(u)
                assert all_specs.setdefault(v, key(u)) == key(u)
            direct.add(codes(spec))
            if alt:
                direct.add(codes(alt))
            choices.append(
                (
                    row["target"],
                    row["item"],
                    codes(spec),
                    codes(alt),
                    tuple(codes(x) for x in cohort if x != spec),
                )
            )
    return choices, all_specs, direct


def paragraphs(raw, measures):
    alphabet = {i: shortcode(g, n) for i, (g, n) in measures.items()}
    first = firsts(raw, "BB")
    for pin, fam, _, ends, seq in records(raw, ("BB",)):
        if pin not in first:
            continue
        for j, start, original in paras(ends, seq):
            yield pin, fam, j, start, original, tuple(alphabet[i] for i in original)


def enumeration(raw, out):
    choices, specs, wanted = batches(out)
    total = Counter()
    works = defaultdict(set)
    no_shared = Counter()
    cases = []
    sizes = defaultdict(Counter)
    for pin, fam, j, offset, seq, a in paragraphs(raw, words(raw)):
        size = sizes[pin, fam]
        size["paras"] += 1
        size["words"] += len(seq)
        size["places"] += max(0, len(seq) - 2)
        for k, tri in enumerate(zip(a, a[1:], a[2:])):
            if 0 in tri:
                continue
            size["eligible"] += 1
            if tri not in specs:
                continue
            size["matched"] += 1
            works[tri].add(fam)
            total[tri] += 1
            if fam != "BB00060":
                no_shared[tri] += 1
            if tri in wanted:
                cases.append([specs[tri], pin, fam, j, k + 1, offset + k + 1])
    census = []
    for (p, f), s in sorted(sizes.items()):
        census.append([p, f, *[s[c] for c in ("paras", "words", "places", "eligible", "matched")]])
    write(out, "source-census", "pin family paragraphs words windows in_bounds matched", census)
    write(
        out,
        "measures",
        "pattern hits families excluding_shared",
        [[specs[k], total[k], len(works[k]), no_shared[k]] for k in sorted(specs)],
    )
    write(out, "sources", "pattern pin family paragraph in_paragraph first", sorted(cases))
    grouped = []
    for target, item, spec, alt, others in choices:
        grouped.append(
            [
                target,
                item,
                specs[spec],
                total[spec],
                len(works[spec]),
                no_shared[spec],
                specs.get(alt, ""),
                total[alt] if alt else "",
                len(others),
                sum(total[r] > 0 for r in others),
                sum(no_shared[r] > 0 for r in others),
                sum(total[r] >= total[spec] for r in others),
            ]
        )
    write(
        out,
        "matches",
        "target item edit hits families excluding_shared comparison other_hits "
        "alternatives alternatives_hit alternatives_excluding_shared at_least",
        grouped,
    )
    print(
        "Scope",
        len(census),
        sum(x[4] for x in census),
        "triples",
        len(specs),
        "specifications",
        len(cases),
        "addresses",
    )
    print("Complete openings", sum(bool(q[3]) for q in grouped), len(grouped))


if __name__ == "__main__":
    enumeration(*map(Path, sys.argv[1:3]))
