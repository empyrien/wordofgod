"""How often does a correct title choice also pass the distance test?"""

import sys
from pathlib import Path
from collections import Counter, defaultdict
import subprocess
import numpy as np
from materials import documents, HERE, load, save, holm
from volumes import BAGS
from volume_test import metric
from recover import groups
from refrain_factor import keys
from spacing import points, UNITS, traces, scan, COLS


def top(h, pins, histograms):
    ids = histograms[h]

    def match(x, y):
        return sum(min(v, y.get(c, 0)) for c, v in x.items())

    den = 1
    best = 0
    winner = None
    # A score is twice the common multiset size divided by the sum of the two sizes.
    for k in pins:
        if k == h:
            continue
        n = match(ids, histograms[k])
        d = ids.total() + histograms[k].total()
        if n * den > best * d:
            winner = k
            best = n
            den = d
        elif n * den == best * d:
            winner = None
    return winner


def main(src, folder, temp):
    exe = Path(temp).resolve() / "spacing-agree"
    subprocess.run(
        [
            "c++",
            "-std=c++17",
            "-O3",
            "-DCONVERGENCE",
            str(HERE / "spacing_scan.cpp"),
            "-o",
            str(exe),
        ],
        check=True,
    )
    D = documents(src, folder)
    at = {k: points(d) for k, d in D.items()}
    vv = (keys(9999, 491929, True) @ BAGS.T).tolist()
    original = load("recover.json")
    trials = load("spacing-trials.json.gz")["data"]
    raw = {}
    result = {}
    combined = np.zeros(len(vv), dtype=np.int64)
    any_hit = np.zeros_like(combined)
    keys3 = ["19-32", "36-71", "15-26"]
    for panel, parts in groups()[0].items():
        if panel not in keys3:
            continue
        pins = sorted(k for r in parts for k in r if at[k])
        q = {k: j for j, k in enumerate(pins)}
        nxt = {x: y for r in parts for x, y in zip(r, r[1:]) if x in q and y in q}
        ids = [q.get(nxt.get(k), -1) for k in pins]
        spells = {k: sorted({u[0] for u in at[k]}) for k in pins}
        exact = {k: Counter(z) for k, z in spells.items()}
        gold = original[panel]["all"]
        assert len(pins) == gold["works"]
        fixed = gold["spelling"]["steps"]
        other = gold["ordinary"]["steps"]
        verified = {k: y for k, y in nxt.items() if top(k, pins, exact) == y}
        assert verified == fixed
        hist = {k: Counter(vv[0][t] for t in row) for k, row in spells.items()}
        assert {k: y for k, y in nxt.items() if top(k, pins, hist) == y} == gold[
            "number"
        ]["steps"]
        for unit in UNITS:
            label = panel + "/" + unit
            seq = [traces(at[k], unit) for k in pins]
            ar, detail = scan(exe, seq, ids, vv, events=True)
            assert ar.tolist() == trials[label]
            concord = np.zeros((3, len(vv)), dtype=np.int64)
            overlap = defaultdict(list)
            for r, indices in detail.items():
                assert len(indices) == ar[COLS.index("correct"), r]
                h = {k: Counter(vv[r][t] for t in row) for k, row in spells.items()}
                for i in indices:
                    x = pins[i]
                    y = nxt[x]
                    values = [x in fixed, top(x, pins, h) == y, x in other]
                    concord[:, r] += values
                    if any(values):
                        overlap[x + "-" + y].append([r, *map(int, values)])
            assert sum(map(len, detail.values())) == sum(ar[COLS.index("correct")])
            combined += concord[0]
            any_hit += concord.sum(axis=0) > 0
            result[label] = {
                t: metric(z) for t, z in zip(["spelling", "abjad", "ordinary"], concord)
            }
            print(label, result[label]["spelling"], flush=True)
            raw[label] = dict(trials=concord.tolist(), matches=overlap)
    pool = {
        u: metric(sum(np.array(raw[k + "/" + u]["trials"][0]) for k in keys3[:2]))
        for u in UNITS
    }
    result["known"] = dict(pooled=pool, holm=holm({u: q["p"] for u, q in pool.items()}))
    result["three_sets"] = dict(
        either_spelling=metric((combined > 0).astype(int)),
        any_method=metric((any_hit > 0).astype(int)),
    )
    print(result["known"], result["three_sets"], flush=True)
    save("convergence.json", result)
    save("convergence-traces.json.gz", raw)


if __name__ == "__main__":
    main(*sys.argv[1:])
