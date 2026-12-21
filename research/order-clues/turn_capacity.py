"""Conditional checks for the proposed 172-word turn. See turn-controls-plan.md."""

from pathlib import Path
from itertools import accumulate, combinations
from bisect import bisect_right
from collections import Counter
from fractions import Fraction
import json, sys
import numpy as np

from epistle_openings import letters
from measure_random import SEED, TRIALS
from line_turns import as_written
from number_lookup import write

RANGE = range(160, 211)


def prob(dist, count):
    ans = [Fraction(1)]
    for f in dist:
        p = Fraction(sum(n for k, n in f.items() if count(k)), sum(f.values()))
        ans = [(u * (1 - p) + v * p) for u, v in zip(ans + [0], [0] + ans)]
    return ans


def checks(dist, actual):
    row = {}
    for mode, fun in [
        ("exact", lambda n: n == 172),
        ("near", lambda n: abs(n - 172) <= 5),
        ("residue", lambda n: n % 19 == 1),
        ("near_residue", lambda n: abs(n % 19 - 1) <= 5 or n % 19 >= 15),
    ]:
        freq = prob(dist, fun)
        score = sum(fun(n) for n in actual)
        tail = sum(freq[score:])
        row[mode] = dict(
            observed=score,
            expected=float(sum(j * c for j, c in enumerate(freq))),
            at_least=float(tail),
        )
    return row


def rotate(w, n, space, half):
    lengths = [len(t) + space for t in w]
    assert n < len(w)
    budget = sum(lengths[:n]) + (lengths[n] // 2 if half else 0)
    total = [0] + list(accumulate(lengths + lengths))
    xs = [bisect_right(total, q + budget) - i - 1 for i, q in enumerate(total[: len(w)])]
    assert xs[0] == n
    return Counter(xs)


def global_test(ds, actual):
    rng = np.random.default_rng(SEED)

    def peak(x):
        f = Counter(int(z) for z in x if int(z) in RANGE)
        return max(f.values(), default=0)

    base = peak(actual)
    pairs = sum(i == j for i, j in combinations(actual, 2))
    exact = Counter(actual)
    expected = [sum(q[k] / sum(q.values()) for q in ds) for k in RANGE]
    out = dict(
        observed_pairs=pairs,
        observed_max=base,
        locations=[k for k in RANGE if exact[k] == base],
        fixed={k: [exact[k], round(m, 5)] for k, m in zip(RANGE, expected)},
    )
    sims = np.stack(
        [
            rng.choice(sorted(d), TRIALS, p=np.array([d[k] for k in sorted(d)]) / sum(d.values()))
            for d in ds
        ],
        axis=1,
    )
    tabs = np.zeros((TRIALS, len(RANGE) + 1), np.int16)
    rows = np.arange(TRIALS)
    equal = np.zeros(TRIALS, np.int32)
    for i in range(len(ds)):
        v = sims[:, i]
        idx = np.where((v >= 160) & (v <= 210), v - 160, len(RANGE))
        tabs[rows, idx] += 1
        if i:
            equal += (sims[:, :i] == v[:, None]).sum(axis=1).astype(np.int32)
    for q in range(100):
        assert max(tabs[q, :-1]) == peak(sims[q])
        assert sum(i == j for i, j in combinations(sims[q], 2)) == equal[q]
    for label, arr, t in [("max", tabs[:, :-1].max(axis=1), base), ("pairs", equal, pairs)]:
        ge = int((arr >= t).sum())
        out[label] = dict(
            mean=float(np.mean(arr)), draws=TRIALS, ge=ge, upper=(1 + ge) / (1 + TRIALS)
        )
    return out


def run(all_docs, raw, observations):
    d = {o["i"]: o for o in observations if o["i"] <= 17}
    output = {}
    for key in ("end", "raw_end"):
        w = {i: all_docs[i]["body"] if key == "end" else " ".join(raw[i]).split() for i in d}
        res = {}
        for method, space, half in [
            ("letters", 0, False),
            ("space", 1, False),
            ("letters_half", 0, True),
            ("space_half", 1, True),
            ("jitter", 0, False),
        ]:
            ds = {}
            for i, o in d.items():
                q = o[key]
                ds[i] = (
                    Counter(range(q - 5, q + 6))
                    if method == "jitter"
                    else rotate(w[i], q, space, half)
                )
            r = {}
            for title, allowed in [
                ("all", set(d)),
                ("nonlow", {i for i, o in d.items() if o["grade"] != "low"}),
                ("high", {i for i, o in d.items() if o["grade"] == "high"}),
            ]:
                keep = [i for i in d if i in allowed]
                actual = [d[i][key] for i in keep]
                dist = [ds[i] for i in keep]
                r[title] = checks(dist, actual)
                if title == "all":
                    r["fixed_and_search"] = global_test(dist, actual)
            r["point_masses"] = {i: [ds[i][172], sum(ds[i].values())] for i in d}
            res[method] = r
        output[key] = res
    return output


def main(paths):
    data = json.loads(Path(__file__).with_name("line-turns.json").read_text())
    return run(letters(paths), as_written(paths[0]), data["observations"])


if __name__ == "__main__":
    write(main(sys.argv[1:4]), sys.argv[4])
