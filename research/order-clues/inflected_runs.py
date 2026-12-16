"""Shared contiguous distinct cores across four corpora and stratified shuffles.
Run from this directory after five_inflected.py. Includes duplicate-family sensitivities.
"""

from collections import defaultdict, Counter
from itertools import combinations
import random, sys
from five_inflected import MODES, SOURCES, PRAISE
from read_streams import family
from intact_spans import save, load
from number_lookup import write

DRAWS = 999
MOTIVE = {family(k) for k in ("BB00096", "BH02622")}
CITATIONS = {family(k) for k in ("BB00080", "BB00525", "BH00033", "BH00094")}
FILTERS = {
    "all": set(),
    "held": MOTIVE,
    "dequoted": MOTIVE | CITATIONS,
    # Post hoc check. AB00003 §122 introduces the quotation printed at §§123 ff.
    "without_traveller": {family("AB00003")},
}
PAIRS = list(combinations(SOURCES, 2))
FIELDS = ("chains", "max", "motivating", "same_four", "n4", "n5", "n6", "n7", "n8")
POOLS = ("forward", "reverse")
SEED = 335700


def possible(runs):
    # A necessary condition for a match in ANY treatment is a shared unordered
    # four. Dropped runs cannot affect a test statistic even after reordering.
    sets = defaultdict(list)
    for i, r in enumerate(runs):
        for w in combinations(sorted(set(r["core"])), 4):
            sets[w].append(i)
    used = set()
    for ids in sets.values():
        if len(set(runs[i]["pin"][:2] for i in ids)) > 1:
            used.update(ids)
    return sorted(used)


def permute(words, rng, kind):
    if not kind:
        return words
    w = list(words)
    if kind == "words":
        rng.shuffle(w)
    else:
        assert kind == "blocks"
        i = rng.randrange(2)
        j = i + 2 * ((len(w) - i) // 2)
        parts = [(w[t], w[t + 1]) for t in range(i, j, 2)]
        rng.shuffle(parts)
        w[i:j] = [u for pair in parts for u in pair]
    return tuple(w)


def windows(w):
    for i in range(len(w) - 3):
        used = set()
        for j in range(i, min(i + 8, len(w))):
            if w[j] in used:
                break
            used.add(w[j])
            if j - i >= 3:
                yield i, w[i : j + 1]


def decode(s, k):
    return s["prefix"][k] + "م" + s["core"][k][:2] + "و" + s["core"][k][-1] + s["suffix"][k]


def loc(s, i, n):
    return dict(
        pin=s["pin"],
        family=s["family"],
        at=s["at"][i : i + n],
        local=s["local"][i : i + n],
        gaps=s["gaps"][i : i + n - 1],
        words=[decode(s, j) for j in range(i, i + n)],
        start_in_run=i + 1,
    )


def tables(runs, ids):
    prepped = []
    for i in ids:
        s = runs[i]
        pools = [code for code, excluded in FILTERS.items() if s["family"] not in excluded]
        prepped.append((i, s["pin"][:2], tuple(s["core"]), pools))
    return prepped


def score(prepped, rng=None, kind=None, full=False):
    pools = {k: {src: set() for src in SOURCES} for k in FILTERS}
    hits = defaultdict(list)
    for i, src, words, tags in prepped:
        sets = [pools[p][src] for p in tags]
        for j, seq in windows(permute(words, rng, kind)):
            for group in sets:
                group.add(seq)
            if full:
                hits[src, seq].append((i, j))
    out = {}
    pairs = {}
    for sample, groups in pools.items():
        back = {src: {w[::-1] for w in group} for src, group in groups.items()}
        for left, right in PAIRS:
            for label, target in zip(POOLS, (groups, back)):
                name = sample + "/" + left + "-" + right + "/" + label
                common = groups[left] & target[right]
                if full:
                    pairs[name] = sorted(common, key=lambda p: (-len(p), p))
                counts = Counter(map(len, common))
                # This tests the given order and also any ordering of that quartet.
                four = sum(len(w) == 4 and set(w) == set(PRAISE) for w in common)
                out[name] = [len(common), max(counts, default=0), int(PRAISE in common), four] + [
                    counts[n] for n in range(4, 9)
                ]
    return out, pairs, hits


def run(mode, runs):
    possible_ids = possible(runs)
    p = tables(runs, possible_ids)
    observed, pairs, hits = score(p, full=True)
    all_obs, all_pairs, _ = score(tables(runs, range(len(runs))), full=True)
    assert all_obs == observed and all_pairs == pairs
    details = {}
    m = {}
    for key, seqs in pairs.items():
        sample, both, kind = key.split("/")
        first, second = both.split("-")
        banned = FILTERS[sample]

        def where(src, w):
            return [
                loc(runs[i], j, len(w))
                for i, j in hits[src, w]
                if runs[i]["family"] not in banned
            ]

        details[key] = [
            dict(
                core=w,
                left=where(first, w),
                right=where(second, w if kind == "forward" else w[::-1]),
            )
            for w in seqs
        ]
        assert all(q["left"] and q["right"] for q in details[key])
        m[key] = dict(actual=dict(zip(FIELDS, observed[key])), null={})
    nulls = {}
    for j, k in enumerate(("words", "blocks")):
        r = random.Random(SEED + MODES.index(mode) * 2 + j)
        batch = defaultdict(list)
        for _ in range(DRAWS):
            values, _, _ = score(p, r, k)
            for label, u in values.items():
                batch[label].append(u)
        nulls[k] = batch
        for label, rows in batch.items():
            summaries = {}
            for field, x, ys in zip(FIELDS, observed[label], zip(*rows)):
                high = sum(y >= x for y in ys)
                summaries[field] = dict(
                    mean=sum(ys) / DRAWS,
                    min=min(ys),
                    max=max(ys),
                    ge=high,
                    tail=(high + 1) / (DRAWS + 1),
                )
            m[label]["null"][k] = summaries
    return dict(runs=len(runs), possible=len(p), scans=m), dict(
        chains=details, fields=FIELDS, draws=nulls
    )


def main(ledger):
    inp = load("inflected-details.json.gz")
    assert list(windows(("a", "b", "a", "c", "d", "f"))) == [
        (1, ("b", "a", "c", "d")),
        (1, ("b", "a", "c", "d", "f")),
        (2, ("a", "c", "d", "f")),
    ]
    out = dict(draws=DRAWS, seed=SEED, filters={k: sorted(g) for k, g in FILTERS.items()})
    records = {}
    for mode in MODES:
        out[mode], records[mode] = run(mode, inp[mode]["runs"])
    save(records, ledger)
    return out


if __name__ == "__main__":
    write(main(sys.argv[1]), sys.argv[2])
