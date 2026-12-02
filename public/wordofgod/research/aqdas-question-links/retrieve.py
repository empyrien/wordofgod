"""Retrieve official note-linked Aqdas paragraphs from original-language questions."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from math import fsum, log, sqrt
from pathlib import Path
import random
import re
from statistics import mean, median
import sys
import unicodedata
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
PARSER = HERE.parent / "abjad-weights" / "questions.py"
sys.dont_write_bytecode = True
sys.path.insert(0, str(PARSER.parent))
from questions import read_questions

ORIGINAL = "https://www.bahai.org/fa/library/authoritative-texts/bahaullah/kitab-i-aqdas/"
ENGLISH = ORIGINAL.replace("/fa/", "/")
CANDIDATES = 190
DRAWS = 19_999
FOLDS = 30
ALPHA = 0.05 / 3
ALIASES = str.maketrans("أإآٱؤئىیک", "ااااويييك")
QUOTES = re.compile(r'«[^«»]*»|[“”][^“”]*[“”]|"[^"]*"')


def plain(element):
    return "".join(element.itertext()).strip()


def by_class(element, name):
    return [child for child in element if name in child.get("class", "").split()]


def anchor_of(paragraph):
    anchor, = by_class(paragraph, "sf")
    return anchor.attrib["id"]


def originals(path):
    paragraphs = {}
    for group in ET.parse(path).iter():
        if not len(group) or group[0].get("class") != "zd cd":
            continue
        if len(group) != 2 or group[1].get("class") != "zd":
            raise ValueError("Unexpected original paragraph markup")
        number = int(plain(group[0]))
        body = group[1]
        if number in paragraphs or len(body) != 1:
            raise ValueError("Duplicate number or unexpected original paragraph children")
        paragraphs[number] = (plain(body), anchor_of(body))
    if tuple(paragraphs) != tuple(range(1, CANDIDATES + 1)):
        raise ValueError("Original paragraphs incomplete or out of order")
    return paragraphs


def english_links(path):
    root = ET.parse(path).getroot()
    if root.get("lang") != "en":
        raise ValueError("Expected official English XHTML")
    parents = {child: node for node in root.iter() for child in node}
    anchors = {node.get("id"): node for node in root.iter() if node.get("id")}

    def section(anchor):
        node = anchors[anchor]
        for _ in range(4):
            node = parents[node]
        return node

    paragraphs = {}
    for node in section("366312870").iter():
        for number in by_class(node, "td"):
            if plain(number).isdecimal():
                paragraphs[anchor_of(node)] = int(plain(number))
    if sorted(paragraphs.values()) != list(range(1, CANDIDATES + 1)):
        raise ValueError("English main-text coverage changed")
    questions = {}
    for node in section("516043926").iter():
        if "if" not in node.get("class", "").split():
            continue
        match = re.fullmatch(r"(\d+)\.", plain(node))
        if match:
            questions[anchor_of(node)] = int(match[1])
    if sorted(questions.values()) != list(range(1, 108)):
        raise ValueError("English question heading coverage changed")

    gold = defaultdict(set)
    evidence = defaultdict(list)
    notes = []
    for block in section("704803062").iter():
        if block.get("class") != "dd" or not len(block):
            continue
        heading = block[0]
        match = re.match(r"(\d+)\.", plain(heading))
        if not match or "ob" not in heading.get("class", "").split():
            continue
        note_number = int(match[1])
        notes.append(note_number)
        linked_paragraphs = set()
        for link in heading.iter():
            label = re.fullmatch(r"¶(\d+)", plain(link))
            if not label:
                continue
            number = int(label[1])
            if paragraphs.get(link.get("href", "")[1:]) != number:
                raise ValueError(f"Note {note_number}: paragraph number/anchor mismatch")
            linked_paragraphs.add(number)
        linked_paragraphs = sorted(linked_paragraphs)
        linked_questions = set()
        for body in list(block)[1:]:
            for link in body.iter():
                focus = link.get("href", "")[1:]
                if focus in questions:
                    number = questions[focus]
                    if int(plain(link)) != number:
                        raise ValueError(f"Note {note_number}: question number/anchor mismatch")
                    linked_questions.add(number)
        if linked_paragraphs:
            for question in linked_questions:
                gold[question].update(linked_paragraphs)
                evidence[question].append({
                    "number": note_number, "anchor": anchor_of(heading),
                    "paragraphs": linked_paragraphs,
                })
    if notes != list(range(1, 195)):
        raise ValueError(f"Notes missing or reordered: parsed {len(notes)}")
    return gold, evidence


def trigrams(source):
    words = []
    current = []
    for char in unicodedata.normalize("NFKC", source).translate(ALIASES):
        category = unicodedata.category(char)
        if category.startswith("M") or char in "ـ\u200c\u200d":
            continue
        if category.startswith("L") and unicodedata.name(char, "").startswith("ARABIC"):
            current.append(char)
        elif current:
            words.append("".join(current))
            current.clear()
    if current:
        words.append("".join(current))
    counts = Counter()
    for word in words:
        wrapped = "^" + word + "$"
        counts.update(wrapped[index:index + 3] for index in range(len(wrapped) - 2))
    return counts


def ranker(paragraphs):
    counts = [trigrams(text) for text, _ in paragraphs.values()]
    frequencies = Counter(feature for row in counts for feature in row)
    weights = {feature: 1 + log((CANDIDATES + 1) / (1 + count))
               for feature, count in frequencies.items()}
    unseen = 1 + log(CANDIDATES + 1)

    def unit_vector(counts):
        vector = {feature: count * weights.get(feature, unseen)
                  for feature, count in counts.items()}
        length = sqrt(fsum(weight * weight for weight in vector.values()))
        return {feature: weight / length for feature, weight in vector.items()}

    documents = [unit_vector(row) for row in counts]

    def rank(text):
        query = unit_vector(trigrams(text))
        scores = [round(fsum(weight * document.get(feature, 0)
                             for feature, weight in query.items()), 12)
                  for document in documents]
        counts_by_score = Counter(scores)
        ranks_by_score = {}
        offset = 1
        for score, count in sorted(counts_by_score.items(), reverse=True):
            ranks_by_score[score] = offset + (count - 1) / 2
            offset += count
        return [ranks_by_score[score] for score in scores]

    return rank


def reciprocal_rank(ranks, gold):
    return 1 / min(ranks[number - 1] for number in gold)


def null_test(rows):
    generator = random.Random(19103)
    observed = mean(reciprocal_rank(row["ranks"], row["gold"]) for row in rows)
    blocks = [list(range(first, first + 10)) for first in range(1, CANDIDATES + 1, 10)]
    values = []
    for _ in range(DRAWS):
        permutation = [0]
        for block in blocks:
            permutation.extend(generator.sample(block, len(block)))
        values.append(mean(reciprocal_rank(row["ranks"], [permutation[p] for p in row["gold"]])
                           for row in rows))
    ordered = sorted(values)
    greater_equal = sum(value >= observed - 1e-15 for value in values)
    return {
        "observed_mrr": observed, "draws": DRAWS, "null_mrr_mean": mean(values),
        "null_mrr_central_95": [ordered[int((len(ordered) - 1) * p)] for p in (0.025, 0.975)],
        "upper_tail_draws": greater_equal, "p": (1 + greater_equal) / (1 + DRAWS), "alpha": ALPHA,
    }


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("english", type=Path)
    parser.add_argument("--output", type=Path, default=HERE / "results.json")
    args = parser.parse_args()

    paragraphs = originals(args.original)
    gold, evidence = english_links(args.english)
    rank = ranker(paragraphs)
    questions = read_questions(args.original)
    rows = []
    uncovered = []
    for item in questions[FOLDS:]:
        if not gold[item.id]:
            uncovered.append(item.id)
            continue
        masked = QUOTES.sub(" ", item.question)
        ranks = rank(item.question)
        masked_ranks = rank(masked)
        best = min(ranks)
        rows.append({
            "question_number": item.id,
            "question_anchor": item.anchors[1], "notes": evidence[item.id],
            "gold": sorted(gold[item.id]), "ranks": ranks, "masked_ranks": masked_ranks,
            "quotation_removed": masked != item.question,
            "best_gold_rank": min(ranks[p - 1] for p in gold[item.id]),
            "top": [p for p in paragraphs if ranks[p - 1] == best],
        })
    if not rows:
        raise ValueError("No eligible holdout")
    assert rank("") == [95.5] * CANDIDATES
    assert reciprocal_rank([4.0, 2.0, 3.0], [1, 2]) == 0.5
    affected = [row for row in rows if row["quotation_removed"]]

    def mrr(subset, field):
        return mean(reciprocal_rank(row[field], row["gold"]) for row in subset) if subset else None

    first = rows[0]
    results = {
        "sha256": {src.name: digest(src) for src in (HERE / "protocol.md", Path(__file__), PARSER)},
        "sources": {
            "original": {"url": ORIGINAL + "kitab-i-aqdas.xhtml", "sha256": digest(args.original)},
            "english": {"url": ENGLISH + "kitab-i-aqdas.xhtml", "sha256": digest(args.english)},
        },
        "eligible_development": [item.id for item in questions[:FOLDS] if gold[item.id]],
        "ineligible_holdout_missing_note_link": uncovered, "eligible_holdout": len(rows),
        "primary": null_test(rows),
        "descriptive": {
            "median_best_rank": median(row["best_gold_rank"] for row in rows),
            **{f"top_{k}_count": sum(row["best_gold_rank"] <= k for row in rows) for k in (1, 5, 10)},
            "masked_mrr": mrr(rows, "masked_ranks"), "quotes_removed_count": len(affected),
            "affected_unmasked_mrr": mrr(affected, "ranks"),
            "affected_masked_mrr": mrr(affected, "masked_ranks"),
        },
        "first_eligible_example": {
            "question_number": first["question_number"],
            "paragraph_anchors": {n: paragraphs[n][1] for n in sorted(set(first["gold"] + first["top"]))},
        },
        "rows": rows,
    }
    args.output.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({key: value for key, value in results.items() if key != "rows"},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
