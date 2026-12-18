"""Infer line changes from repeated-label constraints. No cell numerals in fit()."""

from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
import sys
from between import sources, LINE
from stock_read import dump
from scope import val


def equations(words, m):
    by = defaultdict(list)
    for p in sorted(words):
        by[words[p]].append(p)
    pairs = [
        (s, p, q, m[q] - m[p]) for s, pts in by.items() for p, q in combinations(pts, 2)
    ]
    assert all(p[1] != q[1] for _, p, q, _ in pairs)
    return pairs


def change(model, p):
    return sum(d for col, start, d in model if p[1] == col and p[0] >= start)


def mask(pairs, model):
    return sum(
        (1 << i)
        for i, (_, p, q, d) in enumerate(pairs)
        if change(model, p) - change(model, q) == d
    )


def pop(a):
    return bin(a).count("1")


def fit(pairs):
    # Compress starts with the same effect on the equations. Restore all ties.
    runs = defaultdict(list)
    for c, start in product(LINE, range(2, 20)):
        vec = tuple(
            int(p[1] == c and p[0] >= start) - int(q[1] == c and q[0] >= start)
            for _, p, q, _ in pairs
        )
        if any(vec):
            runs[(c, vec)].append(start)
    result = defaultdict(list)
    result[(0, mask(pairs, ()))].append(())
    for (c, a), starts in runs.items():
        for x in sorted({coef * e[-1] for e, coef in zip(pairs, a) if coef and e[-1]}):
            model = ((c, starts[0], x),)
            result[(1, mask(pairs, model))].append(((c, starts, x),))
    for ((c, a), left), ((d, b), right) in combinations(runs.items(), 2):
        if c == d:
            continue
        # Every equation involving the changed positions reduces to x, y or x-y.
        ax = set()
        by = set()
        dif = set()
        for e, i, j in zip(pairs, a, b):
            if i and j:
                assert i == -j
                dif.add(i * e[-1])
            elif i:
                ax.add(i * e[-1])
            elif j:
                by.add(j * e[-1])
        choices = set(product(ax, by))
        choices.update((x, x - g) for x, g in product(ax, dif))
        choices.update((y + g, y) for y, g in product(by, dif))
        for x, y in sorted(choices):
            if not x or not y:
                continue
            model = ((c, left[0], x), (d, right[0], y))
            result[(2, mask(pairs, model))].append(((c, left, x), (d, right, y)))
    return result


def winners(models, hidden=0):
    best = max((pop(h & ~hidden), -size) for size, h in models)
    return (
        best[0],
        -best[1],
        [
            (h, sets)
            for (size, h), sets in models.items()
            if (pop(h & ~hidden), -size) == best
        ],
    )


def expand(wins):
    for h, sets in wins:
        for choices in sets:
            for parts in product(
                *[[(c, i, v) for i in starts] for c, starts, v in choices]
            ):
                yield h, parts


def run(words, printed, m):
    pairs = equations(words, m)
    labels = list(dict.fromkeys(t[0] for t in pairs))
    models = fit(pairs)
    known = ((5, 6, -4), (7, 7, 20))
    baseline = mask(pairs, ())
    alt = mask(pairs, known)
    best, size, wins = winners(models)
    fitted = list(expand(wins))
    assert all(mask(pairs, t) == h for h, t in fitted)
    linked = []
    for i, (s, p, q, d) in enumerate(pairs):
        linked.append(
            [
                s,
                p,
                q,
                d,
                int(bool(baseline & (1 << i))),
                int(bool(alt & (1 << i))),
                bool(change(known, p) or change(known, q)),
            ]
        )
    checks = []
    for s in labels:
        hidden = sum(1 << i for i, e in enumerate(pairs) if e[0] == s)
        score, num, group = winners(models, hidden)
        test = [(h & hidden) == hidden for h, g in group]
        checks.append(
            [s, (baseline & hidden) == hidden, score, num, all(test), any(test)]
        )
    single = []
    for p in sorted(words):
        if words[p] in labels:
            continue
        pred = {m[p] + change(t, p) for h, t in fitted}
        if len(pred) == 1 and m[p] not in pred:
            single.append([p, words[p], m[p], min(pred), printed[p], val(words[p])])
    return dict(
        pair_count=len(pairs),
        labels=len(labels),
        baseline=pop(baseline),
        prior=pop(alt),
        links=linked,
        by_budget=[max(pop(h) for n, h in models if n <= i) for i in range(3)],
        max_score=best,
        size=size,
        solutions=[t for h, t in fitted],
        name_checks=checks,
        singletons=single,
    )


def tests():
    # Infer offsets from an intentionally tiny two-link example.
    pairs = [
        ("a", (3, 1), (5, 3), 2),
        ("b", (3, 1), (5, 2), 7),
        ("c", (5, 2), (2, 3), -5),
    ]
    score, num, g = winners(fit(pairs))
    assert score == 3 and num == 2
    assert all(mask(pairs, t) == 7 for _, t in expand(g))


def main(html, out):
    tests()
    _, w, n, v, m, p, q = sources(html)
    data = {
        k: run(words, nums, m) for k, words, nums in [("ocean", w, n), ("pi", p, q)]
    }
    for k, r in data.items():
        print(
            k,
            r["pair_count"],
            r["labels"],
            r["by_budget"],
            r["prior"],
            len(r["solutions"]),
            r["solutions"][:4],
        )
        print(
            "labels",
            Counter(
                (base, forced, poss) for _, base, _, _, forced, poss in r["name_checks"]
            ),
        )
        print(
            "singles",
            len(r["singletons"]),
            [sum(x[3] == x[y] for x in r["singletons"]) for y in (4, 5)],
        )
    r = data["ocean"]
    print("outliers", [x for x in r["links"] if not x[5]])
    print("unique", r["singletons"])
    print("bounds", sorted({tuple(b) for t in r["solutions"] for b in t}))
    dump(out / "stock-links.json", data)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:3]))
