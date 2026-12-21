"""Fixed 138+8 word name substitution and conditional randomization."""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import accumulate, permutations
import json
from pathlib import Path
import sys

import numpy as np

from nine_frame import books
from tha_windows import NAMES, values

LABELS = tuple(NAMES)
LENGTHS = tuple(map(len, LABELS))
VALUES = [values(word)[:2] for word in LABELS]
METRICS = ("body", "difference", "joint")
DRAWS = 99_999
SEED = 533033


def effect(body, other, label):
    total, letter = VALUES[label]
    body_match = body == total
    difference_match = body - other - LENGTHS[label] == letter
    return int(body_match) | (int(difference_match) << 1)


def passes(code):
    return (code & 1, (code >> 1) & 1, int(code == 3))


def sites(paths):
    result = []
    for key, words, at in books(paths):
        prefix = list(accumulate(map(len, words), initial=0))
        for index in range(141, len(words) - 4):
            if words[index] not in NAMES:
                continue
            label = LABELS.index(words[index])
            start, border, end = index - 141, index - 3, index + 5
            assert key[:2] in ("BB", "BH", "AB", "IT")
            body = prefix[border] - prefix[start]
            other = prefix[end] - prefix[border] - LENGTHS[label]
            result.append(
                dict(
                    key=key,
                    index=index + 1,
                    location=at(index),
                    start=start + 1,
                    end=end,
                    paragraph=at(start)[0] == at(end - 1)[0],
                    body=body,
                    other=other,
                    label=label,
                    effects=tuple(effect(body, other, candidate) for candidate in range(28)),
                )
            )
    return result


def tabulate(rows):
    by_name = []
    for i, word in enumerate(LABELS):
        actual = [row for row in rows if row["label"] == i]
        winners = [row for row in rows if row["effects"][i]]
        body_value, letter_value = VALUES[i]
        by_name.append(
            dict(
                word=word,
                letters=LENGTHS[i],
                total=body_value,
                initial=letter_value,
                remainder=body_value - letter_value,
                actual_sites=len(actual),
                closing_remainder_at_actual_sites=sum(
                    row["other"] + LENGTHS[i] == body_value - letter_value for row in actual
                ),
                successes_at_actual_spelling=sum_metrics(row["effects"][i] for row in actual),
                successes_at_all_sites=sum_metrics(row["effects"][i] for row in winners),
                successes_at_different_spelling=sum_metrics(
                    row["effects"][i] for row in winners if row["label"] != i
                ),
            )
        )
    return dict(
        eligible=len(rows),
        names=by_name,
        observed=sum_metrics(row["effects"][row["label"]] for row in rows),
        sites_with_any_choice=dict(
            zip(
                METRICS,
                (
                    sum(any(passes(code)[j] for code in row["effects"]) for row in rows)
                    for j in range(3)
                ),
            )
        ),
        sites_with_any_different_choice=dict(
            zip(
                METRICS,
                (
                    sum(
                        any(
                            passes(code)[j]
                            for i, code in enumerate(row["effects"])
                            if i != row["label"]
                        )
                        for row in rows
                    )
                    for j in range(3)
                ),
            )
        ),
        different_spelling_successes_with_observed_match_elsewhere={
            metric: sum(
                record["successes_at_different_spelling"][metric]
                for record in by_name
                if record["successes_at_actual_spelling"][metric]
            )
            for metric in METRICS
        },
        matching_sites=[
            dict(
                key=row["key"],
                index=row["index"],
                location=row["location"],
                start=row["start"],
                end=row["end"],
                body=row["body"],
                closing=row["other"] + LENGTHS[row["label"]],
                word=LABELS[row["label"]],
                choices={
                    metric: [
                        word for word, code in zip(LABELS, row["effects"]) if passes(code)[j]
                    ]
                    for j, metric in enumerate(METRICS)
                },
            )
            for row in rows
            if any(row["effects"])
        ],
    )


def sum_metrics(codes):
    counts = Counter(codes)
    return {
        metric: sum(count * passes(code)[j] for code, count in counts.items())
        for j, metric in enumerate(METRICS)
    }


def compress(rows):
    """Aggregate labels by their outcomes on the sites that can ever match."""
    counts = Counter(row["label"] for row in rows)
    active = [row for row in rows if any(row["effects"][label] for label in counts)]
    signatures = Counter()
    for label, count in counts.items():
        signatures[tuple(row["effects"][label] for row in active)] += count
    return active, tuple(signatures), tuple(signatures.values())


def exact_distribution(signatures, counts):
    """Enumerate active-site match counts with multiplicity of complete tokens."""
    n = sum(counts)
    steps = len(signatures[0])

    @lru_cache(None)
    def suffix(left):
        step = n - sum(left)
        if step == steps:
            return {(0, 0, 0): 1}
        out = Counter()
        for col, count in enumerate(left):
            if count:
                increment = passes(signatures[col][step])
                next_left = left[:col] + (count - 1,) + left[col + 1 :]
                for totals, ways in suffix(next_left).items():
                    out[tuple(a + b for a, b in zip(totals, increment))] += count * ways
        return out

    totals = suffix(counts)
    denominator = sum(totals.values())
    return {key: Fraction(ways, denominator) for key, ways in totals.items()}


def convolve(first, second):
    out = defaultdict(Fraction)
    for lhs, a in first.items():
        for rhs, b in second.items():
            out[tuple(x + y for x, y in zip(lhs, rhs))] += a * b
    return dict(out)


def sample(signatures, counts, rng, draws, totals):
    """Sample only the rows that can match, from the full remaining label pool."""
    left = np.broadcast_to(counts, (draws, len(counts))).copy()
    draw_index = np.arange(draws)
    population = sum(counts)
    for step, codes in enumerate(zip(*signatures)):
        limit = rng.integers(population - step, size=draws)
        i = (left.cumsum(axis=1) <= limit[:, None]).sum(axis=1)
        left[draw_index, i] -= 1
        totals += np.asarray([passes(code) for code in codes])[i]


def shuffle(rows, group, equal_lengths):
    groups = defaultdict(list)
    for row in rows:
        key = row["key"][:2] if group == "stream" else row["key"]
        if equal_lengths:
            key = (key, LENGTHS[row["label"]])
        groups[key].append(row)
    rng = np.random.default_rng(SEED)
    totals = np.zeros((DRAWS, 3), dtype=np.int64)
    exact = {(0, 0, 0): Fraction(1)}
    expected = [Fraction(0) for _ in METRICS]
    strata = []
    for key, members in sorted(groups.items()):
        active, signatures, counts = compress(members)
        record = dict(
            key=key,
            size=len(members),
            distinct_names=len({r["label"] for r in members}),
            potentially_matching_sites=len(active),
        )
        strata.append(record)
        if not active:
            continue
        sample(signatures, counts, rng, DRAWS, totals)
        local = exact_distribution(signatures, counts)
        record["distinct_match_totals"] = len(local)
        exact = convolve(exact, local)
        for signature, count in zip(signatures, counts):
            for code in signature:
                for j, hit in enumerate(passes(code)):
                    expected[j] += Fraction(count * hit, len(members))

    observed = sum_metrics(row["effects"][row["label"]] for row in rows)
    results = {}
    for j, metric in enumerate(METRICS):
        distribution = defaultdict(Fraction)
        for result, probability in exact.items():
            distribution[result[j]] += probability
        assert sum(distribution.values()) == 1
        assert sum(k * p for k, p in distribution.items()) == expected[j]
        histogram = Counter(totals[:, j].tolist())
        threshold = observed[metric]
        results[metric] = dict(
            observed=threshold,
            expected=str(expected[j]),
            expected_decimal=float(expected[j]),
            exact_histogram={k: str(p) for k, p in sorted(distribution.items())},
            simulated_histogram=dict(sorted(histogram.items())),
            exact_ties=str(distribution[threshold]),
            exact_tail_including_ties=str(
                sum((p for k, p in distribution.items() if k >= threshold), Fraction(0))
            ),
            simulated_ties=histogram[threshold],
            simulated_tail_including_ties=sum(v for k, v in histogram.items() if k >= threshold),
            degenerate=len(distribution) == 1,
        )
    exact_any_joint = sum((p for n, p in exact.items() if n[2] > 0), Fraction(0))
    return dict(
        group=group,
        exchange_only_equal_written_lengths=equal_lengths,
        strata=strata,
        results=results,
        exact_any_joint=str(exact_any_joint),
        exact_any_joint_decimal=float(exact_any_joint),
        simulated_draws_with_any_joint=int(np.count_nonzero(totals[:, 2])),
    )


def verify():
    names = (0, 0, 1, 2)
    effect_rows = [(0, 3, 0), (1, 2, 3), (0, 0, 0), (2, 0, 1)]
    rows = [dict(label=label, effects=effects) for label, effects in zip(names, effect_rows)]
    _, signatures, counts = compress(rows)
    exact = exact_distribution(signatures, counts)
    brute = Counter()
    for order in permutations(names):
        brute[
            tuple(
                sum(passes(effects[label])[j] for effects, label in zip(effect_rows, order))
                for j in range(3)
            )
        ] += 1
    assert exact == {key: Fraction(count, 24) for key, count in brute.items()}
    samples = np.zeros((DRAWS, 3), dtype=np.int64)
    sample(signatures, counts, np.random.default_rng(SEED), DRAWS, samples)
    sampled = Counter(map(tuple, samples.tolist()))
    assert not sampled.keys() - exact.keys()
    assert all(abs(sampled[k] / DRAWS - float(p)) < 0.006 for k, p in exact.items())


def run(paths):
    verify()
    work = sites(paths)
    scopes = {"work": work, "paragraph": [row for row in work if row["paragraph"]]}
    return dict(
        body_words=138,
        closing_words=8,
        name_position_in_closing=4,
        seed=SEED,
        draws_per_control=DRAWS,
        random_generator="NumPy PCG64",
        scopes={
            scope: dict(
                **tabulate(rows),
                controls=[
                    shuffle(rows, group, length)
                    for group in ("stream", "book")
                    for length in (False, True)
                ],
            )
            for scope, rows in scopes.items()
        },
    )


if __name__ == "__main__":
    Path(sys.argv[4]).write_text(
        json.dumps(run(sys.argv[1:4]), ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
