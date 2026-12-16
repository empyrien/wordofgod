from itertools import permutations
from pathlib import Path

import numpy as np

from distance_cases import cases


LABELS = range(6)
ORDERS = np.array(list(permutations(LABELS)))
LINKS = [(i, j) for i in LABELS for j in LABELS if i != j]
DRAWS = 9999
SEED = 103617


def score(model, pieces):
    if len(pieces) != 6 or any(not 1 <= len(piece) <= 6 for piece in pieces):
        raise ValueError("A block must have six pieces of one through six words each")

    starts = np.cumsum([0] + [len(piece) for piece in pieces[:-1]])
    ends = starts + [len(piece) - 1 for piece in pieces]
    words = [word for piece in pieces for word in piece]
    codes = model.codes.matrix(words)
    left, right = zip(*LINKS)
    directed = np.zeros((6, 6), dtype=np.int64)
    directed[left, right] = model.values(codes, ends[list(left)], starts[list(right)])
    internal_left = np.arange(len(words) - 1)
    internal_left = internal_left[~np.isin(internal_left, ends)]
    internal = model.values(codes, internal_left, internal_left + 1)

    scores = directed[ORDERS[:, :-1], ORDERS[:, 1:]].sum(axis=1)
    observed = int(scores[0])
    directed_sum = int(directed.sum())
    assert int(scores.sum()) == 120 * directed_sum
    return dict(
        directed=directed.tolist(),
        directed_sum=directed_sum,
        permutation_mean=directed_sum / 6,
        observed=observed,
        worst=int(directed[np.arange(5), np.arange(1, 6)].min()),
        reversed=int(scores[-1]),
        better=int(np.count_nonzero(scores > observed)),
        tied=int(np.count_nonzero(scores == observed)),
        internal_sum=int(internal.sum(dtype=np.int64)),
        internal_count=len(internal),
    ), scores


def simulation(list_of_scores, research=True):
    rng = np.random.Generator(np.random.PCG64(SEED))
    totals = np.zeros(DRAWS, dtype=np.int64)
    maximums = np.full(DRAWS, np.iinfo(np.int64).min, dtype=np.int64)
    observed = []
    for scores in list_of_scores:
        observed.append(int(scores[0]))
        sampled = scores[rng.integers(0, len(ORDERS), size=DRAWS)]
        totals += sampled
        np.maximum(maximums, sampled, out=maximums)

    def statistic(actual, sampled):
        exceedances = int(np.count_nonzero(sampled >= actual))
        tail = (1 + exceedances) / (1 + DRAWS)
        result = dict(observed=actual, exceedances=exceedances, tail=tail)
        if research:
            result["bonferroni"] = min(1.0, 8 * tail)
        return result

    return dict(
        blocks=len(observed),
        draws=DRAWS,
        seed=SEED,
        total=statistic(sum(observed), totals) if observed else None,
        maximum=statistic(max(observed), maximums) if observed else None,
    )


def controls(model, cache):
    rows = []
    for meta, _, words in cases(cache, Path(__file__).with_name("distance-prose.tsv")):
        if meta["length"] != 45 or meta["change"] != "intact":
            continue
        row = {key: meta[key] for key in ("id", "language", "kind", "source")}
        row["three"], _ = score(model, [words[start : start + 3] for start in range(13, 31, 3)])
        row["singles"], _ = score(model, [(word,) for word in words[19:25]])
        rows.append(row)
    assert len(rows) == len({row["id"] for row in rows}) == 48
    return rows


def verify(model=None):
    class Fixture:
        def __init__(self):
            self.codes = self

        def matrix(self, words):
            return np.array([ord(word) for word in words], dtype=np.int64)

        def values(self, codes, left, right):
            return ((codes[left] * 7 + codes[right] * 13) % 41 - 29).astype(np.int32)

        def score(self, words):
            codes = self.matrix(words)
            return self.values(codes, np.arange(len(words) - 1), np.arange(1, len(words)))

    def check_block(predictor, pieces):
        detail, scores = score(predictor, pieces)
        internal = [int(value) for piece in pieces for value in predictor.score(piece)]
        expected = []
        for order in permutations(LABELS):
            words = [word for label in order for word in pieces[label]]
            joined = predictor.score(words)
            expected.append(sum(map(int, joined)) - sum(internal))
        assert scores.dtype == np.int64
        assert scores.tolist() == expected
        observed = expected[0]
        directed = [
            [
                int(predictor.score((left[-1], right[0]))[0]) if i != j else 0
                for j, right in enumerate(pieces)
            ]
            for i, left in enumerate(pieces)
        ]
        assert detail["directed"] == directed
        assert detail["worst"] == min(directed[i][i + 1] for i in range(5))
        assert detail["observed"] == observed
        assert detail["reversed"] == expected[-1]
        assert detail["better"] == sum(v > observed for v in expected)
        assert detail["tied"] == sum(v == observed for v in expected)
        assert detail["internal_count"] == len(internal)
        assert detail["internal_sum"] == sum(internal)
        assert detail["permutation_mean"] == sum(expected) / len(expected)
        return scores

    examples = [
        [tuple(piece) for piece in ("aba", "d", "abcdef", "aba", "ef", "a")],
        [("a",)] * 6,
        [(word,) for word in "abcdef"],
    ]
    score_arrays = [check_block(Fixture(), pieces) for pieces in examples]
    if model is not None:
        examples = [
            [tuple("الله" if word == "a" else word for word in piece) for piece in pieces]
            for pieces in examples
        ]
        for pieces in examples:
            check_block(model, pieces)
    rng = np.random.Generator(np.random.PCG64(SEED))
    sampled = [[int(scores[rng.integers(720)]) for _ in range(DRAWS)] for scores in score_arrays]
    result = simulation(score_arrays)
    observed = [int(scores[0]) for scores in score_arrays]
    for name, combine in (("total", sum), ("maximum", max)):
        row = result[name]
        actual = combine(observed)
        count = sum(combine(per_draw) >= actual for per_draw in zip(*sampled))
        assert row == dict(
            observed=actual,
            exceedances=count,
            tail=(count + 1) / (DRAWS + 1),
            bonferroni=min(1, 8 * (count + 1) / (DRAWS + 1)),
        )
        assert "bonferroni" not in simulation(score_arrays, research=False)[name]
        assert simulation([])[name] is None
    return True
