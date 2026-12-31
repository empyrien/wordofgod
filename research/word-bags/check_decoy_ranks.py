"""Check sorted decoy marginals and demonstrate exact rank matching synthetically."""

from collections import Counter
from itertools import chain
import json
from pathlib import Path
from runpy import run_path
from statistics import mean
from unittest.mock import patch


def shifted_slots(rows):
    return [
        tuple(rows[(i + rank) % len(rows)][rank] for rank in range(4))
        for i in range(len(rows))
    ]


def rank_counts(rows):
    return [Counter(column) for column in zip(*rows)]


def mean_spread(rows):
    return mean(max(row) - min(row) for row in rows)


def historical_audit(challenges):
    slots = shifted_slots(challenges)
    decoys = [tuple(sorted(row)) for row in slots]
    if rank_counts(challenges) != rank_counts(slots):
        raise RuntimeError("The intermediate slots must preserve the rank counts")

    reordered = sum(slot != decoy for slot, decoy in zip(slots, decoys))
    changed_ranks = sum(
        real != decoy for real, decoy in zip(rank_counts(challenges), rank_counts(decoys))
    )
    pooled = Counter(chain.from_iterable(challenges)) == Counter(chain.from_iterable(decoys))
    print(f"Historical rows reordered by sorting {reordered}/{len(decoys)}")
    print(f"Historical sorted rank multisets changed {changed_ranks}/4")
    print(f"Historical pooled value multiset preserved {pooled}")
    print(f"Historical mean spread {mean_spread(challenges):.2f} -> {mean_spread(decoys):.2f}")


def synthetic_audit(decoder):
    # Disjoint rank ranges make sorting a no-op even after the cross-row shift.
    challenges = [
        tuple(100 * rank + row for rank in range(4))
        for row in range(1, 20)
    ]
    decoys = [tuple(sorted(row)) for row in shifted_slots(challenges)]
    if rank_counts(challenges) != rank_counts(decoys):
        raise RuntimeError("The synthetic fixture must match every sorted rank")

    corpus = [
        (f"synthetic-{i}", [f"token{value}" for value in row])
        for i, row in enumerate(challenges, 1)
    ]
    values = {
        word: value
        for row, (_, words) in zip(challenges, corpus)
        for value, word in zip(row, words)
    }
    with patch.object(decoder["letters"], "value", values.__getitem__):
        matches = decoder["index"](corpus, set(challenges + decoys))
    predict = decoder["predict"]
    hits = sum(
        predict(matches[row])["ordered"] == " ".join(words)
        for row, (_, words) in zip(challenges, corpus)
    )
    decoy_matches = sum(bool(predict(matches[row])["alternatives"]) for row in decoys)
    print("Synthetic sorted rank multisets matched 4/4")
    print(f"Synthetic ordered retrieval {hits}/{len(challenges)}")
    print(f"Synthetic decoy hits {decoy_matches}/{len(decoys)}")


def main():
    directory = Path(__file__).resolve().parent
    challenges = json.loads((directory / "challenges.json").read_text(encoding="utf-8"))
    historical_audit([tuple(row["values"]) for row in challenges])
    synthetic_audit(run_path(str(directory / "predict.py")))


if __name__ == "__main__":
    main()
