"""Test two fixed ways to reassemble local quartets in the original Hidden Words."""
import argparse
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bilingual"))
from shared_addresses import parse_source, read_parts, SOURCES

# The shared reader has already normalized the spelling variants.
ABJAD = dict(zip("ابجدهوزحطیکلمنسعفصقرشتثخذضظغ",
                 [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 30, 40, 50, 60, 70,
                  80, 90, 100, 200, 300, 400, 500, 600, 700, 800, 900, 1000]))
ABJAD.update({"ء": 1, "ة": 5, "پ": 2, "چ": 3, "ژ": 7, "گ": 20})
METHODS = ("lexical", "abjad")


def signature(word):
    return len(word), sum(ABJAD[letter] for letter in word)


def similarities(left, right, weights):
    """Two scores from the same weighted word-type vectors and norms."""
    norm = math.sqrt(math.fsum(weights[w] ** 2 for w in left)
                     * math.fsum(weights[w] ** 2 for w in right))
    if not norm:
        return {m: 0.0 for m in METHODS}
    lexical = math.fsum(weights[w] ** 2 for w in left & right)
    bucket = defaultdict(list)
    for w in right:
        bucket[signature(w)].append(w)
    numeric = math.fsum(weights[w] * weights[v] for w in left for v in bucket[signature(w)]
                        if sorted(w) != sorted(v))
    return {"lexical": lexical / norm, "abjad": numeric / norm}


def test_language(passages):
    docs = [{w for w in body if len(w) >= 4} for _, body in passages]
    freq = Counter(w for doc in docs for w in doc)
    weights = {w: 1 + math.log((1 + len(docs)) / (1 + df)) for w, df in freq.items()}
    quartets = []
    for start in range(0, len(docs) - 3, 4):
        a, b, c, d = docs[start:start + 4]
        ab, cd, ac, bd = [similarities(x, y, weights) for x, y in
                          [(a, b), (c, d), (a, c), (b, d)]]
        row = {"first_saying": start + 1}
        for method in METHODS:
            original = ab[method] + cd[method]
            reversed_middle = ac[method] + bd[method]
            diff = original - reversed_middle
            outcome = "tie" if abs(diff) <= 1e-12 else ("win" if diff > 0 else "loss")
            row[method] = {"printed": original, "swapped": reversed_middle, "outcome": outcome}
        quartets.append(row)
    return {"sayings": len(docs), "unused": list(range(len(quartets)*4+1, len(docs)+1)),
            "quartets": quartets}


def totals(quartets, method):
    n = Counter(q[method]["outcome"] for q in quartets)
    decisions = n["win"] + n["loss"]
    numerator = sum(math.comb(decisions, k) for k in range(n["win"], decisions + 1))
    return {"wins": n["win"], "losses": n["loss"], "ties": n["tie"],
            "decision_coverage": decisions / len(quartets),
            "one_sided_p": numerator / 2**decisions}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("xhtml", type=Path)
    opt = parser.parse_args()
    # Same two words, same letters rearranged, and equal-valued distinct spellings.
    example = {"بببب": 1, "جباب": 1, "اببج": 1}
    assert similarities({"بببب"}, {"اببج"}, example) == {"lexical": 0, "abjad": 1}
    assert similarities({"جباب"}, {"اببج"}, example) == {"lexical": 0, "abjad": 0}
    assert similarities({"بببب"}, {"بببب"}, example) == {"lexical": 1, "abjad": 0}
    parts = read_parts(parse_source("hidden_words", opt.xhtml))
    by_language = {lang: test_language(part) for lang, part in parts.items()}
    for group in by_language.values():
        group["summary"] = {m: totals(group["quartets"], m) for m in METHODS}
    all_quartets = [q for g in by_language.values() for q in g["quartets"]]
    result = {"source": SOURCES["hidden_words"], "threshold_per_primary_test": 0.05 / 6,
              "pooled": {m: totals(all_quartets, m) for m in METHODS}, "parts": by_language}
    print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
