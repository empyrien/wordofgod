"""Count necessary six-neighbor opportunities without outputting source words."""

import argparse
from array import array
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [
    str(HERE.parent / "partial-inventory"),
    str(HERE.parent / "paired-petitions"),
]
import inventory  # noqa: E402
from paired import words  # noqa: E402

MIN_LONGER = 106
MIN_SHORTER = 94
MIN_DISTANCE = 9
REQUIRED_SITES = 12
MASK_64 = (1 << 64) - 1
LANGUAGES = ("Ara", "Per")
AUTHORS = ("BB", "BH")


@dataclass(frozen=True, slots=True)
class Paragraph:
    pin: str
    number: int
    language: str
    family: str
    half: int
    tokens: tuple[int, ...]

    @property
    def author(self):
        return self.pin[:2]

    def coordinates(self):
        return {
            "pin": self.pin,
            "paragraph": self.number,
            "tokens": len(self.tokens),
            "language": self.language,
            "family": self.family,
            "half": self.half,
            "link": inventory.link(self.pin, self.number),
        }


def catalogue_column(path, name):
    with path.open(encoding="utf-8", newline="") as handle:
        return {row["pin"]: row[name] for row in csv.DictReader(handle)}


def source_paragraphs(folder):
    languages = catalogue_column(
        HERE.parent / "partial-inventory" / "coverage.csv", "catalogue_language"
    )
    families = catalogue_column(
        HERE.parent / "text-families" / "components.csv", "main"
    )
    halves = {
        family: sha256(("extra21/" + family).encode()).digest()[-1] % 2
        for family in set(families.values())
    }
    dictionary = {}
    paragraphs = []
    census = defaultdict(Counter)
    for pin, _, raw in inventory.records(folder):
        language = languages[pin]
        if language not in LANGUAGES:
            continue
        family = families[pin]
        count = census[pin[:2], language, halves[family]]
        count["records"] += 1
        for number, text in enumerate(inventory.paragraphs(raw), 1):
            count["paragraphs"] += 1
            tokens = words(text)
            length = len(tokens)
            count["tokens"] += length
            if length < MIN_SHORTER:
                continue
            count["shorter_length_eligible"] += 1
            count["longer_length_eligible"] += length >= MIN_LONGER
            encoded = tuple(
                dictionary.setdefault(token, len(dictionary)) for token in tokens
            )
            paragraphs.append(
                Paragraph(pin, number, language, family, halves[family], encoded)
            )
    return paragraphs, census


def six_tokens(tokens, start):
    return tokens[start : start + 6]


def six_neighbors(tokens, center):
    return tokens[center - 3 : center] + tokens[center + 1 : center + 4]


def fingerprint(gram):
    # Hashing finds possible matches. Every reported match is checked by exact
    # equality of the six integer token identifiers.
    return hash(gram) & MASK_64


def gram_index(paragraphs):
    signatures = array("Q")
    offsets = array("Q")
    width = max(len(paragraph.tokens) for paragraph in paragraphs).bit_length()
    for paragraph_id, paragraph in enumerate(paragraphs):
        base = paragraph_id << width
        tokens = paragraph.tokens
        for start in range(len(tokens) - 5):
            signatures.append(fingerprint(six_tokens(tokens, start)))
            offsets.append(base + start)
    signatures = np.frombuffer(signatures, dtype=np.uint64)
    offsets = np.frombuffer(offsets, dtype=np.uint64)
    order = np.argsort(signatures)
    return signatures[order], offsets[order], width


def matched_sites(longer, paragraphs, index, include=None):
    signatures, offsets, width = index
    mask = (1 << width) - 1
    grams = [
        six_neighbors(longer.tokens, center)
        for center in range(3, len(longer.tokens) - 3)
    ]
    queries = np.fromiter(map(fingerprint, grams), dtype=np.uint64, count=len(grams))
    left = signatures.searchsorted(queries, side="left")
    right = signatures.searchsorted(queries, side="right")
    for index_in_longer in np.flatnonzero(right > left):
        center = int(index_in_longer) + 3
        gram = grams[index_in_longer]
        for location in offsets[left[index_in_longer] : right[index_in_longer]]:
            location = int(location)
            paragraph_id = location >> width
            if include is not None and paragraph_id not in include:
                continue
            shorter = paragraphs[paragraph_id]
            if len(shorter.tokens) >= len(longer.tokens):
                continue
            start = location & mask
            if gram == six_tokens(shorter.tokens, start):
                yield paragraph_id, center, start


def greedy_counts(longer, paragraphs, index):
    last_selected = {}
    counts = Counter()
    for paragraph_id, center, _ in matched_sites(longer, paragraphs, index):
        if center - last_selected.get(paragraph_id, -MIN_DISTANCE) >= MIN_DISTANCE:
            last_selected[paragraph_id] = center
            counts[paragraph_id] += 1
    return counts


@dataclass(frozen=True)
class Scope:
    name: str
    author: str | None = None
    language: str | None = None
    half: int | None = None
    exclusion: str | None = None

    def contains(self, paragraph):
        return (
            (self.author is None or self.author == paragraph.author)
            and (self.language is None or self.language == paragraph.language)
            and (self.half is None or self.half == paragraph.half)
        )


def scopes():
    for author in AUTHORS:
        for language in LANGUAGES:
            prefix = f"{author}/{language}"
            for half in (0, 1):
                yield Scope(
                    f"{prefix}/half-{half}/different-family",
                    author,
                    language,
                    half,
                    "family",
                )
                yield Scope(f"{prefix}/half-{half}/all", author, language, half)
            yield Scope(
                f"{prefix}/unsplit/different-family",
                author,
                language,
                exclusion="family",
            )
            yield Scope(
                f"{prefix}/unsplit/different-pin", author, language, exclusion="pin"
            )
            yield Scope(f"{prefix}/unsplit/all", author, language)
        yield Scope(f"{author}/pooled-languages", author=author)
    for language in LANGUAGES:
        yield Scope(f"{language}/pooled-authors", language=language)
    yield Scope("all-authors-and-languages/different-pin", exclusion="pin")
    yield Scope("all-authors-and-languages/all")


def eligible_totals(corpus, scope):
    rows = [paragraph for paragraph in corpus if scope.contains(paragraph)]
    lengths = sorted(len(paragraph.tokens) for paragraph in rows)
    excluded_lengths = defaultdict(list)
    if scope.exclusion:
        for paragraph in rows:
            excluded_lengths[getattr(paragraph, scope.exclusion)].append(
                len(paragraph.tokens)
            )
        for values in excluded_lengths.values():
            values.sort()
    loose = strict = 0
    for paragraph in rows:
        length = len(paragraph.tokens)
        if length < MIN_LONGER:
            continue
        feasible_minimum = max(MIN_SHORTER, (85 * length + 99) // 100)
        upper = bisect_left(lengths, length)
        loose += upper
        strict += upper - bisect_left(lengths, feasible_minimum)
        if scope.exclusion:
            values = excluded_lengths[getattr(paragraph, scope.exclusion)]
            excluded = bisect_left(values, length)
            loose -= excluded
            strict -= excluded - bisect_left(values, feasible_minimum)
    return loose, strict


def full_coordinates(longer, paragraphs, index, survivors):
    sites = defaultdict(lambda: defaultdict(list))
    for paragraph_id, center, start in matched_sites(
        longer, paragraphs, index, survivors
    ):
        sites[paragraph_id][center + 1].append(start + 1)
    for paragraph_id, count in survivors.items():
        shorter = paragraphs[paragraph_id]
        yield {
            "longer": longer.coordinates(),
            "shorter": shorter.coordinates(),
            "ratio_feasible": 100 * len(shorter.tokens) >= 85 * len(longer.tokens),
            "maximum_dispersed_sites": count,
            "all_matches": [
                {"center": center, "shorter_sixgram_starts": sorted(starts)}
                for center, starts in sites[paragraph_id].items()
            ],
        }


def run(folder):
    corpus, census = source_paragraphs(folder)
    panels = list(scopes())
    index = gram_index(corpus)
    print(
        f"Indexed {len(corpus):,} paragraphs and {len(index[0]):,} six-gram occurrences.",
        flush=True,
    )
    histogram = defaultdict(Counter)
    counts = {"without_length_ratio": {}, "with_length_ratio": {}}
    survivor_rows = []
    memberships = [
        {scope for scope in panels if scope.contains(paragraph)} for paragraph in corpus
    ]
    for long_id, longer in enumerate(corpus):
        if len(longer.tokens) < MIN_LONGER:
            continue
        survivors = {}
        for short_id, count in greedy_counts(longer, corpus, index).items():
            shorter = corpus[short_id]
            ratio_feasible = 100 * len(shorter.tokens) >= 85 * len(longer.tokens)
            for scope in memberships[long_id] & memberships[short_id]:
                if scope.exclusion and getattr(longer, scope.exclusion) == getattr(
                    shorter, scope.exclusion
                ):
                    continue
                histogram[scope, False][count] += 1
                if ratio_feasible:
                    histogram[scope, True][count] += 1
            if count >= REQUIRED_SITES:
                survivors[short_id] = count
        if survivors:
            survivor_rows.extend(full_coordinates(longer, corpus, index, survivors))
    for scope in panels:
        totals = eligible_totals(corpus, scope)
        for ratio_check, (label, total) in enumerate(zip(counts, totals)):
            tally = histogram[scope, bool(ratio_check)]
            tally[0] = total - sum(tally.values())
            assert tally[0] >= 0
            counts[label][scope.name] = {
                "length_eligible_pairs": total,
                "pairs_by_maximum_dispersed_sites": dict(sorted(tally.items())),
                "maximum_dispersed_sites": max(tally, default=0),
                "pairs_at_or_above_twelve": sum(
                    n for sites, n in tally.items() if sites >= REQUIRED_SITES
                ),
            }
    survivor_rows.sort(
        key=lambda row: (
            row["longer"]["pin"],
            row["longer"]["paragraph"],
            row["shorter"]["pin"],
            row["shorter"]["paragraph"],
        )
    )
    return {
        "snapshot_commit": inventory.SNAPSHOT["commit"],
        "census": {
            f"{a}/{b}/half-{h}": count for (a, b, h), count in sorted(census.items())
        },
        "counts": counts,
        "surviving_relaxed_pairs": survivor_rows,
    }


def self_test():
    shorter_tokens = tuple(range(94))
    additions = list(range(3, 92, 8))
    longer_tokens = tuple(
        item
        for index, token in enumerate(shorter_tokens)
        for item in ((1000 + index, token) if index in additions else (token,))
    )
    assert len(additions) == REQUIRED_SITES
    assert len(longer_tokens) == MIN_LONGER
    shorter = Paragraph("BB00001", 1, "Ara", "A", 0, shorter_tokens)
    longer = Paragraph("BB00002", 1, "Ara", "B", 0, longer_tokens)
    equal_length = Paragraph("BB00003", 1, "Ara", "C", 1, longer_tokens)
    corpus = [shorter, longer, equal_length]
    index = gram_index(corpus)
    assert greedy_counts(longer, corpus, index) == {0: REQUIRED_SITES}
    rows = list(full_coordinates(longer, corpus, index, {0: REQUIRED_SITES}))
    assert rows[0]["all_matches"] == [
        {"center": center + order + 1, "shorter_sixgram_starts": [center - 2]}
        for order, center in enumerate(additions)
    ]
    assert eligible_totals(corpus, Scope("all")) == (2, 2)
    assert eligible_totals(corpus, Scope("half", half=0, exclusion="family")) == (1, 1)
    # Repeated shorter six-grams can support a site only once.
    repetition = Paragraph("BB00004", 1, "Ara", "D", 0, (0,) * 94)
    repeated_long = Paragraph("BB00005", 1, "Ara", "E", 0, (0,) * 106)
    corpus = [repetition, repeated_long]
    assert greedy_counts(repeated_long, corpus, gram_index(corpus)) == {
        0: REQUIRED_SITES
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "collection", type=Path, nargs="?", help="PI_browser/data/collection"
    )
    parser.add_argument(
        "--output", type=Path, help="Write the coordinate-only JSON result"
    )
    args = parser.parse_args()
    self_test()
    if args.collection is None:
        print("Synthetic opportunity checks passed.")
        return
    if args.output is None:
        parser.error("--output is required when screening the collection")
    result = run(args.collection)
    args.output.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        f"{len(result['surviving_relaxed_pairs']):,} relaxed pairs reach twelve dispersed sites."
    )


if __name__ == "__main__":
    main()
