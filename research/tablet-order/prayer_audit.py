"""Sensitivity to the within-record coupling of endpoints and to the alphabet."""

from materials import load, save, val, documents, holm
from prayers import matrices, distinct, selected, grouped
from linear_path import mandatory, best
from refrain_factor import keys
from refrain_exact import vector
from random import Random
from collections import Counter, defaultdict
import numpy as np
import sys


def restricted(D, gs, rng):
    z = np.zeros((1000, 2), dtype=int)
    stats = Counter()
    for label, group in gs.items():
        w, e = matrices(D, group)
        move = [i for i, x in enumerate(group) if len(D[x].runs) > 1]
        stats["one"] += len(group) - len(move)
        stats["many"] += len(move)
        stats["eligible"] += len(move) if len(move) > 1 else 0
        stats["groups"] += int(len(move) > 1)
        stats["one_two"] += sum(len(D[x].names()) == 2 for x in group)
        stats["diag"] += int(np.trace(w))
        stats["diag_single"] += sum(
            int(w[i, i]) for i, x in enumerate(group) if len(D[x].runs) == 1
        )
        saved = {}
        for t in range(len(z)):
            indices = tuple(rng.sample(move, len(move))) if t else tuple(move)
            if indices not in saved:
                a = distinct(w)
                if move:
                    a[move] = w[list(indices)]
                    np.fill_diagonal(a, 0)
                saved[indices] = best(a)[0], int(a.sum())
            z[t] += saved[indices]
    for i, k in enumerate(["optimized", "available"]):
        y = z[:, i]
        stats[k] = dict(
            real=int(y[0]),
            null=float(y[1:].mean()),
            min=int(y[1:].min()),
            max=int(y[1:].max()),
            upper=float(np.mean(y >= y[0])),
            lower=float(np.mean(y <= y[0])),
        )
    return dict(stats), z.tolist()


def onekey(w, forced, base):
    top, _, f = mandatory(w)
    return top - base, len(f - forced)


def specific(D, gs, alph):
    m = len(alph)
    y = np.zeros((m, 2), dtype=int)
    identical_bags = np.zeros(2, dtype=int)
    different = Counter()
    for label, group in gs.items():
        w, e = matrices(D, group)
        e = distinct(e)
        base, _, forced = mandatory(e)
        ws = [[t for t in D[k].names()[:2]] + D[k].names()[-2:] for k in group]
        title = sorted({t for row in ws for t in row})
        nums = alph @ np.array([vector(v) for v in title], dtype=np.int32).T
        a = np.array([[title.index(v) for v in r] for r in ws])
        n = len(group)
        bags = np.array([["".join(sorted(t)) for t in r] for r in ws])
        b = distinct(
            (bags[:, None, 2:] == bags[None, :, :2]).sum(axis=2, dtype=np.int32)
        )
        identical_bags += onekey(b, forced, base)
        i, j, t = np.nonzero(
            (a[:, None, 2:] != a[None, :, :2]) & (~np.eye(n, dtype=bool))[:, :, None]
        )
        if not len(i):
            continue
        # Only arcs not already matched by spelling can change the weight.
        mask = nums[:, a[i, t + 2]] == nums[:, a[j, t]]
        keys, idx = np.unique(np.packbits(mask, axis=1), axis=0, return_inverse=True)
        different[label] = len(keys)
        table = []
        for row in keys:
            k = tuple(np.unpackbits(row, count=len(i)).nonzero()[0])
            g = e.copy()
            if k:
                take = list(k)
                np.add.at(g, (i[take], j[take]), 1)
            table.append(onekey(g, forced, base))
        ans = np.array(table)[idx.reshape(-1)]
        assert tuple(ans[0]) == onekey(distinct(w), forced, base)
        y += ans
    out = {"matrices": different}
    for i, key in enumerate(["points", "new_links"]):
        v = y[:, i]
        out[key] = dict(
            observed=int(v[0]),
            anagrams=int(identical_bags[i]),
            mean=float(v[1:].mean()),
            ties=int(sum(v[1:] == v[0])),
            p=float(np.mean(v >= v[0])),
        )
    return out, y.tolist()


def catalogue(data):
    support = defaultdict(dict)
    edges = set()
    for name, labs in data.items():
        for label, item in labs.items():
            rec = item["records"]
            for i, j, a, b in item["edges"]:
                k, q = rec[i][0], rec[j][0]
                match = [
                    (t, s, val(t))
                    for t, s in zip(rec[i][4:], rec[j][2:4])
                    if val(t) == val(s)
                ]
                forced = [i, j] in item["abjad"]["forced"]
                exact = [i, j] in item["spelling"]["forced"]
                x = k + "/" + q
                support[x][name] = dict(
                    group=label,
                    values=a,
                    equal_names=b,
                    forced=forced,
                    spelling_forced=exact,
                    matched=match,
                )
                if (
                    forced
                    and a > b
                    and name
                    in ["explore/completed", "reserve/completed", "all/completed"]
                ):
                    edges.add(x)
    return {k: support[k] for k in sorted(edges)}


def main(src, folder):
    D = documents(src, folder)
    alph = keys(9999, 302017, True)
    case = catalogue(load("prayers-graphs.json.gz"))
    main = load("prayers.json")
    rng = Random(301916)
    trials = {}
    p = {}
    results = {"edges": case}
    print("numerical joins", list(case), flush=True)
    for part in ("explore", "reserve"):
        pool = selected(D, part)
        groups = grouped(pool, "completed")
        fixed, shuffle = restricted(pool, groups, rng)
        alt, perms = specific(pool, groups, alph)
        check = main[part + "/completed"]
        assert fixed["optimized"]["real"] == check["abjad"]["total"]
        assert (
            alt["points"]["observed"]
            == check["abjad"]["total"] - check["spelling"]["total"]
        )
        assert alt["new_links"]["observed"] == check["added"].get("extra_forced", 0)
        for k in ("points", "new_links"):
            p[part + "/" + k] = alt[k]["p"]
        print(part, fixed, alt["points"], alt["new_links"], flush=True)
        results[part] = dict(coupling=fixed, numeric=alt)
        trials[part] = dict(coupling=shuffle, numeric=perms)
    results["holm"] = holm(p)
    save("prayer-audit.json", results)
    save("prayer-audit-trials.json.gz", trials)


if __name__ == "__main__":
    main(*sys.argv[1:])
