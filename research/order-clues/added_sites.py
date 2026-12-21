"""Test fixed pairs beside definite name spellings and conditional name shuffles."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import permutations
import json
from pathlib import Path
import sys

import numpy as np

from read_streams import family
from tha_windows import MARKERS, NAMES, SEED, ab, val
from verbs import rows

SEED_PAIR = ("بايات", "الحزن")
STREAMS = ("BB", "BH", "AB", "IT")
WINDOWS = {"preceding": -2, "earlier": 0, "following": 1, "later": 2}
RESTRICTIONS = ("marked", "ba_al", "bayat_al", "qad_ist", "five_five_ba_al")
DRAWS = 99_999
RANDOM_SEED = 510500


def pair(words, start):
    if start < 0 or start + 2 > len(words):
        return None
    tokens = words[start : start + 2]
    values = tuple(map(val, tokens))
    if min(values) <= 0:
        return None
    return tokens, sum(values), sum(map(len, tokens))


def restrictions(words, name_at, start, tokens):
    left, right = tokens
    ba_al = left.startswith("ب") and right.startswith("ال")
    qad_ist = (
        start + 4 <= len(words)
        and words[start + 2] == "قد"
        and len(words[start + 3]) == 6
        and words[start + 3].startswith("است")
    )
    return (
        name_at > 0 and words[name_at - 1] in MARKERS,
        ba_al,
        left == "بايات" and right.startswith("ال"),
        qad_ist,
        ba_al and len(left) == len(right) == 5,
    )


def inspect(paths):
    counts = {
        stream: {
            window: {rule: Counter() for rule in ("all", *RESTRICTIONS)} for window in WINDOWS
        }
        for stream in ("all", *STREAMS)
    }
    hist = defaultdict(Counter)
    names = defaultdict(Counter)
    cases = []
    tha = []
    phrase = []
    sites = []
    for _, pin, paragraph, words in rows(*paths):
        stream = pin[:2]
        assert stream in STREAMS
        for index, token in enumerate(words):
            if words[index : index + 2] == SEED_PAIR:
                nearby = {
                    str(j - index): words[j]
                    for j in range(max(0, index - 2), min(len(words), index + 4))
                    if words[j] in NAMES
                }
                phrase.append(
                    dict(pin=pin, paragraph=paragraph, token=index + 1, nearby_names=nearby)
                )
            if token not in NAMES:
                continue
            target = ab[NAMES[token]]
            names[stream][token] += 1
            outputs = {}
            for window, offset in WINDOWS.items():
                start = index + offset
                result = pair(words, start)
                if result is None:
                    continue
                tokens, total, length = result
                score = total - length
                delta = score - target
                raw_delta = total - target
                tags = [
                    tag
                    for tag, flag in zip(RESTRICTIONS, restrictions(words, index, start, tokens))
                    if flag
                ]
                metrics = dict(
                    eligible=1,
                    adjusted_exact=int(delta == 0),
                    adjusted_one=int(abs(delta) == 1),
                    raw_exact=int(raw_delta == 0),
                    raw_one=int(abs(raw_delta) == 1),
                )
                for stream_key in ("all", stream):
                    for tag in ("all", *tags):
                        counts[stream_key][window][tag].update(metrics)
                    hist[stream_key, window, "adjusted_error"][delta] += 1
                    hist[stream_key, window, "raw_error"][raw_delta] += 1
                detail = dict(
                    window=window,
                    pair_token=start + 1,
                    pair=tokens,
                    value=total,
                    length=length,
                    adjusted=score,
                    target=target,
                    adjusted_error=delta,
                    raw_error=raw_delta,
                    restrictions=tags,
                )
                coordinate = dict(pin=pin, paragraph=paragraph, name_token=index + 1, name=token)
                if min(abs(delta), abs(raw_delta)) <= 1:
                    cases.append(dict(**coordinate, **detail))
                if token == "الثاء":
                    outputs[window] = detail
                if window == "following":
                    sites.append((pin, score, target))
            if token == "الثاء":
                tha.append(
                    dict(pin=pin, paragraph=paragraph, name_token=index + 1, windows=outputs)
                )
    return dict(
        counts=counts,
        hits_and_one_unit_misses=cases,
        tha_sites=tha,
        exact_phrase_sites=phrase,
        name_counts=names,
        histograms={"|".join(key): dict(sorted(h.items())) for key, h in hist.items()},
    ), sites


def pool_parameters(scores, targets):
    score_counts = Counter(scores)
    target_counts = Counter(targets)
    expectation = Fraction(
        sum(n * target_counts[s] for s, n in score_counts.items()), len(scores)
    )
    # Any two-label swap changes the count exactly when a corresponding 2x2 minor is nonzero.
    common = score_counts.keys() & target_counts.keys()
    invariant = not common or len(score_counts) == 1 or len(target_counts) == 1
    return expectation, invariant


def verify():
    for scores, targets in (
        ((1, 2, 9), (1, 1, 2)),
        ((7, 8, 9), (1, 1, 2)),
        ((1, 1, 1), (1, 1, 2)),
        ((1, 2, 9), (1, 1, 1)),
        ((1, 2), (2, 1)),
    ):
        scores_under_permutation = [
            sum(s == t for s, t in zip(scores, order)) for order in permutations(targets)
        ]
        expected, invariant = pool_parameters(scores, targets)
        assert expected == Fraction(sum(scores_under_permutation), len(scores_under_permutation))
        assert invariant == (len(set(scores_under_permutation)) == 1)
    words = ("حرف", "الثاء", *SEED_PAIR, "قد", "استشهد")
    assert pair(words, 2) == (SEED_PAIR, 510, 10)
    assert pair(words, -1) is None and pair(words, 5) is None
    assert all(restrictions(words, 1, 2, SEED_PAIR))


def shuffle(sites, scope, exclude_seed_family):
    pools = defaultdict(list)
    for pin, score, target in sites:
        if exclude_seed_family and family(pin) == family(SEED):
            continue
        pools[pin[:2] if scope == "stream" else pin].append((score, target))
    rng = np.random.default_rng(RANDOM_SEED)
    simulations = np.zeros(DRAWS, dtype=np.int32)
    observed = invariant_matches = 0
    expectation = Fraction(0)
    summaries = {}
    for key, entries in sorted(pools.items()):
        scores, targets = zip(*entries)
        actual = sum(s == t for s, t in entries)
        expected, invariant = pool_parameters(scores, targets)
        expectation += expected
        observed += actual
        summaries[key] = dict(
            sites=len(entries), observed=actual, expectation=str(expected), invariant=invariant
        )
        if invariant:
            invariant_matches += actual
            continue
        # Keep only columns where some assigned target could score. Permute every label first.
        target_array = np.asarray(targets, dtype=np.int16)
        columns = np.flatnonzero(np.isin(scores, targets))
        eligible_scores = np.asarray(scores, dtype=np.int16)[columns]
        for start in range(0, DRAWS, 1024):
            stop = min(start + 1024, DRAWS)
            labels = rng.permuted(
                np.broadcast_to(target_array, (stop - start, len(targets))), axis=1
            )
            simulations[start:stop] += np.count_nonzero(
                labels[:, columns] == eligible_scores, axis=1
            )
    simulations += invariant_matches
    tail_count = int(np.count_nonzero(simulations >= observed))
    return dict(
        sites=sum(map(len, pools.values())),
        observed=observed,
        expectation=str(expectation),
        expectation_decimal=float(expectation),
        draws=DRAWS,
        seed=RANDOM_SEED,
        invariant_pools=sum(row["invariant"] for row in summaries.values()),
        invariant_matches=invariant_matches,
        pools=summaries,
        upper_tail_draws=tail_count,
        upper_tail=(tail_count + 1) / (DRAWS + 1),
        corrected_upper_tail=min(1.0, 4 * (tail_count + 1) / (DRAWS + 1)),
        distribution=sorted(Counter(map(int, simulations)).items()),
    )


if __name__ == "__main__":
    verify()
    test3, sites = inspect(sys.argv[1:4])
    test5 = {
        scope: {
            label: shuffle(sites, scope, omit)
            for label, omit in (("all", False), ("exclude_seed_family", True))
        }
        for scope in ("stream", "record")
    }
    result = dict(test3=test3, test5=test5)
    Path(sys.argv[4]).write_text(
        json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf8"
    )
