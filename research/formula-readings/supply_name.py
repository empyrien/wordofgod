"""Recovery test for variable epithets. No edits to any source.
python3 -B supply_name.py RAW OUT PRIVATE
"""

import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path

from invocations import AUTHORS, FAST, alphabet, isname, records, tag, write


def majority(candidates):
    return min(candidates, key=lambda k: (-candidates[k], k)) if candidates else "-"


def root(name):
    # proxy that deliberately does not attempt triliteral analysis
    return name.removeprefix("ال").removesuffix("ك")


def main(raw, out, private):
    out.mkdir(exist_ok=True, parents=True)
    private.mkdir(exist_ok=True, parents=True)
    _, t = alphabet(raw)
    named = []
    bare = []
    all_names = []
    counts = Counter()
    for p, f, l, b, x in records(raw, AUTHORS):
        w = [t[y] for y in x]
        for i, y in enumerate(w):
            if not isname(y):
                continue
            for extra in (0, 1):
                j = i + 1 + extra
                if w[j : j + 2] != ["الذي", "به"]:
                    continue
                phrase = tuple(w[j + 2 : j + 8])
                row = (p, f, bisect_right(b, i) + 1, i + 1, w[i + 1] if extra else "-", phrase)
                if extra:
                    all_names.append(row)
                if len(phrase) < 6:
                    counts[p[:2], extra] += 1
                    continue
                (named if extra else bare).append(row)
    matching = defaultdict(list)
    for r in named:
        matching[r[-1]].append(r)
    pairs = []
    est = []
    mixed = []
    summ = defaultdict(Counter)
    for r in bare + all_names:
        p, f, n, i, name, phrase = r
        mode = "bare" if name == "-" else "fast" if p == FAST else "covered"
        pool = [v for v in named if v[1] != f]
        freq = Counter(t[4] for t in pool)
        forced = majority(freq)
        hits = Counter()
        local = Counter()
        size = 0
        for t0 in pool:
            z = 0
            for left, right in zip(t0[-1], phrase):
                if left != right:
                    break
                z += 1
            if z > size:
                hits = Counter()
                size = z
            if z == size:
                hits[t0[4]] += 1
            v = root(t0[4])
            if len(v) >= 4 and any(root(a) == v for a in phrase):
                local[t0[4]] += 1
        guess = majority(hits)
        short = majority(local)
        key = tag(" ".join(phrase))
        tied = sum(a == max(hits.values()) for a in hits.values()) if hits else 0
        est.append(
            [
                p,
                f,
                n,
                i,
                mode,
                key,
                len(phrase),
                forced,
                guess,
                size,
                len(hits),
                tied,
                short,
                name,
                int(name == forced) if mode != "bare" else "",
                int(name == guess) if mode != "bare" else "",
                int(name == short) if mode != "bare" else "",
            ]
        )
        s = summ[p[:2], mode]
        s["n"] += 1
        s["prior"] += mode != "bare" and name == forced
        s["prefix"] += mode != "bare" and name == guess
        s["local"] += mode != "bare" and name == short
        s["usable"] += int(size > 0)
        s["tied"] += int(tied > 1)
        s["full"] += int(size == 6)
        s["full_one"] += int(size == 6 and len(hits) == 1)
        if mode == "bare":
            for p2, f2, l2, i2, a, _ in matching.get(phrase, []):
                pairs.append([p, f, n, i, p2, f2, l2, i2, a, int(f == f2), key])
        mixed.append([p, n, i, mode, " ".join(phrase), name, guess])
    columns = "n prior prefix local usable tied full full_one"
    write(
        out,
        "supply-counts",
        "author panel " + columns,
        [
            [
                *k,
                *(v[n] for n in columns.split()),
            ]
            for k, v in sorted(summ.items())
        ],
    )
    write(
        out,
        "supply-results",
        "work family paragraph at panel context_sha256 length frequency prediction depth names ties overlap truth baseline_ok prefix_ok overlap_ok",
        sorted(est),
    )
    write(
        out,
        "supply-pairs",
        "bare family paragraph at named other section slot name related context_sha256",
        sorted(pairs),
    )
    write(private, "supply-context", "work paragraph at panel words actual guess", sorted(mixed))
    bywork = defaultdict(list)
    for r in sorted(est):
        if r[4] == "bare":
            bywork[r[0]].append(r)
    write(
        out,
        "supply-series",
        "work length distinct evidence",
        [
            [p, len(v), len({r[8] for r in v}), sum(r[9] > 0 for r in v)]
            for p, v in sorted(bywork.items())
        ],
    )
    write(
        out,
        "supply-incomplete",
        "author condition fewer_than_six",
        [[p, "named" if b else "bare", counts[p, b]] for p in AUTHORS for b in (0, 1)],
    )


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
