"""Exact arithmetic and specificity. These are post-selection diagnostics."""

from collections import Counter
from itertools import combinations, permutations
from random import Random
from math import factorial
from geometry import ABC, abjad
from sources import save

LETTERS = {c: abjad(i) for i, c in enumerate(ABC)}
VALUES = set(LETTERS.values())
RIVERS = ("ماء", "لبن", "خمر", "عسل")
JOIN = "".join(RIVERS)
PERMS = tuple(permutations(range(4)))
SAMP = 100_000
SEED = 20261219


def sums(tab, ham):
    return tuple(sum(ham if ch == "ء" else tab[ch] for ch in word) for word in RIVERS)


def tests(values):
    """A,B,C in distinct slots. A+B is the outer count. A/C is the
    first letter value. (A+B)/(A/C) has to be an abjad value too."""
    precise, flexible = False, False
    has_sum, has_ratio = False, False
    for i, a in enumerate(values):
        for k, c in enumerate(values):
            if i == k or not c or a % c:
                continue
            r = a // c
            if r not in VALUES:
                continue
            has_ratio |= r == 20
            for j, b in enumerate(values):
                if j == i or j == k:
                    continue
                if (a + b) % r == 0 and (a + b) // r in VALUES:
                    flexible = True
                    if a + b == 1000 and r == 20:
                        precise = True
    has_sum = any(a + b == 1000 for a, b in combinations(values, 2))
    directional = values[2] + values[3] == 1000 and values[2] == 20 * values[0]
    return ("total",) + tuple(
        key
        for key, ok in (
            ("sum", has_sum),
            ("ratio", has_ratio),
            ("fixed", precise),
            ("original_slots", directional),
            ("any_pair", flexible),
        )
        if ok
    )


def deal():
    # The twelve positions are labelled even if two carry the same
    # Arabic character. Within each slot the sum is symmetric. Each
    # equiprobable deal represents 6^4 permutations. Forcing hamza
    # to remain in position three also fixes its slot, and leaves
    # 6^4 / 3 permutations per permissible deal.
    deck = tuple(range(12))
    for x in combinations(deck, 3):
        left = tuple(i for i in deck if i not in x)
        for y in combinations(left, 3):
            left2 = tuple(i for i in left if i not in y)
            for z in combinations(left2, 3):
                yield (x, y, z, tuple(i for i in left2 if i not in z))


def fmt(hist, mult=1):
    return {
        k: hist[k] * mult for k in ("total", "sum", "ratio", "fixed", "original_slots", "any_pair")
    }


def random_keys():
    rng = Random(SEED)
    values = list(LETTERS.values())
    counts = [Counter(), Counter()]
    for _ in range(SAMP):
        rng.shuffle(values)
        key = dict(zip(ABC, values))
        for ham in (0, 1):
            counts[ham].update(tests(sums(key, ham)))
    return counts


def main():
    assert JOIN.index("ء") == 2
    assert len(JOIN) == 12
    pivots = [(20 * c, 1000 - 20 * c, c) for c in range(1, 50)]
    assert len(pivots) == 49
    assert all(a + b == 1000 and a == 20 * c for a, b, c in pivots)
    hand = [Counter(), Counter()]
    frozen = [Counter(), Counter()]
    trial = random_keys()
    weights = [
        {g: sum((LETTERS.get(JOIN[i], ham)) for i in g) for g in combinations(range(12), 3)}
        for ham in (0, 1)
    ]
    solutions = [Counter(), Counter()]
    for groups in deal():
        for ham in (0, 1):
            v = tuple(weights[ham][g] for g in groups)
            flags = tests(v)
            hand[ham].update(flags)
            if "original_slots" in flags:
                by_group = " ".join("".join(sorted(JOIN[i] for i in g)) for g in groups)
                solutions[ham][by_group] += 1
            if 2 in groups[0]:
                frozen[ham].update(flags)
    outputs = {}
    for ham in (0, 1):
        vals = sums(LETTERS, ham)
        ops = {}
        for seq in PERMS:
            digits = "".join(str(s + 1) for s in seq)
            a, d, c, b = (vals[n] for n in seq)
            ops[digits] = dict(
                endpoint_sum=a + b,
                next_ratio=[a, c],
                first_sum=a + b == 1000 and a == 20 * c,
                first_ratio=a == 20 * b and a + c == 1000,
                disjoint=a + b == 1000 and d == 20 * c,
            )
        assert hand[ham]["total"] * 6**4 == factorial(12)
        assert frozen[ham]["total"] * (6**4 // 3) == factorial(11)
        outputs[str(ham)] = dict(
            values=dict(zip(RIVERS, vals)),
            orders=ops,
            slot_deals=solutions[ham],
            permutations_within_words=fmt(Counter(tests(vals)), 6**4),
            partition=fmt(hand[ham], 6**4),
            fixed_hamza=fmt(frozen[ham], 6**4 // 3),
            permuted_weights=fmt(trial[ham]),
        )
        print(ham, outputs[str(ham)]["partition"], outputs[str(ham)]["fixed_hamza"], fmt(trial[ham]))
    save("factors.json", dict(hamza=outputs, solutions=pivots, seed=SEED, iterations=SAMP))


if __name__ == "__main__":
    main()
