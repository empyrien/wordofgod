"""Partition each matched title into opening, middle and closing credit."""

from collections import defaultdict
import sys
import numpy as np
from materials import load, save, documents, holm
from segmentation import official
from archive import pages
from context import subpanel
from volume_test import design, metric
from refrain_factor import keys
from volumes import W, TO, mark, BAGS, incidence, dice, collision_groups

MATS = {
    "opening": {0: 1},
    "middle": {4: 1},
    "closing": {8: 1},
    "cross": {2: 1, 6: 1},
    "direction": {6: 1, 2: -1},
}


def position(d):
    matches = defaultdict(set)
    j = 0
    for row in d.paragraphs.values():
        for token, *_ in row:
            t = mark(token)
            if t:
                after = d.length - 1 - j
                ptr = matches[TO[t]]
                if min(j, after) >= 10:
                    ptr.add(1)
                else:
                    if j <= after:
                        ptr.add(0)
                    if j >= after:
                        ptr.add(2)
            j += 1
    assert j == d.length
    m = np.zeros((len(W), 3))
    for t, q in matches.items():
        m[t, sorted(q)] = 1 / len(q)
    return m


def contrast(matrix, coef):
    return sum(matrix[..., i] * value for i, value in coef.items())


def test(measure, directional=False):
    stat = metric(measure)
    if directional:
        # symmetric center uses all draws, including the actual observation
        center = float(np.mean(measure))
        stat["center"] = center
        stat["p"] = float(
            np.mean(abs(measure - center) >= abs(measure[0] - center) - 1e-10)
        )
    stat["difference"] = float(measure[0] - np.mean(measure[1:]))
    stat["z"] = stat["difference"] / stat["sd"] if stat["sd"] > 1e-10 else None
    return stat


def summary(m):
    stats = {
        label: test(contrast(m, coef), label == "direction")
        for label, coef in MATS.items()
    }
    return dict(
        observed=m[0].reshape((3, 3)).tolist(),
        null=m[1:].mean(axis=0).reshape((3, 3)).tolist(),
        tests=stats,
        holm=holm({k: r["p"] for k, r in stats.items()}),
    )


def numeric_classes(left, right, weights, sets):
    # For a class of size a on the left and b on the right, averaged
    # one-to-one match credit for any pair is min(a,b)/(ab)=1/max(a,b).
    L = left.sum(axis=2) > 0
    R = right.sum(axis=2) > 0
    assert not np.any(L & R)
    lx = [set(np.flatnonzero(z).tolist()) for z in L.T]
    rx = [set(np.flatnonzero(z).tolist()) for z in R.T]
    cache = {}

    def unit(cl):
        hit = sorted(
            set().union(*(lx[i] for i in cl)) & set().union(*(rx[i] for i in cl))
        )
        if not hit:
            return np.zeros(9)
        a = np.zeros((len(hit), 3))
        b = np.zeros_like(a)
        for i in cl:
            a += left[hit, i, :]
            b += right[hit, i, :]
        denom = np.maximum(a.sum(axis=1), b.sum(axis=1))
        return (((weights[hit] / denom)[:, None] * a).T @ b).ravel()

    def trial(groups):
        y = np.zeros(9)
        for cl in groups:
            if cl not in cache:
                cache[cl] = unit(cl)
            y += cache[cl]
        return y

    return np.array([trial(q) for q in sets])


def partition(D, panel, ref, labels, sets):
    rng = np.random.default_rng(231077)
    books = {}
    byname = np.zeros((len(W), 3, 3))
    left = []
    right = []
    weight = []
    count = 0
    analytic = np.zeros(9)
    validations = {j: 0 for j in [0, 1, 11, 101, 9999]}
    for vol, tr in panel.items():
        inputs = subpanel(D, tr, "full", True)
        if len(inputs) < 2:
            continue
        pos, rows = zip(*inputs)
        pairs, groups, a, b = design(rows, pos, False, False)
        p = incidence(rows)
        reg = np.stack([position(D[r["pin"]]) for r in rows])
        assert np.allclose(reg.sum(axis=-1), p)
        n = len(rows)
        old, d = dice(p, None)
        score = np.zeros((n, n, 9))
        for i, j in zip(*np.nonzero(b)):
            c = 2 / d[i, j]
            score[i, j] = (reg[i].T @ reg[j]).ravel() * c
            byname += (a[i, j] - b[i, j]) * c * reg[i, :, :, None] * reg[j, :, None, :]
        assert np.allclose(score.sum(2)[b > 0], (2 * old / d)[b > 0])
        analytic += np.einsum("ij,ijk->k", a - b, score)
        for q in validations:
            extra, _ = dice(p, labels[q])
            validations[q] += float(np.sum(2 * (extra - old) / d * a))
        ids = np.tile(np.arange(n, dtype=np.int32), (10000, 1))
        for group in groups.values():
            if len(group) > 1:
                ids[1:, group] = rng.permuted(ids[1:, group], axis=1)
        sim = np.zeros((10000, 9))
        for i, j in pairs:
            sim += score[ids[:, i], ids[:, j]]
            left.append(reg[i] * (p[j] == 0)[:, None])
            right.append(reg[j] * (p[i] == 0)[:, None])
            weight.append(2 / d[i, j])
        count += len(pairs)
        books[vol] = sim
    full = sum(books.values())
    assert np.max(abs(full.sum(1) - ref)) < 1e-8
    assert np.allclose(byname.sum(axis=0).ravel(), analytic, rtol=0, atol=1e-9)
    nums = numeric_classes(np.array(left), np.array(right), np.array(weight), sets)
    for i, q in validations.items():
        assert abs(nums[i].sum() - q) < 1e-8
    spell = summary(full)
    by = byname.reshape((len(W), 9))
    top = max(
        (k for k in MATS if k != "direction" and spell["tests"][k]["z"] is not None),
        key=lambda k: spell["tests"][k]["z"],
    )
    coef = MATS[top]
    scores = {k: test(contrast(m, coef))["difference"] for k, m in books.items()}
    exclude = max(scores, key=lambda k: abs(scores[k]))
    removed = test(contrast(full - books[exclude], coef))
    top_titles = sorted(zip(W, contrast(by, coef).tolist()), key=lambda q: -q[1])
    rows = dict(
        count=count,
        spelling=spell,
        numeric=summary(nums),
        strongest=dict(
            name=top,
            book=scores,
            removed=exclude,
            other=removed,
            titles=top_titles[:10],
        ),
    )
    return rows, dict(
        spelling=np.round(full, 10).tolist(),
        numeric=np.round(nums, 10).tolist(),
        names=dict(zip(W, by.tolist())),
    )


def main(src, folder, xhtml):
    D = documents(src, folder)
    D.update(official(xhtml))
    panels = load("volumes-records.json.gz")
    panels["archive"] = pages(load("archive-records.json.gz"), 4)
    labels = (keys(9999, 190091, True) @ BAGS.T).tolist()
    sets = [collision_groups(row) for row in labels]
    checks = load("context-trials.json.gz")
    out = {}
    ledger = {}
    for key, panel in panels.items():
        rows, trials = partition(
            D, panel, np.array(checks[key + "/full/local"]), labels, sets
        )
        out[key] = rows
        ledger[key] = trials
        print(
            key,
            rows["count"],
            rows["spelling"]["holm"],
            rows["numeric"]["holm"],
            rows["strongest"]["name"],
            flush=True,
        )
    save("placement.json", out)
    save("placement-trials.json.gz", ledger)


if __name__ == "__main__":
    main(*sys.argv[1:])
