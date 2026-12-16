"""Sensitivity, not a confirmatory p-value. Hold all text fixed and change one common key."""

import sys
import numpy as np
from math import factorial
from itertools import combinations, product
from collections import Counter
from balance_random import draw
from measure_random import TRIALS, SEED, vector
from partners import alpha
from positions import val
from verify_100 import TRIPLES, INSIDE, PAIRS, FRAME, START, END, PREFACE, VERSE
from number_lookup import write

TERMS = [PREFACE, START, END, VERSE, FRAME, "حسبنا الله", *TRIPLES, *INSIDE]
MAT = np.stack([vector(t.replace(" ", "")) for t in TERMS])


def test(w):
    values = w @ MAT.T
    pre, l, r, verse, frm, op = values[:, :6].T
    t = values[:, 6:15]
    rows = values[:, 15:]
    assert np.all(l + r == verse) and np.all(rows == t + frm[:, None])
    mid = t[:, 4]
    total = t.sum(axis=1)
    all100 = verse + 9 * frm + total
    assert np.all(all100 == verse + rows.sum(axis=1))
    last = t[:, 5:].sum(axis=1)
    out = Counter()

    def count(name, q):
        out[name] = int(q.sum())

    for width in (17, 18, 19, 20, 21):
        hit = t == 11 * width
        count(f"11x{width}_middle", hit[:, 4])
        count(f"11x{width}_any", hit.any(axis=1))
    for n in (10, 11, 12, 17, 18, 19, 20, 44, 88, 186, 187, 188):
        count(f"sum_multiple_{n}", total % n == 0)
    wide = np.zeros(len(w), dtype=bool)
    for z in (10, 11, 12):
        for n in (17, 18, 19, 20):
            count(f"sum_multiple_{z}x{n}", total % (n * z) == 0)
            count(f"middle_{z}x{n}", mid == z * n)
            hit = (t == z * n).any(axis=1)
            count(f"any_{z}x{n}", hit)
            wide |= hit
    count("any_product_10to12_and_17to20", wide)
    count("mid_quarter", 4 * mid == verse)
    count("any_quarter", (4 * t == verse[:, None]).any(axis=1))
    count("mid_quarter_fixed209", (4 * mid == verse) & (mid == 209))
    count("mid_quarter_given_fixed_verse_base", verse == 836)
    count("verse_divisible_by_4", verse % 4 == 0)
    count("same_pre_247", pre == 247)
    count("pre_divisible_by19", pre % 19 == 0)
    count("pre_and_verse_divisible19", (pre % 19 == 0) & (verse % 19 == 0))
    count("verse_divisible_by19", verse % 19 == 0)
    count("frame_divisible_by11", frm % 11 == 0)
    count("total_div_by_moving_opening", total % op == 0)
    count("total_equals_moving_opening_x20", total == 20 * op)
    count("total_div_by_moving_frame", total % frm == 0)
    count("total_fixed_3740", total == 3740)
    count("body_div_by_moving_frame", all100 % frm == 0)
    count("body_div_by_88", all100 % 88 == 0)
    count("triple_control", last == 3 * l)
    count("last_four_474", last == 474)
    count("any_position_same_value_as_first", (rows == l[:, None]).any(axis=1))
    count("position_6_same_value_as_first", rows[:, 5] == l)
    count("any_209_and_total_multiple_187", (t == 209).any(axis=1) & (total % 187 == 0))
    count("center_209_and_total_multiple_187", (mid == 209) & (total % 187 == 0))
    count("center_209_and_total_3740", (mid == 209) & (total == 3740))
    count("center_quarter_and_total_moving", (4 * mid == verse) & (total == 20 * op))
    count("three_moving", (4 * mid == verse) & (total == 20 * op) & (last == 3 * l))
    count("fixed_209_and_body_frame", (mid == 209) & (all100 % frm == 0))
    count("fixed_209_and_3740_and_474", (mid == 209) & (total == 3740) & (last == 474))
    sums = np.column_stack(
        [t[:, j : j + length].sum(axis=1) for length in range(1, 5) for j in range(10 - length)]
    )
    broad = np.zeros(len(w), dtype=bool)
    for f in range(1, 5):
        broad |= (
            (sums == f * l[:, None]) | (sums == f * r[:, None]) | (sums * f == verse[:, None])
        ).any(axis=1)
    count("any_block_vs_halves_or_verse", broad)
    count("product_or_ratio", wide | broad)
    # Additional exploratory controls with nearby units and small integer multiples.
    u = np.column_stack([t, rows, pre, l, r, verse, frm, op])
    flip = np.zeros(len(w), dtype=bool)
    for z in (10, 11, 12):
        for n in (17, 18, 19, 20):
            flip |= (u == n * z).any(axis=1)
    count("any_product_among_all_units", flip)
    q = np.column_stack(
        [total, total + 9 * frm, all100, all100 + pre, pre + verse, verse, pre, frm]
    )
    f = np.column_stack([op, frm, pre, l, r, verse])
    num = np.zeros(len(w), dtype=bool)
    for j in range(q.shape[1]):
        for i in range(f.shape[1]):
            # exclude the same quantity as itself
            if (j, i) in [(5, 5), (6, 2), (7, 1)]:
                continue
            num |= (q[:, j] % f[:, i] == 0) & (q[:, j] >= 2 * f[:, i]) & (q[:, j] <= 70 * f[:, i])
    count("multiple_some_unit_2_to_70", num)
    count("block_product_and_multiple", broad & flip & num)
    return out


def orders():
    # Reassign the nine actual, distinct action triples to slots.
    t = [val(x) for x in TRIPLES]
    fits = [c for c in combinations(range(9), 4) if sum(t[i] for i in c) == 474]
    return dict(
        all=factorial(9),
        same_total=factorial(9),
        same_mid=factorial(8),
        match_indices=[[i + 1 for i in c] for c in fits],
        same_last_sum=len(fits) * factorial(4) * factorial(5),
        same_mid_and_last_sum=sum(4 not in c for c in fits) * factorial(4) ** 2,
        same_mid_and_same_order_last_four=factorial(4),
        swaps_in_first_four_survive=True,
        varying_209_triples_in_unrestricted_alphabet=sum(
            val("".join(s)) == 209 for s in product(alpha, repeat=3)
        ),
        alphabet_triples=28**3,
    )


def run():
    baseline = test(np.array([[val(t) for t in alpha]], dtype=np.int32))
    assert baseline["three_moving"] == baseline["fixed_209_and_3740_and_474"] == 1
    sims = {}
    for key in ["all", "within_magnitude", "common_held"]:
        out = Counter()
        for w in np.array_split(draw(key), 32):
            out.update(test(w))
        sims[key] = out
        print(
            key,
            {
                k: out[k]
                for k in [
                    "11x19_middle",
                    "mid_quarter",
                    "any_quarter",
                    "sum_multiple_187",
                    "any_block_vs_halves_or_verse",
                    "block_product_and_multiple",
                    "three_moving",
                ]
            },
        )
    return dict(
        trials=TRIALS,
        seed=SEED,
        observed=baseline,
        simulated=sims,
        orders=orders(),
        checks=dict(preface=val(PREFACE.replace(" ", "")), groups=len(PAIRS) - 1),
    )


if __name__ == "__main__":
    write(run(), sys.argv[1])
