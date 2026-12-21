"""Test a single differing position in two adjacent four-word groups.
The unit for permutation controls is the distinct ordered pair.
"""

from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import sys, json
import numpy as np
from verb_calls import X, Y, run as forecast
from stage import read
from positions import val
from circle_text import conjunctions
from balance_score import openiti
from balance_random import draw
from measure_random import TRIALS, SEED
from native_random import delta
from other_balance_calls import total, HALVES, OMIT
from number_lookup import write

LOCK = "35db29aae93fc5410df599d086cd45896a16d0f975f35fd9939f7e13a871ba2b"
CLASSES = ("BH", "BB", "AB", "IT", "omitted")
WIDTHS = ("19", "same", "free")


def label(k):
    return "omitted" if k in OMIT or k == "BB00032" else k[:2]


def rows(cache, extra, folder):
    for source in [read(cache), read(extra), openiti(folder)]:
        for k, i, t in source:
            yield label(k), k, i, tuple(conjunctions(t).split())


def value(x, y):
    return (total(y) - total(x)) == 2 * total(x[:2])


def triple(a):
    return [total(a[:2]), total(a), len("".join(a))]


def before(k, n, w):
    assert (k, n) == ("BB00004", 568)
    assert list(w[8:16]) == X + Y
    out = {}
    for shift in range(-1, 2):
        x = w[8 + shift : 12 + shift]
        y = w[12 + shift : 16 + shift]
        out[shift] = [triple(x), triple(y), value(x, y)]
    return dict(
        left=list(w[4:8]),
        right=list(w[16:20]),
        shifts=out,
        left_value=val(w[6]),
        right_value=val(w[18]),
        grammatical=w[16] == "الله",
        right_success=val(w[18]) == 766 and w[16:18] == ("الله", "او") and w[19] == "وتكبرون",
        left_success=val(w[6]) == 328 and w[4:6] == ("الله", "او") and w[7] == "وتكبرون",
    )


def adjacent(paths):
    seen = {c: defaultdict(list) for c in CLASSES}
    at_goal = defaultdict(list)
    example = None
    for cls, k, n, w in rows(*paths):
        if k == "BB00004" and n == 568:
            example = before(k, n, w)
        lengths = list(map(len, w))
        for i in range(len(w) - 7):
            left = sum(lengths[i : i + 4])
            right = sum(lengths[i + 4 : i + 8])
            target = left == right == 19
            if not target and w[i] != w[i + 4] and w[i + 1] != w[i + 5]:
                continue
            same = (
                (w[i] == w[i + 4])
                + (w[i + 1] == w[i + 5])
                + (w[i + 2] == w[i + 6])
                + (w[i + 3] == w[i + 7])
            )
            if same == 4 or (same != 3 and not target):
                continue
            x, y = w[i : i + 4], w[i + 4 : i + 8]
            if total(x) < 1 or total(y) < 1:
                continue
            group = "omitted" if x in HALVES or y in HALVES else cls
            if target and value(x, y):
                at_goal[group].append((k, n, i + 1, same, total(x), total(y)))
            if same != 3:
                continue
            tags = []
            for j in (-1, 0, 1):
                if i + j < 0 or i + j + 8 > len(w):
                    continue
                a, b = w[i + j : i + j + 4], w[i + j + 4 : i + j + 8]
                if total(a) < 1 or total(b) < 1:
                    continue
                if value(a, b):
                    tags.append(
                        (j, len("".join(a)), len("".join(b)), sum(u == v for u, v in zip(a, b)))
                    )
            seen[group][x, y].append([k, n, i + 1, tags])
    assert example
    return seen, at_goal, example


def width(x, y, scope):
    a, b = len("".join(x)), len("".join(y))
    return scope == "free" or (a == b and ((scope == "same" and 16 <= a <= 22) or a == 19))


def varying(x, y):
    return next(i for i in range(4) if x[i] != y[i])


def frames(keys):
    # Choose two different labels from the same set of observed substitutions.
    # Expected number over a common permutation of the labels within each frame.
    by = defaultdict(list)
    for x, y in keys:
        j = varying(x, y)
        by[j, x[:j], x[j + 1 :]].append((x, y))
    expected = 0
    examples = []
    for pairs in by.values():
        vocab = {t for pair in pairs for t in pair}
        freq = Counter(total(t) for t in vocab)
        possible = sum(freq[total(t) + 2 * total(t[:2])] for t in vocab)
        n = len(vocab)
        expected += len(pairs) * possible / (n * (n - 1))
        if any(value(a, b) for a, b in pairs):
            examples.append([n, possible, len(pairs), sum(value(a, b) for a, b in pairs)])
    return dict(groups=len(by), expected=expected, positive=examples)


def inspect(book, scope):
    keys = [(x, y) for x, y in book if width(x, y, scope)]
    shifts = Counter()
    places = []
    steps = set()
    pairs = set()
    variants = Counter()
    for x, y in keys:
        j = varying(x, y)
        variants[j + 1] += 1
        for k, n, i, tags in book[x, y]:
            for off, a, b, repeats in tags:
                shifts[off] += 1
                if off == 0:
                    steps.add((k, n, i))
                    places.append([k, n, i, j + 1, total(x), total(y), tags])
                    pairs.add((x[j], y[j]))
    runs = [(k, n, i, i + 8) for k, n, i in sorted(steps) if (k, n, i + 4) in steps]
    return keys, dict(
        n=len(keys),
        occurrences=sum(len(book[key]) for key in keys),
        slot=variants,
        arithmetic_inc_shift=shifts,
        matched=sum(value(x, y) for x, y in keys),
        substitutions=len(pairs),
        locations=places,
        two_successive_steps=runs,
        controls=frames(keys),
    )


def randomize(w, keys, family=False):
    # Stream integer-exact dot products. If family, permit any of three
    # internal cut points and ±1, ±2, ±3. Any of the four varying slots can win.
    cuts = range(1, 4) if family else [2]
    factors = (-3, -2, -1, 1, 2, 3) if family else [2]
    sums = np.zeros(TRIALS, dtype=np.int32)
    if not keys:
        return sums
    mat = np.stack([delta(x, y, j, m) for x, y in keys for j in cuts for m in factors])
    assert max(abs(mat).sum(axis=1)) * 1000 < 2**24
    fast = mat.T.astype(np.float32).copy()
    for a in range(0, TRIALS, 256):
        z = w[a : a + 256]
        hit = z.astype(np.float32) @ fast == 0
        if a == 0:
            assert np.array_equal(hit[:3], z[:3] @ mat.T == 0)
        sums[a : a + len(z)] = hit.sum(axis=1)
    return sums


def stats(counts):
    return dict(
        mean=float(counts.mean()), any=int((counts > 0).sum()), multiple=int((counts >= 2).sum())
    )


def run(paths, calls):
    b = Path(calls).read_bytes()
    assert sha256(b).hexdigest() == LOCK and json.loads(b) == forecast(paths[0])
    seen, all_hits, example = adjacent(paths)
    tables = defaultdict(dict)
    prepared = {}
    for c, g in seen.items():
        for s in WIDTHS:
            prepared[c, s], tables[c][s] = inspect(g, s)
    controls = {}
    for policy in ["all", "within_magnitude"]:
        w = draw(policy)
        part = {}
        for s in WIDTHS:
            all_counts = np.zeros(TRIALS, dtype=np.int32)
            part[s] = {}
            for c in CLASSES:
                nums = randomize(w, prepared[c, s])
                part[s][c] = stats(nums)
                if c != "omitted":
                    all_counts += nums
            part[s]["pooled"] = stats(all_counts)
        keys = [key for c in CLASSES if c != "omitted" for key in prepared[c, "19"]]
        part["any_related_at_19"] = stats(randomize(w, keys, True))
        controls[policy] = part
    return dict(
        calls=LOCK,
        seed=SEED,
        trials=TRIALS,
        example=example,
        arithmetic_at_19=all_hits,
        tables=tables,
        controls=controls,
    )


if __name__ == "__main__":
    write(run(sys.argv[1:4], sys.argv[4]), sys.argv[5])
