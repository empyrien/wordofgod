"""Higher-precision rerun of the slot and hybrid graph calibrations."""

from math import gcd
from ratios import (
    inventory,
    groups,
    slots,
    scan,
    changed,
    identical,
    substitutions,
    VALUES,
    BAGS,
)
from materials import load, save, holm
from refrain_factor import keys
from collections import Counter, defaultdict
from random import Random
from pathlib import Path
import sys
import numpy as np


def blocks(rows, n, seed):
    rng = Random(seed)
    via = substitutions(VALUES)
    answer = []
    for t in range(n):
        idx, _, _ = slots(rows, rand=rng)
        a = scan(identical(idx))
        b = scan(changed(idx, via))
        answer.append([*a, *b])
        if t % 500 == 0:
            print(t, flush=True)
    return answer


def trial(mode, part, stage, work):
    _, info = groups(stage)
    x = inventory({k: r for k, r in info.items() if r["part"] == part})
    out = Path(work, mode + "-" + part + ".json.gz")
    if mode == "blocks":
        save(out, blocks(x, 9999, 611957))
    if mode == "alphabet":
        save(out, alternates(x))


def assemble(idx):
    # For a hybrid edge one name is fixed. Index by that slot and spelling.
    known = defaultdict(list)
    for (c, a, b, u, v), rows in idx.items():
        known[c, a, b, 0, u].append((v, rows))
        known[c, a, b, 1, v].append((u, rows))
    edges = defaultdict(set)
    for group in known.values():
        for i, (u, r) in enumerate(group):
            for j in range(i):
                v, s = group[j]
                if BAGS[u] == BAGS[v]:
                    continue
                key = (min(u, v), max(u, v))
                for x, L in r.items():
                    for y, R in s.items():
                        if x == y:
                            continue
                        q = gcd(x, y)
                        for k in L:
                            for h in R:
                                if k < h:
                                    edges[key].add((k, h, x // q, y // q))
                                elif h < k:
                                    edges[key].add((h, k, y // q, x // q))
    return edges


def alternates(rows, n=99999):
    idx, _, _ = slots(rows)
    arcs = assemble(idx)
    values = np.ascontiguousarray(
        (keys(n, 611957, True) @ np.array(BAGS, dtype=np.int32).T).T
    )
    low = values.min(axis=1)
    high = values.max(axis=1)
    eq = [[] for _ in range(n + 1)]
    for a, b in sorted(arcs):
        if high[a] < low[b] or high[b] < low[a]:
            continue
        for i in np.flatnonzero(values[a] == values[b]):
            eq[i].append((a, b))
    table = {}
    out = []
    for i, mask in enumerate(eq):
        k = tuple(mask)
        if k not in table or i <= 10:
            edges = set().union(*(arcs[q] for q in k))
            if i <= 10:
                assert edges == changed(idx, substitutions(values[:, i]))
            table[k] = scan(edges)
        out.append(table[k])
        if i % 20000 == 0:
            print(i, len(table), flush=True)
    return out


def summary(work):
    study = load("ratios.json")
    result = {}
    trials = {}
    p = {}
    q = {}
    comb = []
    for part in ["explore", "reserve"]:
        series = study[part + "/main"]
        base = load(Path(work, "blocks-" + part + ".json.gz"))
        a = load(Path(work, "alphabet-" + part + ".json.gz"))
        assert (
            len(base) == 9999
            and len(a) == 100000
            and a[0] == [series["hybrid"]["longest"], series["hybrid"]["six"]]
        )
        res = {}
        trials[part] = dict(runs=base, alphabet=a)
        for i, name in [(0, "two"), (2, "hybrid")]:
            y = [series[name]["longest"]] + [r[i] for r in base]
            res[name] = metric(y)
            p[part + "/" + name] = res[name]["p"]
        x = [r[0] for r in a]
        res["alphabet"] = metric(x)
        comb.append(x)
        q[part] = res["alphabet"]["p"]
        result[part] = res
    result["holm"] = holm(p)
    result["holm_alphabets"] = holm(q)
    result["both"] = metric([max(x, y) for x, y in zip(*comb)])
    save("ratio-precision.json", result)
    save("ratio-precision-trials.json.gz", trials)
    print(result["holm"], result["holm_alphabets"], result["both"])


def metric(v):
    k = sum(x >= v[0] for x in v)
    return dict(
        observed=v[0],
        p=k / len(v),
        rank=k,
        mean=float(np.mean(v[1:])),
        distribution=Counter(v[1:]),
    )


if __name__ == "__main__":
    if sys.argv[1] == "summary":
        summary(sys.argv[2])
    else:
        trial(*sys.argv[1:])
