"""Score the registered Ḥamd calls in normalized paragraph text."""

import json
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from hashlib import sha256
from pathlib import Path

from positions import val
from verbs import rows
from verify_100 import ACTIONS

SOURCE = "BB00654"
FIRST = (
    (6, "torah", "jesus", "david"),
    (7, "gospel", "muhammad", "moses"),
    (8, "furqan", "point", "jesus"),
    (9, "bayan", "promised", "muhammad"),
)
PHRASES = {
    "torah": ("التورية", "التوراة"),
    "gospel": ("الانجيل",),
    "furqan": ("الفرقان",),
    "quran": ("القران",),
    "bayan": ("البيان",),
    "david": ("داود",),
    "moses": ("موسي",),
    "jesus": ("عيسي",),
    "muhammad": ("محمد",),
    "point": ("النقطة", "نقطة البيان"),
    "promised": ("من يظهره الله",),
    "king": ("مالك يوم الدين",),
    "king_defective": ("مال يوم الدين",),
    "king_appearing": ("مالك يوم ظهوره",),
    "worship": ("اياك نعبد",),
    "worship_extra": ("اياك ان نعبد",),
    "help": ("اياك نستعين",),
    "path": ("الصراط المستقيم",),
    "guidance_command": ("اهدنا الصراط",),
    "path_paraphrase": ("صراطك المستقيم",),
    "mercy_repeated": ("الرحمن الرحيم الحمد لله رب العالمين الرحمن الرحيم",),
    "nabil": ("نبيل بعد علي",),
    "nabil_prefixed": ("بنبيل بعد علي", "لنبيل بعد علي"),
    "previous_generic": ("كتاب من ظهر من قبلك",),
    "second_previous_generic": ("من ظهر من قبل قبلك",),
}
BOOKS = ("torah", "gospel", "furqan", "quran", "bayan")
OBEY = {"اطيع", "اطيعن", "نطيع", "نطيعن"}
HELP = {"استعين", "استعينن", "نستعين", "نستعينن", "لاستعين", "لاستعينن", "لنستعين", "لنستعينن"}
FOILS = ACTIONS[3:5]
ROLLING = {
    7: ("التورية", "الزبور"),
    8: ("الانجيل", "التورية"),
    10: ("الفرقان", "الانجيل"),
    12: ("البيان", "الفرقان"),
    13: ("كتاب من يظهره الله", "البيان"),
    14: ("كتاب من يظهر من بعد يظهره الله", "كتاب من يظهره الله"),
    15: ("كتاب من ظهر من قبلك", "كتاب من ظهر من قبل قبلك"),
    18: ("كتاب من ظهر من قبلك", "من ظهر من قبل قبلك"),
}


def bare(word):
    return word[1:] if word.startswith(("واياك", "وال")) else word


def pass_phrases(words, lookup):
    # Retain token positions when recovering a leading conjunction.
    hits = defaultdict(list)
    for start, raw in enumerate(words):
        word = bare(raw)
        for tag, phrase in lookup.get(word, ()):
            end = start + len(phrase)
            if tuple(map(bare, words[start:end])) == phrase:
                hits[tag].append((start, end))
    return hits


def local_pairs(left, right, gap):
    for a, b in left:
        j = bisect_right(right, (b - 1, float("inf")))
        for c, d in right[j:]:
            if c - b > gap:
                break
            yield a, d


def mappings(words):
    scans = []
    for start, raw in enumerate(words):
        address = bare(raw)
        if address not in {"اياك", "اباك"}:
            continue
        stop = min(len(words), start + 11)
        for i in range(start + 1, stop):
            verb = words[i]
            if verb not in OBEY | set(FOILS):
                continue
            seconds = [
                [j + 1, words[j]] for j in range(i + 1, stop) if words[j] in HELP | {"لاستغنين"}
            ]
            scans.append(
                {
                    "address": [start + 1, address],
                    "action": [i + 1, verb],
                    "followups": seconds,
                    "exact": address == "اياك"
                    and verb == "اطيع"
                    and any(token == "استعين" for _, token in seconds),
                    "inflected": address == "اياك"
                    and verb in OBEY
                    and any(token in HELP for _, token in seconds),
                }
            )
    return scans


def day_transitions(words):
    for i, word in enumerate(words):
        if word != "يوم":
            continue
        for j in range(i + 1, min(i + 7, len(words) - 1)):
            if words[j] != "الي":
                continue
            before = words[i + 1 : j]
            after = words[j + 1 : j + 7]
            if (
                before
                and before[0] in {"ظهوره", "الظهور", "ظهور"}
                and after[0] in {"يوم", "ظهور", "الظهور", "قيامة", "القيامة"}
            ):
                yield (i, j + 2), [before[0], after[0]]


def appearance_bounds(words):
    """Secondary Arabic/Persian surface search for appearance-to-appearance intervals."""
    appearances = {"ظهور", "ظهوره", "ظهورها", "ظهورك", "ظهوري", "ظهورات"}
    separators = {"الي", "تا", "حتي", "لغاية"}
    for i, word in enumerate(words):
        if word not in appearances:
            continue
        for j in range(i + 1, min(i + 8, len(words) - 1)):
            if words[j] not in separators:
                continue
            for k in range(j + 1, min(j + 5, len(words))):
                if words[k] in appearances:
                    yield i, k + 1


def short_span(words, start, end):
    return {
        "words": [start + 1, end],
        "sha256": sha256(" ".join(words[start:end]).encode()).hexdigest(),
    }


def ordered(hits, a, b):
    return [[x + 1, y] for x, y in local_pairs(hits[a], hits[b], float("inf"))]


def title_calls(source):
    calls = []
    for number, book, following, previous in FIRST:
        hits = source[number][1]
        candidates = [book, "quran"] if book == "furqan" else [book]
        calls.append(
            {
                "paragraph": number,
                "next_day": following,
                "previous_day": previous,
                "book_before_next": {b: ordered(hits, b, following) for b in candidates},
                "next_before_book": {b: ordered(hits, following, b) for b in candidates},
                "book_before_previous": {b: ordered(hits, b, previous) for b in candidates},
                "previous_before_book": {b: ordered(hits, previous, b) for b in candidates},
                "mentions": {
                    tag: [[a + 1, b] for a, b in hits[tag]]
                    for tag in {*candidates, following, previous}
                },
            }
        )
    return calls


def alignment(source, base, target):
    """Align at the first obedience form, then compare its ten-word address window."""
    left = source[base][2][0]
    right = source[target][2][0]
    a, b = left["address"][0] - 1, right["address"][0] - 1
    u, v = source[base][0][a : a + 11], source[target][0][b : b + 11]
    blocks = SequenceMatcher(None, u, v, autojunk=False).get_matching_blocks()
    return {
        "paragraphs": [base, target],
        "ranges": [[a + 1, a + len(u)], [b + 1, b + len(v)]],
        "exact_shared_tokens": sum(block.size for block in blocks),
        "matching_runs": [[a + i + 1, b + j + 1, n] for i, j, n in blocks if n],
    }


def rolling_calls(source):
    calls = []
    for paragraph, phrases in ROLLING.items():
        words = source[paragraph][0]
        found = []
        for phrase in phrases:
            tokens = tuple(phrase.split())
            found.append(
                [
                    [i + 1, i + len(tokens)]
                    for i in range(len(words))
                    if words[i : i + len(tokens)] == tokens
                ]
            )
        calls.append(
            {
                "paragraph": paragraph,
                "book_slots": phrases,
                "phrase_locations": found,
                "in_order": any(a[1] < b[0] for a in found[0] for b in found[1]),
                "given_book_indices": [i + 1 for i, w in enumerate(words) if w == "اوتوا"],
            }
        )
    return calls


def repetitions(source):
    sizes = []
    for paragraph, expected in enumerate(range(1, 5), 13):
        words = source[paragraph][0]
        occurrences = []
        for i in range(len(words) - 3):
            if words[i : i + 3] != ("من", "يظهر", "من"):
                continue
            end = i + 3
            while end < len(words) and words[end] == "بعد":
                end += 1
            occurrences.append(
                {
                    "start": i + 1,
                    "count": end - i - 3,
                    "continuation": " ".join(words[end : end + 3]),
                }
            )
        assert occurrences
        sizes.append(
            {
                "paragraph": paragraph,
                "expected": expected,
                "actual": occurrences[0]["count"],
                "matches": expected == occurrences[0]["count"],
                "occurrences": occurrences,
            }
        )
    return sizes


def day_calls(source):
    calls = []
    for p, start, end in (
        (5, "david", "moses"),
        (6, "moses", "jesus"),
        (7, "jesus", "muhammad"),
        (8, "muhammad", "point"),
        (9, "point", "promised"),
    ):
        words, hits, _ = source[p]
        transitions = list(day_transitions(words))
        locations = [
            [s + 1, a + 1, d + 1]
            for s, _ in hits[start]
            for (a, b), _ in transitions
            for d, _ in hits[end]
            if s < a and b <= d <= b + 1
        ]
        calls.append({"paragraph": p, "from": start, "until": end, "anchors": locations})
    return calls


def main(local, extra, folder):
    lookup = defaultdict(list)
    for tag, forms in PHRASES.items():
        for form in forms:
            tokens = tuple(form.split())
            lookup[tokens[0]].append((tag, tokens))
    counts = defaultdict(Counter)
    refs = defaultdict(list)
    corpora = defaultdict(set)
    source = {}
    for _, work, paragraph, words in rows(local, extra, folder):
        group = work[:2]
        if group not in {"BB", "BH", "AB", "IT"}:
            continue
        corpora[group].add(work)
        count = counts[group]
        count.update({"paragraphs": 1, "words": len(words)})
        hits = pass_phrases(words, lookup)
        scans = mappings(words)
        if work == SOURCE:
            source[paragraph] = (words, hits, scans)
        day = (
            [
                dict(short_span(words, a, b), markers=tags)
                for (a, b), tags in day_transitions(words)
            ]
            if "الي" in words and "يوم" in words
            else []
        )
        bounds = (
            [short_span(words, a, b) for a, b in appearance_bounds(words)]
            if {"الي", "تا", "حتي", "لغاية"}.intersection(words)
            else []
        )
        if hits or scans or day or bounds:
            diagnostics = {}
            for left in BOOKS:
                for right in BOOKS:
                    if left == right:
                        continue
                    pairs = list(local_pairs(hits[left], hits[right], 10))
                    if pairs:
                        diagnostics[f"{left}_then_{right}"] = [
                            short_span(words, a, b) for a, b in pairs
                        ]
            for tag, positions in hits.items():
                count[tag] += len(positions)
            for scan in scans:
                verb = scan["action"][1]
                if verb in FOILS:
                    count[f"foil_{verb}"] += 1
                    count[f"foil_{verb}_with_help"] += any(
                        form in HELP for _, form in scan["followups"]
                    )
            count["mapping_exact"] += sum(x["exact"] for x in scans)
            count["mapping_inflected"] += sum(x["inflected"] for x in scans)
            count["day_transitions"] += len(day)
            count["appearance_bounds"] += len(bounds)
            count["book_pairs"] += sum(map(len, diagnostics.values()))
            names = {k: [[a + 1, b] for a, b in p] for k, p in hits.items() if p}
            for _, book, following, _ in FIRST:
                count[f"call_{book}_{following}"] += len(ordered(hits, book, following))
            count["call_quran_point"] += len(ordered(hits, "quran", "point"))
            informative = set(names) - {
                "moses",
                "jesus",
                "muhammad",
                "david",
                "point",
                "promised",
                *BOOKS,
            }
            if not (
                informative
                or diagnostics
                or scans
                or day
                or bounds
                or work in {SOURCE, "BB00032"}
            ):
                continue
            refs[group].append(
                {
                    "at": [work, paragraph],
                    "phrases": names,
                    "mappings": scans,
                    "transitions": day,
                    "appearance_bounds": bounds,
                    "book_pairs": diagnostics,
                }
            )
    nabil, muhammad, ali = (val(word) for word in ("نبيل", "محمد", "علي"))
    return {
        "input_sha256": {
            Path(p).name: sha256(Path(p).read_bytes()).hexdigest() for p in (local, extra)
        },
        "scope": "Normalized within-paragraph tests; one-based inclusive coordinates.",
        "source": {
            "id": SOURCE,
            "first_treatments": title_calls(source),
            "named_day_transitions": day_calls(source),
            "mapping_alignment_from_paragraph_5": [
                alignment(source, 5, p) for p in (6, 7, 9, 12, 13, 14, 15, 17)
            ],
            "witness_calls_inventory": {
                "4": {
                    key: bool(source[4][1][key]) for key in ("mercy_repeated", "king", "worship")
                },
                "5": {"standard_address": any(x["address"][1] == "اياك" for x in source[5][2])},
                "6_7": [any(word == "لاستعينن" for word in source[p][0]) for p in (6, 7)],
                "8": "اياك اطيعن" in " ".join(source[8][0]),
            },
            "rolling_clauses": rolling_calls(source),
            "fifth_appearance_paragraphs": [16, 17, 18],
            "foils": FOILS,
            "opening_repetitions": repetitions(source),
            "naming": {
                "unprefixed_phrase_occurrences_in_9": len(source[9][1]["nabil"]),
                "prefixed_locations_in_9": [
                    [a + 1, b] for a, b in source[9][1]["nabil_prefixed"]
                ],
                "nabil": nabil,
                "muhammad": muhammad,
                "ali": ali,
                "equal": nabil == muhammad,
            },
        },
        "classes": {g: dict(counts[g], works=len(corpora[g])) for g in sorted(corpora)},
        "references": refs,
    }


if __name__ == "__main__":
    local, extra, folder, output = sys.argv[1:]
    Path(output).write_text(
        json.dumps(
            main(local, extra, folder), ensure_ascii=False, sort_keys=True, separators=(",", ":")
        )
        + "\n",
        encoding="utf8",
    )
