"""Do numerical matches add placement information after spelling and genre?"""

from volumes import load, save, incidence, dice, collision_groups, V, BAGS
from materials import holm
from refrain_factor import keys
from collections import Counter, defaultdict
import numpy as np


def design(rows, pos, exact, clean):
    groups = defaultdict(list)
    for i, d in enumerate(rows):
        count = len(d["titles"])
        groups[
            d["code"], d["n"].bit_length(), count if exact else count.bit_length()
        ].append(i)
    tag = {i: g for g, ids in groups.items() for i in ids}
    ij = []
    obs = np.zeros((len(rows), len(rows)))
    expect = np.zeros_like(obs)
    for j in range(1, len(pos)):
        i = j - 1
        if pos[j] - pos[i] != 1 or (clean and (rows[i]["quote"] or rows[j]["quote"])):
            continue
        a, b = groups[tag[i]], groups[tag[j]]
        if len(a) == len(b) == 1:
            continue
        ij.append((i, j))
        obs[i, j] += 1
        same = tag[i] == tag[j]
        weight = 1 / (len(a) * (len(b) - int(same)))
        expect[np.ix_(a, b)] += weight
        if same:
            expect[a, a] -= weight
    assert np.allclose(obs.sum(), expect.sum()) and not np.any(expect.diagonal())
    return ij, groups, obs, expect


def weighted(P, weights, cl):
    # A single equal-value class contributes exactly the unpaired excess.
    ids = list(cl)
    mask = P[:, ids]
    keep = np.flatnonzero(mask.any(axis=1))
    if len(keep) < 2:
        return 0.0
    v = mask[keep]
    if v.sum(axis=0).astype(bool).sum() < 2:
        return 0.0
    cnt = v.sum(axis=1)
    gain = np.minimum(cnt[:, None], cnt) - v @ v.T
    return float((weights[np.ix_(keep, keep)] * gain).sum())


def metric(v):
    return dict(
        observed=float(v[0]),
        null=float(np.mean(v[1:])),
        sd=float(np.std(v[1:])),
        p=float(np.mean(v >= v[0] - 1e-8)),
        ties=int(sum(abs(v[1:] - v[0]) <= 1e-8)),
    )


def trial(rows, pos, alph, classes, rng, exact, clean):
    ij, groups, a, b = design(rows, pos, exact, clean)
    n = len(alph)
    P = incidence(rows)
    x, d = dice(P, None)
    y, _ = dice(P, V)
    z = 2 * x / d
    assert np.all(y >= x)
    w = (a - b) * (2 / d)
    target = float(((y - x) * w).sum())
    shifts = np.zeros(n)
    spelling = np.zeros(n)
    if ij:
        perm = np.broadcast_to(
            np.arange(len(rows), dtype=np.int32), (n, len(rows))
        ).copy()
        for ids in groups.values():
            if len(ids) > 1:
                perm[1:, ids] = rng.permuted(perm[1:, ids], axis=1)
        # Limit temporary memory to two columns regardless of corpus size.
        for i, j in ij:
            spelling += z[perm[:, i], perm[:, j]]
        assert np.isclose(spelling[0], (a * z).sum())
        for cl, indices in classes.items():
            s = weighted(P, w, cl)
            if abs(s) > 1e-14:
                shifts[indices] += s
        assert np.isclose(shifts[0], target, rtol=0, atol=1e-8)
        for t in [1, 2, 3, n - 1]:
            z0, _ = dice(P, alph[t])
            assert np.isclose(shifts[t], float(((z0 - x) * w).sum()), rtol=0, atol=1e-8)
    p = Counter(d["code"] for d in rows)
    m = Counter()
    for i, j in ij:
        m[rows[i]["code"] if rows[i]["code"] == rows[j]["code"] else "across"] += 1
    strata = np.array([r["code"] for r in rows])
    contributions = {}
    for code in sorted(p):
        q = strata == code
        filt = q[:, None] & q
        contributions[code] = dict(
            n=m[code],
            spell=float((filt * w * x).sum()),
            extra=float((filt * w * (y - x)).sum()),
        )
    observed = dict(
        n=len(rows),
        eligible=len(ij),
        language=p,
        strata=contributions,
        movable=sum(len(g) for g in groups.values() if len(g) > 1),
        spelling=float((a * z).sum()),
        expected_spelling=float((b * z).sum()),
        extra=float((a * 2 * (y - x) / d).sum()),
        expected_extra=float((b * 2 * (y - x) / d).sum()),
        extra_pairs=sum(int(y[i, j] > x[i, j]) for i, j in ij),
        extra_names=sum(int(y[i, j] - x[i, j]) for i, j in ij),
    )
    return observed, spelling, shifts


def main():
    panels = load("volumes-records.json.gz")
    alph = keys(9999, 302109, True) @ BAGS.T
    assert np.array_equal(alph[0], V)
    classes = defaultdict(list)
    for i, row in enumerate(alph.tolist()):
        for cl in collision_groups(row):
            classes[cl].append(i)
    print("classes", len(classes), flush=True)
    levels = {}
    trials = {}
    p = {}
    for mode, exact, clean in [
        ("main", False, False),
        ("count", True, False),
        ("quotes", False, True),
    ]:
        rng = np.random.default_rng(302109)
        for name, books in panels.items():
            key = mode + "/" + name
            data = {}
            cols = np.zeros((2, len(alph)))
            for book, trace in books.items():
                pos, rows = zip(*[(i, d) for i, (slot, d) in enumerate(trace) if d])
                r, s, t = trial(rows, pos, alph, classes, rng, exact, clean)
                data[book] = r
                cols[0] += s
                cols[1] += t
            res = {
                k: sum(d[k] for d in data.values())
                for k in [
                    "eligible",
                    "n",
                    "movable",
                    "spelling",
                    "expected_spelling",
                    "extra",
                    "expected_extra",
                    "extra_pairs",
                    "extra_names",
                ]
            }
            res["books"] = data
            for i, g in enumerate(["spelling_test", "number_test"]):
                res[g] = metric(cols[i])
                if mode == "main":
                    p[key + "/" + g] = res[g]["p"]
            trials[key] = np.round(cols, 10).tolist()
            levels[key] = res
            print(
                key,
                res["eligible"],
                round(res["spelling"] - res["expected_spelling"], 3),
                res["spelling_test"]["p"],
                round(res["extra"] - res["expected_extra"], 3),
                res["number_test"]["p"],
                flush=True,
            )
    levels["holm"] = holm(p)
    save("volume-scores.json", levels)
    save("volume-trials.json.gz", trials)


if __name__ == "__main__":
    main()
