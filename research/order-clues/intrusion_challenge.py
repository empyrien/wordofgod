"""Score five possible interior omissions in withheld seven-piece controls."""

from collections import Counter
import json
from pathlib import Path
import sys

import numpy as np

from distance_cases import build, excerpts, reservations
from distance_model import SCALE, training
from intact_carriers import anchors, block_scores
from intact_spans import REQUIRE
from number_lookup import write
from shared_carriers import ORDERS


HERE = Path(__file__).resolve().parent
POSITIONS = range(2, 7)
SYNTHETIC = ("<left>", "<right>")


def controls(paths):
    model, stats = training(paths[:2])
    prior = json.loads((HERE / "distance-model.json").read_text())
    assert all(prior[key] == value for key, value in stats.items())
    hosts, sources, _ = reservations(paths[0])
    by_pin = {book.k: book for group in hosts.values() for book, _ in group}
    original = iter(json.loads((HERE / "shared-carriers.json").read_text())["cases"])
    for meta, _, passage in build(hosts, sources, excerpts(HERE / "distance-prose.tsv")):
        if meta["length"] != 45 or meta["change"] != "intact":
            continue
        row = next(original)
        fields = {key: meta[key] for key in ("id", "language", "kind", "host")}
        assert all(row[key] == value for key, value in fields.items())
        book = by_pin[meta["host"]]
        rules = {}
        for width in REQUIRE:
            choices = anchors(tuple(book.w), book.p, width)
            assert len(choices) == row["rules"][str(width)]["eligible_strings"]
            rules[width] = choices[0][0] if choices else None
        yield model, fields, passage, rules
    assert next(original, None) is None


def setup(passage, width, anchor, order, position):
    first, size = (13, 3) if width == 2 else (19, 1)
    pieces = [passage[i : i + size] for i in range(first, first + size * 6, size)]
    seven = [pieces[j] for j in ORDERS[order]]
    seven.insert(position - 1, passage[:size])

    # The true pieces and added piece carry the same observed repeated expression.
    # For an unplaceable control, use synthetic flanks outside the passage vocabulary.
    tag = anchor if anchor is not None else (SYNTHETIC[0],) * width + (SYNTHETIC[1],) * width
    assert anchor is not None or set(tag).isdisjoint(passage)
    words = tuple(word for piece in seven for word in tag[:width] + piece + tag[width:])
    stride = 2 * width + size
    spans = [(i * stride + width, i * stride + width + size) for i in range(7)]
    return seven, words, spans


def score_options(model, words, spans):
    scores, eligible, inherited, raw = [], [], [], []
    for omit in POSITIONS:
        six = spans[: omit - 1] + spans[omit:]
        full, values, ok, copied = block_scores(model, words, six)
        scores.append(int(values[1, 0]))
        eligible.append(bool(ok[0]))
        inherited.append(copied.tolist())
        raw.append(int(full["observed"]))
    return scores, eligible, inherited, raw


def ranking(scores, eligible, answer):
    groups = [
        [j for j, value in zip(POSITIONS, scores) if eligible[j - 2] and value == level]
        for level in sorted({v for v, ok in zip(scores, eligible) if ok}, reverse=True)
    ]
    place = next((i for i, group in enumerate(groups) if answer in group), None)
    return dict(
        ranking=groups,
        winners=groups[0] if groups else [],
        rank=1 + sum(map(len, groups[:place])) if place is not None else None,
        ties=len(groups[place]) if place is not None else 0,
        eligible_count=sum(eligible),
    )


def puzzles(paths):
    """Yield (metadata, seven word tuples, five scores, flags, five inheritance lists)."""
    for model, meta, passage, rules in controls(paths):
        anchor = rules[2]
        seven, words, spans = setup(passage, 2, anchor, "ordinary", 4)
        scores, eligible, inherited, raw = score_options(model, words, spans)
        yield (
            dict(
                meta,
                width=2,
                order="ordinary",
                position=4,
                synthetic=anchor is None,
                raw_scores=raw,
            ),
            seven,
            scores,
            eligible,
            inherited,
        )


def count(trials, method):
    total = Counter(
        {
            key: 0
            for key in (
                "puzzles",
                "unplaced",
                "none_eligible",
                "true_eligible",
                "unique",
                "tied_top",
                "top_including_ties",
            )
        }
    )
    credit = 0.0
    for trial in trials:
        total["puzzles"] += 1
        if trial is None:
            total["unplaced"] += 1
            continue
        rank = trial[method]
        total["none_eligible"] += not rank["eligible_count"]
        total["true_eligible"] += rank["rank"] is not None
        winners = rank["winners"]
        if trial["position"] in winners:
            total["top_including_ties"] += 1
            total["unique"] += len(winners) == 1
            total["tied_top"] += len(winners) > 1
            credit += 1 / len(winners)
    return dict(
        total, tie_split_wins=round(credit, 8), uniform_guess_expected=total["puzzles"] / 5
    )


def summarize(trials):
    return {
        method: dict(
            all_positions=count(trials, method),
            by_position={pos: count(trials[i::5], method) for i, pos in enumerate(POSITIONS)},
        )
        for method in ("centered", "raw")
    }


def run(paths):
    cases = []
    for model, meta, passage, rules in controls(paths):
        row = dict(meta, rules={})
        for width, anchor in rules.items():
            trials = {}
            for order in ORDERS:
                entries = []
                for position in POSITIONS:
                    _, words, spans = setup(passage, width, anchor, order, position)
                    values, eligible, inherited, raw = score_options(model, words, spans)
                    if anchor is None:
                        assert all(eligible) and not np.any(inherited)
                    entries.append(
                        dict(
                            position=position,
                            scores=values,
                            eligible=eligible,
                            inherited=inherited,
                            raw_scores=raw,
                            centered=ranking(values, eligible, position),
                            raw=ranking(raw, [True] * 5, position),
                        )
                    )
                trials[order] = dict(positions=entries, summary=summarize(entries))
            row["rules"][width] = dict(anchor_available=anchor is not None, orders=trials)
        cases.append(row)
    assert len(cases) == 48

    summary = {}
    for width in REQUIRE:
        table = {}
        for order in ORDERS:
            groups = dict(all_48=[], placeable=[], synthetic=[])
            for row in cases:
                rule = row["rules"][width]
                entries = rule["orders"][order]["positions"]
                if rule["anchor_available"]:
                    groups["all_48"].extend(entries)
                    groups["placeable"].extend(entries)
                else:
                    groups["all_48"].extend([None] * 5)
                    groups["synthetic"].extend(entries)
            table[order] = {group: summarize(entries) for group, entries in groups.items()}
        summary[width] = table
    return dict(
        score_divisors=dict(centered=24 * SCALE, raw=SCALE),
        omission_positions=list(POSITIONS),
        summary=summary,
        cases=cases,
    )


if __name__ == "__main__":
    write(run(sys.argv[1:4]), sys.argv[4])
