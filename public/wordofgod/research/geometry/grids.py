"""Score the first squares of Arabic source passages against interior word starts.

Usage: python3 grids.py AQDAS.xhtml BAB_EXCERPTS_ORIGINAL.html
"""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import accumulate
import json
from pathlib import Path
import random
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from aqdas.original import SOURCE as AQDAS_URL, VALUES, holm, paragraphs, words
from bab.test_bab import as_text, sections

BAB_URL = "https://www.bahai.org/fa/library/authoritative-texts/the-bab/selections-writings-bab/3"
TERMS = ("باب", "بهاء", "واحد")
ENDPOINTS = ("equal_diagonal_sums", "border_divisible_by_19", "target_occurrences")
SEED = 190519
TRIALS = 9999


def make_paths(n):
    # Column 0 is physically at the right. The first row is read right to left.
    top, bottom, right, left = 0, n - 1, 0, n - 1
    spiral = []
    while top <= bottom and right <= left:
        spiral.extend(top*n+c for c in range(right, left+1))
        top += 1
        spiral.extend(r*n+left for r in range(top, bottom+1))
        left -= 1
        if top <= bottom:
            spiral.extend(bottom*n+c for c in range(left, right-1, -1))
            bottom -= 1
        if right <= left:
            spiral.extend(r*n+right for r in range(bottom, top-1, -1))
            right += 1
    diagonals = [[r*n+r for r in range(n)], [r*n+n-1-r for r in range(n)]]
    perimeter = spiral[:4*(n-1)]
    paths = dict(zip(("diagonal_from_right", "diagonal_from_left"), diagonals))
    paths.update(perimeter=perimeter, spiral=spiral)
    assert sorted(spiral) == list(range(n*n))
    assert len(set(perimeter)) == 4*(n-1)
    return paths


class Grid:
    def __init__(self, n):
        self.n = n
        paths = make_paths(n)
        self.diagonals = paths["diagonal_from_right"], paths["diagonal_from_left"]
        self.perimeter = paths["perimeter"]
        self.lines = [list(range(i*n, (i+1)*n)) for i in range(n)]
        self.lines += [list(range(c, n*n, n)) for c in range(n)]
        self.traversals = {}
        for size in sorted({len(term) for term in TERMS}):
            unique = {}
            for name, path in paths.items():
                for i in range(len(path)-size+1):
                    cells = tuple(path[i:i+size])
                    if any(abs(a-b) > 1 for a, b in zip(cells, cells[1:])):
                        unique.setdefault(cells, name)
            self.traversals[size] = unique

    def hits(self, square):
        found = []
        for term in TERMS:
            for cells, path in self.traversals[len(term)].items():
                if square[cells[0]] != term[0]:
                    continue
                if all(square[i] == c for i, c in zip(cells[1:], term[1:])):
                    found.append((term, path, cells))
        return found

    def score(self, square):
        values = [VALUES[ch] for ch in square]
        sums = [sum(values[i] for i in d) for d in self.diagonals]
        equal = sums[0] == sums[1]
        border = sum(values[i] for i in self.perimeter)
        hits = self.hits(square)
        magic = equal and all(sum(values[i] for i in line) == sums[0] for line in self.lines)
        return (int(equal), int(border % 19 == 0), len(hits)), magic, hits


def controls():
    # Lo Shu: every line sums to 15, using the Arabic letter of value 1..9.
    grid = Grid(3)
    if not grid.score("حاوجهزدطب")[1]:
        raise ValueError("Failed known 3-by-3 magic square")
    if grid.score("احوجهزدطب")[1]:
        raise ValueError("A broken magic square passed")
    grid = Grid(5)
    letters = ["ه"] * 25
    for i, ch in zip((3, 4, 9), "باب"):
        letters[i] = ch
    if [item[2] for item in grid.hits(letters)] != [(3, 4, 9)]:
        raise ValueError("Overlapping perimeter/spiral corner hit was not counted exactly once")
    if grid.hits("باب" + "ه"*22):
        raise ValueError("An ordinary consecutive prose substring was counted")
    # All sixteen border cells have value 1 except one corner of value 4.
    border_example = ["ا"] * 25
    border_example[0] = "د"
    border_example[12] = "غ"
    if not grid.score(border_example)[0][1]:
        raise ValueError("A 19-valued border with a large interior letter failed")
    border_example[0] = "ج"
    if grid.score(border_example)[0][1]:
        raise ValueError("An 18-valued border passed")


def compare(source, units, n, rng):
    grid = Grid(n)
    observed = [0] * len(ENDPOINTS)
    choices = []
    magic_units = []
    path_hits = []
    for unit, tokens in enumerate(units, 1):
        letters = "".join(tokens)
        end = len(letters) - n*n
        if end < 0:
            continue
        starts = [i for i in accumulate(map(len, tokens), initial=0) if i <= end]
        unit_choices = []
        for i in starts:
            counts, magic, hits = grid.score(letters[i:i+n*n])
            unit_choices.append(counts)
            if i == 0:
                observed = [x+y for x, y in zip(observed, counts)]
                if magic:
                    magic_units.append(unit)
                for term, name, cells in hits:
                    path_hits.append(dict(unit=unit, term=term, path=name, cells_1based=[c+1 for c in cells]))
        choices.append(unit_choices)
    if not choices:
        raise ValueError(f"No passages long enough in {source} for {n} by {n}")
    expected = [sum(sum(x[i] for x in opts)/len(opts) for opts in choices) for i in range(3)]
    draws = [[] for _ in ENDPOINTS]
    for _ in range(TRIALS):
        equal, border, targets = 0, 0, 0
        for opts in choices:
            e, b, t = rng.choice(opts)
            equal += e
            border += b
            targets += t
        for score, samples in zip((equal, border, targets), draws):
            samples.append(score)
    tests = []
    for i, name in enumerate(ENDPOINTS):
        samples = sorted(draws[i])
        tests.append(dict(endpoint=name, observed=observed[i], null_mean=expected[i],
                          null_central_95=[samples[int((TRIALS-1)*q)] for q in (.025, .975)],
                          p_upper=(1+sum(s >= observed[i] for s in samples))/(1+TRIALS)))
    return dict(source=source, size=n, eligible=len(choices), movable=sum(len(opts)>1 for opts in choices),
                candidate_starts=sum(map(len, choices)), magic_units=magic_units, tests=tests,
                target_breakdown=dict(Counter(h["term"] for h in path_hits)), target_hits=path_hits)


def bab_units(path):
    # A block is one published excerpt; consecutive paragraphs within it share a grid.
    blocks = sections(path)
    result = []
    for block in blocks:
        pars = re.findall(r"<p\b[^>]*>(.*?)</p>", block, re.S)
        pars = [re.sub(r"<sup\b[^>]*>.*?</sup>", "", p, flags=re.S) for p in pars]
        result.append(" ".join(as_text(p) for p in pars))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("aqdas_xhtml", type=Path)
    parser.add_argument("bab_html", type=Path)
    args = parser.parse_args()
    controls()
    texts = {"Aqdas": paragraphs(args.aqdas_xhtml), "Bab": bab_units(args.bab_html)}
    rng = random.Random(SEED)
    results = []
    for source, passages in texts.items():
        units = [words(p) for p in passages]
        for n in (5, 9, 19):
            results.append(compare(source, units, n, rng))
    tests = [test for row in results for test in row["tests"]]
    for test, adjusted in zip(tests, holm([t["p_upper"] for t in tests])):
        test["p_holm"] = adjusted
    output = dict(replicates=TRIALS, seed=SEED, sources={}, results=results)
    for name, path, url in [("Aqdas", args.aqdas_xhtml, AQDAS_URL), ("Bab", args.bab_html, BAB_URL)]:
        output["sources"][name] = dict(url=url, sha256=sha256(path.read_bytes()).hexdigest(),
                                       units=len(texts[name]))
    out = Path(__file__).with_name("grids.json")
    out.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n")
    for row in results:
        print(row["source"], row["size"], row["eligible"], row["movable"], "magic:", row["magic_units"])
        for t in row["tests"]:
            print(f"  {t['endpoint']}: {t['observed']}, null {t['null_mean']:.2f}, "
                  f"p={t['p_upper']:.4f}, Holm={t['p_holm']:.4f}")


if __name__ == "__main__":
    main()
