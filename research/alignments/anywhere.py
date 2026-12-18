"""Every transfer of a letter order from the 15-letter question, without a location limit.
Original strings remain local. Results give source coordinates and counts.
"""

from collections import Counter, defaultdict
from math import factorial
from pathlib import Path
import sys

import numpy as np

from sentences import save
from materials import cache, load

N = 15
B = 10**6
FACTORIAL = factorial(N)


def maps_in(path):
    d = load(Path(path) / "fifteen.json")
    q, a = (d["source"][label].replace(" ", "") for label in ["question", "answer"])
    maps = sorted(tuple(i - 1 for i in row) for row in d["all_maps"])
    assert len(set(maps)) == 96
    assert all("".join(q[i] for i in row) == a for row in maps)
    return q, a, maps


def spans(t):
    words = t.split()
    i = total = 0
    for j, w in enumerate(words):
        total += len(w)
        while total > N:
            total -= len(words[i])
            i += 1
        if total == N and j >= i + 2:
            yield i + 1, j + 1, " ".join(words[i : j + 1])


def blocks(q, a):
    groups = []
    for c in sorted(set(q), key=lambda c: (-q.count(c), c)):
        groups.append(
            tuple(tuple(i for i, x in enumerate(s) if x == c) for s in (q, a))
        )
    assert [len(slot) for slot, _ in groups] == [3, 2, 2, 2, 2, 1, 1, 1, 1]
    return groups


def mismatches(u, v):
    if u == v:
        return 0
    return sum((Counter(u) - Counter(v)).values())


def distance(s, t, groups):
    return sum(
        mismatches("".join(s[i] for i in left), "".join(t[i] for i in right))
        for left, right in groups
    )


def verify(q, a, maps):
    assert distance(q, a, blocks(q, a)) == 0
    assert len(list(spans("متي يكون موت ا ق اس ي"))) == 1
    assert len(list(spans("يموت يوم كان يقاس ت"))) == 1
    x = list("abcdefghijklmno")
    y = [x[i] for i in maps[8]]
    assert distance(x, y, blocks(q, a)) == 0
    for k in range(16):
        p = "Z" * k + "".join(y[k:])
        assert distance(x, p, blocks(q, a)) == k
    for s, t in [
        (q, a),
        ("a" * 15, "a" * 15),
        ("a" * 12 + "abb", "abc" * 5),
        ("aabc" * 3 + "def", "dbce" * 3 + "xyz"),
    ]:
        assert distance(s, t, blocks(q, a)) == min(
            sum(s[i] != z for i, z in zip(m, t)) for m in maps
        )


def index(path):
    times = Counter()
    by = {}
    sources = []
    counts = Counter()
    for k, n, t in cache(path):
        if k == "BB00506":
            continue
        ii = 0 if k.startswith("BB") else 1
        doc = int(k[2:]) + ii * B
        for i, j, phrase in spans(t):
            counts[k[:2]] += 1
            s = (ii, phrase)
            if s in by:
                z = by[s]
                if sources[z] != doc:
                    sources[z] = -1
            else:
                by[s] = len(sources)
                sources.append(doc)
                times[k[:2]] += 1
    return by, sources, dict(counts), dict(times)


def multiplicity(key):
    prod = 1
    for count in Counter(key).values():
        prod *= factorial(count)
    return prod


def matching_keys(left, right):
    # Compact exact index. Sorted keys are contiguous byte strings of fixed width.
    # A small Python table avoids an array of millions of list objects.
    nxt = np.empty(len(left), dtype=np.int32)
    heads = {}
    for i, key in enumerate(left):
        nxt[i] = heads.get(key, -1)
        heads[key] = i
    for j, key in enumerate(right):
        i = heads.get(key, -1)
        while i >= 0:
            yield i, j
            i = int(nxt[i])


def groups_keys(letters, slots):
    ordered = [np.sort(letters[:, p], axis=1) for p in slots]
    raw = np.ascontiguousarray(np.column_stack(ordered))
    step = raw.shape[1]
    return raw.view(f"S{step}").ravel()


def classify(i, j, keys, sources):
    if sources[i] == sources[j] and sources[i] >= 0:
        return None
    if i == j:
        return None
    x, y = keys[i][1], keys[j][1]
    if x.replace(" ", "") == y.replace(" ", ""):
        return None
    if not set(x.split()).isdisjoint(y.split()):
        return None
    return (
        "B"
        + ("B" if keys[i][0] == 0 else "H")
        + "-B"
        + ("B" if keys[j][0] == 0 else "H")
    )


def passage(pair, orders, keys):
    _, x = keys[pair[0]]
    _, y = keys[pair[1]]
    s, t = x.replace(" ", ""), y.replace(" ", "")
    miss = [sum(s[i] != a for i, a in zip(row, t)) for row in orders]
    good = [list(j + 1 for j in row) for row, m in zip(orders, miss) if m == min(miss)]
    return dict(miss=min(miss), maps=good)


def recount(path, wanted):
    coords = defaultdict(list)
    for k, n, t in cache(path):
        if k == "BB00506":
            continue
        ii = 0 if k.startswith("BB") else 1
        for i, j, p in spans(t):
            if (ii, p) in wanted:
                coords[wanted[ii, p]].append([k, n, i, j])
    return coords


def count(path, out):
    q, a, maps = maps_in(out)
    verify(q, a, maps)
    groups = blocks(q, a)
    table, sources, counts, times = index(path)
    keys = list(table)
    del table
    print(counts, times, len(keys), flush=True)
    alphabet = sorted(set("".join(word for _, word in keys).replace(" ", "")))
    assert len(alphabet) < 255
    # Translate whole joined strings once to convert Arabic to compact byte keys.
    canon = str.maketrans(
        dict(zip(alphabet, range(1, len(alphabet) + 1))) | {" ": None}
    )
    joined = b"".join(s.translate(canon).encode("latin1") for _, s in keys)
    letters = np.frombuffer(joined, dtype="u1").reshape(-1, N)
    assert len(letters) == len(keys)
    eligible = Counter()
    expected = Counter()
    allbags = Counter()
    pairs = []
    flat = groups_keys(letters, [list(range(N))])
    for i, j in matching_keys(flat, flat):
        if i >= j:
            continue
        if sources[i] != sources[j] or sources[i] < 0:
            allbags[str(keys[i][0] + keys[j][0])] += 1
        label = classify(i, j, keys, sources)
        if label is None:
            continue
        for u, v, d in [(i, j, label), (j, i, label[3:] + "-" + label[:2])]:
            eligible[d] += 1
            x = keys[u][1].replace(" ", "")
            ways = 1
            for group, _ in groups:
                ways *= factorial(len(group)) // multiplicity(
                    "".join(x[z] for z in group)
                )
            expected[d] += ways * multiplicity(x)
            pairs.append((u, v))
    del flat
    print(eligible, flush=True)
    # A distance-one pair must match exactly on at least one disjoint half.
    # Test soundness on the known and planted pair in addition to exact enumeration.
    hits = {}
    arms = []
    for subset in [groups[:3], groups[3:]]:
        left = groups_keys(letters, [v[0] for v in subset])
        right = groups_keys(letters, [v[1] for v in subset])
        tally = Counter()
        for i, j in matching_keys(left, right):
            tally["half_equal"] += 1
            if (i, j) in hits:
                continue
            cat = classify(i, j, keys, sources)
            if cat is None:
                continue
            tally["eligible"] += 1
            x, y = (keys[k][1].replace(" ", "") for k in (i, j))
            # At most one letter moved to another letter within the other groups.
            missing = 0
            for g, h in groups:
                missing += mismatches(
                    "".join(x[z] for z in g), "".join(y[z] for z in h)
                )
                if missing > 1:
                    break
            if missing <= 1:
                row = passage((i, j), maps, keys)
                assert missing == row["miss"]
                hits[i, j] = dict(direction=cat, **row)
        arms.append(tally)
        del left, right
    exact = [z for z, t in hits.items() if t["miss"] == 0]
    # Check the grouped computation by an independent brute force over all eligible pairs.
    assert set(exact) == {p for p in pairs if passage(p, maps, keys)["miss"] == 0}
    where = recount(path, {keys[j]: j for p in hits for j in p}) if hits else {}
    cases = [
        row | dict(start=where[i], end=where[j]) for (i, j), row in sorted(hits.items())
    ]
    trials = Counter()
    if exact:
        rng = np.random.default_rng(1154698)
        for rep in range(999):
            target = "".join(rng.permutation(list(a)))
            gs = blocks(q, target)
            n = sum(
                distance(keys[i][1].replace(" ", ""), keys[j][1].replace(" ", ""), gs)
                == 0
                for i, j in pairs
            )
            trials[n] += 1
    return dict(
        length=N,
        alphabet=alphabet,
        ranges=counts,
        distinct=times,
        unordered_inventory_pairs=allbags,
        eligible=eligible,
        expectation={k: v / FACTORIAL for k, v in expected.items()},
        arms=arms,
        cases=cases,
        shuffle=sorted(trials.items()),
    )


if __name__ == "__main__":
    dest = Path(sys.argv[2])
    save(dest / "anywhere.json.gz", count(sys.argv[1], dest))
