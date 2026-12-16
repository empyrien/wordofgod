"""Can the recovered number select the word? Exact unordered sums and matched-language controls."""

from collections import Counter, defaultdict
from itertools import combinations
from functools import lru_cache
from hashlib import sha256
from math import comb, factorial
import sys
import numpy as np
from number_lookup import write
from nine_frame import ORDER, books, form, ADDRESSES, SOURCE
from three_inserts import OMIT
from verify_100 import ACTIONS
from positions import val
from measure_random import SEED, TRIALS


@lru_cache(maxsize=50000)
def v(t):
    return val(t[1:])


def checksum(items):
    return sha256("\n".join(sorted(items)).encode()).hexdigest()


def subsets(words, number, goal, radius=5):
    """Multiply (1 + y*x^v) for each distinct type while truncating x at the largest total.

    Pack coefficients for successive x powers in equal-width fields within Python integers.
    No field can overflow into its neighbour, since there are at most C(N,j)
    subsets of size j. Repeated values on *different* words are kept.
    """
    assert len(set(words)) == len(words)
    n = len(words)
    bits = max(comb(n, i).bit_length() for i in range(number + 1)) + 1
    bits = max(8, ((bits + 7) // 8) * 8)
    cap = (1 << ((goal + radius + 1) * bits)) - 1
    fields = [1] + [0] * number
    for w in words:
        r = v(w)
        assert r > 0
        if r <= goal + radius:
            for j in range(number, 0, -1):
                fields[j] += (fields[j - 1] << (r * bits)) & cap
    counts = [
        (fields[number] >> (x * bits)) & ((1 << bits) - 1)
        for x in range(goal - radius, goal + radius + 1)
    ]
    if n <= 15:
        check = Counter(sum(map(v, c)) for c in combinations(words, number))
        assert all(check[x] == t for x, t in enumerate(counts, goal - radius))
    return counts


def kept(z, n=14):
    return dict(n=len(z), correct=ACTIONS[4] in z, words=sorted(z) if len(z) <= n else None)


def center(words):
    use = set(words)
    s = sum(v(w) for w in ACTIONS) - v(ACTIONS[4])
    assert s == 3531
    p = {x: [w for w in use if v(w) == x] for x in (208, 209, 210)}
    tests = {
        "quarter": lambda r: r == 209,
        "opening_factor": lambda r: (s + r) % 187 == 0,
        "frame_factor": lambda r: (836 + 792 + s + r) % 88 == 0,
        "both_factors": lambda r: (s + r) % 187 == 0 and (836 + 792 + s + r) % 88 == 0,
        "total_factor_11": lambda r: (s + r) % 11 == 0,
    }
    return dict(
        adjacent={x: kept(q) for x, q in p.items()},
        predicates={k: kept([w for w in use if f(v(w))]) for k, f in tests.items()},
    )


def describe(d):
    words = sorted(d)
    if not words:
        return dict(n=0)
    ranks = sorted(words, key=lambda t: (-d[t], t))
    full = {w: [x for x in words if v(x) == v(w)] for w in ACTIONS}
    primary = center(words)
    rest = set(words) - set(ACTIONS[:4] + ACTIONS[5:])
    result = dict(
        n=len(words),
        tokens=sum(d.values()),
        sha256=checksum(words),
        missing=sorted(set(ACTIONS) - set(words)),
        mode_count=d[ranks[0]],
        modes=sorted(w for w in words if d[w] == d[ranks[0]])[:15],
        frequency=d[ACTIONS[4]],
        center_rank=ranks.index(ACTIONS[4]) + 1 if ACTIONS[4] in ranks else None,
        center=primary,
        distinct_center=center(rest),
        options_by_own_weight={w: kept(q) | {"correct": w in q} for w, q in full.items()},
    )

    def estimate(given):
        goal = 3740 - sum(v(t) for t in given)
        n = 9 - len(given)
        x = sorted(set(words) - set(given))
        counts = subsets(x, n, goal)
        expected = counts[5]
        return dict(
            left=n,
            goal=goal,
            pool=len(x),
            all_sets=comb(len(x), n),
            at_goal=expected,
            all_orders=expected * factorial(n),
            possible=set(ACTIONS) <= set(words) | set(given),
            given_not_in_pool=sorted(set(given) - set(words)),
            within5=counts,
        )

    result["sets"] = {
        k: estimate(g)
        for k, g in [
            ("none", ()),
            ("fifth", ACTIONS[4:5]),
            ("last_four", ACTIONS[5:]),
            ("last_five", ACTIONS[4:]),
        ]
    }
    return result


def metrics(y):
    s = y.sum(axis=1)
    c = y[:, 4]
    a = np.any(y == 209, axis=1)

    def f(x):
        return int(np.count_nonzero(x))

    part = (s % 187) == 0
    frame = (s + 836 + 9 * 88) % 88 == 0
    return dict(
        n=len(y),
        center=f(c == 209),
        any209=f(a),
        div187=f(part),
        exactly3740=f(s == 3740),
        frame=f(frame),
        last4=f(y[:, 5:].sum(axis=1) == 474),
        firstfourSum=f(y[:, :4].sum(axis=1) == 3057),
        any_and_187=f(a & part),
        middle_and_187=f((c == 209) & part),
        middle_and_frame=f((c == 209) & frame),
        mid_total=f((c == 209) & (s == 3740)),
        all_three=f((c == 209) & (s == 3740) & (y[:, 5:].sum(axis=1) == 474)),
        neighbor_centers={n: f(c == 11 * n) for n in range(17, 22)},
        divisor={n: f(s % n == 0) for n in (10, 11, 12, 17, 18, 19, 20, 44, 88, 186, 187, 188)},
    )


def sample(d, seed=SEED):
    if len(d) < 9:
        return None
    words = sorted(d)
    vals = np.array([v(t) for t in words], dtype=np.int64)
    g = np.random.default_rng(seed)
    # Uniform on ordered samples without replacement via independent rejection.
    x = g.integers(len(d), size=(TRIALS, 9))
    while True:
        mask = np.any(np.diff(np.sort(x, axis=1), axis=1) == 0, axis=1)
        if not np.any(mask):
            break
        x[mask] = g.integers(len(d), size=(int(mask.sum()), 9))
    return metrics(vals[x])


def collect(k, w, at, d, seq, freqs):
    literal = []
    flex = []
    repeat = defaultdict(list)
    for j, t in enumerate(w):
        x = t[1:] if t.startswith("و") else t
        if not form(x) or v(x) <= 0:
            continue
        flex.append((j, x))
        if t != x:
            continue
        literal.append((j, t))
        d["all"][t] += 1
        if k not in OMIT:
            d["less_exposed"][t] += 1
        if j > 0:
            repeat[w[j - 1]].append((j, t))
            if w[j - 1] in ADDRESSES:
                d["address"][t] += 1
                if k not in OMIT:
                    d["address_other"][t] += 1

    def many(a, kind, parallel=False):
        for h, (i, t) in enumerate(a):
            close = any(
                abs(a[m][0] - i) <= 20 and at(a[m][0])[0] == at(i)[0]
                for m in (h - 1, h + 1)
                if 0 <= m < len(a)
            )
            if close:
                d[kind][t] += 1
        for h in range(8, len(a)):
            part = a[h - 8 : h + 1]
            words = tuple(x for i, x in part)
            if len(set(words)) < 9:
                continue
            gaps = [p[0] - q[0] for q, p in zip(part, part[1:])]
            tags = [kind + "_all"]
            if max(gaps) <= 20:
                tags.append(kind + "_20")
                if at(part[0][0])[0] == at(part[-1][0])[0]:
                    tags.append(kind + "_paragraph")
                if parallel and set(gaps) == {2}:
                    tags.append(kind + "_stride2")
            for tag in tags:
                if words not in seq[tag]:
                    seq[tag][words] = [k, *at(part[0][0])]
                freqs[tag] += 1

    many(literal, "list")
    many(flex, "with_waw")
    for a in repeat.values():
        if len(a) > 1:
            many(a, "same_cue", True)


def language(seq, counts):
    result = {}
    for label, g in sorted(seq.items()):
        z = sorted(g)
        y = np.array([[v(t) for t in a] for a in z])
        m = metrics(y)
        m["occurrences"] = counts[label]
        m["works_represented_after_collapse"] = len({loc[0] for loc in g.values()})
        m["refs"] = [
            g[a]
            for a in z
            if sum(map(v, a)) == 3740 or (v(a[4]) == 209 and sum(map(v, a)) % 187 == 0)
        ][:8]
        result[label] = m
    return result


def run(paths):
    assert subsets(ACTIONS, 9, 3740)[5] == 1 and subsets(ACTIONS, 1, 209)[5] == 1
    names = ("all", "less_exposed", "address", "address_other", "list", "same_cue", "with_waw")
    data = {s: {u: Counter() for u in names} for s in ORDER}
    seq = {s: defaultdict(dict) for s in ORDER}
    counts = {s: Counter() for s in ORDER}
    for k, w, at in books(paths):
        if k == SOURCE:
            continue
        c = k[:2]
        collect(k, w, at, data[c], seq[c], counts[c])
    out = {}
    for s, d in data.items():
        print(s, [(label, len(z)) for label, z in d.items()])
        scores = {
            field: describe(z) for field, z in d.items() if field != "less_exposed" or s == "BB"
        }
        out[s] = dict(
            pools=scores,
            lists=language(seq[s], counts[s]),
            random=sample(d["all"]) if s in ("BB", "BH") else None,
        )
        print(
            s, scores["all"]["center"]["adjacent"][209], scores["all"]["sets"]["none"]["at_goal"]
        )
    return out


if __name__ == "__main__":
    write(run(sys.argv[1:4]), sys.argv[4])
