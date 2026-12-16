"""Enumerate internal insertions/deletions in either direction.
No chosen words from the longer witness appear in the output.
The two versions need not represent independent textual traditions.
"""

from collections import Counter, defaultdict
from math import fsum
from hashlib import sha256
from bisect import bisect_left, bisect_right
from random import Random
import sys
from official_openings import partial, parse
from number_lookup import write

SKIP = {"BH00084", "BH01787"}
MAX = 120
SEED = 391728


def h(w):
    return sha256(" ".join(w).encode()).hexdigest()


def aligned(folder, path, counts):
    data = list(parse(path))
    assert len(data) == 876
    words, index, _ = partial(folder)
    counts["official"] = len(data)
    selected = []
    for ids, blocks in data:
        links = {k for name in ids for k in index.get(name, ())}
        counts["links_" + str(len(links))] += 1
        if len(links) == 1:
            selected.append((next(iter(links)), ids, blocks))
    num = Counter(k for k, _, _ in selected)
    for k, ids, blocks in selected:
        if num[k] != 1:
            counts["duplicate_links"] += 1
            continue
        counts["paired"] += 1
        b = sum(blocks, ())
        a = words[k]
        add = next((i for i in ids if k in index.get(i, ())), ids[0])
        counts["PI_words"] += len(a)
        counts["BRL_words"] += len(b)
        counts["same"] += int(a == b)
        yield k, add, a, b


def bounds(x, i, n):
    a = i
    b = i
    while a and x[a - 1] == x[a - 1 + n]:
        a -= 1
    while b + n < len(x) and x[b] == x[b + n]:
        b += 1
    return a, b


def index(w, k):
    d = defaultdict(list)
    for j in range(len(w) - k + 1):
        d[w[j : j + k]].append(j)
    return d


def tandem(x, b, n):
    return (b >= n and x[b - n : b] == x[b : b + n]) or (
        b + 2 * n <= len(x) and x[b : b + n] == x[b + n : b + 2 * n]
    )


def differences(x, y, anchor, counts):
    # Delete from x to obtain a local context in y. The two whole documents
    # need not have the same length, or agree outside these 2*anchor tokens.
    if x == y:
        return
    t = anchor
    lookup = index(x, t)
    present = index(x, 2 * t)
    freq = index(y, 2 * t)
    unamb = defaultdict(list)
    for j in range(t, len(y) - t + 1):
        ctx = y[j - t : j + t]
        if len(freq[ctx]) != 1 or ctx in present:
            continue
        right = lookup.get(y[j : j + t], ())
        if not right:
            continue
        match = set()
        for p in lookup.get(y[j - t : j], ()):
            a = p + t
            for b in right[bisect_left(right, a + 4) : bisect_right(right, a + MAX)]:
                lo, hi = bounds(x, a, b - a)
                match.add((lo, hi, b - a))
        if len(match) > 1:
            counts["multiple_placements"] += 1
        elif match:
            unamb[next(iter(match))].append(j)
    for (lo, hi, n), matches in sorted(unamb.items()):
        # A repetitive context in y elsewhere can come from more than one block.
        if max(matches) - min(matches) > hi - lo:
            counts["spread"] += 1
            continue
        removed = x[hi : hi + n]
        overlap = hi - lo
        counts["all_spans"] += 1
        if n == 4:
            counts["four"] += 1
        elif n > 60:
            counts["over60"] += 1
        else:
            counts["main_lengths"] += 1
        yield dict(
            n=n,
            long_cut=hi + 1,
            min_cut=lo + 1,
            short_before=matches[-1],
            possible_short=matches,
            width=overlap,
            tandem=tandem(x, hi, n),
            span=h(removed),
            repeated=h(x[lo:hi]),
            repeat_types=len(set(x[lo:hi])),
            repeated_in_short=any(y[a : a + n] == removed for a in range(len(y) - n + 1)),
        )


def reference(x, n, t, skip_long=True):
    # Synthetic controls in the longer work. Generate all equivalent classes
    # with sufficient flanks. Require an eligible unique flanking position
    # exactly as for a real omission. A second possible cut with another
    # length, or the same context in unchanged x, disqualifies that position.
    full = index(x, 2 * t)
    ix = index(x, t)
    i = t
    end = len(x) - n - t
    while i <= end:
        lo, hi = bounds(x, i, n)
        i = hi + 1
        if skip_long and hi - lo >= n:
            continue
        for c in range(max(lo, t), min(hi, end) + 1):
            ctx = x[c - t : c] + x[c + n : c + n + t]
            if ctx in full:
                continue
            # Any competing occurrence surviving in the synthetic shorter
            # work must also cross the cut, and is within 2*t-1 positions.
            band = x[max(c - 2 * t + 1, 0) : c] + x[c + n : c + n + 2 * t - 1]
            if sum(band[a : a + 2 * t] == ctx for a in range(len(band) - 2 * t + 1)) != 1:
                continue
            later = ix[x[c + n : c + n + t]]
            okay = True
            for a in ix[x[c - t : c]]:
                j = a + t
                for z in later[bisect_left(later, j + 4) : bisect_right(later, j + MAX)]:
                    if z - j != n or j < lo or j > hi:
                        okay = False
                        break
                if not okay:
                    break
            if okay:
                yield hi, hi - lo
                break


def ref_summary(cands, i):
    ctl = {}
    for radius in (None, 80):
        use = [(a, b) for a, b in cands if radius is None or abs(a - i) <= radius]
        assert any(a == i for a, b in use), (i, len(use))
        ctl["all" if radius is None else "local"] = [sum(b >= 3 for a, b in use), len(use)]
    return ctl


def poisson_binomial(ps, k):
    # Exact convolution of the conditional independent Bernoulli model.
    v = [1.0]
    for p in ps:
        t = [0.0] * (len(v) + 1)
        for i, x in enumerate(v):
            t[i] += x * (1 - p)
            t[i + 1] += x * p
        v = t
    return fsum(v[k:])


def pooled(rows):
    obs = sum(r["width"] >= 3 for r in rows)
    out = dict(
        n=len(rows),
        width3=obs,
        widths={str(n): k for n, k in sorted(Counter(x["width"] for x in rows).items())},
    )
    for field in ("all", "local"):
        rates = [m / n for r in rows for m, n in [r["control"][field]]]
        out[field] = dict(expected=fsum(rates), tail=poisson_binomial(rates, obs))
    return out


def summary(d):
    main = [r for r in d if 5 <= r["n"] <= 60 and r["pin"] not in SKIP]
    singles = [r for r in main if r["width"] < r["n"] and not r["tandem"]]
    cases = defaultdict(list)
    for r in singles:
        cases[r["pin"]].append(r)
    for k in cases:
        cases[k].sort(key=lambda r: (r["short_before"], r["long_cut"], r["longer"]))
    sel = [v[0] for k, v in sorted(cases.items())]
    rng = Random(SEED)
    random_rows = Counter()
    for i in range(1000):
        sample = [rng.choice(v) for k, v in sorted(cases.items())]
        random_rows[sum(r["width"] >= 3 for r in sample)] += 1
    return dict(
        candidates=len(d),
        both_ways=len(main),
        overlapping_or_tandem=len(main) - len(singles),
        first=pooled(sel),
        first_rows=[[r["pin"], r["longer"], r["long_cut"]] for r in sel],
        random_1000={str(n): k for n, k in sorted(random_rows.items())},
        all_descriptive=pooled(singles),
        under_in_pi=pooled([r for r in singles if r["longer"] == "BRL"]),
        under_in_brl=pooled([r for r in singles if r["longer"] == "PI"]),
    )


def run(folder, src):
    counts = Counter()
    tables = {a: [] for a in (8, 5, 3)}
    checks = defaultdict(Counter)
    for k, z, a, b in aligned(folder, src, counts):
        if a == b:
            continue
        for name, x, y in [("PI", a, b), ("BRL", b, a)]:
            for t, out in tables.items():
                cache = {}
                for item in differences(x, y, t, checks[t]):
                    n = item["n"]
                    item = dict(
                        pin=k,
                        reference=z,
                        longer=name,
                        long_width=len(x),
                        short_width=len(y),
                        **item,
                    )
                    if (
                        5 <= n <= 60
                        and item["width"] < n
                        and not item["tandem"]
                        and k not in SKIP
                    ):
                        if n not in cache:
                            cache[n] = list(reference(x, n, t))
                        item["control"] = ref_summary(cache[n], item["long_cut"] - 1)
                    out.append(item)
    return dict(
        note="Pure local differences with a contiguous matching context in the shorter version. Coordinates long_cut/min_cut are 1-based first removed tokens. short_before counts words before an eligible join, incl. repeated alternatives. Width is the entire shift-equivalent range in the longer. No assignment of copying direction. Only the first eligible row/document at flank=8 is primary. Tail models uniform eligible cut classes, not historical error probability. Hashes of joined normalized words.",
        seed=SEED,
        counts=counts,
        comparisons={
            str(t): dict(tallies=checks[t], summary=summary(out), items=out)
            for t, out in tables.items()
        },
    )


if __name__ == "__main__":
    write(run(*sys.argv[1:3]), sys.argv[3])
