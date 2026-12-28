"""Exact counts for the two conditional comparisons and sensitivity to post-hoc choices.

No simulation is treated as a pre-data p-value for the original observation.
"""

import sys
from collections import Counter, defaultdict
from fractions import Fraction
from math import gcd, lcm
from pathlib import Path
from blind import nums
from fold import score
from sample_texts import table, write


def event(cols):
    # In each language condition on column values and shuffle the last three.
    # Enumerate the row-index tuples that can close at unit 209 or higher.
    a, b, c, d = cols
    candidates = []
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            u = gcd(x, y)
            if u < 209:
                continue
            target = 19 * u - x - y
            if target <= 0:
                continue
            z = [k for k, r in enumerate(c) if r == target]
            for k in z:
                candidates.extend((i, j, k, t) for t, v in enumerate(d) if v % u == 0)
    return candidates


def estimate(n, opportunities):
    # Upper and lower Bonferroni bounds, truncating inclusion-exclusion at two.
    expected = Fraction(len(opportunities), n**3)
    n2 = sum(
        all(a != b for a, b in zip(left, right))
        for i, left in enumerate(opportunities)
        for right in opportunities[:i]
    )
    pairs = Fraction(n2, (n * (n - 1)) ** 3) if n > 1 else Fraction(0)
    return expected, pairs


def exact(out):
    lang = {(r["pin"], r["first"]): r["lang"] for r in table(out, "residue-groups")}
    groups = defaultdict(list)
    for r in table(out, "fourth-sites"):
        if r["scope"] == "record" and int(r["unique"]):
            groups[lang[r["pin"], r["first"]]].append(
                tuple(int(r[x]) for x in "abc") + (nums(r["fourth"])[2],)
            )
    rows = []
    total = pair = Fraction(0)
    for code, v in sorted(groups.items()):
        n = len(v)
        args = event(tuple(zip(*v)))
        mean, second = estimate(n, args)
        pair += second + mean * total
        total += mean
        rows.append([code, n, len(args), str(mean), str(second), float(mean - second), float(mean)])
    rows.append(
        [
            "both",
            sum(map(len, groups.values())),
            "",
            str(total),
            str(pair),
            float(total - pair),
            float(total),
        ]
    )
    write(out, "conditional-bounds", "lang rows events mean pairs lower upper", rows)
    print(rows)


def translate(h, arr, s, once):
    if not once:
        return score(h, arr, s)
    # Remove repeated alignments of the same left x right positions within a paragraph.
    parallel = set()
    mirror = set()
    for left, r in arr:
        right = tuple((j - 1 + s) % h + 1 for j in r)
        for i, j in zip(left, right):
            if i == j:
                parallel.add((i, j))
        for i, j in zip(left[::-1], right):
            if h + 1 - i == j:
                mirror.add((i, j))
    return len(parallel), len(mirror)


def convolution(cache):
    joint = Counter({(0, 0): 1})
    for offsets in cache:
        nxt = Counter()
        for (a, b), n in joint.items():
            for (c, d), m in offsets.items():
                nxt[a + c, b + d] += n * m
        joint = nxt
    return joint


def exact_fold(out):
    # Use exactly the 21 shifts per paragraph in fold.py, including the observed shift.
    sizes = {r["item"]: int(r["half"]) for r in table(out, "fold-sites")}
    proposals = defaultdict(list)
    for r in table(out, "fold-status"):
        if r["item"].startswith("H") and r["reason"] == "ok":
            proposals[r["item"]].append((nums(r["left"]), nums(r["right"])))
    scale = lcm(*(len(pool) for pool in proposals.values()))
    rows = []
    for once in (False, True):
        cache = []
        observations = []
        for k, vals in sorted(proposals.items()):
            sides = [translate(sizes[k], vals, s, once) for s in range(-10, 11)]
            obs = [(a * scale // len(vals), b * scale // len(vals)) for a, b in sides]
            cache.append(Counter(obs))
            observations.append(obs[10])
        joint = convolution(cache)
        allways = 21 ** len(cache)
        assert sum(joint.values()) == allways
        parallel, mirror = [sum(z) for z in zip(*observations)]
        threshold = max(parallel, mirror)
        above = sum(c for q, c in joint.items() if max(q) > threshold)
        equal = sum(c for q, c in joint.items() if max(q) == threshold)
        denom = len(cache) * scale
        if not once:
            base = table(out, "fold-selection")[0]
            assert Fraction(parallel, denom) == Fraction(base["parallel"])
            assert Fraction(mirror, denom) == Fraction(base["mirror"])
        rows.append(
            [
                "unique" if once else "original",
                str(Fraction(parallel, denom)),
                str(Fraction(mirror, denom)),
                above,
                equal,
                allways,
                (above + equal) / allways,
            ]
        )
    write(out, "fold-exact", "measure parallel mirror above ties possibilities rate", rows)
    print(rows)


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    exact(folder)
    exact_fold(folder)
