"""Blind to the inscriptions. Infer possible line totals from masked number readings."""

from collections import defaultdict, Counter
from itertools import permutations, combinations
from pathlib import Path
from sys import argv
import numpy as np
from square import lines, possible, read, NAMES, features
from materials import save, holm

SEED = 600784
DRAWS = 9999
EXAMPLE = (
    195,
    199,
    202,
    188,
    201,
    189,
    194,
    200,
    190,
    204,
    197,
    193,
    198,
    192,
    191,
    203,
)


def arrange(skip):
    """Enumerate all pairs of upper rows. Join to disjoint lower rows on six sums."""
    x = tuple(j for j in range(17) if j != skip)
    assert sum(x) % 4 == 0
    t = sum(x) // 4
    whole = sum(1 << j for j in x)
    positions = defaultdict(list)
    for r in combinations(x, 4):
        if sum(r) == t:
            positions[sum(1 << j for j in r)].extend(permutations(r))
    halves = defaultdict(list)
    for i in positions:
        for j in positions:
            if not (i & j):
                halves[i | j].append((i, j))
    for mask, pairs in halves.items():
        lo = defaultdict(list)
        for i, j in halves.get(whole ^ mask, []):
            for a, b, c, d in positions[i]:
                for e, f, g, h in positions[j]:
                    lo[(a + e, b + f, c + g, d + h, c + h, b + e)].append(
                        (a, b, c, d, e, f, g, h)
                    )
        for i, j in pairs:
            for a, b, c, d in positions[i]:
                for e, f, g, h in positions[j]:
                    key = (
                        t - a - e,
                        t - b - f,
                        t - c - g,
                        t - d - h,
                        t - a - f,
                        t - d - g,
                    )
                    for rest in lo.get(key, ()):
                        yield (a, b, c, d, e, f, g, h) + rest


def banks():
    # 0..15 uses skip 16 for convenience. All other allowed skips are internal.
    allowed = [k for k in range(1, 17) if (sum(range(17)) - k) % 4 == 0]
    assert allowed == [4, 8, 12, 16]
    raw = {}
    for g in reversed(allowed):
        forms = sorted(arrange(g))
        assert len(set(forms)) == len(forms)
        assert all(len(set(lines(u))) == 1 and len(set(u)) == 16 for u in forms)
        raw[g] = np.array(forms, dtype="int16")
    assert (np.array(EXAMPLE) - 188).tolist() in raw[8].tolist()
    assert lines(EXAMPLE) == [784] * 10
    assert set(possible()) == {
        tuple(int(v + 585) for v in u) for u in raw[16] if u[0] == 15
    }
    return raw


def table(bank):
    return bank.sum(axis=1, dtype="int32") // 4


def summary(bank, s, save_winners):
    totals = table(bank)
    best = int(s.max())
    win = np.nonzero(s == best)[0]
    winners = sorted(set(totals[win].tolist()))
    values = sorted(set(totals.tolist()))
    levels = {k: int(s[totals == k].max()) for k in values}
    ranked = sorted(levels.items(), key=lambda x: (-x[1], x[0]))
    res = dict(
        n=len(win),
        best=best,
        totals=winners,
        runner_up=ranked[1][1] if len(ranked) > 1 else None,
    )
    if save_winners:
        res.update(ranking=ranked, matrices=bank[win].tolist())
    return res


def exact(bank, sheets):
    # vectors of units and tens. Include the hundreds only in whole-entry score
    return features(sheets, np.array([[[*str(x)] for x in r[1:]] for r in bank]))


def diagnostic(bank, sheets, feature):
    ids = np.arange(15)
    actual = feature[:, :, ids, ids]
    score = actual.sum(axis=2)
    parts = {k: exact(bank, {k: v})[:, :, ids, ids].sum(2) for k, v in sheets.items()}
    assert np.array_equal(sum(parts.values()), score)
    results = {}
    for j, key in enumerate(NAMES):
        r = summary(bank, score[j], True)
        r["leaving_out"] = {
            k: summary(bank, score[j] - v[j], False) for k, v in parts.items()
        }
        r["cells"] = [summary(bank, score[j] - actual[j, :, i], False) for i in ids]
        results[key] = r
    return results


def permute(bank, feat, res, draws=DRAWS):
    hist = {k: Counter() for k in NAMES}
    rng = np.random.default_rng(SEED)
    # reduce strides to a single contiguous row when sampling
    m = feat.transpose((2, 3, 0, 1)).reshape((15, 15, -1)).copy()
    for start in range(0, draws, 64):
        n = min(64, draws - start)
        p = rng.permuted(np.broadcast_to(np.arange(15), (n, 15)), axis=1)
        tally = m[0, p[:, 0]].copy()
        for i in range(1, 15):
            tally += m[i, p[:, i]]
        scores = tally.reshape(n, 3, len(bank)).max(2)
        for j, k in enumerate(NAMES):
            hist[k].update(scores[:, j].tolist())
    out = {}
    for k, h in hist.items():
        hits = sum(v for i, v in h.items() if i >= res[k]["best"])
        out[k] = dict(hits=hits, p=(1 + hits) / (1 + draws), hist=sorted(h.items()))
    adj = holm({k: v["p"] for k, v in out.items()})
    for k, v in out.items():
        v["holm"] = adj[k]
    return dict(seed=SEED, draws=draws, results=out)


def residues(bank, sheets):
    # Score two digits without a value for the high digit, translating the entire
    # grid by each possible constant, including translations across 99 -> 00.
    allch = np.array([list(f"{j:02d}") for j in range(100)])
    score = np.zeros((2, 16, 100), dtype=np.int8)
    for v in sheets.values():
        match = (
            np.array([list(s[1:]) for s in v["primary"]])[:, None, :]
            == allch[None, :, :]
        )
        score[0] += match.all(axis=2)
        score[1] += match.sum(axis=2).astype(np.int8)
    peaks = {
        k: dict(best=-1, n=0, corner_sum=[])
        for k in ("suffix", "digits", "suffix_no_corner", "digits_no_corner")
    }
    t = table(bank)
    for j in range(100):
        b = bank + j
        best = (score[:, np.arange(16), b % 100]).sum(2)
        cut = best - score[:, 0, b[:, 0] % 100]
        for (k, res), s in zip(peaks.items(), [*best, *cut]):
            mx = int(s.max())
            if mx < res["best"]:
                continue
            if mx > res["best"]:
                res.update(best=mx, n=0, corner_sum=[])
            ids = np.nonzero(s == mx)[0]
            res["n"] += len(ids)
            res["corner_sum"] += list(
                zip((b[ids, 0] % 100).tolist(), ((t[ids] + 4 * j) % 400).tolist())
            )
    for res in peaks.values():
        res["corner_sum"] = sorted(set(res["corner_sum"]))
    return peaks


def study():
    raw = banks()
    info = dict(
        sets={str(k): len(v) for k, v in raw.items()},
        example=EXAMPLE,
        lines=lines(EXAMPLE),
    )
    sheets = read()
    for k, forms in [
        ("consecutive", raw[16]),
        ("enlarged", np.concatenate(list(raw.values()))),
    ]:
        bank = forms + 600 - forms[:, 0, None]
        m = exact(bank, sheets)
        d = diagnostic(bank, sheets, m)
        info[k] = dict(sums=sorted(set(table(bank).tolist())), criteria=d)
        if k == "enlarged":
            info["null"] = permute(bank, m, d)
            info["translations"] = residues(forms, sheets)
    return info


if __name__ == "__main__":
    save(Path(argv[1]) / "inverse.json", study())
