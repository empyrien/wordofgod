"""Addressed readings of the unique highest-scoring directions in spacing.py."""

import sys
from itertools import permutations
from collections import Counter
import numpy as np
from materials import documents, save, load, holm
from spacing import UNITS
from interior import train, walk, scramble
from language import nearby, packet


def spell(D, trail, witnesses, side):
    cues = [witnesses[a + "-" + b][0] for a, b in zip(trail, trail[1:])]
    coords = [cues[0][1:3]] + [u[3:5] for u in cues]
    loci = []
    for k, (p, j) in zip(trail, coords):
        loci.append([D[k].word(p, j - 1 + d * side) for d in [1, 2]])
    count = next((i for i, t in enumerate(loci) if not t[0]), len(loci))
    return dict(works=trail, anchors=coords, locations=loci, prefix=count)


def make(D, g, side):
    points = g["witnesses"]
    rows = {}
    found = {}
    edges = g["steps"]
    both = {
        k: v for k, v in edges.items() if len({q[0] for q in points[k + "-" + v]}) >= 2
    }
    for label, links in [("all", edges), ("multiple", both)]:
        runs = Counter()
        for k in D:
            seq, end = walk(k, links)
            runs[len(seq)] += 1
            if len(seq) < 6:
                continue
            case = label + "/" + k
            data = spell(D, seq, points, side)
            rows[case] = dict(data, end=end)
        found[label] = dict(
            longest=max(runs),
            paths=sum(n for i, n in runs.items() if i >= 6),
            histogram={str(k): runs[k] for k in sorted(runs)},
        )
    return rows, found


def tag(loci, n=6):
    return tuple(tuple(t[0][:3]) for t in loci[:n])


def score(loci, models, ids):
    w = [a[-1] for a, b in loci[:6]]
    results = []
    for m in models.values():
        pair = np.array([[m.weight(x, y) for y in w] for x in w], dtype=np.int64)
        results.append(pair[ids[:, :-1], ids[:, 1:]].sum(axis=1))
    return np.maximum(*results)


def screen(rows, models):
    ids = np.array(list(permutations(range(6))))
    selected = set()
    ok = {k: q for k, q in rows.items() if q["prefix"] >= 6}
    if not ok:
        return [], dict(eligible=0), {}
    seen = {}
    full = []
    for k, q in sorted(ok.items()):
        tk = tag(q["locations"])
        if tk not in seen:
            z = score(q["locations"], models, ids)
            seen[tk] = (k, z)
            full.append(z)
        ref, z = seen[tk]
        q["six"] = dict(
            score=int(z[0]),
            ties=int(np.sum(z == z[0])),
            rank=int(np.sum(z >= z[0])),
            from_case=ref,
        )
        if k.startswith("multiple"):
            selected.add(k)
    best = sorted(
        (k for k, z in seen.values()),
        key=lambda k: (-ok[k]["six"]["score"], k.split("/")[1], k),
    )
    best = best[:3]
    selected.update(best)
    longest = []
    used = set()
    for k in sorted(ok, key=lambda k: (-ok[k]["prefix"], k.split("/")[1], k)):
        q = ok[k]
        tk = tag(q["locations"], min(12, q["prefix"]))
        if tk in used:
            continue
        used.add(tk)
        longest.append(k)
        if len(longest) == 2:
            break
    selected.update(longest)
    z = np.array(full)
    summary = dict(eligible=len(ok), distinct=len(full), best=best, longest=longest)
    tests = {}
    for stat, v, n in [("mean", z.sum(axis=0), len(z)), ("maximum", z.max(axis=0), 1)]:
        tests[stat] = dict(
            observed=float(v[0] / (5000000 * n)),
            expected=float(np.mean(v) / (5000000 * n)),
            score=int(v[0]),
            ties=int(sum(v == v[0])),
            p=float(np.mean(v >= v[0])),
        )
    return sorted(selected), summary, tests


def main(src, folder, ab, temp):
    D = documents(src, folder)
    models, training = train(src, ab)
    logs = load("spacing-traces.json.gz")
    runs = load("spacing.json")
    cases = []
    summary = dict(training=training)
    ps = {}
    ledger = {}
    labels = {}
    for unit in UNITS:
        g = logs["global/" + unit]
        for side in [1, -1]:
            grp = unit + "/" + ("after" if side == 1 else "before")
            rows, stats = make(D, g, side)
            assert (
                stats["multiple"]["longest"] if stats["multiple"]["longest"] >= 2 else 0
            ) == runs["global"][unit]["stats"]["longest"]
            chosen, desc, tests = screen(rows, models)
            print(grp, len(rows), desc, tests, flush=True)
            summary[grp] = dict(walks=stats, screen=desc, tests=tests, chosen=chosen)
            ps.update({grp + "/" + k: v["p"] for k, v in tests.items()})
            for k in chosen:
                key = grp + "/" + k
                q = rows[k]
                n = min(12, q["prefix"])
                data = q["locations"][:n]
                tk = tag(data, n)
                if tk in labels:
                    q["alias"] = labels[tk]
                    continue
                labels[tk] = key
                seq = [a for a, b in data]
                alt = [b for a, b in data]
                for role, stream in [
                    ("ordered", seq),
                    ("shuffled", scramble(seq)),
                    (
                        "neighbor" if all(alt) else "reversed",
                        alt if all(alt) else seq[::-1],
                    ),
                    ("prose", nearby(D, seq, n)),
                ]:
                    cases.append((key, role, stream))
            ledger[grp] = rows
    summary["holm"] = holm(ps)
    summary["blind"] = packet(temp, "spacing", cases, 491931)
    print("blind", len(cases), flush=True)
    save("spacing-walks.json", summary)
    save("spacing-loci.json.gz", ledger)


if __name__ == "__main__":
    main(*sys.argv[1:])
