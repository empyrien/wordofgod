"""Count actual row starts, then compare uniform shifts without using the names."""

import sys
from collections import Counter
from pathlib import Path
from equal import HERE, annotate, grids, save, write
from runs import CHANGES, grid_at

FOUR = (1, 2, 4, 8)
FIVE = FOUR + (16,)


def starts(board):
    """Row numbers starting a chain of at least three rows. Keep distinct totals."""
    return {
        i + 1: sorted(v)
        for i in range(len(board) - 2)
        if (v := board[i] & board[i + 1] & board[i + 2])
    }


def rows(grid):
    return [{grid[i, j][0] for j in range(1, 12)} - {None} for i in range(1, 20)]


def shift(seeds, changes):
    board = [set() for _ in range(19)]
    for j, v in enumerate(seeds, 1):
        start, delta = changes.get(j, (20, 0))
        for i in range(1, 20):
            board[i - 1].add(i * v + (delta if i >= start else 0))
    return board


def stats(seeds, base, specs):
    count = Counter()
    qualifying = []
    counts = Counter()
    for label, changes in specs:
        ss = starts(shift(seeds, changes))
        key = tuple(sorted(ss))
        counts[key] += 1
        found = {(i, n) for i, vs in ss.items() for n in vs}
        count["trials"] += 1
        count["extra_value_or_start"] += int(bool(found - base))
        count["any_new_start"] += int(bool(set(ss) - {1, 2, 4}))
        count["at_8"] += int(8 in ss)
        count["at_16"] += int(16 in ss)
        count["exact_four"] += int(key == FOUR)
        count["exact_five"] += int(key == FIVE)
        count["include_four"] += int(set(FOUR) <= set(ss))
        count["include_five"] += int(set(FIVE) <= set(ss))
        if set(FOUR) <= set(ss) or 16 in ss:
            qualifying.append(
                dict(
                    changes=label,
                    starts=" ".join(map(str, key)),
                    totals=" ".join(
                        f"{i}=" + "+".join(map(str, v)) for i, v in ss.items()
                    ),
                )
            )
    assert sum(counts.values()) == count["trials"]
    return count, qualifying, counts


def joint():
    for a in range(-36, 37):
        for b in range(-60, 61):
            yield f"5.6/{a} 7.7/{b}", {5: (6, a), 7: (7, b)}


def single(seeds, windows, cols=None, include_zero=False):
    for j in cols or range(1, len(seeds) + 1):
        for i in windows:
            for delta in range(-seeds[j - 1], seeds[j - 1] + 1):
                if delta or include_zero:
                    yield f"{j}.{i}/{delta}", {j: (i, delta)}


def compute(base, out):
    cells = annotate(base)[0]
    tables = grids(cells)
    plain = tables["ideal_first_words"]
    seeds = [plain[1, j][0] for j in range(1, 12)]
    assert rows(plain) == shift(seeds, {})
    assert shift(seeds, {5: (6, -4), 7: (7, 20)}) == rows(
        grid_at(plain, [(j, i, d) for j, i, _, d in CHANGES])
    )
    initial = {(i, n) for i, ns in starts(rows(plain)).items() for n in ns}
    totals = {}
    settings = []
    patterns = []
    for tag, specs in [
        ("known_column_five", single(seeds, [6], [5], True)),
        ("known_column_seven", single(seeds, [7], [7], True)),
        ("joint", joint()),
        ("row_six", single(seeds, [6])),
        ("all_onsets", single(seeds, range(2, 20))),
    ]:
        stats_, params, counts = stats(seeds, initial, specs)
        totals[tag] = stats_
        for row in params:
            settings.append(dict(panel=tag, **row))
        for k, v in sorted(counts.items()):
            patterns.append(dict(panel=tag, starts=" ".join(map(str, k)), settings=v))
    observations = {k: starts(rows(g)) for k, g in tables.items()}
    for k in ("pi_reverse", "interleaved"):
        g = tables[k]
        observations[k + "_words_only"] = starts(
            rows({key: (s, None) for key, (n, s) in g.items()})
        )
    # Retain the PI spellings of each numeral in a three-row run.
    word_rows = []
    for start, nums in observations["pi_reverse"].items():
        for n in nums:
            for i in range(start, start + 3):
                for x in cells:
                    if x["figure"] == i and x["reverse"] == n:
                        word_rows.append(
                            dict(
                                start=start,
                                number=n,
                                figure=i,
                                column=x["column"],
                                word=x["word"],
                                value=x["letter_sum"],
                            )
                        )
    write(out, "doubling-cells.csv", word_rows)
    write(out, "settings.csv", settings)
    write(out, "start-sets.csv", patterns)
    data = dict(grids=observations, counts=totals)
    save(out / "doubling.json", data)
    return data


if __name__ == "__main__":
    print(compute(Path(sys.argv[1]), HERE))
