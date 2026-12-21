"""Check the fixed petition-word sequence in the pinned public inventory."""

import argparse
import csv
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
from inventory import normalize, paragraphs, records  # noqa: E402

GROUPS = (
    ("فردانيت", "ربانيت", "ديموميت"),
    ("حماديت", "ياقوتيت"),
    ("قدوسيت", "يمين", "وصافيت", "مجاديت"),
    ("حق", "كافوريت", "ملاكيت"),
    ("عظاميت", "ديانيت", "لاهوتيت"),
    ("قيوميت", "ديهوريت", "وحدانيت", "سبوحيت"),
)
STEMS = tuple(stem for group in GROUPS for stem in group)
EXCLUDED = "BB00038"


def spellings():
    forms = {}
    for slot, stem in enumerate(STEMS, 1):
        independent = (
            (stem[:-1] + "ة", stem[:-1] + "ه") if stem.endswith("يت") else (stem,)
        )
        endings = {stem + suffix for suffix in ("ك", "كم", "ه", "ها", "هم", "نا", "ي")}
        endings.update(article + noun for article in ("", "ال") for noun in independent)
        for prefix in ("", "و", "ف"):
            for preposition in ("", "ب"):
                for form in endings:
                    forms.setdefault(normalize(prefix + preposition + form), set()).add(
                        slot
                    )
    return {form: sorted(slots) for form, slots in forms.items()}


def subsequences(hits):
    # Paths are ordered by hit indices before slot labels. Updating from a
    # snapshot keeps ambiguous parses of one token from matching two slots.
    best = [()] * (len(STEMS) + 1)
    for index, hit in enumerate(hits):
        previous = best.copy()
        for slot in hit["slots"]:
            prefix = min(previous[:slot], key=lambda path: (-len(path), path))
            candidate = prefix + ((index, slot),)
            best[slot] = min(best[slot], candidate, key=lambda path: (-len(path), path))
    longest = min(best, key=lambda path: (-len(path), path))
    return longest, best[-1] if len(best[-1]) == len(STEMS) else ()


def short_sequences(hits):
    boundaries = [0]
    for group in GROUPS:
        boundaries.append(boundaries[-1] + len(group))
    for start, first in enumerate(boundaries[:-2]):
        for last in boundaries[start + 2 :]:
            if last - first < 6:
                continue
            slots = range(first + 1, last + 1)
            for index in range(len(hits) - len(slots) + 1):
                if all(
                    slot in hits[index + offset]["slots"]
                    for offset, slot in enumerate(slots)
                ):
                    yield tuple(
                        (index + offset, slot) for offset, slot in enumerate(slots)
                    )


def positions(path, hits):
    return [{**hits[index], "slot": slot} for index, slot in path]


def inspect_work(pin, hits, work_paragraphs):
    distinct = {slot for hit in hits for slot in hit["slots"]}
    longest, complete = subsequences(hits)
    short = list(short_sequences(hits)) if len(distinct) >= 6 else []
    context = {
        hits[index]["paragraph"]: work_paragraphs[hits[index]["paragraph"] - 1]
        for path in [complete, *short]
        for index, _ in path
    }
    return {
        "pin": pin,
        "distinct_count": len(distinct),
        "distinct_slots": sorted(distinct),
        "first_distinct_slots": list(
            dict.fromkeys(slot for hit in hits for slot in hit["slots"])
        ),
        "longest_length": len(longest),
        "longest": positions(longest, hits),
        "earliest_complete": positions(complete, hits),
        "short_matches": [positions(path, hits) for path in short],
        "match_context": context,
        "hits": hits,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection", type=Path)
    args = parser.parse_args()
    with (HERE.parent / "text-families" / "components.csv").open(
        encoding="utf-8", newline=""
    ) as source:
        components = {row["pin"]: row for row in csv.DictReader(source)}
    excluded_main = components[EXCLUDED]["main"]
    forms = spellings()
    authors = {
        prefix: {
            "nonempty_representatives": 0,
            "complete_works": 0,
            "short_works": 0,
            "short_matches": 0,
        }
        for prefix in ("BB", "BH")
    }
    scanned = set()
    results = []
    for pin, _, raw in records(args.collection):
        row = components.get(pin)
        if row is None or row["main"] != pin or pin == excluded_main:
            continue
        work_paragraphs = paragraphs(raw)
        hits = []
        nonempty = False
        for paragraph, content in enumerate(work_paragraphs, 1):
            tokens = normalize(content).split()
            nonempty |= bool(tokens)
            for token, form in enumerate(tokens, 1):
                if form in forms:
                    hits.append(
                        {
                            "paragraph": paragraph,
                            "token": token,
                            "form": form,
                            "slots": forms[form],
                        }
                    )
        if not nonempty:
            continue
        scanned.add(pin)
        author = authors[pin[:2]]
        author["nonempty_representatives"] += 1
        result = inspect_work(pin, hits, work_paragraphs)
        author["complete_works"] += bool(result["earliest_complete"])
        author["short_works"] += bool(result["short_matches"])
        author["short_matches"] += len(result["short_matches"])
        results.append(result)
    max_distinct = max(result["distinct_count"] for result in results)
    max_length = max(result["longest_length"] for result in results)
    expected = {
        pin
        for pin, row in components.items()
        if row["main"] == pin and pin != excluded_main and int(row["words"]) > 0
    }
    print(
        json.dumps(
            {
                "slots": STEMS,
                "excluded_main": excluded_main,
                "authors": authors,
                "max_distinct": max_distinct,
                "max_distinct_pins": sorted(
                    result["pin"]
                    for result in results
                    if result["distinct_count"] == max_distinct
                ),
                "max_length": max_length,
                "max_length_pins": sorted(
                    result["pin"]
                    for result in results
                    if result["longest_length"] == max_length
                ),
                "expected_but_unscanned": sorted(expected - scanned),
                "scanned_but_not_expected": sorted(scanned - expected),
                "works": sorted(
                    (
                        result
                        for result in results
                        if result["distinct_count"] >= 6
                        or result["distinct_count"] == max_distinct
                        or result["longest_length"] == max_length
                    ),
                    key=lambda result: result["pin"],
                ),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
