"""Run the isolated literal-token sensitivity on the original quotation winners."""

import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path
from statistics import mean

import numpy as np

from quotations import CONTEXT, SHIFT, Index, candidates, select
from scores import DRAW_COUNT, holm, information, sides
from sources import PANELS, bible, quran, works
from study import csv_output, location


SEED = 4614
BUFFER = 8
VARIANTS = ("reach72", "reach24", "clean72", "clean24")
WINDOWS = ("local", "opposite", "distant")
OUTPUTS = (
    "isolated-tests.csv",
    "isolated-strata.csv",
    "isolated-positive.csv",
    "isolated-deletions.csv",
)


def natural(words, direction):
    return words[::-1] if direction == 0 else words


def source_pairs(side):
    return set(pairwise(natural(side.item.omissions[side.direction], side.direction)))


def window_direction(side, kind):
    return 1 - side.direction if kind == "opposite" else side.direction


def isolated_match(side, kind):
    window = side.window(kind)
    if len(window) != CONTEXT:
        return ""
    eligible = side.target.keys() & set(window)
    if len(eligible) != 1 or eligible & set(window[:BUFFER]):
        return ""
    ordered = natural(window, window_direction(side, kind))
    if source_pairs(side) & set(pairwise(ordered)):
        return ""
    return next(iter(eligible))


def qualify(rows, variant):
    clean = variant.startswith("clean")
    distant = variant.endswith("72")
    pools = defaultdict(list)
    for side in rows:
        if (
            len(side.window("local")) != CONTEXT
            or len(side.window("opposite")) != CONTEXT
        ):
            continue
        if distant and len(side.window("distant")) != CONTEXT:
            continue
        item = side.item
        if clean and (item.overlapping or item.continued_left or item.continued_right):
            continue
        pools[side.key].append(side)
    return dict(sorted(pools.items()))


def donors(rows, kind):
    """Return observed and cross-citation hit counts with identical lexical vetoes."""
    near = defaultdict(list)
    far = defaultdict(list)
    adjacent = defaultdict(list)
    for i, side in enumerate(rows):
        words = side.window(kind)
        for term in set(words[:BUFFER]):
            near[term].append(i)
        for term in set(words[BUFFER:]):
            far[term].append(i)
        for pair in set(pairwise(natural(words, window_direction(side, kind)))):
            adjacent[pair].append(i)
    observed = 0
    off_diagonal = 0
    width = len(rows)
    for i, side in enumerate(rows):
        hits = np.zeros(width, dtype=np.int8)
        veto = np.zeros(width, dtype=np.bool_)
        for term in side.target:
            if term in far:
                hits[far[term]] += 1
            if term in near:
                veto[near[term]] = True
        for pair in source_pairs(side):
            if pair in adjacent:
                veto[adjacent[pair]] = True
        accepted = (hits == 1) & ~veto
        observed += int(accepted[i])
        off_diagonal += int(np.count_nonzero(accepted)) - int(accepted[i])
    return observed, off_diagonal


def one_work_mean(rows, hits):
    paired = defaultdict(list)
    for side in rows:
        local, opposite = hits[id(side)][:2]
        paired[side.item.pin, id(side.item)].append(
            int(bool(local)) - int(bool(opposite))
        )
    works = defaultdict(list)
    for (pin, _), comparisons in paired.items():
        works[pin].append(mean(comparisons))
    return {pin: mean(means) for pin, means in sorted(works.items())}


def sign_flip(work_means):
    informative = np.array(
        [value for value in work_means.values() if value], dtype=np.float64
    )
    observed = informative.sum()
    if not len(informative) or abs(observed) <= 1e-12:
        return 1.0, DRAW_COUNT
    rng = np.random.default_rng(SEED)
    count = 0
    for first in range(0, DRAW_COUNT, 256):
        n = min(256, DRAW_COUNT - first)
        signs = rng.integers(0, 2, (n, len(informative)), dtype=np.int8) * 2 - 1
        count += np.count_nonzero(
            np.sum(signs * informative, axis=1) >= observed - 1e-12
        )
    return (1 + count) / (1 + DRAW_COUNT), int(count)


def reach_counts(rows):
    return Counter(
        short_reach=sum(len(side.window("distant")) < CONTEXT for side in rows)
    )


def counts(rows, hits):
    result = Counter()
    for side in rows:
        local, opposite, distant = (bool(x) for x in hits[id(side)])
        result.update(local=local, opposite=opposite, distant=distant)
        result.update(
            own_only=local and not opposite,
            opposite_only=opposite and not local,
            both=local and opposite,
        )
        if len(side.window("distant")) == CONTEXT:
            result.update(distant_n=1, paired_local=local)
    return result


def compare(pools, hits):
    detail = []
    tested = []
    totals = Counter()
    for (direction, size), group in pools.items():
        n = len(group)
        row = dict(direction=direction, source_words=size, eligible=n, tested=0)
        detail.append(row)
        row.update(
            **dict.fromkeys(
                (
                    "local_hits",
                    "opposite_hits",
                    "distant_hits",
                    "distant_n",
                    "own_only",
                    "opposite_only",
                    "both",
                    "short_reach",
                    "distant_paired_local",
                    "other_local",
                    "other_opposite",
                    "other_distant",
                    "other_distant_n",
                )
            )
        )
        if n < 5:
            continue
        tested.extend(group)
        values = counts(group, hits)
        local_count, local_cross = donors(group, "local")
        opposite_count, opposite_cross = donors(group, "opposite")
        assert local_count == values["local"] and opposite_count == values["opposite"]
        distant_rows = [
            side for side in group if len(side.window("distant")) == CONTEXT
        ]
        distant_count = len(distant_rows)
        if distant_count >= 5:
            distant_observed, distant_cross = donors(distant_rows, "distant")
            assert distant_observed == values["distant"]
        else:
            distant_cross = 0
        relatives = dict(
            other_local=local_cross / (n - 1),
            other_opposite=opposite_cross / (n - 1),
            other_distant=distant_cross / (distant_count - 1)
            if distant_count >= 5
            else 0,
            other_distant_n=distant_count if distant_count >= 5 else 0,
        )
        short = reach_counts(group)
        totals.update(values)
        totals.update(relatives)
        totals.update(short)
        row.update(
            tested=n,
            local_hits=local_count,
            opposite_hits=opposite_count,
            distant_hits=values["distant"],
            distant_n=distant_count,
            own_only=values["own_only"],
            opposite_only=values["opposite_only"],
            both=values["both"],
            short_reach=short["short_reach"],
            distant_paired_local=values["paired_local"],
            **relatives,
        )
    return detail, tested, totals


def summarize(pools, hits):
    detail, tested, totals = compare(pools, hits)
    work_means = one_work_mean(tested, hits)
    p, exceedances = sign_flip(work_means)
    n = len(tested)
    any_direction = [set() for _ in range(2)]
    for side in tested:
        local, opposite = (bool(word) for word in hits[id(side)][:2])
        if local != opposite:
            any_direction[int(opposite)].add(side.item.pin)
    return dict(
        eligible=sum(map(len, pools.values())),
        tested=n,
        short_reach=totals["short_reach"],
        own_hits=totals["local"],
        opposite_hits=totals["opposite"],
        own_only=totals["own_only"],
        opposite_only=totals["opposite_only"],
        both=totals["both"],
        neither=n - totals["own_only"] - totals["opposite_only"] - totals["both"],
        distant_n=totals["distant_n"],
        distant_hits=totals["distant"],
        own_hits_on_distant_pairs=totals["paired_local"],
        other_own_rate=totals["other_local"] / n if n else None,
        other_opposite_rate=totals["other_opposite"] / n if n else None,
        other_distant_n=totals["other_distant_n"],
        other_distant_rate=totals["other_distant"] / totals["other_distant_n"]
        if totals["other_distant_n"]
        else None,
        works=len(work_means),
        informative_works=sum(value != 0 for value in work_means.values()),
        own_leaning_works=sum(value > 0 for value in work_means.values()),
        opposite_leaning_works=sum(value < 0 for value in work_means.values()),
        mixed_works=len(any_direction[0] & any_direction[1]),
        work_mean_delta=mean(work_means.values()) if work_means else None,
        exceedances=exceedances if n else None,
        p=p,
        holm=None,
    ), detail


def deletion_rows(pools, hits):
    tested_pools = [group for group in pools.values() if len(group) >= 5]
    work_ids = sorted({side.item.pin for group in tested_pools for side in group})
    for pin in work_ids:
        reduced_groups = [
            [side for side in group if side.item.pin != pin] for group in tested_pools
        ]
        remaining = [
            side for group in reduced_groups if len(group) >= 5 for side in group
        ]
        means = one_work_mean(remaining, hits)
        p, _ = sign_flip(means)
        yield dict(
            dropped=pin,
            tested=len(remaining),
            works=len(means),
            informative_works=sum(value != 0 for value in means.values()),
            work_mean_delta=mean(means.values()) if means else None,
            p=p,
        )


def work_positions(citing_works, positions):
    for pin, paragraphs in citing_works:
        mapping = {}
        starts, numbers = [], []
        offset = 0
        for paragraph, words in paragraphs:
            mapping[paragraph] = offset
            if words:
                starts.append(offset)
                numbers.append(paragraph)
                offset += len(words)
        positions[pin] = mapping, starts, numbers
        yield pin, paragraphs


def witness(index, side, kind, term, positions):
    item = side.item
    direction = window_direction(side, kind)
    skip = SHIFT if kind == "distant" else 0
    start_for_paragraph, starts, paragraphs = positions[item.pin]
    base = start_for_paragraph[item.paragraph]
    left = base + item.span.start - item.continued_left
    right = base + item.span.end + item.continued_right
    citing_positions = []
    for distance, token in enumerate(side.window(kind), skip + 1):
        if token == term:
            absolute = left - distance if direction == 0 else right + distance - 1
            slot = bisect_right(starts, absolute) - 1
            citing_positions.append(
                f"{paragraphs[slot]}.{absolute - starts[slot] + 1}@{distance}"
            )
    source_start, source_end = item.span.source_start, item.span.source_end
    return dict(
        **location(item, index),
        omitted_side=("left", "right")[side.direction],
        control=kind,
        term=term,
        source_positions=" ".join(
            str(source_start - i if side.direction == 0 else source_end + i + 1)
            for i, token in enumerate(item.omissions[side.direction])
            if term == token
        ),
        context_positions=" ".join(citing_positions),
        quotation=" ".join(item.literal),
        omitted=" ".join(natural(item.omissions[side.direction], side.direction)),
        window=" ".join(natural(side.window(kind), direction)),
    )


def run(collection, school, qfile, bible_zip, out):
    out.mkdir(exist_ok=True, parents=True)
    indexes = dict(Bible=Index(bible(bible_zip)), Quran=Index(quran(qfile)))
    positions = {}
    found, _, _ = candidates(
        indexes, work_positions(works(collection, school), positions)
    )
    tests, details, positives, deletions = [], [], [], []
    for name, index in indexes.items():
        selected, _ = select(found[name], 5)
        weight, _, _ = information(index.verses, "literal3")
        for panel in PANELS:
            rows = [
                side
                for (which, _), item in sorted(selected.items())
                if panel == which
                for side in sides(item, "literal3", weight)
            ]
            hits = {
                id(side): tuple(isolated_match(side, kind) for kind in WINDOWS)
                for side in rows
            }
            screened_membership = defaultdict(list)
            tested_membership = defaultdict(list)
            for variant in VARIANTS:
                pools = qualify(rows, variant)
                summary, strata = summarize(pools, hits)
                batch = dict(reference=name, panel=panel, variant=variant)
                tests.append(dict(**batch, **summary))
                details.extend(dict(**batch, **row) for row in strata)
                if variant == "reach72":
                    deletions.extend(
                        dict(**batch, **row) for row in deletion_rows(pools, hits)
                    )
                for group in pools.values():
                    for side in group:
                        screened_membership[id(side)].append(variant)
                        if len(group) >= 5:
                            tested_membership[id(side)].append(variant)
            for side in rows:
                for kind, term in zip(WINDOWS, hits[id(side)], strict=True):
                    if term and id(side) in screened_membership:
                        positives.append(
                            dict(
                                reference=name,
                                screened_in=" ".join(screened_membership[id(side)]),
                                tested_in=" ".join(tested_membership[id(side)]),
                                **witness(index, side, kind, term, positions),
                            )
                        )
    raw = {
        (row["reference"], row["panel"]): row["p"]
        for row in tests
        if row["variant"] == "reach72"
    }
    assert len(raw) == 10
    adjusted = holm(raw)
    for row in tests:
        if row["variant"] == "reach72":
            row["holm"] = adjusted[row["reference"], row["panel"]]
    for row in deletions:
        key = row["reference"], row["panel"]
        reduced_family = dict(raw)
        reduced_family[key] = row["p"]
        row["holm"] = holm(reduced_family)[key]
    for filename, records in zip(
        OUTPUTS, (tests, details, positives, deletions), strict=True
    ):
        csv_output(out / filename, records)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("collection", "school_docx", "quran_json", "bible_usfm_zip", "out"):
        parser.add_argument(name, type=Path)
    run(*vars(parser.parse_args()).values())


if __name__ == "__main__":
    main()
