"""Measure record leverage and decompose the published middle-order numerators."""

from collections import Counter
from hashlib import sha256
from math import lcm
import sys

import numpy as np

from intact_middle import A, B, HERE, N, SEED, count, inherited, windows
from intact_spans import fetch, load as unpack, load_pieces, payload
from number_lookup import write
from read_screen import load

SCORES = ("all", "novel")
NAMED = ("BH00004", "BH00006", "BH00002", "BB00003", "IT08")
GAPS = ("0", "1–3", "4–12", "13+")
PARAGRAPHS = ("within", "across")
COHORTS = ("all_gaps_at_least_13", "all_across", "all_gaps_at_most_3")


def signs(positive, negative, total):
    return dict(positive=positive, negative=negative, zero=total - positive - negative)


def tail(simulated, numerator):
    above = int((simulated >= numerator).sum())
    below = int((simulated <= numerator).sum())
    return dict(
        numerator=int(numerator),
        above_or_equal=above,
        below_or_equal=below,
        upper=(above + 1) / (N + 1),
        lower=(below + 1) / (N + 1),
    )


def tally(bucket, label, parts):
    bucket[label]["n"] += 1
    for score, value in zip(SCORES, parts):
        bucket[label][f"{score}_numerator"] += int(value)


def diagnostics(rows, records, words, published):
    by_record = published["by_record"]
    ranked = {
        score: sorted(
            by_record, key=lambda pin: (-abs(by_record[pin][f"{score}_numerator"]), pin)
        )
        for score in SCORES
    }
    dropped = {score: {0: [], 1: pins[:1], 3: pins[:3]} for score, pins in ranked.items()}
    replay = {score: {n: np.zeros(N, dtype=np.int64) for n in (0, 1, 3)} for score in SCORES}
    denominator = lcm(*(v["n"] for v in by_record.values()))
    equal = np.zeros((2, N), dtype=object)
    equal_observed = [0, 0]
    rng = np.random.Generator(np.random.PCG64(SEED))
    stats = {}
    joins = {gap: {paragraph: Counter() for paragraph in PARAGRAPHS} for gap in GAPS}
    cohorts = {label: Counter() for label in COHORTS}
    grouped = {}
    for row in rows:
        grouped.setdefault(row["pin"], []).append(row)
    assert len({record["family"] for record in records.values()}) == len(records)
    for pin, book_rows in grouped.items():
        record = records[pin]
        word_list = words[pin]
        pieces = load_pieces(record, word_list)
        totals = stats[pin] = Counter()
        simulated = np.zeros((2, N), dtype=np.int64)
        for row in book_rows:
            start = row["first_piece"] - 1
            locations = record["locations"][start : start + 6]
            matrix = np.asarray(row["directed"], dtype=np.int64)
            mask = inherited(
                pieces[start : start + 6],
                [word_list[a - 2] for a, _, _, _ in locations],
                [word_list[b] for _, b, _, _ in locations],
            )
            z, _, copied = windows(matrix, mask)
            values = matrix[A, B]
            versions = np.stack((values, np.where(copied, 0, values)))
            components = versions[:, 0] * 24 - versions.sum(axis=1)
            assert np.array_equal(components.sum(axis=1), z[:, 0])
            totals.update(count(z))
            totals["n"] += 1
            simulated += z[:, rng.integers(0, 24, N)]
            gaps = []
            across = []
            for i, (left, right) in enumerate(zip(locations, locations[1:])):
                skipped = right[0] - left[1] - 1
                assert skipped >= 0
                cross = left[2] != right[2]
                gaps.append(skipped)
                across.append(cross)
                gap = GAPS[np.searchsorted((0, 3, 12), skipped)]
                tally(joins[gap], "across" if cross else "within", components[:, i])
            if min(gaps) >= 13:
                tally(cohorts, COHORTS[0], z[:, 0])
            if all(across):
                tally(cohorts, COHORTS[1], z[:, 0])
            if max(gaps) <= 3:
                tally(cohorts, COHORTS[2], z[:, 0])
        assert all(value == by_record[pin][key] for key, value in totals.items())
        weight = denominator // totals["n"]
        equal += simulated.astype(object) * weight
        for i, score in enumerate(SCORES):
            equal_observed[i] += totals[f"{score}_numerator"] * weight
            for n, removed in dropped[score].items():
                if pin not in removed:
                    replay[score][n] += simulated[i]

    assert stats.keys() == by_record.keys()
    assert list(grouped) == [row["pin"] for row in records.values()]
    assert [row["pin"] for row in rows] == [pin for pin in grouped for _ in grouped[pin]]
    assert sum(
        bucket["n"] for section in joins.values() for bucket in section.values()
    ) == 5 * len(rows)
    weights = {}
    for i, score in enumerate(SCORES):
        numerator_key = f"{score}_numerator"
        published_tail = published[("all_edges", "new_edges")[i]]
        assert (
            sum(
                bucket[numerator_key] for section in joins.values() for bucket in section.values()
            )
            == published_tail["numerator"]
        )
        removals = {}
        for n, removed in dropped[score].items():
            retained = [v for pin, v in stats.items() if pin not in removed]
            totals = sum((v["n"] for v in retained))
            assert retained
            result = tail(replay[score][n], sum(v[numerator_key] for v in retained))
            if n == 0:
                assert result == published_tail
            removals[n] = dict(
                **result,
                excluded=removed,
                records=len(retained),
                blocks=totals,
                block_signs=signs(
                    sum(v[f"{score}_above"] for v in retained),
                    sum(v[f"{score}_below"] for v in retained),
                    totals,
                ),
                record_signs=signs(
                    sum(v[numerator_key] > 0 for v in retained),
                    sum(v[numerator_key] < 0 for v in retained),
                    len(retained),
                ),
            )
        weights[score] = dict(
            omissions=removals,
            equal_records=dict(
                **tail(equal[i], equal_observed[i]),
                divisor=denominator * len(stats),
                mean_numerator_per_block_per_record=equal_observed[i]
                / (denominator * len(stats)),
                record_signs=removals[0]["record_signs"],
            ),
        )

    def with_zeros(bucket):
        return {key: bucket[key] for key in ("n", "all_numerator", "novel_numerator")}

    return dict(
        named_records={pin: stats.get(pin) for pin in NAMED},
        by_record=stats,
        weighting=weights,
        joins={
            gap: {key: with_zeros(v) for key, v in group.items()} for gap, group in joins.items()
        },
        block_cohorts={key: with_zeros(v) for key, v in cohorts.items()},
    )


def run(paths):
    published = load(HERE / "intact-middle.json")
    source = load(HERE / "intact.json")
    blocks = unpack("intact-blocks.json.gz")
    spans = unpack("intact-spans.json.gz")
    for name, doc in (("blocks", blocks), ("spans", spans)):
        assert sha256(payload(doc)).hexdigest() == source["hash_uncompressed"][name]
    assert published["draws"] == N and published["seed"] == SEED
    words = fetch(paths, spans["panels"])
    panels = {}
    for label, panel in published["panels"].items():
        records = {record["pin"]: record for record in spans["panels"][label]["chosen"]}
        panels[label] = diagnostics(blocks[label], records, words, panel)
        print(label, flush=True)
    return dict(
        draws=N,
        seed=SEED,
        score_divisor=published["score_divisor"],
        gap_definition="Normalized source tokens strictly between the preceding end and following start.",
        equal_records_definition="Mean of record means. Divide the exact numerator by the listed divisor before applying score_divisor.",
        named_records_definition="Null indicates no retained scored blocks in the panel.",
        limitations=[
            "Omissions and equal weighting are exploratory diagnostics using the original unrestricted 24-order block draws.",
            "Gap cohorts depend on observed locations and overlap. They have no nominal significance tests.",
            "Catalogued texts and normalized word streams cannot establish manuscript readings or independent evidence.",
            "The AB score is applied across streams with varied original languages, including Persian works with Arabic material.",
            "A score preference requires a separate reading test.",
        ],
        panels=panels,
    )


if __name__ == "__main__":
    write(run(sys.argv[1:4]), sys.argv[4])
