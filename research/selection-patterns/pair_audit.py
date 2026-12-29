"""Read-only audit of how many matches follow from the observed adjacent pairs."""

from collections import Counter, defaultdict
import csv
from functools import cache
from itertools import combinations, groupby
from math import comb, fsum
from pathlib import Path
from fractions import Fraction
import argparse

from blind import results
from conditional import combination
from edits import pairs
from patterns import LABELS, batches, codes, paragraphs, words
from sample_texts import table

ROOT = Path(__file__).resolve().parent


@cache
def miss(n, a, b):
    """P(no intersection) using the shorter side as the draw size."""
    assert 0 <= a <= b <= n and a + b <= n
    return Fraction(comb(n - b, a), comb(n, a))


def tiny():
    for n in range(1, 10):
        for a in range(n + 1):
            for b in range(a, n + 1):
                # Fix b specific positions and enumerate every choice of a positions.
                hits = sum(any(i < b for i in c) for c in combinations(range(n), a))
                assert (hits == comb(n, a)) == (a + b > n)
                if a + b <= n:
                    assert 1 - miss(n, a, b) == Fraction(hits, comb(n, a))


def compute(raw, options):
    wanted = defaultdict(lambda: defaultdict(set))
    for x, m, y in options:
        wanted[m][x].add(y)
    actual = Counter()
    terms = defaultdict(lambda: Fraction(1))
    guaranteed = defaultdict(list)
    windows = 0
    for pin, chunk in groupby(paragraphs(raw, words(raw)), key=lambda r: r[0]):
        centers = defaultdict(list)
        for _, _, j, _, keys, seq in chunk:
            for i in range(1, len(seq) - 1):
                windows += 1
                m = seq[i]
                if m not in wanted:
                    continue
                k = (seq[i - 1], m, seq[i + 1])
                if k in options:
                    actual[k] += 1
                centers[keys[i]].append((seq[i - 1], m, seq[i + 1], j, i))
        for entries in centers.values():
            n = len(entries)
            m = entries[0][1]
            left = Counter(z[0] for z in entries)
            right = Counter(z[2] for z in entries)
            for x in wanted[m].keys() & left.keys():
                for y in wanted[m][x] & right.keys():
                    key = (x, m, y)
                    a, b = left[x], right[y]
                    if a + b > n:
                        par, first = next((j, i) for u, _, v, j, i in entries if u == x and v == y)
                        guaranteed[key].append((n, a, b, pin, par, first))
                    else:
                        terms[key] *= miss(n, min(a, b), max(a, b))
    assert windows == 1555484
    chance = {k: (Fraction(1) if k in guaranteed else 1 - terms[k]) for k in options}
    assert all(actual[k] > 0 for k in guaranteed)
    assert all(chance[k] > 0 for k in actual)
    assert all(chance[k] < 1 for k in options if k not in guaranteed)
    return chance, actual, {k: max(v) for k, v in guaranteed.items()}


def audit(raw, out, export):
    tiny()
    choices, specs, _ = batches(out)
    chance, actual, forced = compute(raw, specs)
    measured = {codes(pairs(r["pattern"])): int(r["hits"]) for r in table(out, "measures")}
    assert set(specs) == set(measured)
    assert all(actual[k] == v for k, v in measured.items())
    grades = {k: r["pass"] for stage in LABELS for k, r in results(out, stage).items()}
    marks = {r["id"]: r for r in table(out, "targets")}
    paired = defaultdict(Counter)
    groups = defaultdict(list)
    selection = []
    detail = []
    for t, item, a, b, others in choices:
        assert b in others
        ea, eb = grades[item, "edit"], grades[item, "comparison"]
        av, bv = int(bool(actual[a])), int(bool(actual[b]))
        groups["all"].append((a, b))
        if ea:
            groups["approved"].append((a, b))
            selection.append((t, a, others))
        if ea + eb == 1:
            outcome = (av, bv) if ea else (bv, av)
            for k in ("both", marks[t]["lang"]):
                paired[k][outcome] += 1
        for side, k, passage in [("edit", a, ea), ("alternative", b, eb)]:
            rival = set(others) | {a}
            rival.remove(k)
            info = forced.get(k, ("",) * 6)
            row = [
                t,
                item,
                side,
                passage,
                specs[k],
                actual[k],
                int(k in forced),
                int(k in forced and info[0] == 1),
                sum(x in forced for x in rival),
                len(rival),
                float(chance[k]),
                *info,
            ]
            detail.append(row)
            if item in ("T01-2", "T23-1"):
                print(item, side, row[4:])
    assert len(detail) == 382
    approved = [r for r in detail if r[2] == "edit" and r[3] and r[5]]
    assert len(approved) == 63 and sum(r[6] for r in approved) == 39
    assert sum(r[7] for r in approved) == 31 and min(r[8] for r in approved) == 2
    for row in detail:
        if row[6]:
            assert row[5] > 0 and row[10] == 1.0 and row[12] + row[13] > row[11]
        else:
            assert row[10] < 1.0 and not any(row[11:])
    for label, rows in groups.items():
        for i, name in enumerate(("edit", "alternative")):
            keys = [r[i] for r in rows]
            print(
                label,
                name,
                "n / matched / forced / only singleton / expected",
                len(keys),
                sum(actual[k] > 0 for k in keys),
                sum(k in forced for k in keys),
                sum(k in forced and forced[k][0] == 1 for k in keys),
                round(fsum(chance[k] for k in keys), 5),
            )
    print(
        "Other orders forced among approved, all and matched",
        sum(bool(r[8]) for r in detail if r[2] == "edit" and r[3]),
        sum(bool(r[8]) for r in detail if r[2] == "edit" and r[3] and r[5]),
    )
    print("Only one passed", dict(paired))
    assert paired["both"] == Counter({(1, 1): 43, (1, 0): 19, (0, 1): 13, (0, 0): 12})
    for line in table(out, "order-test"):
        s = line["sample"]
        pool = [p for p in selection if s in ("joint", marks[p[0]]["lang"], marks[p[0]]["set"])]
        weights, d = combination(pool)
        assert int(line["mandatory"]) == sum(k in forced for k in weights)
        assert int(line["scale"]) == d
        assert sum(w for k, w in weights.items() if actual[k]) == int(line["statistic"])
        exact = float(sum(chance[k] * w for k, w in weights.items()) / d)
        print(
            s,
            "observed / expected / simulated",
            *(round(v, 6) for v in [float(line["difference"]), exact, float(line["null_mean"])]),
        )
    stages = defaultdict(dict)
    for row in table(out, "paired"):
        if row["longer"] == "furtherlong":
            stages[row["item"]][row["arm"]] = int(row["both"])
    both = [name for name, v in stages.items() if v["prose"] and v["append"]]
    assert len(stages) == 24 and len(both) == 17 and "T23-1" in both
    full = [r for r in table(out, "outcomes") if r["stage"] == "furtherlong" and r["arm"] == "main"]
    assert len(full) == 24 and all("3" not in (r["panel1"], r["panel2"]) for r in full)
    print("Both prose controls passed at both lengths", len(both), "of", len(stages))
    if export:
        with export.open("x", encoding="utf8", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(
                "target item side accepted pattern hits forced singleton_only forced_others others chance n left right pin paragraph start".split()
            )
            writer.writerows(detail)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("indexed", type=Path)
    p.add_argument("--data", type=Path, default=ROOT / "data")
    p.add_argument("--export", type=Path, help="New local CSV for the 382 orders")
    args = p.parse_args()
    audit(args.indexed, args.data, args.export)
