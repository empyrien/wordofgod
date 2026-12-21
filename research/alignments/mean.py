"""How much does the arithmetic average narrow down a missing word or group?"""

from collections import Counter
from itertools import combinations, product
from math import comb
from pathlib import Path
import sys

import numpy as np

from chart import WORD
from greatest import SEVEN, SIX, BLOCK
from omissions import wordsums, rows_for, digest
from sentences import save, idx, alpha
from six_orders import sets
from materials import family
from two_scales import num
from refrain_factor import keys

SOURCE = Path(__file__).resolve().parents[1] / "order-clues/bridge-titles.txt"
ACTUAL = [x[2:] for x in SIX]
K = 99999
LABELS = ["penult", "fixed", "member"]
MASKS = ["any", "exact", "four"]


def masks(title, mode):
    if mode == "any":
        return True
    if mode == "four":
        return all(v.startswith("الا") and len(v) == 6 for v in title)
    return all(v.startswith("الا") for v in title) and sorted(map(len, title)) == [
        5,
        5,
        6,
        6,
        6,
        6,
    ]


def count_sets(pool, locked, mode, check=False):
    pending = tuple(q for q in sorted(pool) if q not in locked and q.startswith("ا"))
    total = 666 - sum(num(w) for w in locked)
    amount = 6 - len(locked)
    need = 2 if mode == "exact" else 0
    # Count unlabelled choices of distinct words, including equal values.
    sums = Counter({(0, 0, 0): 1})
    counts = Counter(map(len, pending))
    ways = comb(counts[3], need) * comb(counts[4], amount - need)
    for w in pending:
        if len(w) not in [3, 4]:
            continue
        val = num(w)
        short = int(len(w) == 3)
        if short > need:
            continue
        for (i, z, v), n in list(sums.items()):
            if (
                i < amount
                and z + short <= need
                and i + 1 - z - short <= amount - need
                and v + val <= total
            ):
                sums[i + 1, z + short, v + val] += n
    successes = sums[amount, need, total]
    if check:
        valid = [
            group
            for group in combinations(pending, amount)
            if sorted(map(len, group)) == [3] * need + [4] * (amount - need)
        ]
        assert len(valid) == ways
        assert successes == sum(sum(map(num, g)) == total for g in valid)
    return dict(
        sets=ways,
        hits=successes,
        locked_known=all(x in pool for x in locked),
        missing=[v for v in ACTUAL if v not in locked and v not in pool],
        contains_observed=mode == "exact"
        and all(v in pool for v in ACTUAL if v not in locked),
    )


def hide(pool, mode):
    out = []
    values = wordsums(SIX)
    for j, w in enumerate(ACTUAL):
        # With the penultimate word hidden, the other five sum to five copies
        # of the missing value. At any other slot the penultimate stays fixed.
        subtotal = sum(values) - values[j]
        goal = subtotal // 5 if j == 4 else 6 * values[4] - subtotal
        assert goal == values[j]
        allowed = sorted(
            s
            for s in pool
            if s.startswith("ا")
            and (s == w or s not in ACTUAL)
            and len(s) == (len(w) if mode == "exact" else 4)
        )
        hits = [v for v in allowed if num(v) == goal]
        out.append(
            dict(
                position=j + 1, goal=goal, n=len(allowed), hits=hits, contains=w in hits
            )
        )
    return out


def inventories(dictionary):
    out = {}
    for name, pool in dictionary.items():
        out[name] = dict(
            n=len(pool),
            sha=digest(sorted(pool)),
            lengths=Counter(map(len, pool)),
            modes={},
        )
        for mode in ("exact", "four"):
            out[name]["modes"][mode] = dict(
                two=count_sets(pool, ACTUAL[-2:], mode),
                one=count_sets(pool, ACTUAL[-2:-1], mode),
                hidden=hide(pool, mode),
            )
    return out


def spelling():
    out = []
    for sh, ya, h, art in product((False, True), repeat=4):
        v = [a + int(h) + 31 * art for a in wordsums(SIX)]
        # Same extra hamza convention at all six word starts.
        if sh:
            v[1] += 7
            v[2] += 30
        if ya:
            v[4] -= 9
            v[5] -= 9
        out.append(
            dict(
                shadda=sh,
                final_alif=ya,
                extra_hamza=h,
                article=art,
                values=v,
                total=sum(v),
                residual=sum(v) - len(v) * v[-2],
            )
        )
    return out


def encode(words):
    matrix = np.zeros((len(words), len(alpha)), np.int32)
    for i, w in enumerate(words):
        for x in w[2:]:
            matrix[i, idx[x]] += 1
    return matrix


def criteria(vals):
    total = vals.sum(axis=-1, dtype=np.int32)
    size = vals.shape[-1]
    return np.stack(
        [
            total == size * vals[..., -2],
            total == 111 * size,
            np.any(total[..., None] == vals * size, axis=-1),
        ],
        axis=-1,
    )


def diagnostics(v):
    return dict(
        real=int(v[0]),
        total=len(v),
        ties=int((v[1:] == v[0]).sum()),
        higher=int((v[1:] > v[0]).sum()),
        upper=float((v >= v[0]).mean()),
        mean=float(v[1:].mean()),
    )


def labels(summary):
    return {lab: diagnostics(summary[:, j]) for j, lab in enumerate(LABELS)}


def simulations(collection, k=K):
    """One shuffled alphabet at a time for the entire comparative collection."""
    options = sorted(collection)
    mats = np.array([encode(t) for t in options])
    filters = {mode: np.array([masks(t, mode) for t in options]) for mode in MASKS}
    ref = encode(SIX)
    original = encode(SEVEN)
    tests = {}
    for name, seed, restr in [("matched", 182641, True), ("free", 182642, False)]:
        a = keys(k, seed, restr)
        assert list(a[0] @ ref.T) == wordsums(SIX)
        source = a @ original.T
        target = a @ ref.T
        candidates = np.stack(
            [criteria(np.delete(source, j, axis=1)) for j in range(1, 6)], axis=1
        )
        correct = (candidates.sum(axis=1) == 1) & candidates[:, 0]
        scores = {mode: np.zeros((len(a), 3), dtype=np.int32) for mode in MASKS}
        for lo in range(0, len(a), 300):
            block = a[lo : lo + 300]
            values = (block @ mats.reshape((-1, len(alpha))).T).reshape(
                len(block), len(options), 6
            )
            hit = criteria(values)
            for mode, mask in filters.items():
                scores[mode][lo : lo + len(block)] = hit[:, mask, :].sum(axis=1)
        tests[name] = dict(
            quote=labels(criteria(target)),
            omission=labels(correct),
            sets={m: labels(data) for m, data in scores.items()},
        )
    return tests


def run(folder, original, related, path):
    small = set(ACTUAL + ["امنع", "ازل", "ارحم", "ابهر", "اجدر", "اكرم"])
    for length in (1, 2):
        for mode in ("exact", "four"):
            count_sets(small, ACTUAL[-2:][:length], mode, check=True)
    pools = {
        "chart": set(WORD.values()),
        "prior": {v[2:] for v in SOURCE.read_text().split()},
    }
    combined = set()
    by_author = {}
    for label, source in sets(folder, original, related, path):
        if label == "BRL":
            continue
        rows = list(source)
        if label in ("BB", "BH"):
            pools[label] = {
                w[2:]
                for k, n, t in rows
                if family(k) not in BLOCK
                for w in t.split()
                if w.startswith("الا") and len(w) in (5, 6)
            }
        slots = rows_for(rows)
        if label in ("BB", "BH"):
            pools[label + "_runs"] = {
                w[2:]
                for seq, loc in slots.items()
                if any(family(k) not in BLOCK for k, n, i in loc)
                for w in seq
                if w.startswith("الا") and len(w) in (5, 6)
            }
            combined.add(label)
        by_author[label] = {
            t: loc for t, loc in slots.items() if len(t) == len(set(t)) == 6
        }
    assert len(pools["prior"]) == 191 and len(pools["chart"]) == 355
    refs = sorted(set.union(*(set(by_author[z]) for z in combined)))
    assert SIX in refs

    # The staging alphabet preserves one do-chashmi heh in each collection.
    # Keep rejected types visible. Folding them into standard heh gives an
    # already present word. It cannot add a new type in these vocabularies.
    from sentences import ab

    excluded = {}
    for name, pool in pools.items():
        invalid = {w for w in pool if set(w) - set(ab)}
        excluded[name] = sorted(invalid)
        assert all(w.replace("ھ", "ه") in pool for w in invalid)
        pool.difference_update(invalid)

    def entry(t, loc):
        q = wordsums(t)
        return dict(
            sites=loc,
            values=q,
            counts=criteria(np.array(q, dtype=np.int32)).tolist(),
            corrected=masks(t, "exact"),
            allfour=masks(t, "four"),
            source=set(t) == set(SIX),
        )

    return dict(
        spellings=spelling(),
        exclusions=excluded,
        inventories=inventories(pools),
        sources={
            name: {digest(t): entry(t, loc) for t, loc in m.items()}
            for name, m in by_author.items()
        },
        totals={tag: sum(masks(e, tag) for e in refs) for tag in MASKS},
        simulations=simulations(refs),
    )


if __name__ == "__main__":
    save(Path(sys.argv[5]) / "mean.json.gz", run(*sys.argv[1:5]))
