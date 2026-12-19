"""Widen the family after seeing a 40-word coincidence, and test four-object orders."""

from bisect import bisect_left
from collections import Counter, defaultdict
from pathlib import Path
import csv
import sys
import subprocess
import tempfile

import numpy as np
from balance260 import joinstem, permutation
from nine import stem, raw_weight
from phrases import small
from ladder import ABC
from sources import HERE, table, works
from scramble import alternative

DRAWS = 9999
WIDTH = (20, 40, 60, 80, 100)
SLOTS = ("4321", "3412", "2341", "4231", "1234")
OBJ = ("دموع", "عيني", "حنين", "قلبي")


def four_inputs():
    want = defaultdict(list)
    with (HERE / "phrases-near.csv").open(encoding="utf8") as f:
        for r in csv.DictReader(f):
            t = tuple(r["phrases"].split())
            for o in SLOTS:
                a, b, c, d = [t[int(i) - 1] for i in o]
                want[a, b].append(((c, d), o, t, r["source"], r["left"]))
    return want


def match(x, want, seen, observed):
    loc = defaultdict(list)
    for i, t in enumerate(zip(x.w, x.w[1:])):
        loc[t].append(i)
    for t, v in loc.items():
        if t not in want:
            continue
        for end, o, origin, k, where in want[t]:
            for i in v:
                for j in loc.get(end, []):
                    if j - i > 250:
                        break
                    if j - i < 2:
                        continue
                    if x.key == k:
                        continue
                    for bound in (8, 40, 250):
                        if j - i <= bound:
                            seen[(o, bound)].add((k, where, origin))
                    if origin == OBJ:
                        observed.append([k, where, x.key, x.loc(i), x.loc(j), o, j - i])


def endpoints(x):
    w = x.w
    recorded = Counter()
    for z, f in enumerate((lambda t: t, stem, joinstem)):
        prev = defaultdict(list)
        for j, h in enumerate(w):
            v = f(h)
            if len(v) != 3 or len(set(v)) != 3 or not raw_weight(v):
                continue
            p = prev["".join(sorted(v))]
            for i in reversed(p):
                if j - i > 99:
                    break
                if j - i >= 5 and f(w[i]) != v:
                    recorded[i, j, f(w[i]), v] |= 1 << z
            p.append(j)
    for (i, j, a, b), mask in sorted(recorded.items()):
        yield i, j, a, b, mask


def actual(x, want, seen, observed, stats):
    w = x.w
    match(x, want, seen, observed)
    possible = [i for i, (t, u) in enumerate(zip(w, w[1:])) if t != u and small(t) and small(u)]
    for i, j, a, b, mask in endpoints(x):
        positions = possible[bisect_left(possible, i + 1) : bisect_left(possible, j - 1)]
        if len(positions) < 2:
            continue
        ready = [h for h in positions if len(w[h]) >= 3 and len(w[h + 1]) >= 3]

        def possible_pairs(ps):
            for k, p in enumerate(ps):
                for q in ps[k + 1 :]:
                    if q - p >= 2 and len({w[p], w[p + 1], w[q], w[q + 1]}) == 4:
                        return True
            return False

        if not possible_pairs(positions):
            continue
        order = permutation(a, b)
        if mask & 2:
            strict = possible_pairs(ready)
            for limit in WIDTH:
                if j - i < limit:
                    stats[limit, "short", order] += 1
                    if strict:
                        stats[limit, "strict", order] += 1
        key = (x.key, x.loc(i), x.loc(j), w[i], w[j], a, b, mask, order, j - i, raw_weight(a))
        yield key, [(p - i, w[p], w[p + 1]) for p in positions]


def inputs(path, f):
    stats = Counter()
    wanted = four_inputs()
    observed = []
    keys = []
    details = []
    seen = defaultdict(set)
    terms = {}

    def word(t):
        return terms.setdefault(t, len(terms))

    with (path / "stream").open("w") as out:
        for x in works(f):
            if x.author != "BH":
                continue
            for key, positions in actual(x, wanted, seen, observed, stats):
                keys.append(key)
                a = key[5]
                score = key[-1]
                details.append({k: (p, q) for k, p, q in positions if small(p) + small(q) == score})
                print(word(a), key[-2], int(bool(key[7] & 2)), len(positions), file=out)
                for k, t, v in positions:
                    print(k, word(t), word(v), file=out)
    with (path / "input").open("w") as out:
        print(len(terms), len(keys), len(ABC), DRAWS + 1, file=out)
        codes = list(ABC)
        for t in terms:
            print(len(t), *(codes.index(c) for c in t), file=out)
        out.write((path / "stream").read_text())
        print(*ABC.values(), file=out)
        # Same starting array as the 19,999-draw experiment.
        np.savetxt(out, alternative("fix_equation")[:DRAWS], fmt="%d")
    table("ranges-object.csv", "source where partner at to order gap", observed)
    table(
        "ranges-orders.csv",
        "order bound sites types",
        [
            (s, b, len(seen[s, b]), len({t for _, _, t in seen[s, b]}))
            for s in SLOTS
            for b in (8, 40, 250)
        ],
    )
    table("ranges-eligible.csv", "width rule order count", [[*k, v] for k, v in stats.items()])
    return keys, details


def main(f):
    with tempfile.TemporaryDirectory() as folder:
        p = Path(folder)
        keys, details = inputs(p, f)
        subprocess.run(
            ["c++", "-std=c++17", "-O3", str(HERE / "ranges.cpp"), "-o", str(p / "check")], check=True
        )
        with (p / "input").open("r") as source:
            r = subprocess.run(
                [str(p / "check")], stdin=source, text=True, capture_output=True, check=True
            )
    observed = []
    matrix = []
    for row in r.stdout.splitlines():
        typ, *info = row.split()
        if typ == "O":
            i, left, right, strict = map(int, info)
            k = keys[i]
            terms = details[i][left] + details[i][right]
            assert len(set(terms)) == 4 and (min(map(len, terms)) >= 3) == bool(strict)
            observed.append(
                [
                    *k,
                    left,
                    right,
                    int(right + 1 <= 20),
                    int(k[-2] - left <= 20),
                    strict,
                    " ".join(terms),
                ]
            )
        else:
            assert typ == "S" and len(info) == 16
            matrix.append(list(map(int, info)))
    table(
        "ranges-hits.csv",
        "source at to first last a b mask order gap amount left right forward backward strict terms",
        observed,
    )
    a = np.array(matrix)
    assert a.shape == (DRAWS + 1, 16)
    vals = []
    for g, method in enumerate(("any", "article")):
        for h, cut in enumerate(("short", "strict")):
            r = 8 * g + 4 * h
            for j, n in enumerate(("full", "forward", "backward", "either")):
                block = a[:, r : r + 4]
                u = [block[:, 0], block[:, 1], block[:, 3], np.minimum(block[:, 1], block[:, 3])][j]
                for w in WIDTH:
                    any_hit = u[1:] <= w
                    vals.append(
                        [
                            method,
                            cut,
                            n,
                            w,
                            int(u[0] <= w),
                            DRAWS,
                            int(any_hit.sum()),
                            round(float(any_hit.mean()), 6),
                        ]
                    )
    table("ranges.csv", "endpoints words how width observed draws hit fraction", vals)
    print(len(keys), len(observed))


if __name__ == "__main__":
    main(*sys.argv[1:])
