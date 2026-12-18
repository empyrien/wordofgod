"""Do two letter-conserving pairs share a single order, or extend a second block?
Fast necessary and sufficient test: multiset of ordered letter pairs.
"""

from collections import defaultdict, Counter
from itertools import combinations, product, permutations
from pathlib import Path
from math import comb
import sys
import numpy as np
from sentences import save
from anywhere import matching_keys, groups_keys, index, classify, spans, maps_in
from materials import cache


def cross(path):
    table, sources, counts, times = index(path)
    keys = list(table)
    del table
    alphabet = sorted(set("".join(word for _, word in keys).replace(" ", "")))
    tr = str.maketrans(dict(zip(alphabet, range(1, len(alphabet) + 1))) | {" ": None})
    joined = b"".join(s.translate(tr).encode("latin1") for _, s in keys)
    letters = np.frombuffer(joined, dtype="u1").reshape(-1, 15)
    flat = groups_keys(letters, [list(range(15))])
    pairs = []
    for i, j in matching_keys(flat, flat):
        if i == j or keys[i][0] != 0 or keys[j][0] != 1:
            continue
        if classify(i, j, keys, sources) == "BB-BH":
            pairs.append((keys[i][1], keys[j][1]))
    assert len(set(pairs)) == len(pairs) == 2794
    return sorted(pairs)


def successors(path, pairs):
    wanted = [set(w[i] for w in pairs) for i in range(2)]
    visits = [defaultdict(list), defaultdict(list)]
    for k, n, t in cache(path):
        if k == "BB00506":
            continue
        side = int(k.startswith("BH"))
        for i, j, p in spans(t):
            if p not in wanted[side]:
                continue
            w = t.split()
            ends = {}
            size = 0
            for pos in range(j, len(w)):
                size += len(w[pos])
                if size in (15, 19) and pos >= j + 2:
                    ends[size] = tuple(w[j : pos + 1])
                if size >= 19:
                    break
            visits[side][p].append(((k, n, i, j), ends))
    return visits


def extensions(pairs, visits):
    totals = {15: Counter(), 19: Counter()}
    rows = []
    for i, (a, b) in enumerate(pairs):
        stats = defaultdict(set)
        for (left, c), (r, d) in product(visits[0][a], visits[1][b]):
            for n, t in totals.items():
                t["occurrences"] += 1
                if n not in c or n not in d:
                    continue
                stats[n].add("both")
                t["both_occurrences"] += 1
                p, q = c[n], d[n]
                s, u = "".join(p), "".join(q)
                if sorted(s) != sorted(u):
                    continue
                if s == u:
                    tag = "identical"
                elif sorted(p) == sorted(q):
                    tag = "reordered_words"
                elif set(p).isdisjoint(q):
                    tag = "disjoint"
                else:
                    tag = "partial"
                stats[n].add(tag)
                rows.append(dict(pair=i + 1, left=left, right=r, cells=n, tag=tag))
        for n, flags in stats.items():
            totals[n].update(flags)
    return dict(totals=totals, hits=rows)


def assignments(first, second):
    x, y = (
        list(zip(*[row[ix].replace(" ", "") for row in [first, second]]))
        for ix in range(2)
    )
    assert Counter(x) == Counter(y)
    groups = sorted(set(x))
    for prod in product(
        *(permutations([i for i, ch in enumerate(x) if ch == g]) for g in groups)
    ):
        z = {g: iter(positions) for g, positions in zip(groups, prod)}
        yield tuple(next(z[ch]) for ch in y)


def common(pairs):
    seq = [s.replace(" ", "") for p in pairs for s in p]
    abc = sorted(set("".join(seq)))
    tr = str.maketrans(dict(zip(abc, range(1, len(abc) + 1))))
    data = b"".join(s.translate(tr).encode("latin1") for s in seq)
    arr = (
        np.frombuffer(data, dtype=np.uint8).reshape(len(pairs), 2, 15).astype(np.uint16)
    )
    for i in range(1, len(pairs)):
        joined = arr[:i] * 256 + arr[i]
        joined.sort(axis=2)
        ids = np.flatnonzero((joined[:, 0] == joined[:, 1]).all(axis=1))
        for j in ids:
            yield int(j), i


def check(out):
    q, a, maps = maps_in(out)
    x = "abcdefghijklmno"
    y = "".join(x[i] for i in maps[41])
    pairs = [(q, a), (x, y), (x, x)]
    assert list(common(pairs)) == [(0, 1)]
    assert list(assignments(*pairs[:2])) == [maps[41]]
    # Detectable even when all letters repeat in the second pair.
    assert set(assignments((q, a), ("k" * 15, "k" * 15))) == set(maps)


def run(path, out):
    check(out)
    pairs = cross(path)
    visits = successors(path, pairs)
    locs = [[[loc for loc, _ in visits[j][p[j]]] for j in (0, 1)] for p in pairs]
    assert all(all(items) for items in locs)
    defs = [{v[0] for v in pairs_here[0]} for pairs_here in locs]
    defh = [{v[0] for v in pairs_here[1]} for pairs_here in locs]
    texts = [tuple(w.replace(" ", "") for w in pair) for pair in pairs]
    words = [set(pair[0].split() + pair[1].split()) for pair in pairs]

    def separate(i, j):
        return len(defs[i] | defs[j]) >= 2 and len(defh[i] | defh[j]) >= 2

    def distinct(i, j):
        return all(len(set(w)) >= 7 for w in texts[i] + texts[j]) and all(
            u != v for u, v in zip(texts[i], texts[j])
        )

    def allowed(i, j):
        return words[i].isdisjoint(words[j]) and separate(i, j) and distinct(i, j)

    # Pre-filter the denominator once rather than count successes after seeing them.
    diverse = [i for i, t in enumerate(texts) if len(set(t[0])) >= 7]
    n = sum(allowed(i, j) for i, j in combinations(diverse, 2))
    events = []
    for i, j in common(pairs):
        info = dict(
            one=i + 1,
            two=j + 1,
            records=separate(i, j),
            letters=distinct(i, j),
            words=words[i].isdisjoint(words[j]),
        )
        if allowed(i, j):
            compatible = list(assignments(pairs[i], pairs[j]))
            n_reuse = 0
            extras = []
            for m in compatible:
                for k, (a, b) in enumerate(texts):
                    if not (allowed(i, k) and allowed(j, k)):
                        continue
                    if "".join(a[z] for z in m) == b and all(
                        any(
                            len(set(abc)) == 3
                            for abc in product(*[side[h] for h in [i, j, k]])
                        )
                        for side in (defs, defh)
                    ):
                        n_reuse += 1
                        extras.append([k + 1, [z + 1 for z in m]])
            info.update(
                maps=[[v + 1 for v in m] for m in compatible],
                reuse=n_reuse,
                third=extras,
            )
        events.append(info)
    return dict(
        count=len(pairs),
        occurrences=[sum(len(u[i]) for u in locs) for i in range(2)],
        candidates=comb(len(pairs), 2),
        distinct_letters=len(diverse),
        strict=n,
        events=events,
        locations=locs,
        extensions=extensions(pairs, visits),
    )


if __name__ == "__main__":
    out = Path(sys.argv[2])
    save(out / "consistency.json.gz", run(sys.argv[1], out))
