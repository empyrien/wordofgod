"""CPU-only scoring for a query histogram, literal weight matrix and answer histograms."""

import numpy as np


def histograms(docs, word_values, bins):
    buckets = (word_values - 1) % bins
    return np.stack([np.bincount(buckets[doc], minlength=bins) for doc in docs])


def ranks(scores):
    """Descending rank of every candidate, using the midpoint of exact ties."""
    order = np.argsort(-scores, axis=1, kind="stable")
    ordered = np.take_along_axis(scores, order, axis=1)
    changes = ordered[:, 1:] != ordered[:, :-1]
    edge = np.ones((len(scores), 1), dtype=bool)
    pos = np.arange(1, scores.shape[1]+1)
    first = np.maximum.accumulate(np.where(np.hstack((edge, changes)), pos, 0), axis=1)
    last = np.where(np.hstack((changes, edge)), pos, scores.shape[1]+1)
    last = np.minimum.accumulate(last[:, ::-1], axis=1)[:, ::-1]
    result = np.empty(scores.shape)
    np.put_along_axis(result, order, (first + last) / 2, axis=1)
    return result


def rank_grid(q_counts, weights, a_counts):
    # The positive question length cancels within a single ranking.
    numerator = q_counts @ weights @ a_counts.T
    lengths = a_counts.sum(axis=1)
    if min(lengths) <= 0 or min(q_counts.sum(axis=1)) <= 0:
        raise ValueError("A ranked document has no mapped words")
    if int(numerator.max()) * int(lengths.max()) >= 2**50:
        raise ValueError("Cannot guarantee distinct rational scores stay distinct in float64")
    return ranks(numerator / lengths)


def summary(grid):
    gold = np.diag(grid)
    best = grid.min(axis=1)
    ties = (grid == best[:, None]).sum(axis=1)
    return dict(mrr=float(np.mean(1/gold)), median_rank=float(np.median(gold)),
                top_one_credit=float(np.sum((gold == best) / ties)),
                top_one_unique=int(np.sum((gold == best) & (ties == 1))),
                questions_with_tied_first=int(np.sum(ties > 1)))


def verify():
    q = np.eye(11, 19, dtype=np.int64)
    answers = np.eye(11, dtype=np.int64)
    weights = np.zeros((19, 11), dtype=np.int64)
    order = (np.arange(11) + 3) % 11
    weights[np.arange(11), order] = 5
    planted = rank_grid(q, weights, answers[order])
    assert summary(planted)["top_one_unique"] == 11
    tied = rank_grid(q, np.ones_like(weights), answers)
    assert np.all(tied == 6) and np.isclose(summary(tied)["top_one_credit"], 1)
