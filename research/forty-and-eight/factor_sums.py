"""Enumerate both classes of partitions without choosing a path or reordering cells."""

from collections import Counter
from itertools import combinations, combinations_with_replacement, product
import csv
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
TABLE = HERE.parent / "abjad-weights"
COLS = range(1, 12)
ROWS = range(1, 20)
LETTERS = dict(
    zip(
        [*range(1, 10), *range(10, 100, 10), *range(100, 1000, 100), 1000],
        "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ",
        strict=True,
    )
)
TARGETS = (96, 144, 240, 320)
QUARTET = (28, 32, 36, 40)


def write(out, name, rows):
    with (out / name).open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def packed(values):
    return " ".join(map(str, values))


def sources():
    raw = json.loads((TABLE / "table.json").read_text(encoding="utf8"))
    words = json.loads((TABLE / "name-results.json").read_text(encoding="utf8"))
    assert words["source_sha256"] == raw["source_sha256"]
    vals = {(r, c): raw["rows"][r - 1][c - 1] for r in ROWS for c in COLS}
    sums = {(d["row"], d["column"]): d["prediction"] for d in words["cells"]}
    assert len(sums) == len(vals) == 209
    assert [key for key in vals if key[0] == 1 and vals[key] != sums[key]] == [(1, 3)]
    for label, grid, base in [
        ("printed", vals, sums),
        ("names", sums, sums),
        ("products_32", None, sums),
        ("products_33", None, vals),
        ("printed_with_base_33", vals, vals),
    ]:
        bases = tuple(base[1, c] for c in COLS)
        yield (
            label,
            grid if grid is not None else {(r, c): r * base[1, c] for r, c in vals},
            bases,
        )


def spans(grid, length):
    grouped = {r: {grid[r, c] for c in COLS if (r, c) in grid} for r in ROWS}
    return {
        i: sorted(set.intersection(*(grouped[r] for r in range(i, i + length))))
        for i in range(1, 21 - length)
    }


def covers(bases, table, allowed):
    # One factorization per given sum and product, with smaller factor first.
    options = [sorted({n for n in table.get(z, ()) if n in allowed}) for z in bases]
    return [choice for choice in product(*options) if len(set(choice)) == 4]


def summarize(label, grid, base, partition_rows, solutions, subsets):
    counts = Counter(grid.values())
    spans2 = spans(grid, 2)
    spans3 = spans(grid, 3)
    pair = {n for v in spans2.values() for n in v}
    tri = {n for v in spans3.values() for n in v}
    letter_pairs = set(combinations_with_replacement(LETTERS, 2))
    report = {
        "bases": base,
        "adjacent_totals": sorted(pair),
        "triple_totals": sorted(tri),
        "adjacent_boundaries": spans2,
        "triple_starts": spans3,
    }
    assert len(letter_pairs) == 406
    tables = {k: {} for k in ("integer", "letter", "both_divisible_by_four")}
    for j, z in enumerate(base, 1):
        for a in range(1, z // 2 + 1):
            b = z - a
            t = a * b
            letter = (a, b) in letter_pairs
            four = a % 4 == b % 4 == 0
            for k, active in (
                ("integer", True),
                ("letter", letter),
                ("both_divisible_by_four", four),
            ):
                if active:
                    tables[k].setdefault(z, []).append(t)
            partition_rows.append(
                dict(
                    grid=label,
                    line=j,
                    base=z,
                    a=a,
                    b=b,
                    letter_pair=int(letter),
                    letter_a=LETTERS.get(a, ""),
                    letter_b=LETTERS.get(b, ""),
                    both_divisible_by_four=int(four),
                    product=t,
                    occurrences=counts[t],
                    adjacent=int(t in pair),
                    three_rows=int(t in tri),
                )
            )
    for kind, tab in tables.items():
        answers = {}
        for condition, allowed in [
            ("observed_three", tri),
            ("observed_two", pair),
            ("published_targets", set(TARGETS)),
            ("anywhere", set(counts)),
            ("no_table_filter", {x for seq in tab.values() for x in seq}),
        ]:
            cs = Counter()
            for four in combinations(sorted(base), 4):
                ap = len({b - a for a, b in zip(four, four[1:])}) == 1
                outer = four == QUARTET
                # The unrestricted case can have millions of choices. Only the specified four need the count.
                if condition == "no_table_filter" and not outer:
                    continue
                # For "anywhere" record the quartet and the APs, not millions of rows.
                if condition == "anywhere" and not (ap or outer):
                    continue
                matches = covers(four, tab, allowed)
                cs.update(
                    subsets_examined=1,
                    progressions_examined=int(ap),
                    subsets_matching=int(bool(matches)),
                    progressions_matching=int(ap and bool(matches)),
                    assignments=len(matches),
                )
                if outer:
                    cs.update(
                        quartet_assignments=len(matches),
                        quartet_distinct_sets=len({tuple(sorted(v)) for v in matches}),
                    )
                if condition in ("observed_three", "observed_two", "published_targets"):
                    if matches or ap or outer:
                        subsets.append(
                            dict(
                                grid=label,
                                factors=kind,
                                condition=condition,
                                bases=packed(four),
                                arithmetic_progression=int(ap),
                                ways=len(matches),
                                distinct_sets=len({tuple(sorted(v)) for v in matches}),
                            )
                        )
                    for m in matches:
                        solutions.append(
                            dict(
                                grid=label,
                                factors=kind,
                                condition=condition,
                                bases=packed(four),
                                arithmetic_progression=int(ap),
                                products_in_base_order=packed(m),
                            )
                        )
            answers[condition] = dict(cs)
        report[kind] = answers
    return report


def masked(label, grid, bases, rows):
    masked = {k: v for k, v in grid.items() if k != (9, 5)}
    r8 = {masked[8, c] for c in COLS}
    r10 = {masked[10, c] for c in COLS}
    cross = sorted(r8 & r10)
    assert not spans(masked, 3)[8]
    # Available local places when only a total is supplied. Either replace one entry or fill the hole.
    for total in sorted(set(cross) | {8 * 40}):
        for c in COLS:
            default = 9 * bases[c - 1]
            rows.append(
                dict(
                    grid=label,
                    total=total,
                    line=c,
                    ideal=default,
                    shift=total - default,
                    reaches_outer_rows=int(total in cross),
                    is_masked_line=int(c == 5),
                    unmasked_value=masked.get((9, c), ""),
                )
            )
    diffs = Counter(masked[r, 5] - r * bases[4] for r in ROWS if (r, 5) in masked)
    earlier = Counter(masked[r, 5] - r * bases[4] for r in range(1, 9))
    modes = sorted(n for n, freq in diffs.items() if freq == max(diffs.values()))
    product_positions = [f"{r}.{c}" for (r, c), n in sorted(masked.items()) if n == 320]
    return dict(
        regular=9 * bases[4],
        outer_cross=cross,
        other_320=product_positions,
        shifts_line_five=sorted(diffs.items()),
        earlier_shifts_line_five=sorted(earlier.items()),
        mode_predictions=[9 * bases[4] + n for n in modes],
        masked_answer=grid[9, 5],
    )


def compute(out):
    variants, partitions, solutions, subsets, locations = {}, [], [], [], []
    pairs = [
        dict(
            a=a,
            b=b,
            letter_a=LETTERS[a],
            letter_b=LETTERS[b],
            total=a + b,
            product=a * b,
        )
        for a, b in combinations_with_replacement(LETTERS, 2)
    ]
    write(out, "letter-pairs.csv", pairs)
    for label, grid, bases in sources():
        variants[label] = summarize(label, grid, bases, partitions, solutions, subsets)
        variants[label]["mask"] = masked(label, grid, bases, locations)
    write(out, "partitions.csv", partitions)
    write(out, "solutions.csv", solutions)
    write(out, "subsets.csv", subsets)
    write(out, "placements.csv", locations)
    (out / "pairs.json").write_text(
        json.dumps(variants, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
    return variants


def check():
    with TemporaryDirectory() as d:
        out = Path(d)
        results = compute(out)
        for f in out.iterdir():
            assert (HERE / f.name).read_bytes() == f.read_bytes(), f.name
        for k in ("printed", "names"):
            data = results[k]
            assert data["triple_totals"] == list(TARGETS)
            assert data["mask"]["outer_cross"] == [320]
            assert data["mask"]["mode_predictions"] == [320]
            assert data["integer"]["observed_three"]["subsets_examined"] == 330
            assert data["integer"]["observed_three"]["subsets_matching"] == 3
            assert data["integer"]["observed_three"]["progressions_matching"] == 1
            assert data["letter"]["observed_three"]["assignments"] == 0
            assert data["integer"]["observed_three"]["quartet_assignments"] == 1
        assert results["products_32"]["mask"]["outer_cross"] == [320, 480]
        assert results["products_33"]["mask"]["outer_cross"] == [480]
        assert (
            results["printed_with_base_33"]["integer"]["observed_three"]["assignments"]
            == 0
        )
        print(
            "Verified 406 letter pairs, all partitions, subsets, runs, and the masked location in five comparisons."
        )


if __name__ == "__main__":
    if sys.argv[1:] == ["--write"]:
        compute(HERE)
    check()
