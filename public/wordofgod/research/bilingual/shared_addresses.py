"""Test whether the Arabic Hidden Words index Persian words through shared addresses."""

import argparse
import csv
import hashlib
import json
import math
import random
import statistics
import unicodedata
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = "https://www.bahai.org/fa/library/authoritative-texts/bahaullah/"
SOURCES = {
    "hidden_words": (
        BASE + "hidden-words/hidden-words.xhtml",
        "fdb9d60b21f6becf690bffc270c590ff0623d00cef923259699f9350ebd943f0",
    ),
    "iqan": (
        BASE + "kitab-i-iqan/kitab-i-iqan.xhtml",
        "ed1016c0c08f005658192e6e4a9ea26d63428132b2fa5dbc6001421799c218a3",
    ),
}
XHTML_PARAGRAPH = "{http://www.w3.org/1999/xhtml}p"
PART_LANGUAGES = {71: "ar", 82: "fa"}
LETTERS = set("ابجدهوزحطیکلمنسعفصقرشتثخذضظغءةپچژگ")
ALIASES = str.maketrans({
    "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ي": "ی", "ى": "ی", "ك": "ک",
    "ئ": "ی", "ؤ": "و", "ۀ": "ه", "ٴ": None,
})
SEED = 7182
TRAINING_PARAGRAPHS = 200
CONTROL_COUNT = 20


def parse_source(name, path):
    url, expected = SOURCES[name]
    if path:
        data = path.read_bytes()
    else:
        with urllib.request.urlopen(url, timeout=30) as response:
            data = response.read()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"The {name} edition differs from the recorded hash")
    return ET.fromstring(data)


def words(text):
    output = []
    token = []
    normalized = unicodedata.normalize("NFKC", text).translate(ALIASES)
    for char in normalized:
        if char in LETTERS:
            token.append(char)
        elif char in "ـ\u200c\u200d" or unicodedata.category(char).startswith("M"):
            continue
        elif char.isalpha():
            raise ValueError(f"Unmapped letter {char!r}")
        elif token:
            output.append("".join(token))
            token.clear()
    if token:
        output.append("".join(token))
    return output


def read_parts(root):
    parts = {}
    for group in root.iter():
        rows = [row for row in group if len(row) and row[0].get("class") == "zd xc"]
        if len(rows) not in PART_LANGUAGES:
            continue
        language = PART_LANGUAGES[len(rows)]
        if language in parts:
            raise ValueError(f"Duplicate {language} part")
        passages = []
        for section, row in enumerate(rows, 1):
            has_heading = language == "fa" and section in (19, 36, 47)
            if len(row) != (4 if has_heading else 3):
                raise ValueError(f"Unexpected layout in {language} section {section}")
            if any(child.tag != XHTML_PARAGRAPH for child in row):
                raise ValueError(f"Unexpected element in {language} section {section}")
            number, address, body = row[:3]
            if int("".join(number.itertext())) != section:
                raise ValueError("Non-consecutive source numbering")

            # The fourth paragraph in three Persian entries introduces the next saying.
            address_words = words("".join(address.itertext()))
            body_words = words("".join(body.itertext()))
            if not address_words or not body_words:
                raise ValueError(f"Missing text in {language} section {section}")
            passages.append((address_words, body_words))
        parts[language] = passages
    if set(parts) != {"ar", "fa"}:
        raise ValueError("Both numbered parts are required")
    return parts


def address_noun(address, language):
    prefix = ["یا", "ابن"] if language == "ar" else ["ای", "پسر"]
    if len(address) != 3 or address[:2] != prefix:
        return None
    noun = address[2]
    if language == "fa":
        return noun
    return noun[2:] if noun.startswith("ال") else None


def extract(parts):
    nouns = {
        language: {address_noun(address, language) for address, _ in passages}
        for language, passages in parts.items()
    }
    shared = (nouns["ar"] & nouns["fa"]) - {None}
    pools = defaultdict(list)
    persian_sections = defaultdict(list)
    for section, (address, body) in enumerate(parts["fa"], 1):
        noun = address_noun(address, "fa")
        if noun in shared:
            persian_sections[noun].append(section)
            pools[noun].extend(
                (section, position, word) for position, word in enumerate(body, 1)
            )

    coordinates = []
    runs = []
    previous_position = None
    for arabic_section, (address, _) in enumerate(parts["ar"], 1):
        noun = address_noun(address, "ar")
        if noun not in shared:
            continue
        row = {
            "arabic_section": arabic_section,
            "common_noun": noun,
            "pool_word_index": arabic_section,
            "persian_section": "",
            "body_word_index": "",
            "word": "",
            "run": "",
        }
        if arabic_section <= len(pools[noun]):
            section, position, word = pools[noun][arabic_section - 1]
            if previous_position != (section, position - 1):
                runs.append([])
            runs[-1].append(word)
            previous_position = (section, position)
            row.update(
                persian_section=section, body_word_index=position, word=word, run=len(runs)
            )
        coordinates.append(row)

    matches = {
        noun: {
            "arabic_sections": [
                row["arabic_section"] for row in coordinates if row["common_noun"] == noun
            ],
            "persian_sections": persian_sections[noun],
            "persian_pool_words": len(pools[noun]),
        }
        for noun in sorted(shared)
    }
    return coordinates, runs, matches


def reference_paragraphs(root):
    # In both sections of this edition a single empty anchor identifies a prose paragraph.
    return [
        words("".join(paragraph.itertext()))
        for paragraph in root.iter(XHTML_PARAGRAPH)
        if paragraph.get("class") in (None, "zd")
        and len(paragraph) == 1
        and paragraph[0].get("class") == "sf"
    ]


class WordPairModel:
    def __init__(self, paragraphs):
        self.pairs = Counter()
        self.left_words = Counter()
        self.right_words = Counter()
        for paragraph in paragraphs:
            self.pairs.update(zip(paragraph, paragraph[1:]))
            self.left_words.update(paragraph[:-1])
            self.right_words.update(paragraph[1:])
        # The add-one baseline includes one extra class for words absent from training.
        self.denominator = sum(self.right_words.values()) + len(self.right_words) + 1

    def score(self, left, right):
        base = (self.right_words[right] + 1) / self.denominator
        pair_count = self.pairs[left, right]
        return math.log2((pair_count + 5 * base) / ((self.left_words[left] + 5) * base))


def compare(runs, model, trials, seed):
    if len(runs) < 2:
        raise ValueError("Fewer than two runs: no order test is possible")
    # Score new joins only. A shuffle retains every word within its original run.
    joins = [[model.score(left[-1], right[0]) for right in runs] for left in runs]

    def mean_score(order):
        total = math.fsum(joins[left][right] for left, right in zip(order, order[1:]))
        return total / (len(order) - 1)

    order = list(range(len(runs)))
    observed = mean_score(order)
    shuffled_scores = []
    rng = random.Random(seed)
    for _ in range(trials):
        shuffled = order.copy()
        rng.shuffle(shuffled)
        shuffled_scores.append(mean_score(shuffled))

    at_or_above = sum(score >= observed - 1e-12 for score in shuffled_scores)
    ordered = sorted(shuffled_scores)
    return {
        "observed_mean_log2_lift": observed,
        "shuffle_mean": statistics.mean(shuffled_scores),
        "null_central_95": [ordered[int(q * (trials - 1))] for q in (0.025, 0.975)],
        "shuffles_at_or_above": at_or_above,
        "shuffles": trials,
        "p_upper": (at_or_above + 1) / (trials + 1),
    }


def split_runs(text, lengths):
    runs = []
    start = 0
    for length in lengths:
        runs.append(text[start : start + length])
        start += length
    return runs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hidden-words", type=Path)
    parser.add_argument("--iqan", type=Path)
    args = parser.parse_args()

    parts = read_parts(parse_source("hidden_words", args.hidden_words))
    coordinates, runs, matches = extract(parts)
    references = reference_paragraphs(parse_source("iqan", args.iqan))
    if len(references) < TRAINING_PARAGRAPHS + CONTROL_COUNT or not all(references):
        raise ValueError("Too few complete reference paragraphs")

    model = WordPairModel(references[:TRAINING_PARAGRAPHS])
    lengths = [len(run) for run in runs]
    word_count = sum(lengths)
    target = compare(runs, model, 9999, SEED)
    controls = []
    held_out = references[TRAINING_PARAGRAPHS:]
    for ordinal, paragraph in enumerate(held_out, TRAINING_PARAGRAPHS + 1):
        if len(paragraph) < word_count:
            continue
        control_runs = split_runs(paragraph, lengths)
        score = compare(control_runs, model, 999, SEED + ordinal)
        controls.append({"iqan_prose_ordinal": ordinal, **score})
        if len(controls) == CONTROL_COUNT:
            break
    if len(controls) != CONTROL_COUNT:
        raise ValueError("Insufficient held-out paragraphs of the required length")

    with (HERE / "coordinates.csv").open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=list(coordinates[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(coordinates)

    joins = [
        {
            "from": left[-1],
            "to": right[0],
            "reference_pair_count": model.pairs[left[-1], right[0]],
            "log2_lift": model.score(left[-1], right[0]),
        }
        for left, right in zip(runs, runs[1:])
    ]
    results = {
        "sources": {
            name: {"url": url, "sha256": checksum}
            for name, (url, checksum) in SOURCES.items()
        },
        "numbered_parts": {language: len(part) for language, part in parts.items()},
        "matched_addresses": matches,
        "eligible_arabic_pointers": len(coordinates),
        "out_of_range": len(coordinates) - word_count,
        "persian_candidate": " ".join(word for run in runs for word in run),
        "run_lengths": lengths,
        "novel_joins": joins,
        "test": target,
        "reference_eligible_paragraphs": len(references),
        "reference_training_paragraphs": TRAINING_PARAGRAPHS,
        "training_pairs": sum(model.pairs.values()),
        "control_summary": {
            "tested": len(controls),
            "p_below_05": sum(control["p_upper"] < 0.05 for control in controls),
        },
        "controls": controls,
    }
    (HERE / "results.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    summary = {
        key: value for key, value in results.items()
        if key not in ("controls", "sources", "novel_joins")
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
