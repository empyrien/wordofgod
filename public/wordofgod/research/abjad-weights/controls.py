"""Registered randomization controls for the two fixed abjad matrices."""

from hashlib import sha256
from math import isclose, lcm

import numpy as np

from model_core import histograms, rank_grid


SEED = 19011
MODELS = ("table", "prayer")
CONTROLS = ("matrix_axes", "letter_values", "answer_labels")


def _rank_units(ranks, candidate_count):
    """Represent midpoint ranks as integers in units of half a rank."""
    twice = np.asarray(ranks) * 2
    if (
        not np.all(np.isfinite(twice))
        or np.any(twice < 2)
        or np.any(twice > 2 * candidate_count)
        or not np.array_equal(twice, np.rint(twice))
    ):
        raise ValueError("Expected midpoint ranks in the candidate range")
    return twice.astype(np.int64)


def _summarize(draws, observed, denominator):
    values = np.array([draw / denominator for draw in draws])
    lower, median, upper = np.quantile(values, [0.025, 0.5, 0.975], method="linear")
    exceedances = sum(draw >= observed for draw in draws)
    return {
        "mean": sum(draws) / (len(draws) * denominator),
        "quantiles": {"0.025": float(lower), "0.5": float(median), "0.975": float(upper)},
        "exceedances": exceedances,
        "p": (exceedances + 1) / (len(draws) + 1),
    }


def run_controls(qdocs, adocs, prayer, printed, charcounts, basevals, observed, n=999):
    """Score the same randomization draws for both models at each iteration."""
    candidate_count = len(adocs)
    if len(qdocs) != candidate_count or candidate_count < 1:
        raise ValueError("Questions and answers must have the same positive length")
    if n < 1:
        raise ValueError("At least one draw is required")
    if printed.shape != (19, 11) or prayer.shape != (209,):
        raise ValueError("Expected a 19-by-11 printed matrix and 209 prayer words")
    if charcounts.ndim != 2 or charcounts.shape[1] != 28 or basevals.shape != (28,):
        raise ValueError("Expected counts for 28 letters and 28 base values")

    rows = np.arange(candidate_count)
    # Each rank r is represented by 2r. An exact integer sum avoids floating
    # artifacts when different sets of ranks yield the same reciprocal mean.
    scale = lcm(*range(2, 2 * candidate_count + 1))
    reciprocal = [0, 0] + [2 * (scale // rank) for rank in range(2, 2 * candidate_count + 1)]
    denominator = candidate_count * scale

    def rank_sum(units):
        return sum(reciprocal[rank] for rank in units)

    values = charcounts @ basevals
    q_counts = histograms(qdocs, values, 19)
    a_counts = histograms(adocs, values, 11)
    weights = {"table": printed, "prayer": values[prayer].reshape(19, 11)}
    fixed_grids = {}
    fixed_stats = {}
    draws = {model: {control: [] for control in CONTROLS} for model in MODELS}

    for model in MODELS:
        grid = rank_grid(q_counts, weights[model], a_counts)
        if grid.shape != (candidate_count, candidate_count):
            raise ValueError("Expected one rank per question and candidate answer")
        fixed_grids[model] = _rank_units(grid, candidate_count)
        fixed_stats[model] = rank_sum(fixed_grids[model][rows, rows])
        if not isclose(
            observed[model], fixed_stats[model] / denominator, rel_tol=1e-12, abs_tol=0.0
        ):
            raise ValueError(f"Observed MRR does not match the computed ranks for {model}")

    rng = np.random.Generator(np.random.PCG64(SEED))
    digest = sha256()
    for _ in range(n):
        row_order = rng.permutation(19)
        column_order = rng.permutation(11)
        letter_order = rng.permutation(28)
        answer_order = rng.permutation(candidate_count)
        for order in (row_order, column_order, letter_order, answer_order):
            digest.update(order.astype("<i8").tobytes())

        shuffled_values = charcounts @ basevals[letter_order]
        shuffled_q = histograms(qdocs, shuffled_values, 19)
        shuffled_a = histograms(adocs, shuffled_values, 11)
        shuffled_weights = {"table": printed, "prayer": shuffled_values[prayer].reshape(19, 11)}
        for model in MODELS:
            permuted_matrix = weights[model][np.ix_(row_order, column_order)]
            permuted_grid = rank_grid(q_counts, permuted_matrix, a_counts)
            shuffled_grid = rank_grid(shuffled_q, shuffled_weights[model], shuffled_a)
            draws[model]["matrix_axes"].append(
                rank_sum(_rank_units(permuted_grid[rows, rows], candidate_count))
            )
            draws[model]["letter_values"].append(
                rank_sum(_rank_units(shuffled_grid[rows, rows], candidate_count))
            )
            draws[model]["answer_labels"].append(
                rank_sum(fixed_grids[model][rows, answer_order])
            )

    return {
        "trace": {
            "seed": SEED,
            "draws_per_control": n,
            "numpy_version": np.__version__,
            "generator": "numpy.random.Generator(numpy.random.PCG64(seed))",
            "permutation_sizes_in_draw_order": [19, 11, 28, candidate_count],
            "permutation_axes_in_draw_order": ["rows", "columns", "letters", "answers"],
            "permutations_sha256_le_i64": digest.hexdigest(),
            "quantile_method": "linear",
        },
        "models": {
            model: {
                control: _summarize(draws[model][control], fixed_stats[model], denominator)
                for control in CONTROLS
            }
            for model in MODELS
        },
    }
