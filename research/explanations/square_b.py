#!/usr/bin/env python3
"""Independent ordered substitution check, using collect.py only as corpus adapter."""

import argparse
from collections import Counter, defaultdict
import csv
from itertools import combinations, permutations
import json
from pathlib import Path
import sys

LETTERS = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
VALUES = dict(
    zip(LETTERS, (*range(1, 10), *range(10, 100, 10), *range(100, 1000, 100), 1000))
)
HOLDOUT = set("ياقوت ناسوت ايقان انسان انعام".split())


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def index_corpus(collection, adapter, rows):
    locations = defaultdict(lambda: defaultdict(list))
    clitic_locations = defaultdict(lambda: defaultdict(list))
    vocabulary = set()
    detected = []
    works = set()
    paragraphs = tokens = 0
    for work, paragraph, words in adapter.inventory(collection):
        works.add(work)
        paragraphs += 1
        tokens += len(words)
        vocabulary.update(words)
        for pos, word in enumerate(words, 1):
            # Exact normalized article-bearing surface form.
            if word.startswith("ال"):
                locations[word][work, paragraph].append(pos)
            if stem := adapter.definite(word):
                clitic_locations["ال" + stem][work, paragraph].append(pos)
        for i, j, x, y in adapter.marks(words):
            detected.append((work, paragraph, i + 1, j + 1, x, y))
    expected = [
        (
            r["pin"],
            int(r["p"]),
            int(r["first"]),
            int(r["second"]),
            r["left"],
            r["right"],
        )
        for r in rows
    ]
    if sorted(detected) != sorted(expected):
        raise ValueError("The reconstructed corpus does not reproduce markers.csv")
    return (
        locations,
        clitic_locations,
        {
            "works_with_words": len(works),
            "nonempty_paragraphs": paragraphs,
            "tokens": tokens,
            "distinct_normalized_surfaces": len(vocabulary),
            "distinct_clitic_inclusive_candidate_stems": len(clitic_locations),
            "distinct_exact_article_surfaces": len(locations),
            "distinct_exact_article_candidate_stems": sum(
                bool(adapter.STEM.fullmatch(word[2:])) and word not in adapter.SKIP
                for word in locations
            ),
            "markers_reproduced": len(rows),
            "works_with_markers": len({entry[0] for entry in detected}),
        },
    )


def ordered_positions(word):
    positions = defaultdict(list)
    for i, j in combinations(range(len(word)), 2):
        if word[i] != word[j]:
            positions[word[i] + word[j]].append((i, j))
    return positions


def replace(word, positions, new):
    letters = list(word)
    for i, letter in zip(positions, new):
        letters[i] = letter
    return "".join(letters)


def changes(pair, values, replacements):
    x, y = pair
    if not set(x + y) <= values.keys():
        return
    left = ordered_positions(x)
    right = ordered_positions(y)
    for old in sorted(left.keys() & right.keys()):
        for new in replacements[sum(values[c] for c in old)]:
            if set(old) & set(new):
                continue
            for xpos in left[old]:
                xnext = replace(x, xpos, new)
                for ypos in right[old]:
                    ynext = replace(y, ypos, new)
                    if len({x, y, xnext, ynext}) == 4:
                        yield old, new, xpos, ypos, xnext, ynext


def measure(groups, locations, values, include_ledger=True):
    replacements = defaultdict(list)
    for a, b in permutations(sorted(values), 2):
        replacements[values[a] + values[b]].append(a + b)
    results = {}
    for name, sites_by_pair in groups.items():
        counts = Counter(
            {
                key: 0
                for key in (
                    "pairs_with_only_assigned_letters",
                    "pairs_with_any_arithmetic_choice",
                    "arithmetic_choices_after_distinctness",
                    "choices_left_attested",
                    "choices_right_attested",
                    "choices_both_attested",
                    "pairs_both_attested",
                    "both_attested_choice_site_checks",
                    "checks_yprime_in_source_paragraph",
                    "checks_x_xprime_in_same_work_paragraph",
                    "checks_both",
                    "complete_pairs",
                )
            }
        )
        counts["pairs"] = len(sites_by_pair)
        counts["marker_sites"] = sum(map(len, sites_by_pair.values()))
        records = []
        complete_works = set()
        vocab_quartets = set()
        for pair, sites in sorted(sites_by_pair.items()):
            x, y = pair
            counts["pairs_with_only_assigned_letters"] += set(x + y) <= values.keys()
            pair_has_choice = pair_has_attestation = pair_complete = False
            for old, new, xpos, ypos, xnext, ynext in changes(
                pair, values, replacements
            ):
                counts["arithmetic_choices_after_distinctness"] += 1
                pair_has_choice = True
                lx = locations.get("ال" + xnext, {})
                ly = locations.get("ال" + ynext, {})
                counts["choices_left_attested"] += bool(lx)
                counts["choices_right_attested"] += bool(ly)
                both = bool(lx and ly)
                original_left = locations.get("ال" + x, {})
                contacts = original_left.keys() & lx.keys()
                details = {
                    "pair": pair,
                    "changed_stems": [xnext, ynext],
                    "letters_before": old,
                    "letters_after": new,
                    "letter_sum": sum(values[c] for c in old),
                    "stem_positions_1_based": [
                        [p + 1 for p in xpos],
                        [p + 1 for p in ypos],
                    ],
                    "changed_left_corpus_occurrences": sum(map(len, lx.values())),
                    "changed_right_corpus_occurrences": sum(map(len, ly.values())),
                    "source_checks": [],
                }
                if both:
                    counts["choices_both_attested"] += 1
                    pair_has_attestation = True
                    vocab_quartets.add((x, y, xnext, ynext))
                for work, paragraph, first, second in sites:
                    right_here = ly.get((work, paragraph), [])
                    left_in_work = [
                        [p, original_left[k, p], lx[k, p]]
                        for k, p in sorted(contacts)
                        if k == work
                    ]
                    complete = bool(right_here and left_in_work)
                    if both:
                        counts["both_attested_choice_site_checks"] += 1
                        counts["checks_yprime_in_source_paragraph"] += bool(right_here)
                        counts["checks_x_xprime_in_same_work_paragraph"] += bool(
                            left_in_work
                        )
                        counts["checks_both"] += complete
                        if complete:
                            complete_works.add(work)
                            pair_complete = True
                    details["source_checks"].append(
                        {
                            "site": [work, paragraph, first, second],
                            "yprime_positions": right_here,
                            "left_contacts": left_in_work,
                        }
                    )
                if include_ledger and name == "all_screened":
                    records.append(details)
            counts["pairs_with_any_arithmetic_choice"] += pair_has_choice
            counts["pairs_both_attested"] += pair_has_attestation
            counts["complete_pairs"] += pair_complete
        counts["distinct_vocabulary_quartets"] = len(vocab_quartets)
        results[name] = {
            "counts": dict(counts),
            "complete_works": sorted(complete_works),
        }
        if include_ledger and name == "all_screened":
            results[name]["all_arithmetic_choices"] = records
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection", type=Path)
    parser.add_argument(
        "study",
        type=Path,
        help="explanations directory containing collect.py and reading inputs",
    )
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(args.study.resolve()))
    import collect

    markers = read_csv(args.study / "markers.csv")
    ratings = defaultdict(list)
    for reading in read_csv(args.study / "readers.csv"):
        ratings[int(reading["row"])].append(reading["category"])
    if set(ratings) != set(range(1, 1 + len(markers))) or any(
        len(r) != 2 for r in ratings.values()
    ):
        raise ValueError("Expected exactly two ratings per marker")
    locations, clitic_locations, corpus = index_corpus(
        args.collection.resolve(), collect, markers
    )
    groups = {
        name: defaultdict(list)
        for name in (
            "approved_after_holdout",
            "approved_held_out",
            "all_screened",
            "all_screened_after_holdout",
            "all_screened_held_out",
        )
    }
    for i, row in enumerate(markers, 1):
        pair = row["left"], row["right"]
        site = row["pin"], int(row["p"]), int(row["first"]), int(row["second"])
        held = bool(HOLDOUT.intersection(pair))
        groups["all_screened"][pair].append(site)
        groups["all_screened_held_out" if held else "all_screened_after_holdout"][
            pair
        ].append(site)
        if ratings[i] == ["G", "G"]:
            groups["approved_held_out" if held else "approved_after_holdout"][
                pair
            ].append(site)
    result = {
        "corpus": corpus,
        "locations_use_exact_article_surfaces": True,
        "ordinary_eastern_values": measure(groups, locations, VALUES),
        "post_hoc_sensitivity_assign_ta_marbuta_value_5": measure(
            groups, locations, VALUES | {"ة": VALUES["ه"]}
        ),
        "post_hoc_sensitivity_include_definite_forms_with_clitics": measure(
            groups, clitic_locations, VALUES, include_ledger=False
        ),
    }
    args.output.write_text(
        json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
