"""Seams measured by repeated names. The exact rule is in spacing-plan.md."""

import sys
from collections import Counter
from math import factorial
from itertools import permutations
from pathlib import Path
import subprocess
from random import Random
import numpy as np
from materials import HERE, documents, family, holm, save, load
from volumes import W, TO, V, BAGS, mark
from volume_test import metric
from recover import groups
from refrain_factor import keys
from interior import walk

COLS = "positive multiple triple maximum unique strong longest correct equations connections".split()
UNITS = ("letters", "words")


def points(doc):
    hits = []
    a = b = 0
    for p, row in doc.paragraphs.items():
        for j, (w, *_) in enumerate(row):
            if t := mark(w):
                f = a + len(w) - len(t)
                hits.append([TO[t], p, j + 1, f, doc.letters - f, b, doc.length - b])
            a += len(w)
            b += 1
    assert a == doc.letters and b == doc.length
    return hits


def traces(pin, unit):
    a = 3 + 2 * UNITS.index(unit)
    return [(t[0], t[a], t[a + 1]) for t in pin]


def scan(exe, seq, gold, vv, events=False, windows=False):
    h = len(vv[0])
    assert all(len(v) == h for v in vv)
    txt = [f"{len(seq)} {h} {len(vv)}"]
    for g, rows in zip(gold, seq):
        txt.append(
            f"{g} {len(rows)} " + " ".join(" ".join(str(x) for x in r) for r in rows)
        )
    txt.extend(" ".join(map(str, row)) for row in vv)
    data = subprocess.run(
        [str(exe)],
        input="\n".join(txt) + "\n",
        capture_output=True,
        text=True,
        check=True,
    ).stdout.splitlines()
    lines = iter(data)
    array = []
    saved = {} if events or windows else [{}, {}]
    for i in range(len(vv)):
        *row, m = map(int, next(lines).split())
        assert len(row) == len(COLS) and (not i or m == 0 or events or windows)
        array.append(row)
        for _ in range(m):
            tag, a, b, n = map(int, next(lines).split())
            if tag == 3:
                saved.setdefault(a, {}).setdefault(b, []).append(n)
            elif tag == 2:
                saved.setdefault(a, []).append(b)
            else:
                saved[tag][(a, b)] = n
    assert next(lines, None) is None
    return np.array(array).T, saved


def simple(seq, gold, values):
    arcs = {}
    for i, A in enumerate(seq):
        for j, B in enumerate(seq):
            if i == j:
                continue
            score = len(
                {t for t, _, b in A for q, f, _ in B if t == q and b + f == values[t]}
            )
            if score:
                arcs[i, j] = score
    win = {}
    many = {k: v for k, v in arcs.items() if v > 1}
    for i in range(len(seq)):
        row = sorted(((v, j) for (k, j), v in arcs.items() if k == i), reverse=True)
        if row and (len(row) == 1 or row[0][0] > row[1][0]):
            v, j = row[0]
            win[i, j] = v
    paths = {i: j for i, j in win if (i, j) in many}
    true = [(i, j) for i, j in enumerate(gold) if (i, j) in arcs]
    return [
        len(arcs),
        len(many),
        sum(int(x > 2) for x in arcs.values()),
        max(arcs.values(), default=0),
        len(win),
        len(paths),
        max((len(walk(i, paths)[0]) for i in paths), default=0),
        sum(int((i, j) in win) for i, j in true),
        sum(arcs[t] for t in true),
        len(true),
    ], [many, win]


def check(exe):
    # A pair crossing a ten-unit seam, a duplicate vote, and a decoy.
    seq = [
        [(0, 4, 6), (0, 6, 4), (1, 9, 1)],
        [(0, 0, 10), (0, 2, 8), (1, 4, 6)],
        [(1, 4, 6)],
    ]
    gold = [1, -1, -1]
    got, details = scan(exe, seq, gold, [[6, 5]])
    assert details[0][0, 1] == details[1][0, 1] == 2 and got[7, 0] == 1
    rng = Random(120491)
    for _ in range(70):
        n = rng.randint(2, 15)
        seq = []
        for i in range(n):
            L = rng.randint(2, 30)
            seq.append(
                [
                    (rng.randrange(5), f, L - f)
                    for f in rng.sample(range(L), rng.randint(0, L))
                ]
            )
        g = [rng.randrange(-1, n) for i in range(n)]
        vv = [[rng.randint(1, 35) for j in range(5)] for _ in range(4)]
        obs, det = scan(exe, seq, g, vv)
        for a, v in enumerate(vv):
            r, d = simple(seq, g, v)
            assert list(obs[:, a]) == r and (a > 0 or det == d)
    return 280


def proofs(source, target, at, unit, delta=0):
    h = 3 + 2 * UNITS.index(unit)
    # sort by first destination occurrence, then first source occurrence
    return [
        [W[y[0]], x[1], x[2], y[1], y[2], x[h + 1], y[h], int(V[y[0]])]
        for y in at[target]
        for x in at[source]
        if x[0] == y[0] and x[h + 1] + y[h] == int(V[x[0]]) + delta
    ]


def edges(work, unit, at, paths, exe, vv, global_pool=False):
    pins = sorted(k for r in paths for k in r if at[k])
    q = {k: i for i, k in enumerate(pins)}
    nxt = {x: y for r in paths for x, y in zip(r, r[1:]) if x in q and y in q}
    g = [q.get(nxt.get(k), -1) for k in pins]
    assert len(q) == len(pins)
    seq = [traces(at[k], unit) for k in pins]
    counts, (multi, winners) = scan(exe, seq, g, vv)
    if len(pins) < 50:
        c, det = simple(seq, g, vv[0])
        assert det == [multi, winners] and c == list(counts[:, 0])
    wanted = sorted(set(multi) | set(winners) | {(q[x], q[y]) for x, y in nxt.items()})
    vals = {}
    near = {}
    for i, j in wanted:
        x, y = pins[i], pins[j]
        p = proofs(x, y, at, unit)
        if p:
            if (i, j) in winners or (i, j) in multi:
                assert len({z[0] for z in p}) == (winners | multi)[i, j]
            vals[x + "-" + y] = p
        if g[i] == j:
            close = {str(d): v for d in [-1, 1] if (v := proofs(x, y, at, unit, d))}
            if close:
                near[x + "-" + y] = close
    steps = {pins[i]: pins[j] for i, j in winners}
    yes = {x: y for x, y in nxt.items() if steps.get(x) == y}
    assert (
        len(yes) == counts[7, 0]
        and sum(len({v[0] for v in vals.get(x + "-" + y, [])}) for x, y in nxt.items())
        == counts[8, 0]
    )
    info = dict(
        pool=len(pins),
        gold=len(nxt),
        stats=dict(zip(COLS, map(int, counts[:, 0]))),
        accepted=yes,
        near_n=len(near),
        near_only=sum(x not in vals for x in near),
        tests={
            k: metric(z)
            for k, z in zip(COLS, counts)
            if k
            in (["multiple", "longest"] if global_pool else ["correct", "equations"])
        },
    )
    record = dict(steps=steps, witnesses=vals, near=near, expected=nxt)
    print(
        work,
        unit,
        len(pins),
        len(nxt),
        *[int(n) for n in counts[:, 0]],
        len(near),
        flush=True,
    )
    return info, record, counts


def chart(order, at):
    rows = {x: {p[0] for p in at[x]} for x in order}
    counts = {x: Counter(int(V[i]) for i in row) for x, row in rows.items()}

    def score(x, y, t):
        if x == y:
            return 0
        same = len(rows[x] & rows[y])
        if t == "spelling":
            return same
        if t == "additional":
            return (counts[x] & counts[y]).total() - same
        return len({v[0] for v in proofs(x, y, at, t)})

    return {
        t: [[score(x, y, t) for y in order] for x in order]
        for t in [*UNITS, "spelling", "additional"]
    }


def total(z, arr):
    return sum(z[i][j] for i, j in zip(arr, arr[1:]))


def distribution(z):
    n = len(z)
    # Histograms of directed paths indexed by the set of used vertices and last one.
    dp = [{} for _ in range(1 << n)]
    for i in range(n):
        dp[1 << i][i] = Counter({0: 1})
    for bits in range(1, (1 << n) - 1):
        todo = [i for i in range(n) if not (bits >> i) & 1]
        for j in todo:
            row = dp[bits | (1 << j)].setdefault(j, Counter())
            for i, hist in dp[bits].items():
                inc = z[i][j]
                for s, t in hist.items():
                    row[s + inc] += t
    h = sum(dp[-1].values(), Counter())
    assert h.total() == factorial(n)
    if n <= 7:
        assert h == Counter(total(z, x) for x in permutations(range(n)))
    a = total(z, range(n))
    b = total(z, range(n - 1, -1, -1))

    def rank(q):
        return dict(
            score=q,
            at_or_above=sum(x for k, x in h.items() if k >= q),
            ties=h[q],
            p=sum(x for k, x in h.items() if k >= q) / h.total(),
        )

    return dict(
        observed=rank(a),
        reversed=rank(b),
        expectation=sum(k * v for k, v in h.items()) / h.total(),
        optimal=max(h),
        optima=h[max(h)],
        histogram={str(k): h[k] for k in sorted(h)},
    )


def panel(at, order):
    mats = chart(order, at)
    results = {}
    for s, m in mats.items():
        distribution([q[:7] for q in m[:7]])
        results[s] = distribution(m)
    correction = holm({s: r["observed"]["p"] for s, r in results.items()})
    volumes = load("witnesses-traces.json.gz")["volumes"]
    part = {
        v: {
            d[3]: d[:2]
            for d in volumes[v]
            if d[3] and (v == "49" or 311 <= d[0] <= 325)
        }
        for v in ("49", "92")
    }
    keep = set(part["49"]) & set(part["92"])
    lo = {v: [k for k in p if k in keep] for v, p in part.items()}
    all_m = chart(lo["92"], at)
    ix = {k: i for i, k in enumerate(lo["92"])}
    surrounding = {}
    for v, items in lo.items():
        j = items.index(order[0])
        e = j + len(order)
        assert items[j:e] == order
        sub = {
            "entire": items,
            "before": items[:j],
            "after": items[e:],
            "outside": items[:j] + items[e:],
        }
        surrounding[v] = {"locations": [[k, *part[v][k]] for k in items]}
        for name, sublist in sub.items():
            row = [ix[t] for t in sublist]
            surrounding[v][name] = dict(
                length=len(row), scores={s: total(z, row) for s, z in all_m.items()}
            )
    return dict(
        order=order,
        matrices=mats,
        ranks=results,
        holm=correction,
        comparison=surrounding,
        comparison_matrices=all_m,
    )


def main(src, folder, temp):
    exe = Path(temp).resolve() / "spacing-scan"
    subprocess.run(
        ["c++", "-std=c++17", "-O3", str(HERE / "spacing_scan.cpp"), "-o", str(exe)],
        check=True,
    )
    tested = check(exe)
    print("synthetic checked", tested, flush=True)
    D = documents(src, folder)
    at = {k: points(d) for k, d in D.items()}
    parts, _ = groups()
    main_pool = [[k] for k, d in D.items() if family(k) == k and not d.marked]
    out = dict(simulated=tested, main_pool=len(main_pool))
    trace = {}
    book = parts["49-92"][0]
    out["prayers"] = panel(at, book)
    print(
        "common subset",
        len(out["prayers"]["comparison"]["92"]["locations"]),
        flush=True,
    )
    samples = {}
    for big in [False, True]:
        vv = (
            keys(999 if big else 9999, 491930 if big else 491929, True) @ BAGS.T
        ).tolist()
        assert vv[0] == V.tolist()
        for key, runs in ({"global": main_pool} if big else parts).items():
            out[key] = {}
            for unit in UNITS:
                desc, tr, values = edges(key, unit, at, runs, exe, vv, big)
                out[key][unit] = desc
                trace[key + "/" + unit] = tr
                samples[key + "/" + unit] = values
    pooled = {}
    all_p = {}
    glob = {}
    for unit in UNITS:
        agg = sum(samples[key + "/" + unit] for key in ("19-32", "36-71"))
        pooled[unit] = {x: metric(agg[COLS.index(x)]) for x in ["correct", "equations"]}
        all_p.update({unit + "/" + t: z["p"] for t, z in pooled[unit].items()})
        glob.update(
            {unit + "/" + t: z["p"] for t, z in out["global"][unit]["tests"].items()}
        )
    out["known"] = dict(pooled=pooled, holm=holm(all_p))
    out["global"]["holm"] = holm(glob)
    save("spacing.json", out)
    save("spacing-traces.json.gz", trace)
    save(
        "spacing-trials.json.gz",
        dict(columns=COLS, data={k: v.tolist() for k, v in samples.items()}),
    )


if __name__ == "__main__":
    main(*sys.argv[1:])
