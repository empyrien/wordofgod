"""Compare the two readers' line edges with the typed lines of INBA 3 and 29.

Usage: python3 check_lines.py SOURCES
"""

import csv
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
from run import VOLUMES, letter, pages_of
from streams import words_of

VOLUME = {"a": "INBA 3", "b": "INBA 29"}


def align(typed, read):
    """Pair typed and written lines in order, as many pairs with equal edges as possible."""
    def score(i, j):
        return sum(a is not None and a == b for a, b in zip(typed[i], read[j]))
    n, m = len(typed), len(read)
    best = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            best[i][j] = max(best[i + 1][j + 1] + score(i, j) + .01, best[i + 1][j], best[i][j + 1])
    out, i, j = {}, 0, 0
    while i < n and j < m:
        if best[i][j] == best[i + 1][j + 1] + score(i, j) + .01:
            out[i] = j
            i, j = i + 1, j + 1
        elif best[i][j] == best[i + 1][j]:
            i += 1
        else:
            j += 1
    return out


def main():
    sources = Path(sys.argv[1])
    typed = {v: dict(pages_of(sources / VOLUMES[v])) for v in VOLUME.values()}
    readers = []
    for k in (1, 2):
        rows = {}
        for r in csv.DictReader(open(HERE / f"reader-{k}.csv", encoding="utf-8-sig")):
            first, last = words_of(r["first"]), words_of(r["last"])
            rows.setdefault(r["page"], []).append((first[0][0] if first else None, last[-1][-1] if last else None))
        readers.append(rows)
    result, misses = [], []
    for page in readers[0]:
        lines = typed[VOLUME[page[0]]][int(page[1:])]
        edges = [(letter(x, "LF", False), letter(x, "LL", False)) for x in lines]
        maps = [align(edges, r[page]) for r in readers]
        row = dict(page=f"{VOLUME[page[0]]} p. {page[1:]}", typed_lines=len(lines), read_1=len(readers[0][page]), read_2=len(readers[1][page]))
        for side, name in ((0, "first"), (1, "last")):
            ok = [[i in m and r[page][m[i]][side] == e[side] for i, e in enumerate(edges)] for m, r in zip(maps, readers)]
            row[f"{name}_both"] = sum(a and b for a, b in zip(*ok))
            row[f"{name}_either"] = sum(a or b for a, b in zip(*ok))
            misses += [(row["page"], i + 1, name) for i, (a, b) in enumerate(zip(*ok)) if not (a or b)]
        result.append(row)
        print(row)
    total = {k: sum(r[k] for r in result) for k in result[0] if k != "page"}
    print(total)
    print(misses)
    (HERE / "line-check.json").write_text(json.dumps(dict(pages=result, total=total, neither_reader=misses), indent=1) + "\n")


if __name__ == "__main__":
    main()
