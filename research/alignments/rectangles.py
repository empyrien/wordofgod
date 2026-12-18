"""Test two fixed axes across sequences of whole works in different volumes."""

from collections import defaultdict, Counter
from itertools import combinations, product
from pathlib import Path
import sys
import re

from neighbors import POSITIONS
from materials import save, load
from inventory import catalog


def generate(n):
    orient = defaultdict(list)
    for width in range(2, n):
        h = n // width
        if width * h != n:
            continue
        for rows_down, cols_across in product([1, -1], repeat=2):
            t = tuple(
                r * width + c
                for c in range(width)[::cols_across]
                for r in range(h)[::rows_down]
            )
            orient[t].append((h, width, rows_down, cols_across))
    return dict(orient)


SIZES = [i for i in range(4, 37) if generate(i)]
ROUTES = {i: generate(i) for i in SIZES}


def scan(a, b):
    # Work IDs appear at most once in a book. A shared uninterrupted
    # interval has all its b positions inside a range of the same size.
    by = {k: j for j, (_, k) in enumerate(b) if k}
    assert len(by) == sum(bool(k) for _, k in b)
    for i, (_, key) in enumerate(a):
        if key not in by:
            continue
        z = []
        lo = hi = by[key]
        for u, k in a[i : i + 36]:
            if k not in by:
                break
            p = by[k]
            lo = min(lo, p)
            hi = max(hi, p)
            z.append(p)
            n = len(z)
            if n not in ROUTES or hi - lo + 1 != n:
                continue
            # Invert positions to obtain the sequence read from b, expressed in a's indexes.
            q = [0] * n
            for t, x in enumerate(z):
                q[x - lo] = t
            yield i, lo, n, tuple(q)


def measure(book, other, a, b, group, exposed, counts, found):
    for i, j, n, q in scan(a, b):
        tally = counts[group][n]
        tally["windows"] += 1
        expected = tuple(range(n))
        distance = min(
            sum(x != y for x, y in zip(q, p)) for p in (expected, expected[::-1])
        )
        if not distance:
            tally["linear"] += 1
        else:
            tally["nonlinear"] += 1
        if q not in ROUTES[n]:
            continue
        tally["fits"] += 1
        if distance >= 4:
            tally["at_least_four_changed"] += 1
        keys = [v[1] for v in a[i : i + n]]
        assert [keys[x] for x in q] == [v[1] for v in b[j : j + n]]
        found.append(
            dict(
                mode=group,
                books=[book, other],
                original_locations=[
                    [p + 1 for p, k in x] for x in (a[i : i + n], b[j : j + n])
                ],
                ids=keys,
                shape=ROUTES[n][q],
                distance=distance,
                overlap=sorted(exposed.intersection(keys)),
                permutation=[x + 1 for x in q],
            )
        )


def checks():
    assert (0, 2, 1, 3) in ROUTES[4]
    for n in SIZES:
        for t in ROUTES[n]:
            a = list(enumerate(range(1, n + 1)))
            b = [(j, i + 1) for j, i in enumerate(t)]
            assert (0, 0, n, t) in set(scan(a, b))
            assert sum(1 for x, y, k, q in scan(b, a) if k == n and q in ROUTES[n]) == 1
            b.insert(2, (0, None))
            assert not any(k == n for i, j, k, q in scan(a, b))
    assert (0, 1, 3, 2, 4, 5) not in ROUTES[6]
    assert (0, 4, 8, 1, 5, 9, 2, 6, 10, 3, 7, 11) in ROUTES[12]
    print("All shapes and their inverses reproduced. A blank blocks every full fit.")


def run(folder, out):
    checks()
    books = load(POSITIONS)["books"]
    days = {
        k
        for k, r in catalog(folder).items()
        if re.search(r"AMB#\d+", r["Publications"])
    }
    sets = {k: {v for p, v in q if v} for k, q in books.items()}
    counts = {k: defaultdict(Counter) for k in ["unbroken", "shared"]}
    found = []
    pairs = Counter()
    for first, second in combinations(sorted(books), 2):
        pairs["all"] += 1
        shared = sets[first] & sets[second]
        if len(shared) < 4:
            continue
        a, b = [[(i, k) for i, (p, k) in enumerate(books[f])] for f in (first, second)]
        pairs["unbroken"] += 1
        measure(first, second, a, b, "unbroken", days, counts, found)
        if len(shared) >= 10:
            pairs["shared"] += 1
            filtered = [[e for e in seq if e[1] in shared] for seq in (a, b)]
            measure(first, second, *filtered, "shared", days, counts, found)
    for kind, stats in counts.items():
        s = Counter()
        for n, c in stats.items():
            if n >= 6:
                s.update(c)
        print(kind, pairs[kind], dict(stats[4]), dict(s))
    save(
        out / "rectangles.json",
        dict(
            pairs=pairs,
            shapes={k: len(v) for k, v in ROUTES.items()},
            counts=counts,
            examples=found,
        ),
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
