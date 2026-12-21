"""Reproduce the old association baseline for fixed step-seven distance controls."""

from collections import defaultdict
import json
from pathlib import Path
from statistics import median
import sys

import numpy as np

from distance_cases import ORDERS, cases
from read_streams import family
from stride_model import AR, FA, HERE, LANG, SCALE, Model, study

LENGTHS = (15, 45)
STEP = 7
LEVELS = ("starts", "records", "families")


def sliding_sums(transitions, length, step=STEP):
    """Return the summed adjacent transitions at every valid original-word start.

    transitions[i] is the score from position i to i+step. Split the
    transitions by residue so an ordinary prefix difference yields each sum.
    """
    count = max(0, len(transitions) - (length - 2) * step)
    scores = np.empty(count, dtype=np.int64)
    for residue in range(min(step, count)):
        lane = transitions[residue::step]
        prefix = np.concatenate(([0], np.cumsum(lane, dtype=np.int64)))
        scores[residue::step] = prefix[length - 1 :] - prefix[: -(length - 1)]
    return scores


def transitions(model, words):
    return np.fromiter(
        (model.value(left, right) for left, right in zip(words, words[STEP:])),
        dtype=np.int32,
        count=max(0, len(words) - STEP),
    )


class Background:
    def __init__(self):
        self.windows = []
        self.records = {}
        self.families = {}
        self.peak = None
        self.ties = []

    def add(self, pin, group, scores, starts=None):
        if not scores.size:
            return
        self.windows.append(scores.astype(np.int32))
        peak = int(scores.max())
        self.records[pin] = peak
        self.families[group] = max(peak, self.families.get(group, peak))
        if self.peak is None or peak >= self.peak:
            if peak != self.peak:
                self.peak = peak
                self.ties.clear()
            offsets = np.flatnonzero(scores == peak)
            if starts is not None:
                offsets = starts[offsets]
            self.ties.extend([pin, int(offset) + 1] for offset in offsets)

    def distributions(self):
        return [
            np.sort(np.concatenate(self.windows)),
            np.sort(list(self.records.values())),
            np.sort(list(self.families.values())),
        ]

    def summary(self):
        return dict(
            starts=sum(map(len, self.windows)),
            records=len(self.records),
            families=len(self.families),
            peak_sum_micro=self.peak,
            peak_locations=sorted(self.ties),
        )


def language_starts(words, count):
    width = 14 * STEP + 1

    def cue_counts(cues):
        prefix = np.concatenate(([0], np.cumsum([word in cues for word in words])))
        return (prefix[width:] - prefix[:-width]) * 1000

    ar, fa = cue_counts(AR), cue_counts(FA)
    labels = np.full(count, 2)
    labels[(ar >= 75 * width) & (fa < 30 * width)] = 0
    labels[(fa >= 75 * width) & (ar < 50 * width)] = 1
    return labels


def backgrounds(model, cache):
    result = {length: Background() for length in LENGTHS}
    strata = {code: Background() for code in LANG}
    previous = json.loads((HERE / "stride-scores.json").read_text())
    assert previous["paths"][0] == "seven" and previous["scale"] == SCALE
    assert model.stats == previous["audit"]["training"]
    records = words = verified_starts = 0
    for book in study(cache):
        records += 1
        words += len(book.w)
        joins = transitions(model, book.w)
        group = family(book.k)
        for length in LENGTHS:
            scores = sliding_sums(joins, length)
            result[length].add(book.k, group, scores)
            if scores.size:
                for start in {0, len(scores) // 2, len(scores) - 1}:
                    target = book.w[start : start + length * STEP : STEP]
                    assert scores[start] == model.evaluate(target)
                    verified_starts += 1
            if length == 15 and scores.size:
                codes = language_starts(book.w, len(scores))
                for index, code in enumerate(LANG):
                    starts = np.flatnonzero(codes == index)
                    strata[code].add(book.k, group, scores[starts], starts)
    assert (records, words) == (previous["audit"]["records"], previous["audit"]["words"])
    check = {}
    for code, background in dict(strata, all=result[15]).items():
        d = background.summary()
        pin, start = d["peak_locations"][0]
        observed = [
            0,
            d["starts"],
            d["records"],
            d["families"],
            d["peak_sum_micro"],
            pin,
            start,
            len(d["peak_locations"]),
            d["families"],
            d["families"],
        ]
        assert observed == previous["screens"][f"unrestricted/{code}"]["original"]
        check[code] = observed
    return result, dict(
        stride_scores_unrestricted_route_zero=check,
        training=model.stats,
        corpus_records=records,
        corpus_words=words,
        direct_sum_checks=verified_starts,
    )


def exceedances(distributions, score):
    counts = {}
    for level, values in zip(LEVELS, distributions):
        left = int(np.searchsorted(values, score, side="left"))
        right = int(np.searchsorted(values, score, side="right"))
        counts[level] = dict(
            greater=len(values) - right, tied=right - left, ge=len(values) - left
        )
    return counts


def trial(model, meta, words, target, distribution):
    length = meta["length"]
    scores = sliding_sums(transitions(model, words), length)
    start = meta["start"] - 1
    at = int(scores[start])
    target_score = model.evaluate(target)
    route = {start}
    pos = start
    for step in meta["true_steps"]:
        pos += step
        route.add(pos)
    if meta["change"] in ORDERS:
        assert at == target_score
    best = int(scores.max())
    winners = np.flatnonzero(scores == best)
    chosen = int(winners[0])
    overlap = len(route.intersection(range(chosen, chosen + length * STEP, STEP)))
    greater = int(np.count_nonzero(scores > at))
    target_ties = np.flatnonzero(scores == at)
    return dict(
        meta,
        true_route_sum_micro=target_score,
        at_start_sum_micro=at,
        peak_sum_micro=best,
        peak_start=chosen + 1,
        peak_tied_starts=(winners + 1).tolist(),
        at_score_tied_starts=(target_ties + 1).tolist(),
        at_start_rank=1 + greater + int(np.searchsorted(target_ties, start)),
        positions_correct=overlap,
        exact_start=chosen == start,
        exact=overlap == length,
        at_least_80_percent=overlap * 5 >= length * 4,
        at_least_half=overlap * 2 >= length,
        bh_at_start=exceedances(distribution, at),
    )


def counts(rows):
    return dict(
        trials=len(rows),
        **{
            key: sum(r[key] for r in rows)
            for key in ("exact_start", "exact", "at_least_80_percent", "at_least_half")
        },
        peak_tie_trials=sum(len(r["peak_tied_starts"]) > 1 for r in rows),
        target_score_tie_trials=sum(len(r["at_score_tied_starts"]) > 1 for r in rows),
        bh={
            level: {
                "target_above_all": sum(r["bh_at_start"][level]["ge"] == 0 for r in rows),
                "median_ge": median(r["bh_at_start"][level]["ge"] for r in rows),
            }
            for level in LEVELS
        },
    )


def compare(rows):
    paired = defaultdict(dict)
    for row in rows:
        paired[row["id"]][row["change"]] = row["at_start_sum_micro"]
    comparisons = {}
    for change in ORDERS[1:]:
        deltas = [scores["intact"] - scores[change] for scores in paired.values()]
        comparisons[change] = dict(
            wins=sum(d > 0 for d in deltas),
            ties=sum(d == 0 for d in deltas),
            losses=sum(d < 0 for d in deltas),
        )
    return comparisons


def summarize(rows):
    groups = defaultdict(list)
    for r in rows:
        for language in ("all", r["language"]):
            for kind in ("all", "authored" if r["kind"] != "source" else "source"):
                groups[r["length"], language, kind].append(r)
            if r["kind"] != "source":
                groups[r["length"], language, r["kind"]].append(r)
    return [
        dict(
            length=length,
            language=language,
            kind=kind,
            intact_vs=compare(group),
            localization={
                change: counts([r for r in group if r["change"] == change])
                for change in sorted({r["change"] for r in group})
            },
        )
        for (length, language, kind), group in sorted(groups.items())
    ]


def main(cache, extra, prose, output):
    model = Model([cache, extra])
    raw, audit = backgrounds(model, cache)
    distributions = {length: bg.distributions() for length, bg in raw.items()}
    rows = [
        trial(model, meta, words, target, distributions[meta["length"]])
        for meta, words, target in cases(cache, prose)
    ]
    assert len(rows) == 480
    intact = {
        (row["id"], row["length"]): row["at_start_sum_micro"]
        for row in rows
        if row["change"] == "intact"
    }
    for row in rows:
        if row["change"] in ORDERS[1:]:
            row["intact_minus_at_start_sum_micro"] = (
                intact[row["id"], row["length"]] - row["at_start_sum_micro"]
            )
    payload = dict(
        step=STEP,
        scale=SCALE,
        audit=audit,
        background={length: bg.summary() for length, bg in raw.items()},
        groups=summarize(rows),
        rows=rows,
    )
    Path(output).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:])
