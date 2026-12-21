"""Lengths, collision rates and Quran source matches. Uses three pinned downloads."""

from collections import Counter, defaultdict
import json, sys
from pathlib import Path
import numpy as np
from circle_text import printlist, joined, REFS, quran, HASHES, ALT
from positions import val
from partners import idx, alpha

TRIALS = 99999
SEED = 519836
# Word starts in Tanzil Simple (one-based, including initial invocation at 48.1)
START = [1, 1, 1, 13, 1, 12, 21, 5, 13, 1, 1, 50, 16, 1, 1, 5, 1, 1, 10, 1]
# Canonical full word counts (the 3rd has a short reading in PI).
WORD_COUNTS = [4, 4, 3, 6, 4, 5, 5, 5, 3, 5, 4, 5, 5, 4, 6, 5, 4, 4, 3, 4]


def starts(q):
    starts = START.copy()
    if q["48.1"][0] == "انا":
        starts[15] = 1
    return starts


def normalized_source(q):
    return {
        i: " ".join(q[r][j - 1 : j - 1 + n])
        for i, (r, j, n) in enumerate(zip(REFS, starts(q), WORD_COUNTS), 1)
    }


def examples(q, base):
    source = normalized_source(q)
    for i in source:
        assert len(source[i].split()) == WORD_COUNTS[i - 1]
    counts = Counter()
    lookup = defaultdict(list)
    for r, w in q.items():
        for n in range(2, 7):
            for j in range(len(w) - n + 1):
                t = " ".join(w[j : j + n])
                counts[t] += 1
                if t in base.values() or t in source.values():
                    lookup[t].append([r, j + 1])
    return [
        dict(
            id=i,
            ref=REFS[i - 1],
            first=starts(q)[i - 1],
            words=len(x.split()),
            PI=joined(x),
            reference=joined(source[i]),
            PI_chars=len(joined(x)),
            ref_chars=len(joined(source[i])),
            PI_total=val(joined(x)),
            ref_total=val(joined(source[i])),
            PI_exact_occ=counts[x],
            ref_occ=counts[source[i]],
            examples=lookup[source[i]][:4],
        )
        for i, x in base.items()
    ]


def number(n):
    return dict(n=int(n), trials=TRIALS, plus_one=(int(n) + 1) / (TRIALS + 1))


def collision(x):
    # Any equality, allowing more than one pair in a row.
    z = np.sort(x, axis=1)
    return number(np.any(z[:, 1:] == z[:, :-1], axis=1).sum())


def sample_unique(x, n, rng):
    assert len(x) >= n
    picked = rng.integers(len(x), size=(TRIALS, n))
    while True:
        z = np.sort(picked, axis=1)
        bad = np.where(np.any(z[:, 1:] == z[:, :-1], axis=1))[0]
        if len(bad) == 0:
            return np.asarray(x)[picked]
        picked[bad] = rng.integers(len(x), size=(len(bad), n))


def comparisons(q, base, rng):
    found = {i: val(joined(s)) for i, s in base.items() if len(joined(s)) == 19}
    hits = [[i, j, found[i]] for i in found for j in found if i < j and found[i] == found[j]]
    a = np.zeros((len(found), 28), dtype=np.int32)
    for i, j in enumerate(found):
        for ch in joined(base[j]):
            a[i, idx[ch]] += 1
    w = np.tile(np.asarray([val(c) for c in alpha], dtype=np.int32), (TRIALS, 1))
    rng.permuted(w, axis=1, out=w)
    p = collision(w @ a.T)
    distinct = defaultdict(set)
    # All whole-word windows inside a single verse. No repetition across identical spellings.
    for words in q.values():
        for j in range(len(words)):
            s = ""
            for k in range(j, len(words)):
                s += words[k]
                if len(s) >= 19:
                    if len(s) == 19:
                        distinct[k - j + 1].add(s)
                    break
    all_texts = set().union(*distinct.values())
    # Remove any string with two possible word counts from the stratified pools.
    sizes = Counter(t for group in distinct.values() for t in group)
    pools = {n: sorted(t for t in v if sizes[t] == 1) for n, v in distinct.items()}
    match = Counter(len(base[i].split()) for i in found)
    assert all(val(s) > 0 for s in all_texts)
    part = sample_unique([val(s) for s in sorted(all_texts)], len(found), rng)
    full = collision(part)
    byword = np.column_stack(
        [sample_unique([val(t) for t in pools[n]], k, rng) for n, k in sorted(match.items())]
    )
    return dict(
        items=len(found),
        pair_equalities=hits,
        permuted_weights=p,
        distinct=len(all_texts),
        ambiguous=sum(count > 1 for count in sizes.values()),
        pools={n: len(u) for n, u in sorted(pools.items())},
        target_widths=dict(sorted(match.items())),
        any=full,
        width_matched=collision(byword),
    )


def poisson_binomial(ps, threshold):
    mass = np.asarray([1.0])
    for p in ps:
        mass = np.convolve(mass, [1.0 - p, p])
    return float(mass[threshold:].sum()), float(sum(ps))


def widths(q):
    d = defaultdict(list)
    for w in q.values():
        a = np.cumsum([0] + list(map(len, w)))
        for n in range(2, 7):
            d[n].extend((a[n:] - a[:-n]).tolist())
    return d


def disp(groups):
    return {
        n: dict(n=len(a), nineteen=a.count(19), near=sum(16 <= x <= 22 for x in a))
        for n, a in sorted(groups.items())
    }


def check_len(d, series, rng, near):
    by_size = Counter(len(t.split()) for t in series.values())
    target = sum(len(joined(t)) == 19 for t in series.values())
    pool = {n: [x for x in d[n] if not near or 16 <= x <= 22] for n in by_size}
    p, expect = poisson_binomial(
        [pool[n].count(19) / len(pool[n]) for n, m in by_size.items() for _ in range(m)], target
    )
    draws = np.column_stack(
        [rng.choice(pool[n], size=(TRIALS, m), replace=True) for n, m in sorted(by_size.items())]
    )
    top = np.zeros(TRIALS, dtype=int)
    same = None
    for key in range(10, 31):
        counts = np.sum(draws == key, axis=1)
        top = np.maximum(top, counts)
        if key == 19:
            same = counts
    return dict(
        n=len(series),
        target=target,
        expected=round(expect, 7),
        exact_p=float(format(p, ".10g")),
        score19=number(np.sum(same >= target)),
        best10to30=number(np.sum(top >= target)),
        best_observed_in_simulation=int(top.max()),
    )


def run(cache, paths):
    rng = np.random.default_rng(SEED)
    base = printlist(cache)
    collapsed = {i: x for i, x in base.items() if i not in (13, 17)}
    out = {"hashes": HASHES, "seed": SEED, "versions": {}}
    for mode, path in zip(HASHES, paths):
        q = quran(path, mode)
        d = widths(q)
        if mode == "json":
            # Only the JSON text was specified for null sampling. The others audit spelling.
            out["collision"] = comparisons(q, base, rng)
            out["lengths"] = {
                label: {
                    band: check_len(d, series, rng, band == "near") for band in ("all", "near")
                }
                for label, series in [("all20", base), ("paired18", collapsed)]
            }
        out["versions"][mode] = dict(pools=disp(d), source=examples(q, base))
    short = {**base, **ALT}
    out["with_alternates"] = {i: [len(joined(x)), val(joined(x))] for i, x in short.items()}
    return out


if __name__ == "__main__":
    if len(sys.argv) != 6:
        raise SystemExit("cells.py original.tsv quran.json simple.txt uthmani.txt cells.json")
    Path(sys.argv[-1]).write_text(
        json.dumps(run(sys.argv[1], sys.argv[2:5]), indent=2, ensure_ascii=False) + "\n",
        encoding="utf8",
    )
