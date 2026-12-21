"""Matched passage exchanges in two source collections and one commentary collection.

The rolling hash only narrows the comparison. Verify the literal tuples inside
every hash group. Within the statistic each unordered signed difference votes once.
"""

from array import array
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import json, sys
import numpy as np
from stage import read
from positions import val
from partners import ab, idx, alpha

WEIGHTS = np.array([ab[x] for x in alpha], dtype=np.int32)
DRAWS = 9999


@lru_cache(None)
def glyphs(w):
    return tuple(sorted(idx[g] for g in w))


def difference(a, b):
    x, y = Counter(glyphs(a)), Counter(glyphs(b))
    return tuple(sorted((tuple(sorted((x - y).elements())), tuple(sorted((y - x).elements())))))


def display(d):
    return ["".join(alpha[i] for i in arr) for arr in d]


EXCLUDE = difference("محمد", "نبيل")


def encode(cache, author):
    vocab = {}
    ids = array("I")
    paragraph = array("I")
    loc = []
    for k, i, t in read(cache):
        if not k.startswith(author):
            continue
        w = t.split()
        if len(w) < 5:
            continue
        p = len(loc)
        loc.append((k, i, len(ids)))
        ids.extend(vocab.setdefault(s, len(vocab)) for s in w)
        paragraph.extend([p] * len(w))
    admissible = np.asarray([len(s) >= 2 and val(s) > 0 for s in vocab], dtype=bool)
    return (
        np.frombuffer(ids, dtype=np.uint32),
        np.frombuffer(paragraph, dtype=np.uint32),
        loc,
        list(vocab),
        admissible,
    )


def groups(data, r):
    ids, para, loc, vocab, eligible = data
    mask = eligible[ids[r:-r]] & (para[: -2 * r] == para[2 * r :])
    z = np.flatnonzero(mask) + r
    fingerprints = np.zeros(len(z), dtype=np.uint64)
    for offset in range(-r, r + 1):
        if not offset:
            continue
        fingerprints *= np.uint64(1099511628211)
        fingerprints += ids[z + offset] + 1
    order = np.argsort(fingerprints, kind="stable")
    z = z[order]
    fingerprints = fingerprints[order]
    # Keep only blocks of size >=2 with a change of middle token.
    diff = fingerprints[1:] != fingerprints[:-1]
    changed = np.flatnonzero(~diff & (ids[z[1:]] != ids[z[:-1]]))
    boundaries = np.r_[0, np.flatnonzero(diff) + 1, len(z)]
    for b in np.unique(np.searchsorted(boundaries, changed, side="right") - 1):
        actual = defaultdict(lambda: defaultdict(dict))
        for p in z[boundaries[b] : boundaries[b + 1]]:
            p = int(p)
            key = ids[p - r : p].tobytes() + ids[p + 1 : p + 1 + r].tobytes()
            pin, i, start = loc[para[p]]
            actual[key][vocab[ids[p]]].setdefault(pin, (pin, i, p - start + 1))
        for g in actual.values():
            if len(g) > 1:
                yield g


def two_works(d, e):
    # Return a deterministic witness with different inventory labels.
    (k, x), (l, y) = next(iter(d.items())), next(iter(e.items()))
    if k != l:
        return x, y
    if len(d) > 1:
        return next(iter(v for h, v in d.items() if h != k)), y
    if len(e) > 1:
        return x, next(iter(v for h, v in e.items() if h != l))
    return None


def observe(buckets, save):
    all_pairs = set()
    active = set()
    same = Counter()
    by_diff = defaultdict(dict)
    stats = Counter()
    nframes = 0
    for group in buckets:
        eligible = False
        lengths = defaultdict(list)
        for t in group:
            lengths[len(t)].append(t)
        for choices in lengths.values():
            for a, b in combinations(sorted(choices), 2):
                witness = two_works(group[a], group[b])
                if not witness:
                    continue
                if glyphs(a) == glyphs(b):
                    stats["permutation_or_variants"] += 1
                    continue
                eligible = True
                d = difference(a, b)
                active.add(d)
                all_pairs.add((a, b))
                stats["eligible_context_pairs"] += 1
                if d == EXCLUDE:
                    stats["known_context_pairs"] += 1
                if val(a) != val(b):
                    continue
                same[(a, b)] += 1
                entry = by_diff[d].setdefault(
                    (a, b), dict(words=[a, b], value=val(a), example=witness, contexts=0)
                )
                entry["contexts"] += 1
        nframes += int(eligible)
    results = {
        "distinct_contexts": nframes,
        "counts": dict(stats),
        "word_pairs": len(all_pairs),
        "word_pairs_equal": len(same),
        "differences_all": len(active),
        "differences_without_known": len(active - {EXCLUDE}),
        "equal_all": len(by_diff),
        "equal_without_known": len(set(by_diff) - {EXCLUDE}),
        "has_excluded": EXCLUDE in by_diff,
    }
    if save:
        results["matches"] = [
            dict(
                delta=display(d), known=d == EXCLUDE, entries=[values[k] for k in sorted(values)]
            )
            for d, values in sorted(by_diff.items())
        ]
    return results, active - {EXCLUDE}, set(by_diff) - {EXCLUDE}


def shuffled(blocked):
    rng = np.random.Generator(np.random.PCG64(677913 if blocked else 677912))
    values = np.empty((DRAWS, 28), dtype=np.int32)
    for q in values:
        if blocked:
            for j in range(0, 28, 9):
                q[j : j + 9] = rng.permutation(WEIGHTS[j : j + 9])
        else:
            q[:] = rng.permutation(WEIGHTS)
    return np.ascontiguousarray(values.T)


def calibrate(diffs, values, measured):
    hits = np.zeros(DRAWS, dtype=np.int32)
    y = 0
    for u, v in sorted(diffs):
        total = values[u[0]].copy()
        for j in u[1:]:
            total += values[j]
        for j in v:
            total -= values[j]
        hits += total == 0
        y += sum(int(WEIGHTS[j]) for j in u) == sum(int(WEIGHTS[j]) for j in v)
    assert measured == y
    upper = int((hits >= y).sum())
    return dict(
        mean=float(hits.mean()),
        at_least=upper,
        tail=(1 + upper) / (1 + DRAWS),
        range=[int(hits.min()), int(hits.max())],
        histogram=sorted(Counter(map(int, hits)).items()),
    )


def run(primary, secondary):
    keys = {n: shuffled(n == "decades") for n in ("all", "decades")}
    result = {
        "draws": DRAWS,
        "excluded": display(EXCLUDE),
        "table": dict(zip(alpha, WEIGHTS.tolist())),
    }
    matches = {}
    for a in ("BB", "BH", "AB"):
        v = encode(secondary if a == "AB" else primary, a)
        result[a] = {}
        for r in [4] if a == "AB" else [4, 6, 2]:
            row, d, e = observe(groups(v, r), save=r == 4)
            result[a][r] = row
            if r == 4:
                matches[a] = e
                row["controls"] = {k: calibrate(d, m, len(e)) for k, m in keys.items()}
                row["conservative"] = max(t["tail"] for t in row["controls"].values())
            print(
                a,
                r,
                row["word_pairs"],
                row["differences_without_known"],
                row["equal_without_known"],
                row.get("conservative"),
                flush=True,
            )
        del v
    p = 0.0
    for i, a in enumerate(sorted(["BB", "BH"], key=lambda a: result[a][4]["conservative"])):
        p = min(1.0, max(p, (2 - i) * result[a][4]["conservative"]))
        result[a][4]["holm"] = p
    result["both_excluding_known"] = [display(d) for d in sorted(matches["BB"] & matches["BH"])]
    return result


if __name__ == "__main__":
    data = run(sys.argv[1], sys.argv[2])
    Path(sys.argv[3]).write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )
