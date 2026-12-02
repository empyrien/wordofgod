"""Score the registered five-name order and exact numerical multiset."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "word-bags"))
from make_challenge import load_score

POINTERS = ("عادل", "فاضل", "سلطان", "عالم", "قادر")
ROTATIONS = {POINTERS[i:] + POINTERS[:i] for i in range(len(POINTERS))}
READINGS = {
    conjunction + article + name + ending: name
    for name in POINTERS
    for conjunction in ("", "و", "ف")
    for article in ("", "ال")
    for ending in ("", "ا")
}

numbers = load_score("book-pointers")
healing = load_score("healing-key")
SIGNATURE = tuple(sorted(map(numbers.value, POINTERS)))


def inba61_pages(path, last_page):
    segments = []
    for line in path.read_text().splitlines():
        marker = healing.PAGE_LINE.fullmatch(line)
        if marker:
            segments.append((int(marker[1]), []))
        elif segments:
            segments[-1][1].append(line)

    expected_labels = tuple(range(2, 24)) + tuple(range(25, 30)) + (29,)
    expected_labels += tuple(range(31, 62)) + (61, 62, 63, 64, 66, 66, 67, 69, 71)
    if tuple(label for label, _ in segments) != expected_labels:
        raise ValueError("Unexpected INBA 61 page-marker run")
    printed = [page for page in range(2, 72) if page not in {24, 70}]
    pages = {page: "\n".join(lines) for page, (_, lines) in zip(printed, segments)}
    for page, opening in ((24, "العطشان فراتك"), (70, "غالبا على مملكتك")):
        before, found, after = pages[page - 1].partition(opening)
        if not found:
            raise ValueError(f"Scan-verified opening of page {page} is absent")
        pages[page - 1] = before
        pages[page] = found + after
    pages[72] = last_page.read_text()
    return {page: numbers.normalize(pages[page]).split() for page in sorted(pages)}


def occurrences(pages):
    return {
        page: [dict(page=page, word=i, form=word, name=READINGS[word])
               for i, word in enumerate(words, 1) if word in READINGS]
        for page, words in pages.items()
    }


def first_order(occurrence_groups):
    rows = []
    for start, end, occurrences_here in occurrence_groups:
        first = {}
        for match in occurrences_here:
            first.setdefault(match["name"], match)
        if len(first) == len(POINTERS):
            order = tuple(first)
            rows.append(dict(pages=[start, end], order=order,
                             matches_rotation=order in ROTATIONS,
                             first_occurrences=list(first.values())))
    return dict(opportunities=len(rows), rotations=sum(row["matches_rotation"] for row in rows),
                rows=rows)


def order_test(pages):
    found = occurrences(pages)
    counts = Counter(occurrence["name"] for name_matches in found.values()
                     for occurrence in name_matches)
    single = first_order((page, page, matches) for page, matches in found.items())
    adjacent = first_order((page, page + 1, found[page] + found[page + 1])
                           for page in found if page + 1 in found)
    complete_pages = {row["pages"][0] for row in single["rows"]}
    for row in adjacent["rows"]:
        a, b = row["pages"]
        row["includes_complete_single_pages"] = sorted({a, b} & complete_pages)
        row["first_occurrences_cross_page_break"] = (
            len({match["page"] for match in row["first_occurrences"]}) > 1
        )
    overlaps = [[left["pages"], right["pages"]] for i, left in enumerate(adjacent["rows"])
                for right in adjacent["rows"][i + 1:]
                if left["pages"][1] >= right["pages"][0]]
    return dict(pages=len(pages), adjacent_pairs=sum(page + 1 in pages for page in pages),
                frequencies={name: counts[name] for name in POINTERS},
                occurrences={page: matches for page, matches in found.items() if matches},
                single=single, adjacent=adjacent, overlapping_adjacent_opportunities=overlaps)


def multiset_test(corpus):
    matches = []
    units = windows = valued_windows = 0
    for location, words in corpus:
        units += 1
        values = list(map(numbers.value, words))
        for index, group in enumerate(zip(*(values[i:] for i in range(len(POINTERS))))):
            windows += 1
            if None in group:
                continue
            valued_windows += 1
            if tuple(sorted(group)) == SIGNATURE:
                phrase = words[index:index + len(POINTERS)]
                matches.append(dict(unit=location, word=index + 1, words=phrase, values=group,
                                    predicted_start=phrase[0] == POINTERS[0],
                                    exact_order=tuple(phrase) == POINTERS))
    grouped = Counter(tuple(match["words"]) for match in matches)
    return dict(units=units, windows=windows, valued_windows=valued_windows,
                hit_count=len(matches), distinct_readings=len(grouped),
                predicted_start_hits=sum(match["predicted_start"] for match in matches),
                readings=[dict(words=phrase, occurrences=count) for phrase, count in sorted(grouped.items())],
                matches=matches)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("inba62", "inba61", "inba49", "additional"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--inba61-last-page", type=Path,
                        default=Path(__file__).with_name("inba61-page72.txt"))
    args = parser.parse_args()

    original = numbers.normalize(args.inba62.read_text())
    span = re.search("مثلا اگر در بيان مظهر عدلي است او است عادل.*?قدرتي است او است قادر", original)
    if span is None:
        raise ValueError("Cannot locate the five-name passage in the supplied Persian Bayán")
    attested_order = tuple(word for word in span[0].split() if word in POINTERS)
    if attested_order != POINTERS:
        raise ValueError("Source order differs from protocol")

    repaired = inba61_pages(args.inba61, args.inba61_last_page)
    corpora = dict(inba61=repaired.items(), inba49=healing.pages(args.inba49),
                   additional=numbers.tablets(args.additional))
    planted = list(POINTERS)
    planted[0], planted[1] = planted[1], planted[0]
    changed = planted.copy()
    changed[1] += "ا"
    planted_result = multiset_test([("permuted", planted)])
    changed_result = multiset_test([("unit-change", changed)])
    if planted_result["hit_count"] != 1 or changed_result["hit_count"] != 0:
        raise ValueError("Five-name matcher failed its controls")

    result = dict(
        sources_sha256={name: sha256(path.read_bytes()).hexdigest()
                        for name, path in vars(args).items()},
        source_order=attested_order,
        ordered_values=list(map(numbers.value, POINTERS)),
        multiset=SIGNATURE,
        order_test=order_test(repaired),
        multiset_tests={name: multiset_test(corpus) for name, corpus in corpora.items()},
        controls=dict(permuted=planted_result, unit_change=dict(words=changed,
                      values=list(map(numbers.value, changed)), **changed_result)),
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
