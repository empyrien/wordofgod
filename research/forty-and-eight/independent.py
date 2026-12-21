"""Recheck the factor-sum and placement claims without importing factor_sums.py."""

from collections import Counter, defaultdict
from itertools import combinations, product
import json
from math import isqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "abjad-weights"
TARGETS = (96, 144, 240, 320)
QUARTET = (28, 32, 36, 40)
ABJAD = {*range(1, 10), *range(10, 100, 10), *range(100, 1000, 100), 1000}


def load():
    literal = json.loads((SOURCE / "table.json").read_text(encoding="utf8"))
    word_file = json.loads((SOURCE / "name-results.json").read_text(encoding="utf8"))
    assert literal["source_sha256"] == word_file["source_sha256"]
    words = [[0] * 11 for _ in range(19)]
    for cell in word_file["cells"]:
        words[cell["row"] - 1][cell["column"] - 1] = cell["prediction"]
    assert all(all(row) for row in words)
    return literal["rows"], words


def factors(n):
    return [(d, n // d) for d in range(1, isqrt(n) + 1) if n % d == 0]


def indexed_products(totals, allow):
    result = defaultdict(set)
    for n in totals:
        for a, b in factors(n):
            if allow(a, b):
                result[a + b].add(n)
    return result


def recurrence(grid, length):
    seen_in = defaultdict(set)
    for row, line in enumerate(grid, 1):
        for n in line:
            seen_in[n].add(row)
    return {
        n: tuple(sorted(r for r in rows if all(r + j in rows for j in range(length))))
        for n, rows in sorted(seen_in.items())
        if any(all(r + j in rows for j in range(length)) for r in rows)
    }


def progression(bases):
    return bases[-1] - bases[0] == 3 * (bases[1] - bases[0]) and (
        bases[2] - bases[1] == bases[1] - bases[0]
    )


def proposals(sums, indexed):
    return {
        values
        for values in product(*(sorted(indexed[s]) for s in sums))
        if len(set(values)) == 4
    }


def ideal_grid(bases):
    return [[r * s for s in bases] for r in range(1, 20)]


def variants(printed, words):
    return {
        "printed": (printed, words[0]),
        "names": (words, words[0]),
        "products_32": (ideal_grid(words[0]), words[0]),
        "products_33": (ideal_grid(printed[0]), printed[0]),
        "printed_with_base_33": (printed, printed[0]),
    }


def check_public_counts(printed, words):
    saved = json.loads((HERE / "pairs.json").read_text(encoding="utf8"))
    filters = {
        "integer": lambda a, b: True,
        "letter": lambda a, b: a in ABJAD and b in ABJAD,
        "both_divisible_by_four": lambda a, b: a % 4 == b % 4 == 0,
    }
    for label, (grid, bases) in variants(printed, words).items():
        subsets = list(combinations(sorted(bases), 4))
        aps = [q for q in subsets if progression(q)]
        two, three = recurrence(grid, 2), recurrence(grid, 3)
        assert sorted(two) == saved[label]["adjacent_totals"]
        assert sorted(three) == saved[label]["triple_totals"]
        assert len(subsets) == 330
        assert len(aps) == (6 if 32 in bases else 5)

        for condition, allowed in (
            ("observed_two", two),
            ("observed_three", three),
            ("published_targets", TARGETS),
        ):
            for kind, allow in filters.items():
                inverted = indexed_products(allowed, allow)
                matches = {s: proposals(s, inverted) for s in subsets}
                actual = (
                    len(subsets),
                    len(aps),
                    sum(bool(v) for v in matches.values()),
                    sum(bool(matches[a]) for a in aps),
                    sum(map(len, matches.values())),
                    len(matches.get(QUARTET, ())),
                )
                expected = saved[label][kind][condition]
                names = (
                    "subsets_examined",
                    "progressions_examined",
                    "subsets_matching",
                    "progressions_matching",
                    "assignments",
                    "quartet_assignments",
                )
                assert actual == tuple(expected.get(n, 0) for n in names), (
                    label,
                    kind,
                    condition,
                    actual,
                )
        print(label, "progressions:", aps, "triple runs:", list(three.items()))

    inverted = indexed_products(TARGETS, filters["integer"])
    print("Target divisor sums in first-figure bases:")
    for n in TARGETS:
        print(n, [(a, b, a + b) for a, b in factors(n) if a + b in words[0]])
    covers = {
        s: sorted(v)
        for s in combinations(sorted(words[0]), 4)
        if (v := proposals(s, inverted))
    }
    assert covers == {
        (28, 32, 36, 40): [(96, 240, 320, 144)],
        (28, 32, 40, 48): [(96, 240, 144, 320)],
        (28, 32, 40, 84): [(96, 240, 144, 320)],
    }
    print("Three match sets:", covers)


def check_withholding(printed):
    adjacent = recurrence(printed, 2)
    cell_values = {n for row in printed for n in row}
    bound = max(QUARTET) ** 2 // 4
    restrictions = {
        "integer": lambda a, b: True,
        "multiples of four": lambda a, b: a % 4 == b % 4 == 0,
        "one factor equal to four or eight": lambda a, b: a in (4, 8) or b in (4, 8),
        "single abjad letters": lambda a, b: a in ABJAD and b in ABJAD,
    }
    for label, allow in restrictions.items():
        all_products = indexed_products(range(1, bound + 1), allow)
        anywhere = proposals(QUARTET, indexed_products(cell_values, allow))
        pairs = proposals(QUARTET, indexed_products(adjacent, allow))
        choices = proposals(QUARTET, all_products)
        print(
            label,
            "assignments unrestricted/anywhere/adjacent:",
            len(choices),
            len(anywhere),
            len(pairs),
        )
        if label == "multiples of four":
            print("  adjacent assignments:", sorted(pairs))
        for held in TARGETS:
            known = set(TARGETS) - {held}
            possible = {next(iter(set(v) - known)) for v in choices if known <= set(v)}
            eligible = sorted(possible & cell_values)
            print(
                "  withholding", held, "possible:", len(possible), "anywhere:", eligible
            )
            if label == "multiples of four":
                print("    unrestricted:", sorted(possible))
    four_products = indexed_products(
        range(1, bound + 1), restrictions["multiples of four"]
    )
    print(
        "All 4-multiple products by quartet base:",
        [(q, sorted(four_products[q])) for q in QUARTET],
    )
    print("The adjacent counterexample 224 occurs at boundaries:", adjacent[224])
    print("Mim–ha sum 48, single-letter factorizations:")
    for n in range(1, 48**2 // 4 + 1):
        for a, b in factors(n):
            if a + b == 48 and a in ABJAD and b in ABJAD:
                print(a, b, n, "adjacent:", n in adjacent)


def check_placement(printed, words):
    for label, (grid, bases) in variants(printed, words).items():
        middle = set(grid[8][:4] + grid[8][5:])
        outside = set(grid[7]) & set(grid[9])
        needed = sorted(outside - middle)
        base = bases[4]
        earlier = Counter(row[4] - r * base for r, row in enumerate(grid[:8], 1))
        modes = sorted(
            n for n, tally in earlier.items() if tally == max(earlier.values())
        )
        print(
            label,
            "ninth figure line five:",
            "pure product",
            9 * base,
            "additive alternative",
            9 + base,
            "earlier-line modes",
            [9 * base + n for n in modes],
            "unfilled outer matches",
            needed,
        )
    print("320 substitutable positions and shifts from the ideal ninth figure:")
    print([(i, 320 - 9 * n) for i, n in enumerate(words[0], 1)])
    print("Known triple middle-cell masks, keeping only the two outside figures:")
    for n, starts in recurrence(printed, 3).items():
        for a in starts:
            prior, center, following = printed[a - 1 : a + 2]
            hole = center.index(n)
            options = (set(prior) & set(following)) - set(
                center[:hole] + center[hole + 1 :]
            )
            print(n, (a + 1, hole + 1), sorted(options))


if __name__ == "__main__":
    literal, names = load()
    assert len(list(combinations(sorted(ABJAD), 2))) + len(ABJAD) == 406
    check_public_counts(literal, names)
    check_withholding(literal)
    check_placement(literal, names)
