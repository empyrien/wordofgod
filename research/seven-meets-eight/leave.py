"""Mask all comparisons touching the selected words. Read no cell numerals in the fit."""

from collections import defaultdict, Counter
from itertools import product, combinations
from pathlib import Path
import json
import sys
from equal import HERE, write, save, annotate
import spacing

FIRST = (28, 58, 32, 40, 36, 48, 60, 72, 84, 96, 108)
TRIPLE = {(8, 4), (9, 5), (10, 3)}
ALL = TRIPLE | {(1, 10), (2, 6), (3, 3), (2, 8), (3, 6), (4, 5), (4, 7), (5, 6), (6, 4)}
GOAL = {1: [96], 2: [144], 4: [240], 8: [320]}


def effect(model, p):
    return sum(d for col, start, d in model if p[1] == col and p[0] >= start)


def equation(a, b):
    return b[0] * FIRST[b[1] - 1] - a[0] * FIRST[a[1] - 1]


def fit(pairs):
    """Find optima over two different columns, retaining every optimal onset."""
    best = (-1, 0)
    winners = set()

    def score(model):
        nonlocal best, winners
        score = sum(effect(model, p) - effect(model, q) == d for w, p, q, d in pairs)
        rank = (score, -len(model))
        if rank > best:
            best = rank
            winners = set()
        if rank == best:
            winners.add(model)

    score(())
    # A step only affects pair equations involving at least one changed cell.
    groups = defaultdict(list)
    for col, start in product(range(1, 12), range(2, 20)):
        pattern = tuple(
            int(p[1] == col and p[0] >= start) - int(q[1] == col and q[0] >= start)
            for _, p, q, _ in pairs
        )
        if any(pattern):
            groups[(col, pattern)].append(start)
    for (c, pat), onsets in groups.items():
        shifts = {d * t for t, (*_, d) in zip(pat, pairs) if t and d}
        for x in shifts:
            score(((c, onsets[0], x),))
    for (a, left), (b, right) in combinations(groups, 2):
        if a == b:
            continue
        x, y, diff = set(), set(), set()
        for p, q, (*_, t) in zip(left, right, pairs):
            if p * q:
                assert p == -q
                diff.add(t * p)
            elif p:
                x.add(t * p)
            elif q:
                y.add(t * q)
        opts = (
            set(product(x, y))
            | {(u, u - v) for u, v in product(x, diff)}
            | {(v + u, v) for v, u in product(y, diff)}
        )
        for u, v in opts:
            if u and v:
                score(((a, groups[(a, left)][0], u), (b, groups[(b, right)][0], v)))
    restore = {(c, s[0]): s for (c, _), s in groups.items()}
    expanded = set()
    for model in winners:
        for times in product(*(restore[c, t] for c, t, v in model)):
            expanded.add(tuple(sorted((c, t, v) for t, (c, _, v) in zip(times, model))))
    assert all(
        sum(effect(m, p) - effect(m, q) == d for _, p, q, d in pairs) == best[0]
        for m in expanded
    )
    return best[0], sorted(expanded)


def independent_pi(base):
    words = defaultdict(list)
    for r in annotate(base)[0]:
        if r["word"]:
            words[r["word"]].append((r["figure"], r["column"]))
    return sorted(
        (w, p, q, equation(p, q))
        for w, pts in words.items()
        for p, q in combinations(pts, 2)
    )


def compute(base, out):
    links = json.loads((HERE.parent / "machine/stock-links.json").read_text())
    results = []
    winrows = []
    evidence = []
    masks = {}
    for key in ("pi", "ocean"):
        pairs = [
            (s, tuple(p), tuple(q), d) for s, p, q, d, *unused in links[key]["links"]
        ]
        assert all(d == equation(a, b) and a[1] != b[1] for w, a, b, d in pairs)
        if key == "pi":
            assert independent_pi(base) == sorted(pairs)
        words = {w for w, p, q, _ in pairs if p in ALL or q in ALL}
        filters = {
            "full": lambda w, p, q: False,
            "320": lambda w, p, q: p in TRIPLE or q in TRIPLE,
            "twelve": lambda w, p, q: p in ALL or q in ALL,
            "all_same_words": lambda w, p, q: w in words,
            "rows_8_to_10": lambda w, p, q: 8 <= p[0] <= 10 or 8 <= q[0] <= 10,
            "rows_1_to_10": lambda w, p, q: min(p[0], q[0]) <= 10,
        }
        masks[key] = sorted(words)
        for name, hide in filters.items():
            train = [(w, p, q, d) for w, p, q, d in pairs if not hide(w, p, q)]
            best, fits = fit(train)
            for w, p, q, d in train:
                if 5 in (p[1], q[1]):
                    evidence.append(
                        dict(
                            source=key,
                            mask=name,
                            word=w,
                            p="%d.%d" % p,
                            q="%d.%d" % q,
                            difference=d,
                        )
                    )
            cnt = Counter()
            for model in fits:
                changes = {col: (start, amt) for col, start, amt in model}
                board = spacing.shift(FIRST, changes)
                result = spacing.starts(board)
                has = 5 in changes and changes[5][1] == -4
                rec = dict(
                    minus_four=int(has),
                    by_nine=int(has and changes[5][0] <= 9),
                    all_four=int(result == GOAL),
                    # Separate sensitivity checks, neither included in fitting.
                    scale=int(all(effect(model, (5, j)) == 0 for j in range(5, 12))),
                    eight_five=int(effect(model, (8, 5)) + 8 * 36 == 284),
                )
                rec["both"] = rec["scale"] * rec["eight_five"]
                rec["both_and_four"] = rec["both"] * rec["all_four"]
                cnt.update(rec)
                winrows.append(
                    dict(
                        source=key,
                        mask=name,
                        steps=" ".join(f"{c}.{start}/{d}" for c, start, d in model),
                        starts=" ".join(map(str, result)),
                        **rec,
                    )
                )
            results.append(
                dict(
                    source=key,
                    mask=name,
                    comparisons=len(train),
                    satisfied=best,
                    min_steps=len(fits[0]),
                    models=len(fits),
                    **cnt,
                )
            )
    write(out, "held.csv", results)
    write(out, "models.csv", winrows)
    write(out, "fifth-line.csv", evidence)
    save(out / "excluded-repeat-labels.json", masks)
    return results


if __name__ == "__main__":
    compute(Path(sys.argv[1]), HERE)
