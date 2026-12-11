"""Repeat two existing literal rules and inventory possible chapter-opening evidence."""

import argparse
from collections import Counter, defaultdict
import csv
from difflib import SequenceMatcher
from hashlib import sha256
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from inventory import HERE, SNAPSHOT, link, normalize, paragraphs, records

sys.path.insert(0, str(HERE.parent / "sequence-echo"))
sys.path.insert(0, str(HERE.parent / "names-transfer"))
from other_tablets import triples
from transfer import forms, scan, tokens

PRAYER = "BH00870"
BOOK = "BB00003"
SPIRIT = "BB00009"


def prayer_test(rows):
    windows = []
    for number, paragraph in enumerate(rows, 1):
        for start, end, marker, names in triples(normalize(paragraph).split()):
            windows.append(dict(paragraph=number, offset=start + 1, end=end, marker=marker, names=names))
    starts = []
    matches = []
    for first in windows:
        if any(word[2] != "ي" for word in first["names"]):
            continue
        starts.append(first)
        target = [word[:2] + "ا" + word[3] for word in first["names"]]
        for second in windows:
            if (second["paragraph"], second["offset"] - 1) < (first["paragraph"], first["end"]):
                continue
            if second["marker"] == first["marker"] and second["names"] == target:
                matches.append([first, second])
    return dict(triplets=len(windows), potential_starts=starts, matches=matches)


def opening_candidates(rows):
    formula = "بسم الله الرحمن الرحيم"
    starts = [i for i, text in enumerate(rows) if normalize(text) == formula]
    candidates = []
    for i in starts:
        if i + 1 >= len(rows):
            continue
        first = rows[i+1].split()[0]
        if normalize(first).startswith("الم") and len(normalize(first)) > 3:
            candidates.append(dict(paragraph=i+2, token=first, link=link(SPIRIT, i+2)))
    return dict(formula_paragraphs=len(starts), candidates=candidates, verified_chapters=None,
                status="unscored", reason="Paragraph boundaries and exposure do not establish eligibility.")


def compare(folder, output):
    coverage = []
    metrics = {"BB": Counter(), "BH": Counter()}
    duplicate_groups = defaultdict(list)
    names = dict(groups=0, paragraphs=0, words=0, counts_by_order=Counter(), matches=[], eligible=[])
    quoted = {}
    cue = " راس كل عشرة "
    cue_hits = []
    prayer = {}
    openings = None
    control = None
    for pin, metadata, raw in records(folder):
        rows = paragraphs(raw)
        word_count = sum(len(p.split()) for p in rows)
        digest = sha256(raw).hexdigest()
        totals = metrics[pin[:2]]
        totals["files"] += 1
        coverage.append([pin, metadata["Language"].strip(), digest, len(rows), word_count, link(pin) if rows else ""])
        if not rows:
            continue
        totals.update(nonempty=1, paragraphs=len(rows), whitespace_tokens=word_count)
        normalized_file = "\n\n".join(rows).encode("utf-8")
        duplicate_groups[sha256(normalized_file).hexdigest()].append(pin)
        if pin == "BB00365":
            quoted["source"] = tokens(" ".join(rows[:3]))
        elif pin == "BH00004":
            quoted["quotation"] = tokens(rows[127])
        if pin.startswith("BB"):
            for number, paragraph in enumerate(rows, 1):
                if cue in f" {normalize(paragraph)} ":
                    cue_hits.append(link(pin, number))
        if pin == SPIRIT:
            openings = opening_candidates(rows)
        if pin.startswith("BH") or pin == BOOK:
            words = [(i, tokens(text)) for i, text in enumerate(rows, 1)]
            if pin == BOOK:
                control = scan([words])
                continue
            result = scan([words])
            names["groups"] += 1
            names["paragraphs"] += len(rows)
            names["words"] += result["words"]
            names["counts_by_order"].update(result["counts_by_order"])
            for hit in result["matches"]:
                hit.pop("group")
                hit.update(pin=pin, link=link(pin, hit["row"]))
                names["matches"].append(hit)
            for root in result["all_forms_anywhere_in_group"]:
                locations = {}
                for word in forms(root):
                    locations[word] = [[i, j] for i, row in words
                                       for j, token in enumerate(row, 1) if token == word]
                names["eligible"].append(dict(pin=pin, root=root, positions=locations))
            test = prayer_test(rows)
            if test["triplets"]:
                prayer[pin] = test
    if not control or not control["counts_by_order"]["123"]:
        raise ValueError("Book of Names positive control failed")
    if len(prayer.get(PRAYER, {}).get("matches", [])) != 1:
        raise ValueError("Long Healing Prayer positive control failed")
    if openings is None:
        raise ValueError("Missing Book of the Spirit")
    names["eligible"].sort(key=lambda row: (row["pin"], row["root"]))
    names["book_control_counts"] = control["counts_by_order"]
    names["book_control_hits"] = [
        dict(paragraph=hit["row"], offset=hit["offset"], root=hit["root"], order=hit["order"])
        for hit in control["matches"]
    ]
    # A retrospective alignment after the eligibility check pointed to BH00004.
    source, quotation = quoted["source"], quoted["quotation"]
    blocks = SequenceMatcher(None, source, quotation, autojunk=False).get_matching_blocks()
    alignment = dict(source="BB00365:1-3", quotation="BH00004:128",
                     source_words=len(source), quotation_words=len(quotation),
                     matching_blocks=[dict(source_start=i+1, quotation_start=j+1, words=size)
                                      for i, j, size in blocks if size])
    report = dict(quotation_check=alignment, commit=SNAPSHOT["commit"], coverage=metrics, ten_letter_cue=sorted(cue_hits),
                  identical_after_paragraph_cleanup=sorted(sorted(v) for v in duplicate_groups.values() if len(v) > 1),
                  book_of_names=names, healing_prayer=prayer, book_of_the_spirit=openings)
    output.mkdir(parents=True, exist_ok=True)
    with (output / "coverage.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["pin", "catalogue_language", "original_sha256", "paragraphs", "whitespace_tokens", "original_link"])
        writer.writerows(sorted(coverage))
    (output / "results.json").write_text(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True)+"\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    compare(args.collection, args.output)
