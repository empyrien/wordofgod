"""Adjacent equalities with a shifted column and an independent word-value check."""

from collections import defaultdict
from itertools import groupby, product
from pathlib import Path
import sys
from equal import annotate, grids, write, save, HERE

CHANGES = [(5, 6, 36, -4), (7, 7, 60, 20)]


def grid_at(base, offsets):
    return {
        (i, j): (n + sum(amt for col, row, amt in offsets if j == col and i >= row), s)
        for (i, j), (n, s) in base.items()
    }


def repeats(grid, only_words=False):
    occurs = defaultdict(list)
    for (i, j), (n, s) in grid.items():
        if n is not None and (not only_words or n == s):
            occurs[n].append((i, j))
    for n, cells in sorted(occurs.items()):
        byrow = defaultdict(list)
        for i, j in sorted(cells):
            byrow[i].append(j)
        for _, chunk in groupby(enumerate(sorted(byrow)), lambda p: p[1] - p[0]):
            rows = [i for index, i in chunk]
            if len(rows) > 1:
                yield n, rows, byrow


def consecutive(grid, width, only_words=False):
    result = set()
    for n, rows, byrow in repeats(grid, only_words):
        for i in range(len(rows) - width + 1):
            r = rows[i : i + width]
            for cols in product(*(byrow[t] for t in r)):
                result.add((r[0], n, cols))
    return result


def stats(g, original):
    two = consecutive(g, 2)
    three = consecutive(g, 3)
    checked = consecutive(g, 2, True)
    return dict(
        boundaries=len({i for i, n, c in two}),
        adjacent_pairs=len(two),
        triples=len(three),
        new_triples=len(three - original),
        word_boundaries=len({i for i, n, c in checked}),
        word_pairs=len(checked),
        word_triples=len(consecutive(g, 3, True)),
        triple_details=" ".join(
            f"{i}/{n}/" + ".".join(map(str, c)) for i, n, c in sorted(three)
        ),
    )


def compute(base, out):
    cells = annotate(base)[0]
    tables = grids(cells)
    plain = tables["ideal_first_words"]
    fixed = grid_at(plain, [(j, i, d) for j, i, _, d in CHANGES])
    tables["known_offsets"] = fixed
    baseline = consecutive(plain, 3)
    info = {}
    changes = []
    spans = []
    for name, g in tables.items():
        info[name] = stats(g, baseline)
        for mode in [False, True]:
            for n, rows, byrow in repeats(g, mode):
                paths = " | ".join(
                    f"{i}." + ("/".join(map(str, byrow[i]))) for i in rows
                )
                spans.append(
                    dict(
                        version=name,
                        require_sum=int(mode),
                        number=n,
                        first=rows[0],
                        last=rows[-1],
                        length=len(rows),
                        path=paths,
                    )
                )
    for col, first, limit, known in CHANGES:
        results = []
        for diff in range(-limit, limit + 1):
            g = grid_at(plain, [(col, first, diff)])
            s = stats(g, baseline)
            results.append(s)
            changes.append(dict(column=col, first=first, offset=diff, **s))
        target = results[limit + known]
        info[str(col)] = {
            "at": target,
            "tested": len(results),
            "as_good_or_better": {
                key: sum(v[key] >= target[key] for v in results)
                for key in target
                if key != "triple_details"
            },
        }
    write(out, "spans.csv", spans)
    write(out, "offsets.csv", changes)
    save(out / "offsets.json", info)
    return info


if __name__ == "__main__":
    print(compute(Path(sys.argv[1]), HERE))
