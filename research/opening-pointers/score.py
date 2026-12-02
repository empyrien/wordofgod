"""Score a fixed cross-author prediction for the fourth word of opening addresses."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
import random
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bab-sequences"))
from sequences import qa

FOLD = str.maketrans("ٱأإآکی", "ااااكي")


def opening(raw):
    text = unicodedata.normalize("NFC", raw).translate(FOLD)
    text = "".join(c for c in text if c != "ـ" and not unicodedata.category(c).startswith("M"))
    tokens = re.findall("[ء-غف-ي]+", text)
    if len(tokens) >= 4 and tokens[:2] == ["يا", "اهل"] and tokens[2].startswith("ال"):
        return tokens[2], tokens[3]


def tablets(path):
    root = ET.parse(path).getroot()
    sections = [s for s in root.find("{*}body")[0][0] if s.get("class") == "xc dd"]
    assert len(sections) == 875
    for entry, section in enumerate(sections, 1):
        for p in section.findall(".//{*}p"):
            if p.find(".//{*}a[@class='jc']") is not None:
                continue
            anchor = p.find("{*}a[@class='sf']")
            if anchor is not None:
                yield entry, anchor.get("id"), "".join(p.itertext())


def unique_mode(tallies):
    ranking = tallies.most_common(2)
    if ranking and (len(ranking) == 1 or ranking[0][1] > ranking[1][1]):
        return ranking[0][0]


def index(rows):
    by_unit = defaultdict(lambda: defaultdict(list))
    for unit, locus, raw in rows:
        pair = opening(raw)
        if pair:
            by_unit[unit][pair].append(locus)
    return by_unit


def tallies(by_unit):
    all_keys = defaultdict(Counter)
    for rows in by_unit.values():
        for key, token in rows:
            all_keys[key][token] += 1
    return all_keys


def permute(predictions, covered):
    keys = sorted(set(row["address"] for row in covered))
    words = [predictions[key] for key in keys]
    if len(set(words)) < 2:
        return {"keys": keys, "reason": "Fewer than two distinct winning words"}
    per_entry = Counter(row["entry"] for row in covered)
    weights = defaultdict(Counter)
    for row in covered:
        weights[row["address"]][row["actual"]] += Fraction(1, per_entry[row["entry"]])

    def score(proposed):
        return sum(weights[key][word] for key, word in zip(keys, proposed))

    observed = score(words)
    exact = len(keys) <= 8
    if exact:
        trials = sorted(set(permutations(words)))
    else:
        rng = random.Random(1729)
        trials = [rng.sample(words, len(words)) for _ in range(9999)]
    scores = [score(trial) for trial in trials]
    tail = sum(value >= observed for value in scores)
    correction = int(not exact)
    return {"keys": keys, "observed": float(observed), "expected": float(sum(scores) / len(scores)),
            "exact": exact, "trials": len(scores), "tail": tail,
            "p": (tail + correction) / (len(scores) + correction)}


def run(source, target):
    chapters, _ = qa(source)
    source_rows = index((chapter, segment, text)
                        for chapter, segments in chapters.items() for segment, text in segments)
    source_tally = tallies(source_rows)
    multi_chapter = {key for key in source_tally
                     if sum(any(cue == key for cue, _ in rows) for rows in source_rows.values()) >= 2}
    predictions = {key: winner for key, counts in source_tally.items()
                   if key in multi_chapter and (winner := unique_mode(counts))}
    defaults = Counter(predictions.values())
    best_defaults = sorted(word for word, count in defaults.items() if count == max(defaults.values()))

    target_rows = index(tablets(target))
    target_tally = tallies(target_rows)
    results = []
    for entry, rows in target_rows.items():
        for (key, actual), loci in rows.items():
            others = target_tally[key].copy()
            others.subtract(word for cue, word in rows if cue == key)
            comparison = unique_mode(+others)
            results.append({"entry": entry, "address": key, "actual": actual, "loci": loci,
                            "prediction": predictions.get(key), "comparison": comparison})
    covered = [row for row in results if row["prediction"]]
    paired = [row for row in covered if row["comparison"]]
    return {
        "sha256": {p.name: sha256(p.read_bytes()).hexdigest() for p in (source, target)},
        "source": [{"chapter": chapter, "address": key, "actual": actual, "segments": loci}
                   for chapter, rows in source_rows.items() for (key, actual), loci in rows.items()],
        "source_tally": source_tally,
        "predictions": predictions,
        "results": results,
        "summary": {
            "total": len(results),
            "target_entries": len(target_rows),
            "covered": len(covered),
            "covered_entries": len(set(row["entry"] for row in covered)),
            "hits": sum(row["prediction"] == row["actual"] for row in covered),
            "paired": len(paired),
            "paired_entries": len(set(row["entry"] for row in paired)),
            "pairs_source_only": sum(row["prediction"] == row["actual"] != row["comparison"] for row in paired),
            "pairs_target_only": sum(row["comparison"] == row["actual"] != row["prediction"] for row in paired),
            "pairs_both_right": sum(row["comparison"] == row["prediction"] == row["actual"] for row in paired),
            "pairs_both_wrong": sum(row["comparison"] != row["actual"] != row["prediction"] for row in paired),
            "source_default_hits": {word: sum(row["actual"] == word for row in covered) for word in best_defaults},
            "permutation": permute(predictions, covered),
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("target", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    assert opening("يَا أَهْلَ الأَرْضِ، اسْمَعُوا") == ("الارض", "اسمعوا")
    assert opening("اسمعوا يا أهل الأرض جميعا") is None
    data = run(args.source, args.target)
    args.output.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(data["summary"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
