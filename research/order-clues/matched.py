"""Do the second halves meet their targets unusually often relative to other lines with the same third word?"""

from collections import Counter, defaultdict
import sys
import numpy as np
from native_random import sets
from other_balance_calls import total
from number_lookup import write

SEED = 637187
N = 99999
GROUPS = ("BH", "BB", "AB", "IT")
CUTS = ("free", "range", "same", "19")
CHAIN = {"بن", "عن", "ثنا"}


def cases(found):
    for (x, y), (key, _, _) in found.items():
        a, b = len("".join(x)), len("".join(y))
        assert x[2] == y[2]
        lengths = ["free"]
        if 16 <= a <= 22 and 16 <= b <= 22:
            lengths.append("range")
            if a == b:
                lengths.append("same")
                if a == 19:
                    lengths.append("19")
        yield x[2], total(x) + 2 * total(x[:2]), total(y), (a // 2, b // 2), key[:4], lengths


def offsets(rows):
    counts = Counter(b - a for z, a, b, *_ in rows)
    sizes = [counts[d] for d in range(-20, 21)]
    return dict(
        n=len(rows),
        sizes=sizes,
        zero=sizes[20],
        at_least=sum(n >= sizes[20] for n in sizes),
        strictly_above=sum(n > sizes[20] for n in sizes),
    )


def simulate(left, right, rng, counts):
    # Only positions with an attainable sum matter. Invert the permutation if
    # this leaves fewer positions. Duplicate values remain separate tokens.
    available = set(right)
    wants = set(left)
    if len(available) == 1 or len(wants) == 1:
        counts += sum(a == b for a, b in zip(left, right))
        return
    x = [a for a in left if a in available]
    y = [b for b in right if b in wants]
    if not x:
        return
    if len(x) > len(y):
        x, right = y, left
    n = len(right)
    v = np.array(right)
    if len(x) == 1:
        counts += v[rng.integers(n, size=N)] == x[0]
    else:
        # Draw a full random permutation independently for each replicate.
        for start in range(0, N, max(1, 2000000 // n)):
            out = counts[start : start + max(1, 2000000 // n)]
            shuffled = rng.permuted(np.tile(v, (len(out), 1)), axis=1)
            out += np.count_nonzero(shuffled[:, : len(x)] == x, axis=1)


def compare(rows, partition, rng):
    pools = defaultdict(list)
    for z, a, b, width, book, _ in rows:
        extra = {"word": None, "bins": width, "source": book}[partition]
        pools[z, extra].append((a, b))
    obs = sum(a == b for z, a, b, *_ in rows)
    hit = np.zeros(N, dtype=np.int64)
    fixed = 0
    fixed_goals = 0
    expected = 0
    for items in pools.values():
        u, v = zip(*items)
        c = Counter(v)
        if len(u) == 1:
            fixed += 1
        if len(c) == 1:
            fixed_goals += len(u)
        expected += sum(c[x] for x in u) / len(v)
        simulate(u, v, rng, hit)
    # An internal Monte Carlo check with a conservative tolerance.
    assert abs(float(hit.mean()) - expected) < max(0.001, 9 * float(hit.std()) / N**0.5)
    tail = int((hit >= obs).sum())
    return dict(
        groups=len(pools),
        fixed=fixed,
        only_one_value=fixed_goals,
        observed=obs,
        expected=expected,
        draw_mean=float(hit.mean()),
        tail=tail,
        p=(1 + tail) / (N + 1),
        distribution=dict(sorted(Counter(map(int, hit)).items())),
    )


def run(paths):
    rng = np.random.default_rng(SEED)
    results = {}
    for cls in GROUPS:
        data = list(cases(sets(cls, paths)))
        result = {}
        for cut in CUTS:
            subset = [r for r in data if cut in r[-1]]
            result[cut] = {}
            for key, rows in (
                ("all", subset),
                ("minus_three", [r for r in subset if r[0] not in CHAIN]),
            ):
                result[cut][key] = dict(
                    offset=offsets(rows),
                    **{p: compare(rows, p, rng) for p in ("word", "bins", "source")},
                )
        results[cls] = result
        print(cls, result["free"]["all"]["word"], flush=True)
    main = {c: results[c]["free"]["all"]["word"]["p"] for c in GROUPS}
    prev = 0
    holm = {}
    for j, k in enumerate(sorted(main, key=main.get)):
        prev = max(prev, min(1, main[k] * (len(main) - j)))
        holm[k] = prev
    return dict(seed=SEED, trials=N, holm=holm, results=results)


if __name__ == "__main__":
    write(run(sys.argv[1:4]), sys.argv[4])
