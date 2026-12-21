"""Independent enumeration of connected sets on the Kitáb-i-Asmá’ table."""

import argparse
import json
from collections import Counter
from itertools import combinations
from pathlib import Path


DIGITS = dict(
    zip(
        "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ",
        [*range(1, 10), *range(10, 100, 10), *range(100, 1001, 100)],
    )
)
# Report the treatment of written hamza separately from the basic 28 values.
CONVENTIONS = {
    "hamza=0, seated ya=10": {"ء": 0, "ئ": 10},
    "hamza=1, seated hamza=1": {"ء": 1, "ئ": 1},
    "hamza=1, seated ya=10": {"ء": 1, "ئ": 10},
    "hamza=0, seated hamza=0": {"ء": 0, "ئ": 0},
    "omit any word with hamza": {"ء": None, "ئ": None},
}
TARGET = "ارفع اعز اجل اجمل اعلي ابهي".split()
SEVENTH = "امنع"


def neighbors(cell):
    row, col = cell
    return {(row + 1, col), (row - 1, col), (row, col + 1), (row, col - 1)}


def grow(allowed, size):
    current = {frozenset({cell}) for cell in allowed}
    adjacency = {cell: neighbors(cell) & allowed for cell in allowed}
    for _ in range(1, size):
        current = {
            group | {new}
            for group in current
            for new in set.union(*(adjacency[cell] for cell in group)) - group
        }
    return current


def connected(group):
    seen = set()
    fringe = {next(iter(group))}
    while fringe:
        seen.update(fringe)
        fringe = set.union(*(neighbors(cell) for cell in fringe)) & group - seen
    return seen == group


def path(group):
    degrees = sorted(len(neighbors(cell) & group) for cell in group)
    return degrees == [1, 1, 2, 2, 2, 2] and connected(group)


def canonical_shape(group):
    shapes = []
    for swap_axes in (False, True):
        for x_sign in (-1, 1):
            for y_sign in (-1, 1):
                points = [
                    (y_sign * y, x_sign * x) if swap_axes else (x_sign * x, y_sign * y)
                    for x, y in group
                ]
                x_min = min(x for x, _ in points)
                y_min = min(y for _, y in points)
                shapes.append(sorted((x - x_min, y - y_min) for x, y in points))
    return min(shapes)


def value(word, convention):
    numbers = [convention[char] for char in word]
    return sum(numbers) if None not in numbers else None


def totals(groups, chart, values, target_shape, fixed_pair):
    report = Counter()
    hits = []
    for group in groups:
        words = [chart[cell] for cell in group]
        starts_alif = all(word.startswith("ا") for word in words)
        lengths = sorted(map(len, words))
        filters = ["all"]
        if starts_alif:
            filters.append("alif")
        if lengths == [4] * 6:
            filters.append("4x6")
            if starts_alif:
                filters.append("4x6+alif")
        if lengths == [3, 3, 4, 4, 4, 4]:
            filters.append("3x2+4x4")
            if starts_alif:
                filters.append("3x2+4x4+alif")
            if all(len(chart[cell]) == 4 for cell in group if cell[0] == 2):
                filters.append("3x2(row I)+4x4")
                if starts_alif:
                    filters.append("3x2(row I)+4x4+alif")
        rows = Counter(row for row, _ in group)
        count_four_two = rows == {1: 4, 2: 2}
        if count_four_two:
            filters += ["I.4 II.2 / " + filt for filt in filters]
        weights = [values[cell] for cell in group]
        group_has_path = path(group)
        for filt in filters:
            report[filt, "sets"] += 1
            report[filt, "paths"] += group_has_path
            if fixed_pair <= group:
                report[filt, "fixed pair"] += 1
            if None in weights:
                continue
            total = sum(weights)
            if total == 666:
                report[filt, "666"] += 1
                report[filt, "666 paths"] += group_has_path
                if fixed_pair <= group:
                    report[filt, "666 fixed pair"] += 1
            if total % 6 == 0 and total // 6 in weights:
                report[filt, "mean retained"] += 1
                if total == 666:
                    report[filt, "666 with mean retained"] += 1
        if None not in weights and sum(weights) == 666:
            hits.append((tuple(sorted(group)), canonical_shape(group) == target_shape))
    return report, sorted(hits)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "grid",
        nargs="?",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "last-gate/key.json",
    )
    args = parser.parse_args()
    full_chart = {
        (row, col): word
        for row, col, _, word, *_ in json.loads(args.grid.read_text())["chart"]
    }
    assert len(full_chart) == 19 * 19
    spelling_counts = Counter(full_chart.values())
    chart = {
        cell: word for cell, word in full_chart.items() if spelling_counts[word] == 1
    }
    coords = {word: cell for cell, word in chart.items()}
    ordered = [coords[word] for word in TARGET]
    observed = frozenset(ordered)
    observed_shape = canonical_shape(observed)
    fixed_pair = {coords[word] for word in TARGET[-2:]}

    print(
        "duplicated spellings",
        sorted(word for word, count in spelling_counts.items() if count > 1),
    )
    print("occupied eligible cells", len(chart))
    print("observed and seventh coordinates", ordered, coords[SEVENTH])
    print("values", [value(word, DIGITS) for word in TARGET + [SEVENTH]])
    print(
        "ordered adjacency",
        [right in neighbors(left) for left, right in zip(ordered, ordered[1:])],
    )
    print("observed induces simple path", path(observed))
    six = grow(set(chart), 6)

    # Compare independent connectivity flood fills for every six from a small rectangle.
    rectangle = {cell for cell in chart if cell[0] <= 4 and cell[1] <= 5}
    small = {
        group
        for group in map(frozenset, combinations(rectangle, 6))
        if connected(group)
    }
    assert small == {group for group in six if group <= rectangle}
    print("rectangle independent brute force", len(rectangle), len(small))

    first = [cell for cell in chart if cell[0] == 1]
    second = [cell for cell in chart if cell[0] == 2]
    row_choices = [
        frozenset(a + b)
        for a in combinations(first, 4)
        for b in combinations(second, 2)
    ]
    two_rows = {group for group in row_choices if connected(group)}
    assert two_rows == {
        group for group in six if Counter(row for row, _ in group) == {1: 4, 2: 2}
    }
    assert observed in two_rows
    print("all possible row choices and connected", len(row_choices), len(two_rows))
    print(
        "all eligible connected sets with observed shape",
        sum(canonical_shape(group) == observed_shape for group in six),
    )

    for label, convention in CONVENTIONS.items():
        values = {
            cell: value(word, {**DIGITS, **convention}) for cell, word in chart.items()
        }
        print("\n", label)
        report, hits = totals(six, chart, values, observed_shape, fixed_pair)
        print(
            "filter | sets | paths | 666 | 666 paths | fixed pair | 666 fixed pair | mean retained | 666 with mean retained"
        )
        for filt in sorted({filt for filt, _ in report}):
            columns = [
                "sets",
                "paths",
                "666",
                "666 paths",
                "fixed pair",
                "666 fixed pair",
                "mean retained",
                "666 with mean retained",
            ]
            print(filt, *(report[filt, key] for key in columns), sep=" | ")
        for cells, matches_shape in hits:
            print(
                "666 hit",
                cells,
                " ".join(chart[cell] for cell in cells),
                "matching shape" if matches_shape else "",
            )
        print("all two-row combinations, regardless of connectivity")
        all_rows, _ = totals(row_choices, chart, values, observed_shape, fixed_pair)
        for filt in sorted(
            {filt for filt, _ in all_rows if filt.startswith("I.4 II.2 / ")}
        ):
            print(filt, *(all_rows[filt, key] for key in columns), sep=" | ")


if __name__ == "__main__":
    main()
