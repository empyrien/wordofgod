"""Describe what was predicted, what balances and how fragile that balance is."""
import argparse
from collections import Counter
import csv
from itertools import combinations, permutations, product
import json
from math import comb, isclose
from pathlib import Path

from geometry import ORDER, area, polygons
from score import MAP

HERE = Path(__file__).resolve().parent
VALUES = dict(zip("ابجدهوزحطيكلمنسعفصقرشتثخذضظغ",
                  (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 30, 40, 50, 60, 70,
                   80, 90, 100, 200, 300, 400, 500, 600, 700, 800, 900, 1000)))
VALUES["ة"] = 5  # same as the original project table
IDS = ("I", "II", "III", "IV", "V", "VI")
TARGET = (52, 92, 52)  # noticed, not predicted


def abjad(word):
    return sum(VALUES[c] for c in word)


def three(six):
    a, b, c, d, e, f = six
    return d + f, a + b, c + e


def pairing(pool):
    if not pool:
        yield ()
    else:
        for j in range(1, len(pool)):
            for tail in pairing(pool[1:j] + pool[j + 1:]):
                yield ((pool[0], pool[j]), *tail)


def totals():
    counts, nouns, types = (Counter() for _ in range(3))
    with (HERE / "verses.csv").open(encoding="utf8", newline="") as f:
        for r in csv.DictReader(f):
            sector = r["sector"]
            if ORDER[IDS.index(sector)] != r["position"]:
                raise ValueError("Different order")
            n = int(r["multiplicity"])
            types[sector] += 1
            counts[sector] += n
            occurrences = {1: 2, 6: 3, 7: 2}.get(int(r["number"]), 1) if sector == "I" else 1
            nouns[sector] += n * occurrences
    return tuple(tuple(c[i] for i in IDS) for c in (counts, nouns, types))


def shapes(six):
    a, b, c, d, e, f = six
    result = []
    for right, left in [(c, d), (d, c)]:
        for fr, fl in [(e, f), (f, e)]:
            result.append(three((a, b, right, left, fr, fl)))
    return result


def allocated(n, p, radius=None):
    weights = {k: comb(n, k) * p ** k * (1 - p) ** (n - k)
               for k in range(n + 1) if radius is None or abs(k - n / 2) <= radius}
    total = sum(weights.values())
    return {k: w / total for k, w in weights.items()}


def split(arm_total, foot_total, arm_left, foot_left, radius=None):
    arms = allocated(arm_total, arm_left, radius)
    feet = allocated(foot_total, foot_left, radius)
    sums = Counter()
    for (a, u), (f, v) in product(arms.items(), feet.items()):
        sums[a + f] += u * v
    if not isclose(sum(sums.values()), 1.0):
        raise ValueError("Not normalized")
    return round(sums[(arm_total + foot_total) / 2], 9)


def report():
    six, nouns, types = totals()
    a, b, c, d, e, f = six
    observed = three(six)
    pairs = list(pairing(tuple(range(6))))
    paired = [
        {"pairs": [[IDS[u], IDS[v]] for u, v in grouping],
         "sums": [six[u] + six[v] for u, v in grouping]}
        for grouping in pairs
    ]
    explored = Counter(three(s) for s in permutations(six))
    arms, feet = c + d, e + f
    areas = [area(polygons()[s]) for s in ORDER]
    side = areas[3] / (areas[2] + areas[3]), areas[5] / (areas[4] + areas[5])
    p = split(arms, feet, 0.5, 0.5)
    n = arms + feet
    assert isclose(p, comb(n, n // 2) / 2 ** n, abs_tol=1e-9)
    deletions = []
    for key in ORDER:
        name = MAP[key]
        for j, ch in enumerate(name):
            short = name[:j] + name[j + 1:]
            pair = abjad(short), abjad(name), abjad(short)
            deletions.append(dict(name=name, position=j + 1, removed=ch, remaining=short,
                                  target=list(pair), observed=observed == pair,
                                  among_720=explored[pair]))
    shifts, moves = [], []
    for i, sector in enumerate(IDS):
        for v in (-1, 1):
            x = list(six)
            x[i] += v
            shifts.append(dict(sector=sector, change=v, sums=list(three(x))))
        for j, destination in enumerate(IDS):
            if i == j:
                continue
            x = list(six)
            x[i] -= 1
            x[j] += 1
            moves.append(dict(origin=sector, destination=destination, sums=list(three(x)),
                              balance=three(x) == TARGET))
    table = []
    for i, (key, marks) in enumerate(zip(ORDER, [2, 3, 3, 3, 4, 4])):
        table.append(dict(region=IDS[i], location=key, name=MAP[key], marks=marks,
                          predicted=6 * marks, types=types[i], occurrences=six[i],
                          difference=six[i] - 6 * marks, earth=nouns[i], sky=nouns[i],
                          area=round(areas[i], 3), proportional=round(sum(six) * areas[i] / sum(areas), 4)))
    assert len(paired) == 15 and sum(explored.values()) == 720
    assert len(shifts) == 12 and len(moves) == 30
    return dict(
        predictions=dict(proposed=6 * 19, seen=sum(six), differences={str(k): sum(six) - k
                         for k in [19, 95, 100, 114]}, matches=sum(t["difference"] == 0 for t in table)),
        chambers=table, vertical=observed, crossed=(d + e, a + b, c + f),
        labels=dict((key, abjad(MAP[key])) for key in ORDER),
        names_after_deletion=deletions, pairings=paired,
        occurrences_in_15=sum(sorted(r["sums"]) == sorted(TARGET) for r in paired),
        permutations_named=explored[TARGET], equal_sides=sum(value for (left, _, right), value
                                                               in explored.items() if left == right),
        possible_fixed_pairs=shapes(six),
        left_share_by_area=[round(s, 9) for s in side],
        tie_references=dict(equal=p, by_area=split(arms, feet, *side),
                            balanced_equal=split(arms, feet, 0.5, 0.5, radius=2),
                            balanced_area=split(arms, feet, *side, radius=2)),
        shifts=shifts, reassignments=moves, surviving_moves=sum(r["balance"] for r in moves),
        surviving_shifts=sum(r["sums"] == list(TARGET) for r in shifts),
        surviving_swaps=sum(three(tuple(six[j] if k == i else six[i] if k == j else six[k]
                                        for k in range(6))) == TARGET for i, j in combinations(range(6), 2))
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    data = json.dumps(report(), indent=2, ensure_ascii=False) + "\n"
    if args.check:
        if data != (HERE / "balance.json").read_text(encoding="utf-8"):
            raise SystemExit("Different balance table")
        print("Reproduced printed-count arithmetic and sensitivity checks.")
    else:
        print(data, end="")


if __name__ == "__main__":
    main()
