"""One omission from each track, or none. Rerun both searches after each shuffle."""

import numpy as np
from pathlib import Path
from sys import argv
from collections import Counter
from transfer import flexible, extra
from letters import bank, decode, rules
from materials import holm, save
from circle_text import joined, printlist

SEED = 2011122
N = 9999


def encoded(texts, votes):
    a = sorted(set("".join(texts)))
    ix = {c: i for i, c in enumerate(a)}
    code = np.asarray([[ix[c] for c in t] for t in texts], dtype=int)
    weight = np.asarray([[v[c] for c in a] for v in votes], dtype=np.int8)
    return weight[:, code.T].transpose(1, 0, 2).copy()


def dynamic(grid, p):
    # A single gap on each side shifts one interval by one symbol. A score
    # cannot exceed 57, so signed byte storage suffices for differences too.
    last = grid[0, p[:, 0]]
    total = last.copy()
    best = np.zeros_like(total)
    forward = best.copy()
    backward = best.copy()
    for j in range(1, 19):
        cur = grid[j, p[:, j]]
        total += cur
        forward += grid[j, p[:, j - 1]]
        backward += grid[j - 1, p[:, j]]
        forward -= last
        backward -= last
        np.maximum(best, np.maximum(forward, backward) - cur, out=best)
        np.maximum(0, forward, out=forward)
        np.maximum(0, backward, out=backward)
        last = cur
    return total, total + best


def rankings(ts, query, voters):
    a, b = flexible(ts, voters)
    pos = ts.index(query) if query in ts else None

    def one(v):
        r = dict(top=int(v.max()), n=int((v == v.max()).sum()))
        if pos is not None:
            x = v[pos]
            r.update(score=int(x), better=int((v > x).sum()), tied=int((v == x).sum()))
        return r

    return [one(v) for v in (a, b)]


def main(qpath, original, out):
    forms = printlist(original)
    query = joined(forms[5])
    bb = [joined(t) for t in forms.values() if len(joined(t)) == 19]
    standard = list(bank(qpath))
    more = sorted(set(extra(qpath)) - set(standard))
    texts = standard + more + bb
    a, b = len(standard), len(standard) + len(more)
    groups = {"Q": slice(0, a), "Qw": slice(0, b), "BB": slice(b, None)}
    rng = np.random.default_rng(SEED)
    p = rng.permuted(np.broadcast_to(np.arange(19), (N, 19)), axis=1)
    tests = {}
    details = {}
    for mode in ["primary", "options"]:
        voters = rules(decode("Konya"), mode)
        votes = voters["together"]
        grid = encoded(texts, votes)
        for perm in [np.arange(19), p[0], p[-1]]:
            brute = flexible(texts, [votes[j] for j in perm])
            result = dynamic(grid, perm[None, :])
            assert all(np.array_equal(j, i[0]) for i, j in zip(result, brute))
        h = {(k, d): Counter() for k in groups for d in range(2)}
        for i in range(0, N, 24):
            results = dynamic(grid, p[i : i + 24])
            for (k, d), counts in h.items():
                counts.update(results[d][:, groups[k]].max(axis=1).tolist())
        r = {}
        for k, sl in groups.items():
            r[k] = {u: rankings(texts[sl], query, z) for u, z in voters.items()}
            for j, t in enumerate(r[k]["together"]):
                val = t["top"]
                hist = h[k, j]
                hits = sum(n for i, n in hist.items() if i >= val)
                tests[f"{mode}_{k}_{'skip' if j else 'direct'}"] = dict(
                    maximum=val,
                    hits=hits,
                    p=(1 + hits) / (1 + N),
                    hist=sorted(hist.items()),
                )

        def local(seq):
            return [v.tolist() for v in flexible(seq, votes)]

        orientations = [
            "".join(query[(i * j + k) % 19] for i in range(19))
            for j in [1, -1]
            for k in range(19)
        ]
        swaps = []
        for i in range(19):
            j = (i + 1) % 19
            t = list(query)
            t[i], t[j] = t[j], t[i]
            swaps.append("".join(t))
        details[mode] = dict(
            ranks=r, orientations=local(orientations), swaps=local(swaps)
        )
    assert len(tests) == 12
    for k, v in holm({k: d["p"] for k, d in tests.items()}).items():
        tests[k]["holm"] = v
    save(
        out / "konya.json",
        dict(prayer=query, detail=details, tests=tests, seed=SEED, rearrangements=N),
    )


if __name__ == "__main__":
    main(*map(Path, argv[1:]))
