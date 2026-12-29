"""Does orientation belong to a particular letter, or to the form of a reply?
python3 -B research/formula-readings/frame_exchange.py RAW OUTPUT PRIVATE
Requires NumPy. Run frame.py and frame_copy.py first.
"""

from __future__ import annotations

import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path

import numpy as np
from frame import CUT, FOLD, alphabet, records, sign, triples, write
from frame_copy import read

TRIALS = 9999
FA = set("كه را از در است ان اين با بر وي يك شد شود شده تا چه مي اينكه".split())
WAYS = ["all", "no_copy", "paragraphs"]
POLICIES = ["shuffle", "length", "persian"]


def windows(x, offset):
    tokens = list(triples(x))
    count = Counter(tokens)
    return {t: j + offset for j, t in enumerate(tokens) if count[t] == 1}


def window_match(a, b, allowed):
    seen1 = set()
    seen2 = set()
    for t in sorted((a.keys() & b.keys()).intersection(allowed), key=lambda t: a[t]):
        x, y = a[t], b[t]
        if x in seen1 or y in seen2:
            continue
        seen1.update(range(x - 2, x + 3))
        seen2.update(range(y - 2, y + 3))
        yield x, y, t


def permute(windows, kind):
    n = len(windows)
    r = np.random.default_rng(388)
    order = sorted(range(n), key=lambda i: (windows[i][2:] if kind == "length" else windows[i][1:]))
    groups = [order[j : j + 8] for j in range(0, n, 8)]
    if len(groups) > 1 and len(groups[-1]) < 4:
        tail = groups.pop()
        groups[-1].extend(tail)
    if kind == "shuffle":
        groups = [list(range(n))]
    for_shuffle = np.tile(np.arange(n, dtype=int), (TRIALS, 1))
    for block in groups:
        for_shuffle[:, block] = r.permuted(for_shuffle[:, block], axis=1)
    assert np.all(np.sort(for_shuffle, axis=1) == np.arange(n))
    return for_shuffle


def evaluate(m, counts, alloc):
    n = m.shape[0]
    votes = m.diagonal()
    multi = (counts.diagonal() >= 2).sum()
    positive = (votes > 0).sum()
    negative = (votes < 0).sum()
    ref = m[np.arange(n)[None, :], alloc]
    more = (counts[np.arange(n)[None, :], alloc] >= 2).sum(axis=1)
    plus = (ref > 0).sum(axis=1)
    nb = (ref != 0).sum(axis=1)
    numer = plus * 2 - nb
    denom = positive + negative
    stats = [
        ("balance", positive - negative, numer),
        ("available", multi, more),
        ("fraction", positive / denom if denom else None, plus / np.maximum(nb, 1)),
    ]
    for test, obs, sim in stats:
        high = (sim >= obs - 1e-12) if obs is not None else None
        if test == "fraction" and denom:
            # Compare by cross products. A draw with no directions supplies no evidence of a lower ratio.
            high = plus * denom >= nb * positive

        def nice(v):
            return format(float(v), ".10g") if v is not None else ""

        yield [
            test,
            n,
            int(positive),
            int(negative),
            int((nb == 0).sum()),
            nice(obs),
            nice(np.mean(sim)),
            nice(np.median(sim)),
            nice(np.quantile(sim, 0.99)),
            int(high.sum()) if obs is not None else "",
            nice((1 + int(high.sum())) / (TRIALS + 1)) if obs is not None else "",
        ]


def run(r, out, private):
    markers = {
        z["work"]: int(z["mark"]) - 1
        for z in read(out, "anchors")
        if z["sample"] == "test" and z["rule"] == "scribe"
    }
    names = sorted(markers)
    _, v = alphabet(r)
    v = [w.translate(FOLD) for w in v]
    docs = {}
    fams = set()
    need = set()
    for p, f, l, b, h in records(r, ("BH",)):
        if h:
            fams.add(f)
        if p not in markers:
            continue
        k = markers[p]
        w = [v[i] for i in h]
        a = max(0, k - CUT)
        c = k + 1
        d = min(len(w), c + CUT)
        x = windows(w[a:k], a)
        y = windows(w[c:d], c)
        need.update(x)
        docs[p] = (w, b, x, y, (p, sum(t in FA for t in w[c:d]) / (d - c), d - c, k - a, p))
    have = defaultdict(set)
    for p, f, l, b, h in records(r, ("BH",)):
        have[f].update(need.intersection(triples([v[t] for t in h])))
    freq = Counter(z for items in have.values() for z in items)
    n = len(names)
    assert n == 115
    order = [docs[p][4] for p in names]
    draws = {name: permute(order, name) for name in POLICIES}
    references = {
        (t["option"], t["work"], t["method"]): int(t["sign"])
        for t in read(out, "signs")
        if t["rule"] == "scribe" and t["side"] == "end"
    }
    known = {
        (t["option"], t["work"]): int(t["hits"])
        for t in read(out, "hits")
        if t["rule"] == "scribe" and t["side"] == "end" and t["sample"] == "test"
    }
    rows = []
    results = []
    explain = []
    versions = []
    for option in ("any", "rare"):
        eligible = need if option == "any" else {a for a in need if 100 * freq[a] <= len(fams)}
        matrices = {t: np.zeros((n, n), dtype="i1") for t in WAYS}
        counts = np.zeros((n, n), dtype="i2")
        common = Counter()
        fractions = Counter()
        counts_each = Counter()
        for i, p in enumerate(names):
            w, b, L, _, _ = docs[p]
            for j, q in enumerate(names):
                v, c, _, R, _ = docs[q]
                z = list(window_match(L, R, eligible))
                if i == j:
                    assert known[option, p] == len(z)
                counts[i, j] = len(z)
                numbers = [0, 0, 0]
                for (a, h, u), (x, y, t) in combinations(z, 2):
                    direct = sign(y - h)
                    assert direct and x > a
                    if i != j:
                        common[u, t] += 1
                        fractions[u, t] += direct
                        counts_each[u] += direct
                        counts_each[t] += direct
                    numbers[0] += direct
                    if x - a == y - h and w[a : x + 3] == v[h : y + 3]:
                        continue
                    numbers[1] += direct
                    if bisect_right(b, a) != bisect_right(b, x) and bisect_right(
                        c, h
                    ) != bisect_right(c, y):
                        numbers[2] += direct
                for method, balance in zip(WAYS, numbers):
                    matrices[method][i, j] = sign(balance)
                    if i == j:
                        assert sign(balance) == references.get((option, p, method), 0)
                if i == j or z:
                    rows.append([option, p, q, len(z), *numbers])
        for way, m in matrices.items():
            for kind in POLICIES:
                for line in evaluate(m, counts, draws[kind]):
                    results.append([option, way, kind, *line])
                    if way == "all" and line[0] != "available":
                        print(option, kind, *line)
        for k in sorted(common, key=lambda x: (-common[x], x))[:25]:
            versions.append(
                [
                    option,
                    common[k],
                    fractions[k],
                    *[sha256(" ".join(t).encode()).hexdigest() for t in k],
                ]
            )
            explain.append(
                [option, "pair", common[k], fractions[k], " ".join(k[0]), " ".join(k[1])]
            )
        for k in sorted(counts_each, key=lambda x: (-counts_each[x], x))[:25]:
            explain.append([option, "term", "", counts_each[k], " ".join(k), ""])
    write(
        out,
        "frame-exchange",
        "option condition group statistic n yes no zero observed mean median q99 at_least upper",
        results,
    )
    write(out, "frame-excess", "option occurrences balance first second", versions)
    write(private, "frame-roles", "option role occurrences balance first second", explain)
    write(
        private, "frame-matrix", "option left right matches balance without_copy paragraphs", rows
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
