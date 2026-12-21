"""Independently evaluate paired-tens eligibility, assignments and bridge coordinates."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
import json
import os
from pathlib import Path
import re
import sys

LETTERS = "يكلمنسعفصق"
TENS = set(LETTERS)
ABJAD_WORD = re.compile("[ابجدهوزحطيكلمنسعفصقرشتثخذضظغ]{4,}")
DISCOVERY = ("الياقوت", "الناسوت")
ORIGINAL_IDS = ("BH00007", "BH00004", "BH00648")
AUTHORS = ("BB", "BH")
NEAR, FAR = "1-19", "20-38"


def canonical(pairs):
    return tuple(sorted("".join(sorted(pair)) for pair in pairs))


HISTORICAL = canonical(("يق", "كص", "لف", "مع", "نس"))
ORIGINAL = canonical(("يق", "نس"))
ORIGINAL_LETTERS = frozenset("يقنس")
REDUCED_HISTORICAL = tuple(pair for pair in HISTORICAL if pair not in ORIGINAL)


@dataclass(frozen=True, slots=True)
class Comparison:
    pin: str
    paragraph: int
    first: int
    second: int
    source_first: str
    source_second: str
    form_first: str
    form_second: str
    alternatives: tuple
    slots: tuple

    @property
    def distance(self):
        return self.second - self.first

    @property
    def band(self):
        return NEAR if self.distance <= 19 else FAR

    @property
    def word_pair(self):
        return tuple(sorted((self.form_first, self.form_second)))

    @property
    def abjad_match(self):
        return set(self.alternatives).issubset(HISTORICAL)

    @property
    def reduced(self):
        return ORIGINAL_LETTERS.isdisjoint("".join(self.alternatives))

    @property
    def location(self):
        return (self.pin, self.paragraph, self.first, self.second)


def token_form(word):
    return word[1:] if word.startswith(("وال", "فال")) else word


@lru_cache(maxsize=131072)
def endpoint(word):
    return (
        word not in DISCOVERY
        and ABJAD_WORD.fullmatch(word) is not None
        and len(TENS.intersection(word)) >= 2
    )


@lru_cache(maxsize=262144)
def contrast(left, right):
    if left == right:
        return None
    slots = []
    used = set()
    for slot, (a, b) in enumerate(zip(left, right, strict=True), 1):
        if a == b:
            continue
        if len(slots) == 2 or a not in TENS or b not in TENS or a in used or b in used:
            return None
        slots.append(slot)
        used.update((a, b))
    if len(slots) != 2:
        return None
    configuration = canonical(
        "".join(word[i - 1] for i in slots) for word in (left, right)
    )
    return None if configuration == ORIGINAL else (configuration, tuple(slots))


def paragraph_comparisons(pin, paragraph, tokens, forms):
    by_length = defaultdict(list)
    for position, form in enumerate(forms, 1):
        if endpoint(form):
            by_length[len(form)].append(position)
    found = []
    for positions in by_length.values():
        for right_index, right_pos in enumerate(positions):
            right = forms[right_pos - 1]
            for left_index in range(right_index - 1, -1, -1):
                left_pos = positions[left_index]
                if right_pos - left_pos > 38:
                    break
                left = forms[left_pos - 1]
                changes = contrast(*sorted((left, right)))
                if changes is not None:
                    configuration, slots = changes
                    found.append(
                        Comparison(
                            pin,
                            paragraph,
                            left_pos,
                            right_pos,
                            tokens[left_pos - 1],
                            tokens[right_pos - 1],
                            left,
                            right,
                            configuration,
                            slots,
                        )
                    )
    return sorted(found, key=lambda row: (row.first, row.second))


def divisions(letters):
    if not letters:
        yield ()
        return
    first, *rest = letters
    for partner in rest:
        for other in divisions(tuple(letter for letter in rest if letter != partner)):
            yield canonical(((first, partner), *other))


def rank(assignments, actual, counts, measure):
    def count_for(assignment, band):
        return sum(counts[band][pair] for pair in combinations(assignment, 2))

    denominators = {band: sum(counts[band].values()) for band in counts}
    states = []
    for assignment in assignments:
        hits = {band: count_for(assignment, band) for band in counts}
        near = Fraction(hits[NEAR], denominators[NEAR]) if denominators[NEAR] else None
        far = Fraction(hits[FAR], denominators[FAR]) if denominators[FAR] else None
        score = (
            near
            if measure == "near"
            else (near - far if near is not None and far is not None else None)
        )
        states.append((assignment, hits, score))
    chosen = next(score for assignment, _, score in states if assignment == actual)
    greater = (
        sum(score > chosen for _, _, score in states) if chosen is not None else None
    )
    equal = (
        sum(score == chosen for _, _, score in states) if chosen is not None else None
    )
    return {
        "assignments": len(states),
        "historical_score": fraction_record(chosen),
        "strictly_higher": greater,
        "tied_including_historical": equal,
        "at_least_as_high": None if greater is None else greater + equal,
        "minimum_rank": None if greater is None else greater + 1,
    }, states


def fraction_record(value):
    return None if value is None else [value.numerator, value.denominator]


def bands(rows):
    result = {}
    for band in (NEAR, FAR):
        occurrences = [row for row in rows if row.band == band]
        distinct = {}
        for row in occurrences:
            distinct.setdefault(row.word_pair, row.alternatives)
        hits = [row for row in occurrences if row.abjad_match]
        result[band] = {
            "eligible_distinct": len(distinct),
            "eligible_occurrences": len(occurrences),
            "eligible_configurations": len(set(distinct.values())),
            "eligible_representatives": len({row.pin for row in occurrences}),
            "numerical_distinct": len({row.word_pair for row in hits}),
            "numerical_occurrences": len(hits),
            "numerical_representatives": sorted({row.pin for row in hits}),
            "numerical_configurations": sorted({row.alternatives for row in hits}),
            "first_eligible": occurrences[0].location if occurrences else None,
            "first_numerical": hits[0].location if hits else None,
        }
    return result


def add_pair_rows(writer, author, scope, rows):
    seen = defaultdict(list)
    for row in rows:
        seen[row.band, row.word_pair].append(row)
    counts = {band: Counter() for band in (NEAR, FAR)}
    for (band, pair), occurrences in sorted(seen.items()):
        first = occurrences[0]
        assert all(row.alternatives == first.alternatives for row in occurrences)
        counts[band][first.alternatives] += 1
        writer.writerow(
            (
                author,
                scope,
                band,
                *pair,
                *first.alternatives,
                int(first.abjad_match),
                len(occurrences),
                len({row.pin for row in occurrences}),
                *first.location,
            )
        )
    return counts


def selected_bridge(rows, tokens, prior):
    for row in rows:
        if not 3 <= row.distance <= 19 or not row.abjad_match or row.first <= prior:
            continue
        prior = row.second
        yield row, tokens[row.second - 3 : row.second - 1]


def writer(output, name, fields):
    handle = output.enter_context(name.open("w", newline="", encoding="utf-8"))
    csv_writer = csv.writer(handle)
    csv_writer.writerow(fields.split())
    return csv_writer


def main():
    from contextlib import ExitStack

    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("base", type=Path, help="pinned PI Browser collection folder")
    cli.add_argument("out", type=Path)
    args = cli.parse_args()
    research = Path(
        os.environ.get("PAIRED_TENS_RESEARCH", Path(__file__).resolve().parents[1])
    )
    sys.path.insert(0, str(research / "partial-inventory"))
    sys.dont_write_bytecode = True
    import inventory

    with (research / "text-families/components.csv").open(
        encoding="utf-8", newline=""
    ) as stream:
        families = {row["pin"]: row["main"] for row in csv.DictReader(stream)}
    named = {families[pin]: pin for pin in ORIGINAL_IDS}
    assert len(named) == 3
    cooccurrences = defaultdict(set)
    members = defaultdict(list)
    observations = defaultdict(list)
    bridges = defaultdict(list)
    all_representatives = defaultdict(list)
    args.out.mkdir(parents=True, exist_ok=True)

    with ExitStack() as files:
        original_csv = writer(
            files,
            args.out / "original-nouns.csv",
            "member representative paragraph ruby_positions nasut_positions named_family",
        )
        for pin, _, raw in inventory.records(args.base):
            family = families[pin]
            members[family].append(pin)
            is_included = pin == family and family not in named
            if is_included:
                all_representatives[pin[:2]].append(pin)
            for index, paragraph in enumerate(inventory.paragraphs(raw), 1):
                tokens = inventory.normalize(paragraph).split()
                forms = [token_form(token) for token in tokens]
                if all(noun in forms for noun in DISCOVERY):
                    cooccurrences[family].add(pin)
                    positions = [
                        " ".join(
                            str(i) for i, form in enumerate(forms, 1) if form == noun
                        )
                        for noun in DISCOVERY
                    ]
                    original_csv.writerow(
                        (pin, family, index, *positions, named.get(family, ""))
                    )
                if not is_included:
                    continue
                current = paragraph_comparisons(pin, index, tokens, forms)
                observations[pin[:2]].extend(current)
                bridges[pin].extend(
                    (row, words) for row, words in selected_bridge(current, tokens, 0)
                )

        additional = set(cooccurrences) - named.keys()
        representative_only = {pin for pin in additional if pin in cooccurrences[pin]}
        summary = {
            "named_families": {
                pin: {
                    "named_id": named[pin],
                    "pinned_members": sorted(members[pin]),
                    "members_with_cooccurrence": sorted(cooccurrences[pin]),
                }
                for pin in sorted(named)
            },
            "further_families_with_cooccurrence": {
                pin: sorted(cooccurrences[pin]) for pin in sorted(additional)
            },
            "authors": {},
        }
        evidence_csv = writer(
            files,
            args.out / "eligible.csv",
            "author pin paragraph first second distance band source_first source_second "
            "form_first form_second slot_1 slot_2 configuration_1 configuration_2 "
            "abjad_match remove_four_eligible cooccurrence_any_member cooccurrence_main",
        )
        bridge_csv = writer(
            files,
            args.out / "bridges.csv",
            "author pin order paragraph first second distance form_first form_second "
            "configuration_1 configuration_2 token_position_1 token_position_2 "
            "token_1 token_2 cooccurrence_any_member cooccurrence_main",
        )
        types_csv = writer(
            files,
            args.out / "distinct.csv",
            "author scope band word_1 word_2 configuration_1 configuration_2 abjad_match "
            "occurrences representatives first_pin first_paragraph first_position second_position",
        )
        ranks_csv = writer(
            files,
            args.out / "ranks.csv",
            "author scope test assignment near_hits far_hits score_numerator score_denominator",
        )
        work_csv = writer(
            files,
            args.out / "bridge-works.csv",
            "author pin bridges opening continuation cooccurrence_any_member cooccurrence_main",
        )

        assignments = tuple(sorted(divisions(LETTERS)))
        restricted = tuple(
            assignment
            for assignment in assignments
            if set(ORIGINAL).issubset(assignment)
        )
        reduced_assignments = tuple(
            sorted(
                divisions(
                    tuple(
                        letter for letter in LETTERS if letter not in ORIGINAL_LETTERS
                    )
                )
            )
        )
        assert (
            len(set(assignments)) == 945
            and len(restricted) == len(set(reduced_assignments)) == 15
        )
        for author in AUTHORS:
            rows = sorted(observations[author], key=lambda row: row.location)
            corpus = sorted(all_representatives[author])
            for row in rows:
                evidence_csv.writerow(
                    (
                        author,
                        *row.location,
                        row.distance,
                        row.band,
                        row.source_first,
                        row.source_second,
                        row.form_first,
                        row.form_second,
                        *row.slots,
                        *row.alternatives,
                        int(row.abjad_match),
                        int(row.reduced),
                        int(row.pin in additional),
                        int(row.pin in representative_only),
                    )
                )
            for pin in corpus:
                n = len(bridges[pin])
                flags = (int(pin in additional), int(pin in representative_only))
                work_csv.writerow((author, pin, n, int(n >= 4), int(n >= 8), *flags))
                for order, (row, words) in enumerate(bridges[pin], 1):
                    bridge_csv.writerow(
                        (
                            author,
                            pin,
                            order,
                            row.paragraph,
                            row.first,
                            row.second,
                            row.distance,
                            row.form_first,
                            row.form_second,
                            *row.alternatives,
                            row.second - 2,
                            row.second - 1,
                            *words,
                            *flags,
                        )
                    )
            report = {
                "representatives": len(corpus),
                "named_excluded_representatives": sorted(
                    pin
                    for pin in named
                    if pin.startswith(author) and pin in members[pin]
                ),
                "named_excluded_members": {
                    family: sum(pin.startswith(author) for pin in members[family])
                    for family in sorted(named)
                },
                "further_excluded_representatives_any_member": sorted(
                    set(corpus) & additional
                ),
                "further_excluded_representatives_main": sorted(
                    set(corpus) & representative_only
                ),
                "scopes": {},
            }
            for scope, omitted in (
                ("primary", set()),
                ("exclude_cooccurrence", additional),
                ("exclude_cooccurrence_main", representative_only),
            ):
                scoped = [row for row in rows if row.pin not in omitted]
                without_four = [row for row in scoped if row.reduced]
                counts = add_pair_rows(types_csv, author, scope, scoped)
                reduced_counts = add_pair_rows(
                    types_csv, author, scope + "_remove_four", without_four
                )
                bridge_counts = {
                    pin: len(bridges[pin]) for pin in corpus if pin not in omitted
                }
                bridge_report = {
                    "maximum": max(bridge_counts.values(), default=0),
                    "openings": sorted(
                        pin for pin, count in bridge_counts.items() if count >= 4
                    ),
                    "continuations": sorted(
                        pin for pin, count in bridge_counts.items() if count >= 8
                    ),
                }
                bridge_report["opening_count"] = len(bridge_report["openings"])
                bridge_report["continuation_count"] = len(
                    bridge_report["continuations"]
                )
                scoped_report = {
                    "bands": bands(scoped),
                    "remove_four_bands": bands(without_four),
                    "bridges": bridge_report,
                    "ranks": {},
                }
                for name, choices, observed, population, measure in (
                    ("near_minus_far", assignments, HISTORICAL, counts, "difference"),
                    ("restricted", restricted, HISTORICAL, counts, "difference"),
                    ("near_only", assignments, HISTORICAL, counts, "near"),
                    (
                        "remove_four",
                        reduced_assignments,
                        REDUCED_HISTORICAL,
                        reduced_counts,
                        "difference",
                    ),
                ):
                    topline, state = rank(choices, observed, population, measure)
                    scoped_report["ranks"][name] = topline
                    for assignment, hits, score in state:
                        numerator, denominator = fraction_record(score) or ("", "")
                        ranks_csv.writerow(
                            (
                                author,
                                scope,
                                name,
                                " ".join(assignment),
                                hits[NEAR],
                                hits[FAR],
                                numerator,
                                denominator,
                            )
                        )
                report["scopes"][scope] = scoped_report
            summary["authors"][author] = report
    (args.out / "toplines.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
