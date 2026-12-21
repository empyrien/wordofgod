"""Score directional reuse and run matched permutations."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from math import log

import numpy as np

from quotations import CONTEXT, SHIFT, Candidate
from sources import SUFFIXES


MODES = ("stripped3", "stripped2", "literal3")
DRAW_COUNT = 9999
SEED = 4613
PREFIXES = ("وال", "فال", "ال", "و", "ف")
SIZE_BANDS = {
    1: "1",
    2: "2–3",
    3: "2–3",
    **dict.fromkeys(range(4, 7), "4–6"),
    **dict.fromkeys(range(7, 13), "7–12"),
}


@lru_cache(maxsize=200000)
def readings(token, mode):
    limit = 2 if mode == "stripped2" else 3
    if mode == "literal3":
        return (token,) if len(token) >= limit else ()
    initial = {token}
    for prefix in PREFIXES:
        if token.startswith(prefix):
            initial.add(token[len(prefix) :])
    endings = {
        form[: -len(ending)]
        for form in initial
        for ending in SUFFIXES
        if form.endswith(ending)
    }
    return tuple(sorted(form for form in initial | endings if len(form) >= limit))


def forms(tokens, mode):
    return {form for token in tokens for form in readings(token, mode)}


def information(verses, mode):
    frequency = Counter()
    for verse in verses:
        frequency.update(forms(verse.words, mode))
    common = {
        form
        for form in sorted(frequency, key=lambda form: (-frequency[form], form))[:100]
    }
    weights = {
        form: log((1 + len(verses)) / (1 + count))
        for form, count in frequency.items()
        if count > 1 and form not in common
    }
    return weights, frequency, common


@dataclass(slots=True)
class Side:
    item: Candidate
    direction: int
    target: dict
    mode: str

    @property
    def key(self):
        return self.direction, SIZE_BANDS[len(self.item.omissions[self.direction])]

    def window(self, kind):
        direction = self.direction
        if kind == "opposite":
            direction = 1 - direction
        offset = SHIFT if kind == "distant" else 0
        return self.item.contexts[direction][offset : offset + CONTEXT]

    def matching(self, words):
        return sorted(self.target.keys() & forms(words, self.mode))

    def score(self, words):
        return sum(self.target[term] for term in self.matching(words))


def sides(item, mode, weight):
    quoted = forms(item.literal, mode)
    result = []
    for direction, omission in enumerate(item.omissions):
        if omission:
            target = {
                term: weight[term]
                for term in sorted(forms(omission, mode) - quoted)
                if term in weight
            }
            result.append(Side(item, direction, target, mode))
    return result


def matrix(rows, windows):
    columns = defaultdict(list)
    for column, window in enumerate(windows):
        for term in forms(window, rows[column].mode):
            columns[term].append(column)
    result = np.zeros((len(rows), len(rows)), dtype=np.float64)
    for row, side in enumerate(rows):
        for term, weight in side.target.items():
            if term in columns:
                result[row, columns[term]] += weight
    return result


def expectation(scores):
    observed = scores.diagonal()
    return (scores.sum(axis=1) - observed) / (len(scores) - 1)


def permuted_totals(scores, rng, permuted):
    n = len(scores)
    row_ids = np.arange(n)
    for first in range(0, DRAW_COUNT, 128):
        batch = permuted[first : first + 128]
        orders = rng.permuted(np.broadcast_to(row_ids, (len(batch), n)), axis=1)
        batch += scores[row_ids, orders].sum(axis=1)


def work_sensitivity(differences):
    if not differences:
        return None, None, 0
    work_means = np.array(
        [np.mean(differences[pin]) for pin in sorted(differences)], dtype=np.float64
    )
    observed = work_means.sum()
    rng = np.random.default_rng(SEED)
    at_least = 0
    for i in range(0, DRAW_COUNT, 128):
        size = min(128, DRAW_COUNT - i)
        signs = rng.integers(0, 2, (size, len(work_means)), dtype=np.int8) * 2 - 1
        scores = np.sum(signs * work_means, axis=1)
        at_least += np.count_nonzero(scores >= observed - 1e-10)
    return (
        float(work_means.mean()),
        float((1 + at_least) / (1 + DRAW_COUNT)),
        len(work_means),
    )


def matched_test(rows, abridged=False, collect=False):
    grouped = defaultdict(list)
    for row in rows:
        width = len(row.window("local"))
        if width == CONTEXT or (abridged and width > 0):
            grouped[row.key + (width,)].append(row)
    totals = Counter()
    strata = []
    residuals = defaultdict(list)
    rng = np.random.default_rng(SEED)
    permutation = np.zeros(DRAW_COUNT)
    for key, group in sorted(grouped.items()):
        detail = dict(
            direction=key[0],
            size=key[1],
            context_words=key[2],
            n=len(group),
            weight=None,
            expected=None,
            hits=None,
            expected_hits=None,
        )
        strata.append(detail)
        if len(group) < 5:
            continue
        scores = matrix(group, [row.window("local") for row in group])
        local = scores.diagonal()
        baseline = expectation(scores)
        hit_rate = np.count_nonzero(local)
        baseline_hit_rate = expectation(scores > 0).sum()
        totals.update(
            n=len(group),
            weight=local.sum(),
            expected=baseline.sum(),
            hits=hit_rate,
            expected_hits=baseline_hit_rate,
        )
        detail.update(
            weight=float(local.mean()),
            expected=float(baseline.mean()),
            hits=int(hit_rate),
            expected_hits=float(baseline_hit_rate),
        )
        permuted_totals(scores, rng, permutation)
        if collect:
            for side, difference in zip(group, local - baseline, strict=True):
                residuals[side.item.pin].append(float(difference))
    n = totals["n"]
    cluster_effect, cluster_p, work_count = work_sensitivity(residuals)
    if not n:
        return dict(
            n=0,
            weight=None,
            expected=None,
            delta=None,
            hit_rate=None,
            expected_hit_rate=None,
            p=1.0,
            exceedances=None,
            work_count=work_count,
            cluster_effect=cluster_effect,
            cluster_p=cluster_p,
        ), strata
    exceedances = int(np.count_nonzero(permutation >= totals["weight"] - 1e-10))
    return dict(
        n=n,
        weight=float(totals["weight"] / n),
        expected=float(totals["expected"] / n),
        delta=float((totals["weight"] - totals["expected"]) / n),
        hit_rate=float(totals["hits"] / n),
        expected_hit_rate=float(totals["expected_hits"] / n),
        p=(1 + exceedances) / (1 + DRAW_COUNT),
        exceedances=exceedances,
        work_count=work_count,
        cluster_effect=cluster_effect,
        cluster_p=cluster_p,
    ), strata


def paired_control(rows, kind):
    grouped = defaultdict(list)
    differences = defaultdict(list)
    totals = Counter()
    for row in rows:
        near, alternative = row.window("local"), row.window(kind)
        width = min(len(near), len(alternative))
        if width == 0:
            continue
        near, alternative = near[:width], alternative[:width]
        local_score = row.score(near)
        alternative_score = row.score(alternative)
        totals.update(pairs=1, local=local_score, alternative=alternative_score)
        differences[row.item.pin].append(local_score - alternative_score)
        grouped[row.key + (width,)].append((row, near, alternative))
    for group in grouped.values():
        if len(group) < 5:
            continue
        subset, own, other = zip(*group, strict=True)
        local_scores = matrix(subset, own)
        alternative_scores = matrix(subset, other)
        totals.update(
            matched_n=len(group),
            matched_local=local_scores.diagonal().sum(),
            matched_alternative=alternative_scores.diagonal().sum(),
            expected_local=expectation(local_scores).sum(),
            expected_alternative=expectation(alternative_scores).sum(),
        )
    n, matched = totals["pairs"], totals["matched_n"]
    cluster_effect, cluster_p, work_count = work_sensitivity(differences)
    return dict(
        n=n,
        local=totals["local"] / n if n else None,
        alternative=totals["alternative"] / n if n else None,
        delta=(totals["local"] - totals["alternative"]) / n if n else None,
        matched_n=matched,
        matched_local=float(totals["matched_local"] / matched) if matched else None,
        matched_alternative=float(totals["matched_alternative"] / matched)
        if matched
        else None,
        expected_local=float(totals["expected_local"] / matched) if matched else None,
        expected_alternative=float(totals["expected_alternative"] / matched)
        if matched
        else None,
        work_count=work_count,
        cluster_effect=cluster_effect,
        cluster_p=cluster_p,
    )


def holm(raw_p):
    adjusted = {}
    previous = 0
    for i, (key, value) in enumerate(
        sorted(raw_p.items(), key=lambda item: (item[1], item[0]))
    ):
        previous = min(1.0, max(previous, value * (len(raw_p) - i)))
        adjusted[key] = previous
    return adjusted
