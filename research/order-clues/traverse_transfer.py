"""Conditional screens after a single observed self-return. No confirmatory p-values."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from math import factorial
from pathlib import Path
import sys
from traverse_return import FIRST, SECOND, TOKEN, PHRASE, span
from traverse import records, catalogue, load, np, write, val


def widen(t, runs):
    eligible = [
        (h, k, j, t[k][j - 1])
        for h, (k, i, j) in enumerate(runs)
        if k not in (FIRST, SECOND)
    ]
    sources = []
    info = defaultdict(Counter)
    pins = defaultdict(set)
    src = defaultdict(set)
    results = []
    targets = {k: [i for i, v in enumerate(w) if v == TOKEN] for k, w in t.items()}
    for h, k, j, word in eligible:
        d = 0
        for q, v in enumerate(t[k][j : j + 16]):
            if val(v) < 1:
                break
            d += val(v)
            if v != TOKEN:
                continue
            sources.append([h, k, j, q + 1, d, word])
            for g, m, y, other in eligible:
                if k == m:
                    continue
                name = (
                    "same"
                    if word == other
                    else "equal"
                    if val(word) == val(other)
                    else "unequal"
                )
                a = info[name]
                a["total"] += 1
                if y + d > len(t[m]):
                    continue
                a["fits"] += 1
                pins[name].add(m)
                src[name].add(k)
                if targets[m] and targets[m][-1] >= y:
                    a["present"] += 1
                if t[m][y + d - 1] == TOKEN:
                    a["hit"] += 1
                    size, left = span(t[k], j + q, t[m], y + d - 1)
                    phrase = (
                        t[k][j + q - 2 : j + q + 2]
                        == t[m][y + d - 3 : y + d + 1]
                        == PHRASE
                    )
                    a["phrase"] += int(phrase)
                    results.append(
                        [h, g, name, k, j + q + 1, m, y + d, size, left, phrase]
                    )
    for name in info:
        info[name].update(
            sources=len(src[name]),
            destinations=len(pins[name]),
            shared=len(src[name] & pins[name]),
        )
    return dict(counts=info, sources=sources, hits=results)


def tails(t, runs, rr):
    # Recreate the original simulation, now counting, and using the original
    # source-word index for the comparison dropping first instructions.
    rng = np.random.default_rng(172361)
    tables = defaultdict(lambda: defaultdict(lambda: np.zeros(20, dtype=int)))
    sims = defaultdict(lambda: np.zeros(9999, dtype=int))
    observed = Counter()
    total = Counter()
    for h in sorted({r["h"] for r in rr["units"]}):
        priority = rng.random((9999, 16))
        k, _, j = runs[h]
        for rule, rows in rr.items():
            r = next(r for r in rows if r["h"] == h)
            m, _, y = runs[r["g"]]
            a, b = t[k], t[m]
            offsets = r["offsets"][: len(a) - j]
            if not offsets:
                continue
            order = None
            for q, d in enumerate(offsets):
                groups = (
                    ["all"]
                    + (["later"] if q else [])
                    + (["unreduced"] if rule == "unreduced" else [])
                )
                for group in groups:
                    total[group] += 1
                    observed[group] += int(span(a, j + q, b, y + d - 1)[0] >= 4)
                if y + d + 19 <= len(b):
                    for s in range(20):
                        if span(a, j + q, b, y + d - 1 + s)[0] >= 4:
                            for group in groups:
                                tables[group][m][s] += 1
                options = [
                    p + 1 - y
                    for p in range(y, y + offsets[-1])
                    if a[j + q] == b[p] and span(a, j + q, b, p)[0] >= 4
                ]
                if not options:
                    continue
                if order is None:
                    order = np.argsort(priority[:, : len(offsets)], axis=1)
                    at = np.cumsum(np.diff([0] + offsets)[order], axis=1)
                hit = np.isin(at[order == q], options)
                for group in groups:
                    sims[group] += hit
    out = {}
    for group, table in tables.items():
        hist = np.array([1])
        for line in table.values():
            hist = np.convolve(hist, np.bincount(line))
        target = int(sum(line[0] for line in table.values()))
        trial = sims[group]
        out[group] = dict(
            total=total[group],
            observed=observed[group],
            shift_target=target,
            shift_distribution=hist.tolist(),
            p_shift=float(hist[target:].sum() / hist.sum()),
            shuffle_distribution=np.bincount(trial).tolist(),
            p_shuffle=(int((trial >= observed[group]).sum()) + 1) / 10000,
        )
    assert sum(out["all"]["shuffle_distribution"][1:]) == 4470
    return out


def exact(t):
    steps = list(map(val, t[FIRST][3298:3309]))
    assert steps.pop(7) == 361
    matches = []
    for i in range(11):
        for subset in combinations(range(10), i):
            if sum(steps[j] for j in subset) == 965:
                matches.append([list(subset), factorial(i) * factorial(10 - i)])
    count = sum(z[1] for z in matches)
    return dict(
        others=steps,
        subsets=matches,
        count=count,
        orders=factorial(11),
        proportion=str(Fraction(count, factorial(11))),
    )


def main(original, out):
    t = records(original)
    runs, _ = catalogue(t)
    rr = load(out / "traverse-scored.json.gz")
    result = dict(wider=widen(t, runs), controls=tails(t, runs, rr), exact=exact(t))
    print(
        result["wider"]["counts"],
        len(result["wider"]["sources"]),
        len(set(z[1] for z in result["wider"]["sources"])),
        result["wider"]["hits"][:4],
        result["controls"],
        result["exact"],
    )
    write(result, out / "traverse-transfer.json")


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]))
