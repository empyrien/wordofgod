"""Retrieval from explicitly stated terms; all chapter starts, continuous windows
and order controls. The readings were visible before setting up the test.
"""

from collections import defaultdict, Counter
from itertools import permutations
import sys
import numpy as np
from stage import read
from positions import val
from circle_text import conjunctions
from kawthar import data, groups, load, PAIRS, KNOWN, ORIGINAL
from number_lookup import write
from numpy.lib.stride_tricks import sliding_window_view

SCHEMES = [("written", "written"), ("all", "all"), ("all", "written"), ("lexical", "written")]
MASKS = {
    "5-7": (5, 6, 7),
    "5-8": (5, 6, 7, 8),
    "4-7": (4, 5, 6, 7),
    "4-8": (4, 5, 6, 7, 8),
    "1-2": (1, 2),
    "10": (1, 2, 4, 5, 6, 7, 8),
    "10_no1": (2, 4, 5, 6, 7, 8),
    "10_no4": (1, 2, 5, 6, 7, 8),
    "10_no1no4": (2, 5, 6, 7, 8),
}
TOL = [0, 1, 2, 3, 4, 5]


def calls(source):
    return {
        j + 1: sum(source[x - 1] for x in ids) + d
        for j, (ids, d) in enumerate(zip(PAIRS, KNOWN))
        if d is not None
    }


def shape(mask, indices):
    lo = 1 if mask.startswith("10") else min(indices)
    width = 10 if mask.startswith("10") else max(indices) - lo + 1
    return width, [i - lo for i in indices], lo


def matrix(v, width):
    blocks = [
        sliding_window_view(np.array(w, dtype="int32"), width)
        for w in v.values()
        if len(w) >= width
    ]
    bases = np.cumsum([0] + [len(m) for m in blocks])
    ids = np.array([i for i, w in v.items() if len(w) >= width])
    return np.concatenate(blocks), bases, ids


def locations(ix, bases, ids):
    z = np.searchsorted(bases, ix, side="right") - 1
    return [(int(i), int(j)) for i, j in zip(ids[z], ix - bases[z])]


def test(grid, query, mask, words, drop=None):
    idx = MASKS[mask]
    width, cols, origin = shape(mask, idx)
    m, bases, ids = grid[width]
    included = [(c, query[t]) for c, t in zip(cols, idx) if t != drop]
    a = m[:, [x for x, v in included]]
    b = np.array([v for x, v in included], dtype="int32")
    d = np.max(np.abs(a - b), axis=1)
    true_position = int(bases[list(ids).index(108)]) + origin - 1
    ix = np.flatnonzero(d <= 5)
    locs = locations(ix, bases, ids)
    forms = [tuple(words[ch][j : j + width]) for ch, j in locs]
    assert all(len(w) == width for w in forms)
    start = ix[np.isin(ix, bases[:-1])]
    hits = [int(np.count_nonzero(d[ix] <= t)) for t in TOL]
    distinct = [len({f for f, v in zip(forms, d[ix]) if v <= t}) for t in TOL]
    out = dict(
        width=width,
        slots=[t for t in idx if t != drop],
        n=len(d),
        chapter_starts=len(ids),
        calls=b.tolist(),
        positions=hits,
        distinct=distinct,
        starts=[int(np.count_nonzero(d[start] <= t)) for t in TOL],
        true_error=int(d[true_position]),
        true_signed=(m[true_position, cols] - [query[i] for i in idx]).tolist(),
        examples=[[ch, j + 1, int(dist)] for (ch, j), dist in list(zip(locs, d[ix]))[:10]],
    )
    if drop is not None:
        col = drop - origin
        u = words[108][drop - 1]
        out["dropped"] = drop
        out["drop_results"] = []
        for t in TOL:
            candidates = {f[col] for f, v in zip(forms, d[ix]) if v <= t}
            out["drop_results"].append([len(candidates), u in candidates])
    elif mask in ("4-8", "5-7"):
        # A permutation match within five requires a sorted-values match within five.
        ok = np.max(abs(np.sort(a, axis=1) - np.sort(b)), axis=1) <= 5
        z = a[ok]
        counts = []
        for alt in permutations(b):
            dt = np.max(np.abs(z - alt), axis=1)
            counts.append([int(np.sum(dt <= t)) for t in TOL])
        assert counts[0] == hits
        out["orders"] = dict(
            permutations=len(counts),
            other_with_hits=np.count_nonzero(np.array(counts[1:]), axis=0).tolist(),
            other_total=np.sum(counts[1:], axis=0).tolist(),
            max_other=np.max(counts[1:], axis=0).tolist(),
        )
    return out


def corpus(q, raw, scheme, side, hamza, dagger):
    w = groups(q)
    v = groups(data(q, raw, hamza, scheme, dagger))
    x = groups(data(q, raw, hamza, side, dagger))[112]
    sig = calls(x)
    grids = {width: matrix(v, width) for width in set(shape(k, j)[0] for k, j in MASKS.items())}
    rows = {key: test(grids, sig, key, w) for key in MASKS}
    # Test the same frame with each known constraint removed in turn.
    left = {k: [test(grids, sig, k, w, t) for t in MASKS[k]] for k in ("4-8", "10")}
    dictionary = {}
    coords = defaultdict(set)
    for ch, a in v.items():
        for t, n in zip(w[ch], a):
            coords[n].add(t)
    for j, n in sig.items():
        acceptable = coords.get(n, set())
        dictionary[j] = dict(n=n, choices=len(acceptable), true=w[108][j - 1] in acceptable)
    return dict(rows=rows, omissions=left, dictionary=dictionary)


def inventory(path):
    query = calls(ORIGINAL[112])
    total = defaultdict(Counter)
    exact = defaultdict(lambda: defaultdict(Counter))
    examples = defaultdict(lambda: defaultdict(list))
    anchors = defaultdict(list)
    for mask, slots in MASKS.items():
        width, cols, origin = shape(mask, slots)
        obj = (mask, width, [(c, query[s]) for c, s in zip(cols, slots)])
        for a in range(query[slots[0]] - 5, query[slots[0]] + 6):
            anchors[a].append(obj)
    actual = "انا اعطيناك الكوثر فصل لربك وانحر ان شانئك هو الابتر".split()
    for k, p, t in read(path):
        g = "commentary" if k == "BB00007" else k[:2]
        w = conjunctions(t).split()
        n = len(w)
        nums = list(map(val, w))
        for mask, slots in MASKS.items():
            width, _, _ = shape(mask, slots)
            total[g][mask] += max(n - width + 1, 0)
        for j, y in enumerate(nums):
            if y not in anchors:
                continue
            for mask, width, off in anchors[y]:
                i = j - off[0][0]
                if i < 0 or i + width > n:
                    continue
                dif = []
                for index, u in off:
                    d = nums[i + index] - u
                    if abs(d) > 5:
                        break
                    dif.append(d)
                else:
                    dist = max(map(abs, dif))
                    span = w[i : i + width]
                    m = 0 if mask.startswith("10") else min(MASKS[mask]) - 1
                    same = span == actual[m : m + width]
                    tab = exact[g][mask]
                    for b in (0, 2, 5):
                        if dist <= b:
                            tab[str(b)] += 1
                            if same:
                                tab[str(b) + ".quoted"] += 1
                    if len(examples[g][mask]) < 15:
                        examples[g][mask].append([k, p, i + 1, dif, same])
    return dict(n=total, result=exact, examples=examples)


def run(simple, uth, full, cache):
    out = {}
    for ss, ptr, kind in [(simple, full, "simple"), (uth, uth, "uthmani")]:
        q, raw = load(ss, ptr, kind)
        for a, b in SCHEMES:
            for seat in (False, True):
                for dagger in [False, True] if kind == "uthmani" else [False]:
                    name = ".".join(
                        [kind, "hamza" if seat else "chair", a, b]
                        + (["restored"] if dagger else [])
                    )
                    print(name, flush=True)
                    out[name] = corpus(q, raw, a, b, seat, dagger)
    return dict(tolerance=TOL, chapters=out, inventory=inventory(cache))


if __name__ == "__main__":
    write(run(*sys.argv[1:5]), sys.argv[5])
