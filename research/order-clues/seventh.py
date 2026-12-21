"""What constraints does 7 x 693 impose on name pairs?
Integers and finite sets only, neither a significance test nor a reconstruction.
"""

import csv, json, sys
from collections import Counter, defaultdict
from itertools import permutations
from math import comb, isqrt
from pathlib import Path
from stage import ROOT, normalize, read
from circle_text import NAMES, HEADER, SIX, conjunctions
from positions import val
from partners import alpha
from native_names import digest
from water_name import FIRST, SECOND, FOURTH, V
from number_lookup import write

GOALS = (
    19,
    28,
    31,
    49,
    66,
    95,
    99,
    110,
    111,
    114,
    120,
    139,
    202,
    313,
    361,
    662,
    693,
    1000,
    1002,
    1111,
    2041,
)
PHRASE = "صراطعليحق"
INITIALS = "المصركهيعطسح قن".replace(" ", "")
assert len(set(INITIALS)) == 14 and val(INITIALS) == 693 and val("المتكبر") == 693
assert set(INITIALS) == set(PHRASE + "نمسكه")
PRODUCT = 7 * 693


def divisors(n):
    return sorted(a for k in range(1, isqrt(n) + 1) if n % k == 0 for a in sorted({k, n // k}))


def sums():
    # dp[k][t] is number of k-subsets of distinct letters summing to t.
    s = [Counter() for _ in range(15)]
    s[0][0] = 1
    for c in alpha:
        for k in range(14, 0, -1):
            for a, n in s[k - 1].items():
                s[k][a + val(c)] += n
    assert sum(s[14].values()) == comb(28, 14)
    return s


def phrase(s):
    outs = {}
    for term in ("نمسكه", "منسكه", "تمسكه", "انفسكم", "نمسك", "نسكه"):
        t = PHRASE + term
        outs[term] = dict(
            n=len(t),
            distinct=len(set(t)),
            total=val(t),
            missing="".join(c for c in alpha if c in INITIALS and c not in t),
            extra="".join(c for c in alpha if c in t and c not in INITIALS),
            exact_set=set(t) == set(INITIALS),
        )
    # Number of 5-letter distinct, non-reusing continuations that fit the value
    available = [c for c in alpha if c not in PHRASE]
    from itertools import combinations

    banks = [
        "".join(v) for v in combinations(available, 5) if val("".join(v)) == 693 - val(PHRASE)
    ]
    return dict(
        letters=INITIALS,
        sum=val(INITIALS),
        prefix=PHRASE,
        prefix_value=val(PHRASE),
        missing_value=693 - val(PHRASE),
        variants=outs,
        letters_left=len(available),
        distinct_five_sets=len(banks),
        five_sets=banks[:18],
        orders_per_set=120,
        subset_count=sum(s.values()),
        totals=len(s),
        min=min(s),
        max=max(s),
        at_693=s[693],
        at_most_693=sum(v for k, v in s.items() if k <= 693),
        every_named_total={str(n): s[n] for n in GOALS},
        at_693_with_one_letter_replaced=sum(
            val(a) == val(b) for a in INITIALS for b in alpha if b not in INITIALS
        ),
    )


def banks(cache):
    # Each bank maps normalized spelling hash to value. Keep the earlier list methods.
    data = json.loads(Path(__file__).with_name("names-lists.json").read_text(encoding="utf8"))
    for k, d in data.items():
        yield k, {key: v for key, v, m in d["normalized"]}

    def make(ls):
        terms = sorted({normalize(s).replace(" ", "") for s in ls if s})
        return {digest(s): val(s) for s in terms if val(s) > 0}

    for k, ls in [
        ("circle", NAMES),
        ("ch59", HEADER),
        ("adjacent_six", SIX.split()),
        ("observed", [FIRST, SECOND, *V, FOURTH]),
    ]:
        yield k, make([t if t == "الله" or t.startswith("ال") else "ال" + t for t in ls])
    seq = list(csv.DictReader((ROOT / "two-names" / "names.csv").open(encoding="utf8")))
    assert len(seq) == 361
    every = set()
    for col in ["opening", "noun", "closing_1", "closing_2", "closing_3", "union"]:
        ls = {k[col] for k in seq if k[col]} if col != "union" else every
        every.update(ls)
        yield "361_" + col, make(ls)
        yield "361_" + col + "_al", make(["ال" + t for t in ls])
        if col == "union":
            yield "361_either", make(ls | {"ال" + t for t in ls})
    voc = defaultdict(set)
    for k, n, s in read(cache):
        w = conjunctions(s).split()
        voc[k[:2]].update(w)
        # mechanical screen with a narrower right-neighbor vocabulary
        for a, b, c in zip(w, w[1:], w[2:]):
            if (
                a in ("اسم", "باسم", "لاسم", "واسم", "وباسم", "فاسم", "فباسم")
                and b == "الله"
                and c.startswith("ال")
            ):
                voc[k[:2] + "_after"].add(c)
        if k in ("BB00014", "BB00007", "BB00022", "BB00054", "BB00421"):
            voc["five_books_al"].update(t for t in w if t.startswith("ال") and len(t) > 3)
    voc["all"] = voc["BB"] | voc["BH"]
    for k, terms in sorted(voc.items()):
        yield k, make(terms)
        if k in ("BB", "BH", "all"):
            yield k + "_al", make(t for t in terms if t.startswith("ال") and len(t) > 3)


def summary(db, s):
    n = len(db)
    by = Counter(db.values())
    vals = sorted(by)
    direct = Counter()
    hit = []
    same = 0
    all_types = 0
    bound = 7 * max(s)
    for i, x in enumerate(vals):
        if x * x > bound and x * x > PRODUCT:
            break
        for y in vals[i:]:
            p = x * y
            if p > bound:
                break
            count = by[x] * by[y] if x != y else by[x] * (by[x] + 1) // 2
            if p == PRODUCT:
                hit.append([x, y, by[x], by[y], count])
            if p % 7:
                continue
            q = p // 7
            if q in s:
                same += count
                all_types += count * s[q]
                if q in by:
                    direct["letter_total_with_word"] += count
            if q in GOALS:
                direct["fixed_goals"] += count
    for q in GOALS:
        direct["value_" + str(q)] = by[q]

    def presence(t):
        return digest(t) in db

    wanted = [FIRST, SECOND, FOURTH, *V[:-1], "المتكبر", "نمسكه", "منسكه", "تمسكه", "انفسكم"]
    found = [w for w in wanted if presence(w)]
    if all(presence(t) for t in ("الحي", "المحيي")):
        assert hit
    return dict(
        types=n,
        values=len(vals),
        unord_pairs_with_repeat=n * (n + 1) // 2,
        pairs_4851=sum(t[-1] for t in hit),
        factor_values=hit,
        attested=found,
        candidates_if_49_known=by[99],
        candidates_if_99_known=by[49],
        candidates_for_last_word_total=by[693 - val(PHRASE)],
        any_14_set=same,
        pair_and_set_count=all_types,
        **direct,
    )


def ways(p, s, ref):
    d = divisors(p)
    keys = [a for a in d if p // a in s]
    return dict(
        product=p,
        minus7=p - 7,
        remainder=p % 7,
        positive_remainder=(p - 1) % 7 + 1,
        quotient=p // 7,
        exact=p % 7 == 0,
        exact_seven_matches=s[p // 7] if p % 7 == 0 else 0,
        using_any_divisor=[[a, p // a, s[p // a]] for a in keys],
        divisors_for_693=p // 693 if p % 693 == 0 else None,
        other_divisions_with_fixed_goals=[[a, p // a] for a in d if p // a in GOALS],
        subtract7_is_word=p - 7 in ref,
        repeated_remainder_word=p % 7 in ref,
        exact_is_word=(p % 7 == 0 and p // 7 in ref),
    )


def quartet(s, ref):
    out = {}
    for c in V:
        for article in (True, False):
            items = [FIRST, SECOND, c, FOURTH]
            if not article:
                items = [w[2:] for w in items]
            key = " ".join(items)
            u = list(map(val, items))
            pairs = Counter((a * d, b * c) for a, b, c, d in permutations(u))
            cases = {}
            for a, b in pairs:
                cases[str(a) + "_" + str(b)] = pairs[a, b]
            prods = sorted({a for a, b in pairs})
            m = defaultdict(Counter)
            for a, b in permutations_pairs(u):
                for label, fn in [
                    ("exact", lambda p: p // 7 if not p % 7 else -1),
                    ("minus", lambda p: p - 7),
                    ("rem", lambda p: p % 7),
                    ("pos", lambda p: (p - 1) % 7 + 1),
                ]:
                    x, y = fn(a), fn(b)
                    for group, fun in [
                        ("goals", lambda q: q in GOALS),
                        ("target", lambda q: q == 693),
                        ("any14", lambda q: q in s),
                        ("word", lambda q: q in ref),
                    ]:
                        for name, check in [
                            ("outer", fun(x)),
                            ("inner", fun(y)),
                            ("either", fun(x) or fun(y)),
                            ("both", fun(x) and fun(y)),
                        ]:
                            m[label + "_" + group][name] += int(check)
            out[key] = dict(
                numbers=u,
                order_counts=cases,
                first_pair=[u[0] * u[3], u[1] * u[2]],
                score_of_24=m,
                products={str(p): ways(p, s, ref) for p in prods},
            )
    return out


def permutations_pairs(u):
    return [(a * d, b * c) for a, b, c, d in permutations(u)]


def run(cache):
    s = sums()[14]
    z = {}
    ref = None
    for k, db in banks(cache):
        z[k] = summary(db, s)
        if k == "all":
            ref = set(db.values())
    factors = [[n, PRODUCT // n] for n in divisors(PRODUCT) if n * n <= PRODUCT]
    return dict(
        note="Distinct spelling types, no frequency weighting. Pairs unordered with repetition. Score of 24 labels positions even when words repeat. A 14-set is a selection of 14 different Eastern letters. No probability claim.",
        goals=GOALS,
        phrase=phrase(s),
        factorizations=factors,
        banks=z,
        quartets=quartet(s, ref),
    )


if __name__ == "__main__":
    write(run(sys.argv[1]), sys.argv[2])
