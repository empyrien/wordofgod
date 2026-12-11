"""Cover a middle name, using only BB candidates. See rhyme-plan.md."""
from collections import defaultdict
from pathlib import Path
import argparse
import json
import sys

sys.dont_write_bytecode = True
from counts import abjad, arithmetic, ADDRESSES, records, normalize, paragraphs, SNAPSHOT


def describe(options, answer):
    return dict(n=len(options), includes_answer=answer in options,
                candidates=sorted(options) if len(options) <= 10 else None)


def compute(folder):
    forms = arithmetic()["seven_names"] + ["ظهور"]
    positions, passages, examples = [], [], []
    vocab, by_value = set(), defaultdict(set)
    for pin, meta, raw in records(folder):
        if pin == "BH00870":
            for i, p in enumerate(paragraphs(raw), 1):
                words = normalize(p).split()
                if len(words) >= 9 and words[0:2] == words[3:5] == words[6:8] == ["بك", "يا"]:
                    passages.append((i, words[2:9:3]))
                for j, word in enumerate(words, 1):
                    positions.append(word)
                    if word in forms:
                        examples.append(dict(word=word, paragraph=i, within=j, position=len(positions)))
        elif pin.startswith("BB"):
            for i, p in enumerate(paragraphs(raw), 1):
                words = normalize(p).split()
                for word in words:
                    if abjad(word) is not None:
                        vocab.add(word)
                        by_value[abjad(word)].add(word)
    queries = {}
    for _, triple in passages:
        for seq in (triple, triple[:2], triple[1:]):
            for connect in (" ", " بك يا "):
                queries[connect.join(seq)] = []
    # Complementary check after seeing the forward results.
    queries["ديموم قيوم"] = []
    for pin, meta, raw in records(folder, "BB"):
        for i, p in enumerate(paragraphs(raw), 1):
            text = " " + normalize(p) + " "
            for seq in queries:
                if " " + seq + " " in text:
                    queries[seq].append([pin, i])
    seven = set.union(*(by_value[v] for v in ADDRESSES[:7]))
    rows = []
    for i, (a, b, c) in passages:
        ending = next((a[-k:] for k in (2, 1) if a[-k:] == c[-k:]), "")
        matches = {word for word in vocab if word.endswith(ending)}
        value = abjad(b)
        rows.append(dict(paragraph=i, triple=[a, b, c], ending=ending, value=value,
                         ending_only=describe(matches, b), value_only=describe(by_value[value], b),
                         both=describe(matches & by_value[value], b),
                         seven=describe(matches & seven, b)))
    groups = {}
    for name, subset in (("discovery", [r for r in rows if r["paragraph"] == 21]),
                         ("others", [r for r in rows if r["paragraph"] != 21]), ("all", rows)):
        stats = dict(n=len(subset), in_vocabulary=sum(r["triple"][1] in vocab for r in subset),
                     first_seven=sum(r["value"] in ADDRESSES[:7] for r in subset),
                     fourteen=sum(r["value"] in ADDRESSES for r in subset))
        for key in ("ending_only", "value_only", "both", "seven"):
            options = [r[key] for r in subset]
            stats[key] = dict(correct_unique=sum(t["n"] == 1 and t["includes_answer"] for t in options),
                              wrong_unique=sum(t["n"] == 1 and not t["includes_answer"] for t in options),
                              multiple=sum(t["n"] > 1 for t in options),
                              empty=sum(t["n"] == 0 for t in options),
                              includes_answer=sum(t["includes_answer"] for t in options))
        groups[name] = stats
    return dict(commit=SNAPSHOT["commit"], BB_types=len(vocab), prayer_words=len(positions),
                forms=examples, addresses=[dict(expected=w, value=abjad(w),
                actual=positions[abjad(w)-1] if abjad(w) <= len(positions) else None) for w in forms],
                groups=groups, rows=rows, matches_in_BB=queries)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    args.out.write_text(json.dumps(compute(args.collection), ensure_ascii=False, indent=2)+"\n", encoding="utf8")
