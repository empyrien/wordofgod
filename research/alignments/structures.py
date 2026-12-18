"""Cross-work equal totals and parallel steps. All scores recomputed for each key."""

from collections import Counter, defaultdict
from itertools import combinations
import sys
from pathlib import Path
import numpy as np
from sentences import panels, WEIGHTS, save, MODES
from refrain_factor import keys

N = 9999
SIDES = [("matched", 18122026, True), ("unrestricted", 18122027, False)]
TESTS = ["equal", "double", "step", "triple"]


def reference(size=N):
    for name, seed, flag in SIDES:
        v = keys(size, seed, flag)
        assert v[0].tolist() == list(WEIGHTS)
        yield name, v


def stats(a):
    obs = int(a[0])
    n = len(a) - 1
    return dict(
        observed=obs,
        mean=float(np.mean(a[1:])),
        q025_50_975=np.quantile(a[1:], [0.025, 0.5, 0.975]).tolist(),
        more=int(np.sum(a[1:] > obs)),
        ties=int(np.sum(a[1:] == obs)),
        n=n,
        p=float(np.mean(a >= obs)),
    )


def collisions(v, work, triples=False):
    # Each pair is counted exactly at the distance separating its sorted positions.
    order = np.argsort(v, axis=1, kind="stable")
    s = np.take_along_axis(v, order, axis=1)
    pair = np.zeros(len(v), dtype=np.int64)
    tri = np.zeros_like(pair)
    for gap in range(1, s.shape[1]):
        row, col = np.nonzero(s[:, :-gap] == s[:, gap:])
        if not len(row):
            break
        left = work[order[row, col]]
        right = work[order[row, col + gap]]
        ok = left != right
        pair += np.bincount(row[ok], minlength=len(v))
        if triples:
            for j in range(1, gap):
                mid = work[order[row, col + j]]
                valid = ok & (mid != left) & (mid != right)
                tri += np.bincount(row[valid], minlength=len(v))
    return pair, tri


def batch(values, work, starts):
    equal, tri = collisions(values, work, True)
    a = values[:, starts].astype(np.int64)
    b = values[:, starts + 1].astype(np.int64)
    step = collisions(np.abs(a - b), work[starts])[0]
    # Pack two unordered non-negative int32s into one int64, including zero.
    assert np.all(values >= 0) and np.max(values) < 2**31
    u = (np.minimum(a, b) << 32) + np.maximum(a, b)
    double = collisions(u, work[starts])[0]
    return np.array([equal, double, step, tri]).T


def direct(s, w, starts):
    # Slower reference for comparator checks and the complete list of real hits.
    equal, triples, doubles, steps = [], [], [], []
    groups = defaultdict(list)
    near = Counter()
    for i, x in enumerate(s):
        for j in groups[x]:
            if w[j] != w[i]:
                equal.append((j, i))
        for a, b in combinations(groups[x], 2):
            if len({w[i], w[a], w[b]}) == 3:
                triples.append((a, b, i))
        for delta in range(1, 6):
            near[delta] += sum(
                w[j] != w[i] for y in (x - delta, x + delta) for j in groups.get(y, ())
            )
        groups[x].append(i)
    eligible = set(starts)
    for i, j in combinations(starts, 2):
        if w[i] == w[j] or abs(s[i + 1] - s[i]) != abs(s[j + 1] - s[j]):
            continue
        choices = []
        for a, d in [(j, 1), (j + 1, -1)]:
            z = s[i] - s[a]
            if s[i + 1] - s[a + d] != z:
                continue
            length = 2
            while (
                i + length - 1 in eligible
                and a + length * d - int(d == 1) in eligible
                and s[i + length] - s[a + length * d] == z
            ):
                length += 1
            choices.append((a, d, z, length))
        if any(z == 0 for a, d, z, t in choices):
            doubles.append((i, j))
        steps.append((i, j, choices))
    return dict(equal=equal, double=doubles, step=steps, triple=triples, near=near)


def denominator(work, starts):
    counts = Counter(work)
    a = b = c = 0
    for n in counts.values():
        c += n * b
        b += n * a
        a += n
    m = len(starts)
    two = m * (m - 1) // 2 - sum(
        v * (v - 1) // 2 for v in Counter(work[i] for i in starts).values()
    )
    return dict(equal=b, double=two, step=two, triple=c)


def compare(units, size=N, block=256):
    seen = {}
    labels = []
    rows = [u for u in units if not u.earlier]
    work = [seen.setdefault(u.work, len(seen)) for u in rows]
    starts = [i - 1 for i, u in enumerate(rows) if u.follow]
    assert all(i >= 0 and work[i] == work[i + 1] for i in starts)
    vectors = np.array([u.counts for u in rows], dtype=np.int32)
    for u in rows:
        labels.append(u.label)
    raw = direct([u.total for u in rows], work, starts)
    actual = {k: len(raw[k]) for k in TESTS}
    detail = dict(labels=labels, **raw)
    align = [c for i, j, x in raw["step"] for c in x]
    info = dict(
        rows=len(rows),
        links=len(starts),
        opportunities=denominator(work, starts),
        ordinary=actual,
        near=raw["near"],
        step_continuations=sum(
            any(t >= 3 for a, d, z, t in x) for i, j, x in raw["step"]
        ),
        longest_equal=max(
            [int(bool(actual["equal"]))] + [t for a, d, z, t in align if z == 0]
        ),
        longest_step=max([0] + [t for a, d, z, t in align]),
    )
    for name, key in reference(size):
        scores = []
        for i in range(0, len(key), block):
            v = key[i : i + block] @ vectors.T
            scores.append(batch(v, np.array(work), np.array(starts, dtype=int)))
        s = np.vstack(scores)
        assert s[0].tolist() == list(actual.values())
        info[name] = {k: stats(s[:, j]) for j, k in enumerate(TESTS)}
    return info, detail


def checks():
    rng = np.random.default_rng(13)
    for width in [2, 3, 6, 31, 100]:
        s = rng.integers(1, 6, size=(30, width))
        work = np.arange(width) // 4
        starts = [
            i for i in range(width - 1) if work[i] == work[i + 1] and rng.random() < 0.9
        ]
        result = batch(s, work, np.array(starts, dtype=int))
        for v, b in zip(s.tolist(), result):
            r = direct(v, work.tolist(), starts)
            assert [len(r[k]) for k in TESTS] == b.tolist()
        const = direct([0] * width, work.tolist(), starts)
        assert denominator(work.tolist(), starts) == {k: len(const[k]) for k in TESTS}
    r = direct(
        [12, 18, 40, 56, 40, 18, 12, 60, 19, 25, 47],
        [0] * 4 + [1] * 4 + [2] * 3,
        [0, 1, 2, 4, 5, 6, 8, 9],
    )
    assert (0, 5) in r["double"]
    assert (6, -1, 0, 3) in r["step"][0][2] or any(
        (6, -1, 0, 3) in x for i, j, x in r["step"]
    )
    assert any((8, 1, -7, 3) in x for i, j, x in r["step"])
    print(
        "Checked all scores on 150 small tables, ordered, reversed and translated runs."
    )


def main(folder, out):
    checks()
    info = {}
    for mode in MODES:
        data, source = panels(folder, mode)
        summary = dict(source=source)
        for part, units in data.items():
            summary[part], hits = compare(units)
            save(out / f"{part}-{mode}-matches.json", hits)
            print(
                mode,
                part,
                summary[part]["ordinary"],
                summary[part]["longest_step"],
                {k: v["p"] for k, v in summary[part]["matched"].items()},
                flush=True,
            )
        info[mode] = summary
    save(out / "structures.json", info)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
