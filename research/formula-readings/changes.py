"""Run the submitted comparison first. Two index/spelling checks then use exact five-word keys.
python3 -B research/formula-readings/changes.py RAW OUT PRIVATE
"""

import json
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import groupby
from pathlib import Path
from unittest.mock import patch

import claude_changes as experiment
from numeral_advice import alphabet, records, write


def exact(S, start):
    # An independent pass with an injective, fixed-width representation of the word IDs.
    bits = max(S, default=0).bit_length() or 1
    pos = len(S).bit_length()
    mask = (1 << pos) - 1
    word_mask = (1 << (4 * bits)) - 1
    data = []
    for i, j in zip(start, start[1:]):
        n = 0
        for k in range(i, j):
            n = ((n & word_mask) << bits) | S[k]
            if k >= i + 4:
                data.append((n << pos) | (k - 4))
    data.sort()
    seeds = []
    for _, group in groupby(data, key=lambda n: n >> pos):
        a = next(group) & mask
        b = next(group, None)
        if b is not None and next(group, None) is None:
            seeds.append(((b & mask) - a, a))
    del data
    found = []
    coverage = Counter()
    last = -1
    stop = -1
    for d, i in sorted(seeds):
        if d == last and i < stop:
            continue
        x = bisect_right(start, i) - 1
        y = bisect_right(start, i + d) - 1
        if x == y:
            continue
        lo = max(start[x], start[y] - d)
        hi = min(start[x + 1], start[y + 1] - d)
        assert S[i : i + 5] == S[i + d : i + d + 5]
        a = i
        b = i + 5
        changes = []
        while a > lo:
            if S[a - 1] == S[a + d - 1]:
                a -= 1
            elif a >= lo + 3 and S[a - 3 : a - 1] == S[a + d - 3 : a + d - 1]:
                changes.append(a - 1)
                a -= 3
            else:
                break
        while b < hi:
            if S[b] == S[b + d]:
                b += 1
            elif b + 3 <= hi and S[b + 1 : b + 3] == S[b + d + 1 : b + d + 3]:
                changes.append(b)
                b += 3
            else:
                break
        last = d
        stop = b
        coverage[x, y] += b - a
        if len(changes) >= experiment.MIN_SITES:
            found.append((x, y, a, b, d, sorted(changes)))
    return found, coverage


def compatible(d):
    return [
        d["verdict"],
        d["share"],
        d["se"],
        *(d["rates"][z] for z in experiment.KINDS),
        *(d["counts"][z] for z in experiment.KINDS),
        d["used"],
    ]


def fixed(q):
    return ["" if k is None else format(k, ".12g") if isinstance(k, float) else k for k in q]


def dependence(output):
    # The same record can occur in multiple comparisons. Treat a whole connected set as one block.
    roots = {}

    def root(p):
        roots.setdefault(p, p)
        while p != roots[p]:
            roots[p] = roots[roots[p]]
            p = roots[p]
        return p

    def ids(m):
        return [v.split(":")[0] for v in m["span"][::2]]

    for t in output:
        a, b = ids(t)
        roots[root(a)] = root(b)
    groups = defaultdict(list)
    for t in output:
        groups[root(ids(t)[0])].append(t)
    units = [
        {
            key: tuple(sum(v["score"][key][i] for v in block) for i in (0, 1))
            for key in experiment.KINDS
        }
        for block in sorted(groups.values(), key=lambda s: -sum(len(t["lines"][0]) for t in s))
    ]
    return groups, len(roots), units


def run(r, o, path):
    o.mkdir(exist_ok=True, parents=True)
    path.mkdir(exist_ok=True, parents=True)
    _, v = alphabet(r)
    rows = [(p, f, l, b, [v[t] for t in w]) for p, f, l, b, w in records(r, ("BB", "BH"))]
    stats = []
    breadth = []
    sites = []
    selections = []
    print("Rows and words", len(rows), sum(len(x[-1]) for x in rows), flush=True)
    assert (
        sha256(Path(experiment.__file__).read_bytes()).hexdigest()
        == "910d8d01f2cd6daf8703d3f5ec5d9a8d994c5b112c4a181c18b6824e32cd613f"
    )
    for tag in ("original", "exact", "usual_spelling"):
        if tag == "original":
            out = experiment.run(rows)
            assert out["verdict"] != "INVALID"
            for name in ("planted", "shuffled"):
                simulated = experiment.analyse(experiment.synthetic(name == "planted"))
                stats.append([name, "all", *compatible(simulated)])
        else:
            with (
                patch.object(experiment, "shared", exact),
                patch.object(
                    experiment, "skeleton", experiment.skeleton if tag == "exact" else str
                ),
            ):
                out = experiment.analyse(rows)
        (path / f"{tag}.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n")
        info = out["coverage"]
        passages = out["passages"]
        groups, n, units = dependence(passages)
        print(tag, compatible(out), info, len(groups), n, flush=True)
        stats.append([tag, "decision", *compatible(out)])
        table = [m["score"] for m in passages]
        for kind, values in [
            ("all", table),
            ("drop_longest", table[1:]),
            ("by_component", units),
            ("drop_largest_component", units[1:]),
        ]:
            stats.append([tag, kind, *compatible(experiment.decide(values))])
        cov = Counter({k: v for k, v in info.items() if isinstance(v, int)}) | Counter()
        breadth.append(
            [
                tag,
                *[cov[k] for k in ("works", "witnesses", "words", "stretches")],
                *[info["excluded"][a] for a in ("copies", "overlap", "parallel")],
                len(passages),
                n,
                len(groups),
                max([len(x) for x in groups.values()], default=0),
                *[info["authors"].get(k, 0) for k in ("BB-BB", "BB-BH", "BH-BH")],
            ]
        )
        for j, item in enumerate(passages, 1):
            group = next(k for k, w in groups.items() if item in w)
            sites.append(
                [
                    tag,
                    j,
                    group,
                    *item["span"],
                    *item["lang"],
                    len(item["lines"][0]),
                    *[i for a in experiment.KINDS for i in item["score"][a]],
                ]
            )
            for arm, words in enumerate(item["lines"], 1):
                h = sha256(" ".join(w[1] for w in words).encode()).hexdigest()
                selections.append([tag, j, arm, len(words), " ".join(w[0] for w in words), h])
    write(
        o,
        "changes-coverage",
        "panel records representatives words aligned copies overlap repeated remaining families components max_component BB_BB BB_BH BH_BH",
        breadth,
    )
    write(
        o,
        "changes-scores",
        "panel unit verdict share se change near run n_change n_near n_run units",
        map(fixed, stats),
    )
    write(
        o,
        "changes-sites",
        "panel pair group first1 last1 first2 last2 lang1 lang2 sites change n_change near n_near run n_run",
        sites,
    )
    write(o, "changes-positions", "panel pair arm sites words sha256", selections)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
