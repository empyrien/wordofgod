"""Recheck equality and equal steps on two other volumes, adjusting for local density."""

from collections import Counter, defaultdict
from itertools import combinations
import sys
from pathlib import Path
import numpy as np
import re

from sentences import (
    get,
    Unit,
    clean,
    numbered,
    normalize,
    tokens,
    tag,
    LETTER,
    BOOKS,
    vector,
    save,
    panels,
    WEIGHTS,
)
from structures import N, denominator, keys
from materials import holm

BODY = (None, "zd", "id", "id zd", "dd", "zd dd")
SCOPES = ("equal", "step")


def source(folder, part, fetch=False):
    if part == "C":
        body = get(folder, "prayers-meditations", fetch)[1][0][-1]
        i = n = 0
        for p in body.iter():
            if tag(p) != "p":
                continue
            if p.get("class") == "ub":
                i += 1
                n = 0
                assert int("".join(p.itertext()).strip()) == i
            else:
                n += 1
                assert i > 0
                yield f"PM{i:03}", n, p
        assert i == 184
    elif part == "D":
        body = get(folder, "additional-tablets-bahaullah", fetch)[1][0][0]
        i = 0
        for e in body:
            if e.get("class") != "xc dd":
                continue
            i += 1
            n = 0
            for group in e:
                if "".join(group.itertext()).strip().startswith("["):
                    continue
                for p in group.iter():
                    if tag(p) == "p":
                        n += 1
                        yield f"AT{i:03}", n, p
        assert i == 876
    else:
        raise ValueError(part)


def shingles(w):
    return {w[i : i + 12] for i in range(len(w) - 11)}


def additional(folder, fetch=False):
    earlier = set()
    vectors = set()
    # Include every numbered paragraph in the first three sources, even
    # when a missing stop made it unusable in the main alignment.
    for code in BOOKS:
        for part, work, n, address, t, gap in numbered(folder, code):
            s = normalize(t)
            w = tokens(s)
            earlier.update(shingles(w))
            if all(c in LETTER for c in "".join(w)):
                vectors.add(vector("".join(w)))
    result = {}
    reports = {}
    for part in ("C", "D"):
        data = []
        stats = Counter()
        hist = Counter()
        unknown = Counter()
        ids = set()
        for work, n, p in source(folder, part, fetch):
            stats["paragraphs"] += 1
            if p.get("class") not in BODY:
                stats["format"] += 1
                continue
            t = clean(p)
            address = p.find("./{*}a[@class='sf']").get("id")
            assert address not in ids
            ids.add(address)
            w = tokens(normalize(t))
            if re.search(r"…|\. *\.|\d", t):
                stats["numeral_omission"] += 1
                continue
            bad = [c for c in "".join(w) if c not in LETTER]
            if bad:
                stats["unknown"] += 1
                unknown.update(bad)
                continue
            if len(w) < 12:
                stats["short"] += 1
                continue
            h = shingles(w)
            v = vector("".join(w))
            if not h.isdisjoint(earlier):
                stats["shared_12"] += 1
                continue
            if v in vectors:
                stats["same_vector"] += 1
                continue
            earlier.update(h)
            vectors.add(v)
            follow = bool(data and work == data[-1].work and data[-1].number + 1 == n)
            data.append(Unit(part, work, n, 1, address, t, w, v, "", follow))
            hist[work] += 1
            stats["retained"] += 1
        assert stats["paragraphs"] * 2 == sum(stats.values())
        result[part] = data
        reports[part] = dict(
            counts=stats, unknown=unknown, works=len(hist), longest=max(hist.values())
        )
    return result, reports


def arrays(rows):
    work = np.unique([u.work for u in rows], return_inverse=True)[1].reshape(-1)
    starts = np.array([j - 1 for j, u in enumerate(rows) if u.follow], dtype=int)
    return work, starts


def transforms(v, work, starts):
    return [(v, work), (np.abs(v[:, starts + 1] - v[:, starts]), work[starts])]


def tally(v, work):
    order = np.argsort(v, axis=1, kind="stable")
    s = np.take_along_axis(v, order, axis=1)
    w = work[order]
    equal = np.zeros(len(v), dtype=np.int64)
    near = np.zeros_like(equal)
    for gap in range(1, s.shape[1]):
        delta = s[:, gap:] - s[:, :-gap]
        good = delta <= 25
        if not good.any():
            break
        good &= w[:, gap:] != w[:, :-gap]
        near += good.sum(axis=1)
        equal += (good & (delta == 0)).sum(axis=1)
    return np.column_stack((equal, near - equal))


def real(v, work, index):
    by = defaultdict(list)
    counts = np.zeros(26, dtype=int)
    pairs = []
    for i, t in enumerate(v.tolist()):
        for offset in range(-25, 26):
            for j in by.get(t + offset, ()):
                if work[i] != work[j]:
                    counts[abs(offset)] += 1
                    if offset == 0:
                        pairs.append([int(index[j]), int(index[i])])
        by[t].append(i)
    return counts.tolist(), pairs


def longer(s, links, eq, steps):
    valid = set(links)
    matches = []
    for i, j in steps:
        for offset, direction in [(0, 1), (1, -1)]:
            b = j + offset
            diff = s[i] - s[b]
            if s[i + 1] - s[b + direction] != diff:
                continue
            n = 2
            while (
                i + n - 1 in valid
                and b + n * direction - (direction == 1) in valid
                and s[i + n] - s[b + n * direction] == diff
            ):
                n += 1
            if n >= 3 or diff == 0:
                matches.append([i, b, direction, diff, n])
    return dict(
        double=len(
            {(i, b if d == 1 else b - 1) for i, b, d, z, n in matches if z == 0}
        ),
        step_continuations=len(
            {(i, b if d == 1 else b - 1) for i, b, d, z, n in matches if n >= 3}
        ),
        events=matches,
    )


def local(a):
    estimate = a[:, 1] / 50
    return (a[:, 0] - estimate) / np.sqrt(estimate + 1)


def summary(a):
    obs = a[0]
    return dict(
        value=float(obs),
        mean=float(a[1:].mean()),
        q025_50_975=np.quantile(a[1:], [0.025, 0.5, 0.975]).tolist(),
        greater=int((a[1:] > obs).sum()),
        ties=int((a[1:] == obs).sum()),
        n=len(a) - 1,
        p=float(np.mean(a >= obs)),
    )


def samples(size):
    yield "matched", keys(size, 18122026, True)
    k = keys(size, 18122028, True)
    k[:, 18:] = k[0, 18:].copy()
    yield "high_fixed", k


def measure(rows, size=N, block=96):
    work, starts = arrays(rows)
    vectors = np.array([u.counts for u in rows], dtype=np.int32)
    base = vectors @ np.array(WEIGHTS)
    pos = [np.arange(len(rows)), starts]
    opportunities = denominator(work.tolist(), starts.tolist())
    frequencies = {}
    detail = dict(indices=[[r.label, r.anchor, r.total] for r in rows])
    for j, (v, w) in enumerate(transforms(base[None, :], work, starts)):
        hist, hits = real(v[0], w, pos[j])
        frequencies[SCOPES[j]] = hist
        detail[SCOPES[j]] = hits
    out = dict(
        n=len(rows),
        links=len(starts),
        opportunities={k: opportunities[k] for k in SCOPES},
        delta_0_25=frequencies,
        extended=longer(
            base.tolist(), starts.tolist(), detail["equal"], detail["step"]
        ),
    )
    for name, alphabets in samples(size):
        scores = []
        for i in range(0, len(alphabets), block):
            v = alphabets[i : i + block] @ vectors.T
            scores.append(
                np.stack([tally(a, k) for a, k in transforms(v, work, starts)], axis=1)
            )
        a = np.vstack(scores)
        result = {}
        p = {}
        for j, key in enumerate(SCOPES):
            h = frequencies[key]
            assert a[0, j].tolist() == [h[0], sum(h[1:])]
            r = result[key] = dict(
                raw=summary(a[:, j, 0]),
                near=summary(a[:, j, 1]),
                adjusted=summary(local(a[:, j])),
            )
            for field in ("raw", "adjusted"):
                p[key + "_" + field] = r[field]["p"]
        result["holm"] = holm(p)
        out[name] = result
    return out, detail


def checks():
    rng = np.random.default_rng(1888)
    for m in [1, 5, 70, 119]:
        w = rng.integers(0, 5, size=m)
        v = rng.integers(0, 80, size=(20, m))
        r = tally(v, w)
        for i, a in enumerate(v):
            counts = Counter(
                abs(a[j] - a[k]) for j, k in combinations(range(m), 2) if w[j] != w[k]
            )
            assert r[i].tolist() == [counts[0], sum(counts[x] for x in range(1, 26))]
    print("All within-25 counts match a direct pair check.", flush=True)


def main(folder, out):
    checks()
    extra, reports = additional(folder)
    result = dict(input=reports)
    print(reports, flush=True)
    for mode in ("written", "paragraph"):
        data, _ = panels(folder, mode)
        for part, units in data.items():
            label = mode + "_" + part
            result[label], _ = measure([u for u in units if not u.earlier])
            print(label, result[label]["matched"]["holm"], flush=True)
    for part, units in extra.items():
        result[part], events = measure(units)
        save(out / (part + "-paragraph-events.json"), events)
        print(part, result[part]["matched"]["holm"], flush=True)
    save(out / "paragraphs.json", result)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
