"""All uniform starts and all 88 single shifts, with fixed boundaries."""

from itertools import accumulate
import sys
import numpy as np
from distance_model import SCALE
from distance_joins import arrays
from stride_model import LANG
from number_lookup import write
from pathlib import Path

MIN = -(10**8)
LENGTHS = (15, 45)
MODES = ("total", "sustained")


def uniform(column, d, length):
    # Fold the one-dimensional transition column into rows of d then integrate
    # down the columns. No slice is consumed unless wholly inside one record.
    n = len(column)
    end = n - d * (length - 1)
    if end <= 0:
        return np.empty(0, np.int32)
    p = np.zeros((n + d - 1) // d * d + d, dtype=np.int64)
    p[d : d + n] = column
    mat = p.reshape((-1, d))
    np.cumsum(mat, axis=0, out=mat)
    return (p[(length - 1) * d : (length - 1) * d + end] - p[:end]).astype(np.int32)


def single(a):
    # An in-place update moves the shifted edge right by one gap, keeping
    # every other term except the first two joins at that edge.
    n = len(a)
    end = max(0, n - 307)
    win = np.full(end, MIN, np.int32)
    code = np.full(end, 127, np.int8)
    for h, delta in enumerate((-1, 1)):
        m = n - 308 - delta
        if m <= 0:
            continue
        odd = 7 + delta
        previous = a[:m, odd - 2] + uniform(a[odd:, 5], 7, 44)
        assert len(previous) == m
        for j in range(44):
            if j:
                i = (j - 1) * 7
                previous += a[i : i + m, 5] - a[i : i + m, odd - 2]
                previous += a[i + 7 : i + 7 + m, odd - 2] - a[i + odd : i + odd + m, 5]
            route = 2 * j + h
            change = (previous > win[:m]) | ((previous == win[:m]) & (route < code[:m]))
            win[:m][change] = previous[change]
            code[:m][change] = route
    return win, code


def steps(length, code=None, gap=7):
    return [
        gap if code is None or i != code // 2 else 6 + 2 * (code % 2) for i in range(length - 1)
    ]


def path(first, gaps):
    return list(accumulate([first] + gaps))


def exact(a, j, gaps):
    idx = path(j, gaps)
    assert idx[-1] < len(a)
    return int(sum(int(a[i, d - 2]) for i, d in zip(idx, gaps)))


def verify(a):
    n = len(a)
    checked = 0
    for d in range(2, 20):
        for length in LENGTHS:
            avg = uniform(a[:, d - 2], d, length)
            assert len(avg) == max(0, n - d * (length - 1))
            for j in range(len(avg)):
                assert avg[j] == exact(a, j, steps(length, None, d))
                checked += 1
    b, c = single(a)
    assert len(b) == len(c) == max(n - 307, 0)
    for j in range(len(b)):
        opt = max((exact(a, j, steps(45, r)), -r) for r in range(88) if n - j > 307 + 2 * (r % 2))
        assert opt == (b[j], -int(c[j]))
        checked += 44 + 44 * (n - j > 309)
    return checked


def summarize(z):
    n = len(z)
    return dict(
        n=n,
        maximum=int(z.max()),
        ties=int((z == z.max()).sum()),
        mean=round(float(z.mean()), 3),
        above_zero=int((z > 0).sum()),
    )


def regions(stream, span):
    width = 1 + span
    ar, fa = [1000 * (z[width:] - z[:-width]) for z in stream]
    return np.where(
        (ar >= 75 * width) & (fa < 30 * width),
        0,
        np.where((fa >= 75 * width) & (ar < 50 * width), 1, 2),
    ).astype(np.int8)


class Frame:
    def __init__(self, meta):
        self.meta = meta
        self.lengths = np.array([n for _, _, n, _ in meta], np.int32)
        self.starts = np.array([s for _, _, _, s in meta], np.int32)
        assert np.all(self.lengths > 0) and self.starts[0] == 0
        assert (self.starts[1:] == (self.starts + self.lengths)[:-1]).all()
        self.rec = np.repeat(np.arange(len(meta), dtype=np.int32), self.lengths)
        self.remaining = (self.starts + self.lengths)[self.rec] - np.arange(
            len(self.rec), dtype=np.int32
        )
        self.bh = np.array([k.startswith("BH") for k, _, _, _ in meta])[self.rec]
        self.group, self.family = np.unique([r[1] for r in meta], return_inverse=True)

    def detail(self, idx):
        m = int(self.rec[idx])
        k, f, n, i = self.meta[m]
        return dict(pin=k, family=f, position=int(idx - i + 1), length=n)

    def best(self, indices, z, d, length, used=None):
        cand = indices
        if used:
            forbid = np.array([r[1] in used for r in self.meta])
            cand = cand[~forbid[self.rec[cand]]]
        if not len(cand):
            return None
        top = z[cand].max()
        ids = cand[z[cand] == top]
        j = min(ids, key=lambda i: (self.meta[self.rec[i]][0], i))
        return dict(
            **self.detail(j),
            step=d,
            words=length,
            score=int(top),
            ties=len(ids),
            starts=int(len(cand)),
            available_next=bool(self.remaining[j] > (2 * length - 1) * d),
        )

    def base(self, v, span, extra=None):
        # A stored vector of sorted start, book and family maxima for ranking insertions.
        m = self.bh[: len(v)] & (self.remaining[: len(v)] > span)
        if extra is not None:
            m &= extra
        pos = np.flatnonzero(m)
        valid = v[pos]
        peaks = np.full(len(self.meta), MIN, dtype=np.int64)
        np.maximum.at(peaks, self.rec[pos], valid)
        fam = np.full(len(self.group), MIN, dtype=np.int64)
        np.maximum.at(fam, self.family, peaks)
        return [np.sort(z[z > MIN]) for z in (valid, peaks, fam)]

    def evaluate(self, a, cum, root):
        all_stats = []
        chosen = []
        for d in range(2, 20):
            sums = uniform(a[:, d - 2], d, 15)
            for length in LENGTHS:
                span = (length - 1) * d
                n = len(self.rec) - span
                full = sums if length == 15 else uniform(a[:, d - 2], d, length)
                valid = self.remaining[:n] > span
                assert int(valid.sum()) == int(np.maximum(self.lengths - span, 0).sum())
                if d == 7:
                    save_baseline(root, "total" + str(length), self.base(full, span))
                score = {"total": full}
                if length == 45:
                    score["sustained"] = np.minimum.reduce(
                        [sums[i * d : i * d + n] for i in (0, 15, 30)]
                    )
                    if d == 7:
                        save_baseline(root, "sustained45", self.base(score["sustained"], span))
                for prefix, inside in (("BH", self.bh[:n]), ("BB", ~self.bh[:n])):
                    idx = np.flatnonzero(valid & inside)
                    for mode, z in score.items():
                        peak = self.best(idx, z, d, length)
                        all_stats.append(
                            dict(author=prefix, method=mode, **summarize(z[idx]), peak=peak)
                        )
                if d not in (6, 7, 8) or length != 45:
                    continue
                region = regions(cum, span)
                for prefix, inside in (("BH", self.bh[:n]), ("BB", ~self.bh[:n])):
                    for c, lang in enumerate(LANG):
                        idx = np.flatnonzero(valid & inside & (region == c))
                        avoid = set()
                        for mode, z in score.items():
                            item = self.best(idx, z, d, length, avoid)
                            if item is None:
                                continue
                            avoid.add(item["family"])
                            rec = next(t for t in self.meta if t[0] == item["pin"])
                            j = rec[3] + item["position"] - 1
                            seg = [int(sums[j + i * d]) for i in (0, 15, 30)]
                            seams = [int(a[j + i * d, d - 2]) for i in (14, 29)]
                            assert sum(seg) + sum(seams) == full[j]
                            assert min(seg) == score["sustained"][j]
                            chosen.append(
                                dict(
                                    language=lang,
                                    author=prefix,
                                    method=mode,
                                    **item,
                                    segments=seg,
                                    joins=seams,
                                    total=int(full[j]),
                                )
                            )
        return all_stats, chosen

    def drift(self, a, root):
        # Trim the raw series before the next work at each start. There are 44
        # admissible shortening routes at the last two starts without lengthening.
        v = np.full(len(a), MIN, np.int32)
        code = np.full(len(a), -1, np.int8)
        for _, _, n, b in self.meta:
            if n < 308:
                continue
            peak, route = single(a[b : b + n])
            v[b : b + len(peak)] = peak
            code[b : b + len(peak)] = route
        assert np.array_equal(v > MIN, self.remaining > 307)
        assert np.all(self.remaining[code >= 0] > 307 + 2 * (code[code >= 0] % 2))
        save_baseline(root, "drift45", self.base(v, 307))
        out = {}
        for pref, inside in (("BH", self.bh), ("BB", ~self.bh)):
            idx = np.flatnonzero((v > MIN) & inside)
            p = self.best(idx, v, 7, 45)
            r = next(row for row in self.meta if row[0] == p["pin"])
            j = r[3] + p["position"] - 1
            c = int(code[j])
            assert exact(a, j, steps(45, c)) == p["score"]
            # The next segment of a flexibly shifted start was never part of the test.
            p.pop("available_next")
            out[pref] = dict(
                **summarize(v[idx]),
                routes=int(len(idx) * 44 + ((self.remaining > 309) & inside).sum() * 44),
                peak=p,
                changed_gap=c // 2 + 1,
                new_step=6 + 2 * (c % 2),
            )
        return out


def save_baseline(root, label, data):
    for u, a in zip(("starts", "records", "families"), data):
        np.save(Path(root) / f"{label}-{u}.npy", a)


def main(path):
    _, meta, scores, reg = arrays(path)
    m = meta[:-480]
    n = meta[-480][3]
    assert len(m) == 12309 and all(row[0][:2] in ("BH", "BB") for row in m)
    a = scores[:n]
    check = 0
    for size in (28, 29, 30, 99, 307, 308, 309, 310, 350):
        t = np.random.default_rng(12983 + size).integers(
            -140000, 140001, size=(size, 18), dtype=np.int32
        )
        check += verify(t)
    check += verify(np.zeros((311, 18), dtype=np.int32))
    check += verify(a[:357])
    frame = Frame(m)
    cum = [
        np.concatenate((np.zeros(1, np.int32), np.cumsum(reg[:n, i], dtype=np.int32)))
        for i in (0, 1)
    ]
    stats, chosen = frame.evaluate(a, cum, path)
    drift = frame.drift(a, path)
    return dict(
        scale=SCALE,
        checked=check,
        statistics=stats,
        chosen=chosen,
        drift=drift,
        note="One-based word positions in each record. The scale is 10000 per natural log unit. Source language refers to the contiguous span. Within an author and a language stratum the strongest sustained choice omits the family with the highest total. Identical families can occur in different strata. The 15-word baseline and two 45-word scores cover every eligible start of each spacing. Means use raw sums, so divide by the relevant number of joins for comparisons across lengths. Adjacent starts and steps are dependent.",
    )


if __name__ == "__main__":
    write(main(sys.argv[1]), sys.argv[2])
