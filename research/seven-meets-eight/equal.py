"""Compare the two writing directions and count all equal cells, including ties."""

from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import csv
import json
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "third-word"))
from passages import c as common, value, save  # noqa: E402


def write(out, filename, records):
    with (out / filename).open("w", encoding="utf8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(records[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(records)


def parse(base):
    _, _, raw = next(common.inv.records(base, "BB00005"))
    lines = common.inv.paragraphs(raw)[1508:1527]
    assert len(lines) == 19
    for i, line in enumerate(lines, 1):
        words = re.split(r"(?:\d+\s*)+", line)
        digits = [[int(n) for n in g.split()] for g in re.findall(r"(?:\d+\s*)+", line)]
        first = common.inv.normalize(words[0]).split()[2:]
        if i > 10:
            assert first.pop() == "والعشر"
        last = common.inv.normalize(words[1]).split()
        if i == 1:
            first = [s.removeprefix("يا") for s in first if s != "يا"]
            last = [s.removeprefix("يا") for s in last]
        if i == 19:
            assert last[-2] == "هو"
            last[-2:] = ["".join(last[-2:])]
        if i == 10:
            assert not last and len(digits) == 1
            digits.append([None] * 6)
            last = [None] * 6
        assert len(first) == len(digits[0]) == 5 and len(last) == len(digits[1]) == 6
        yield i, first + last, digits


def annotate(base):
    cells = []
    summary = defaultdict(Counter)
    group = []
    for i, forms, digits in parse(base):
        for b, d in enumerate(digits):
            block = "lower" if b else "upper"
            tmp = Counter()
            for j, (n, r) in enumerate(zip(d, reversed(d)), 6 if b else 1):
                word = forms[j - 1]
                total = value(word) if word else None
                row = dict(
                    figure=i,
                    column=j,
                    block=block,
                    word=word,
                    letter_sum=total,
                    direct=n,
                    reverse=r,
                    direct_match=int(n is not None and total == n),
                    reverse_match=int(r is not None and total == r),
                )
                tmp.update(
                    direct=row["direct_match"],
                    reverse=row["reverse_match"],
                    present=int(n is not None),
                    expected=1,
                )
                cells.append(row)
            group.append(dict(figure=i, block=block, **tmp))
            summary[block].update(tmp)
    assert len(cells) == 209
    return cells, group, summary


def published():
    old = HERE.parent / "abjad-weights"
    data = json.loads((old / "name-results.json").read_text())
    nums = json.loads((old / "table.json").read_text())
    assert data["source_sha256"] == nums["source_sha256"]
    rows = data["cells"]
    assert len(rows) == 209
    for x in rows:
        assert x["printed"] == nums["rows"][x["row"] - 1][x["column"] - 1]
        assert x["exact_match"] == (x["prediction"] == x["printed"])
    return {(x["row"], x["column"]): (x["printed"], x["prediction"]) for x in rows}


def grids(cells):
    old = published()
    pi = {(x["figure"], x["column"]): x["letter_sum"] for x in cells}
    grids = {"interleaved": old}
    for direction in ["direct", "reverse"]:
        grids["pi_" + direction] = {
            (x["figure"], x["column"]): (x[direction], x["letter_sum"]) for x in cells
        }
    # One declared diagnostic for the changed label boundary. Not a primary score.
    grids["pi_mixed"] = {
        (x["figure"], x["column"]): (
            x["direct" if x["block"] == "upper" and x["figure"] > 10 else "reverse"],
            x["letter_sum"],
        )
        for x in cells
    }
    for name, source, mode in [
        ("ideal_printed", old, 0),
        ("ideal_first_words", old, 1),
        ("ideal_pi", grids["pi_reverse"], 0),
    ]:
        grids[name] = {
            (i, j): (source[1, j][mode] * i, source[i, j][1]) for i, j in sorted(pi)
        }
    return grids


def equalities(label, grid):
    rows = defaultdict(list)
    for (i, j), (n, s) in grid.items():
        if n is not None:
            rows[n].append((i, j, s))
    for n, coords in sorted(rows.items()):
        for (a, b, x), (c, d, y) in combinations(sorted(coords), 2):
            if a != c:
                yield dict(
                    version=label,
                    number=n,
                    first_row=a,
                    first_col=b,
                    first_sum=x,
                    second_row=c,
                    second_col=d,
                    second_sum=y,
                    adjacent=int(a + 1 == c),
                    both_sums=int(x == n and y == n),
                )


def compute(base, out):
    cells, group, summary = annotate(base)
    write(out, "blocks.csv", group)
    write(out, "cells.csv", cells)
    pairs = []
    byrow = []
    scores = {}
    for name, grid in grids(cells).items():
        edges = list(equalities(name, grid))
        pairs.extend(edges)
        reps = defaultdict(list)
        for e in edges:
            reps[e["first_row"], e["second_row"]].append(e)
        for i in range(1, 19):
            values = reps.get((i, i + 1), [])
            totals = sorted(set(e["number"] for e in values))
            agreed = sorted(set(e["number"] for e in values if e["both_sums"]))
            byrow.append(
                dict(
                    version=name,
                    start=i,
                    cell_pairs=len(values),
                    different_totals=len(totals),
                    totals=" ".join(map(str, totals)),
                    agreed=" ".join(map(str, agreed)),
                )
            )
        scores[name] = dict(
            seeds=[grid[1, j][0] for j in range(1, 12)],
            matches=sum(n == s and n is not None for n, s in grid.values()),
            pairs=len(edges),
            distinct_row_pairs=len(reps),
            both=sum(e["both_sums"] for e in edges),
            adjacent=sum(e["adjacent"] for e in edges),
            adjacent_row_pairs=sum(b == a + 1 for a, b in reps),
            both_adjacent=sum(e["both_sums"] * e["adjacent"] for e in edges),
            both_adjacent_row_pairs=len(
                {e["first_row"] for e in edges if e["adjacent"] and e["both_sums"]}
            ),
            target=[(a, b) for (a, b), (n, s) in grid.items() if n == 224],
        )
    write(out, "cross-row.csv", pairs)
    write(out, "adjacent.csv", byrow)
    data = dict(directions=summary, scores=scores)
    save(out / "counts.json", data)
    return data


if __name__ == "__main__":
    print(compute(Path(sys.argv[1]), HERE))
