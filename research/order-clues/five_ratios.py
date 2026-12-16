"""Does the order of the same nouns track a ratio of distances?
Keep actual order counts rather than assuming six equiprobable orders.
"""

import sys
from collections import Counter, defaultdict
from itertools import combinations, permutations
from fractions import Fraction
from hashlib import sha256
import numpy as np
from read_streams import family
from three_ends import BOOK, LETTER
from intact_spans import load, save
from five_paths import GROUPS, rank
from number_lookup import write

SEED = 117224
N = 9999


def scan(books, allowed, wide):
    exclude = {family(LETTER), family(BOOK)}
    pools = defaultdict(list)
    for label, row in books.items():
        if row["family"] in exclude or row["pin"][:2] not in allowed:
            continue
        for word, d, seq, flags in row["forms"]:
            if not wide and set(flags) - set("ab"):
                continue
            pools[tuple(sorted(seq))].append(
                (row["pin"], row["family"], word, d, rank(seq), flags)
            )
    stats = Counter()
    counts = defaultdict(lambda: np.zeros(N + 1, dtype=np.int16))
    bykey = {}
    rev = np.array([rank(a[::-1]) for a in permutations("abc")])
    pairs = 0
    for key, rows in sorted(pools.items()):
        if len(rows) < 2:
            continue
        seed = sha256((str(SEED) + repr(key) + repr(rows)).encode()).hexdigest()
        rng = np.random.default_rng(int(seed[:32], 16))
        values = np.tile([r[4] for r in rows], (N + 1, 1))
        rng.permuted(values[1:], axis=1, out=values[1:])
        current = defaultdict(lambda: np.zeros(N + 1, dtype=bool))
        for a, b in combinations(range(len(rows)), 2):
            if rows[a][1] == rows[b][1]:
                continue
            pairs += 1
            lo, hi = sorted((rows[a][3], rows[b][3]))
            ratio = Fraction(hi, lo)
            current[ratio] |= rev[values[:, a]] == values[:, b]
        for ratio, v in current.items():
            stats[ratio] += 1
            counts[ratio] += v
        if current:
            bykey["-".join(key)] = dict(
                n=len(rows),
                ratios={str(c): [int(v[0]), int(v[1:].sum())] for c, v in current.items()},
            )
    if not counts:
        return {}, {}
    eligible = [d for d in sorted(counts) if stats[d] >= 5]
    # Include 1 and 2 in the table even below the five-set minimum. Use
    # the minimum everywhere for the relative maximum across ratios.
    centered = {q: counts[q].astype(np.int64) * (N + 1) - int(counts[q].sum()) for q in counts}
    maxima = np.maximum.reduce([centered[q] for q in eligible]) if eligible else None
    rows = {}
    for r in sorted(counts):
        total = counts[r]
        obs = int(total[0])
        raw = int((total >= obs).sum())
        rows[str(r)] = dict(
            sets=stats[r],
            observed=obs,
            expected=round(float(total[1:].mean()), 6),
            low=int(total[1:].min()),
            high=int(total[1:].max()),
            eligible=r in eligible,
            tail=raw / (N + 1) if r in eligible else None,
            maximum_tail=int((maxima >= centered[r][0]).sum()) / (N + 1)
            if r in eligible
            else None,
        )
    return dict(
        pairs=pairs,
        sets=len(bykey),
        ratios=rows,
        eligible=len(eligible),
        global_tail=int((maxima >= maxima[0]).sum()) / (N + 1) if eligible else None,
    ), dict(bykey=bykey, counts={str(c): v.tolist() for c, v in sorted(counts.items())})


def run(path):
    books = load("three-ends-details.json.gz")["books"]
    report = {}
    data = {}
    for mode in ("plain", "waw"):
        for g, a in GROUPS.items():
            key = mode + "/" + g
            result, part = scan(books, a, mode == "waw")
            report[key] = result
            data[key] = part
    save(data, path)
    return dict(trials=N, seed=SEED, report=report)


if __name__ == "__main__":
    write(run(sys.argv[1]), sys.argv[2])
