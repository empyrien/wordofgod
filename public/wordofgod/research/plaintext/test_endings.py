"""Run the three fixed Arabic Hidden Words plaintext candidates in protocol.md."""

import argparse
from collections import Counter
import hashlib
import io
import json
import math
from pathlib import Path
import random
import statistics
import sys
import urllib.request

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "aqdas"))
sys.path.insert(0, str(HERE.parent / "paired"))
import original as aqdas
import hidden_words

EASTERN = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
ALPHABET = EASTERN + "ءة"
KEY = "قيوم"
SEED = 271190
TARGET_SHUFFLES = 9999
CONTROL_SHUFFLES = 999
SOURCES = {
    "aqdas": (aqdas.SOURCE, "5ce725c72ffa07947c725cdea956a178917e158bfd3d803bd1f667b353b8c80d"),
    "hidden_words": hidden_words.SOURCES["ar"],
}


def read_source(name, path):
    url, expected = SOURCES[name]
    if path:
        data = path.read_bytes()
    else:
        with urllib.request.urlopen(url, timeout=30) as response:
            data = response.read()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Source bytes differ from the studied edition: {name}")
    return data


def normalize(text):
    return "".join(aqdas.words(text))


def transition_scores(training):
    counts = Counter()
    preceding = Counter()
    for paragraph in training:
        counts.update(zip(paragraph, paragraph[1:]))
        preceding.update(paragraph[:-1])
    return {(a, b): math.log2((counts[a, b] + 1) / (preceding[a] + len(ALPHABET)))
            for a in ALPHABET for b in ALPHABET}


def score(text, model):
    return math.fsum(model[pair] for pair in zip(text, text[1:])) / (len(text) - 1)


REVERSE = str.maketrans(EASTERN, EASTERN[::-1])
KEY_SHIFTS = [EASTERN.index(ch) for ch in KEY]
DECODING = [str.maketrans(EASTERN, EASTERN[-shift:] + EASTERN[:-shift]) for shift in KEY_SHIFTS]
ENCODING = [str.maketrans(EASTERN, EASTERN[shift:] + EASTERN[:shift]) for shift in KEY_SHIFTS]


def keyed(text, tables):
    return "".join(ch.translate(tables[i % len(tables)]) for i, ch in enumerate(text))


def routes(source):
    return {"unchanged": source, "reversed_alphabet": source.translate(REVERSE),
            "bab_qayyum_key": keyed(source, DECODING)}


def shuffled(text, trials, seed):
    rng = random.Random(seed)
    for _ in range(trials):
        letters = list(text)
        rng.shuffle(letters)
        yield "".join(letters)


def comparison(observed, null):
    ordered = sorted(null)
    greater = sum(s >= observed - 1e-12 for s in null)
    return {"bits_per_transition": observed,
            "null_mean": statistics.mean(null),
            "null_central_95": [ordered[int(q * (len(null) - 1))] for q in (.025, .975)],
            "null_at_least_as_high": greater, "p_upper": (1 + greater) / (1 + len(null))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--aqdas", type=Path, help="local official Arabic Aqdas XHTML")
    parser.add_argument("--hidden-words", type=Path, help="local official Arabic Hidden Words XHTML")
    args = parser.parse_args()
    original_data = read_source("aqdas", args.aqdas)
    sections = [normalize(p) for p in aqdas.paragraphs(io.BytesIO(original_data))]
    hidden = hidden_words.numbered_section(read_source("hidden_words", args.hidden_words), "ar")
    source = "".join(normalize(body)[-1] for address, body in hidden)
    if len(source) != 71 or set(ALPHABET) != set(aqdas.VALUES):
        raise ValueError("Unexpected stream length or source alphabet")
    train = sections[:150]
    model = transition_scores(train)
    # One shuffle supplies the same source permutation for all three routes.
    candidates = routes(source)
    nulls = {name: [] for name in candidates}
    for null_source in shuffled(source, TARGET_SHUFFLES, SEED):
        for name, text in routes(null_source).items():
            nulls[name].append(score(text, model))
    tests = {k: {"stream": v, **comparison(score(v, model), nulls[k])} for k,v in candidates.items()}
    adjusted = aqdas.holm([value["p_upper"] for value in tests.values()])
    for value, p in zip(tests.values(), adjusted):
        value["p_holm"] = p

    controls = []
    first = None
    for paragraph_number, paragraph in enumerate(sections[150:],151):
        if len(paragraph) < len(source):
            continue
        block = paragraph[:len(source)]
        if first is None:
            first = (paragraph_number, block)
        null = [score(s, model) for s in shuffled(block, CONTROL_SHUFFLES, SEED + paragraph_number)]
        controls.append({"paragraph": paragraph_number, **comparison(score(block, model), null)})
    if not controls:
        raise ValueError("No eligible positive controls")
    num, block = first
    # Independent known answers with checkpoints for exceptional symbols and key advancement.
    if "ابءة".translate(REVERSE) != "غظءة" or ALPHABET.translate(REVERSE).translate(REVERSE) != ALPHABET:
        raise ValueError("Reversed-alphabet known-answer test failed")
    if keyed(KEY, DECODING) != "اااا" or keyed("ءةوم", DECODING) != "ءةاا":
        raise ValueError("Known-answer or passthrough phase test failed")
    if block.translate(REVERSE).translate(REVERSE) != block or keyed(keyed(block, ENCODING), DECODING) != block:
        raise ValueError("Round-trip recovery failed on held-out prose")
    positive_scores = [p["bits_per_transition"] for p in controls]
    output = {
        "sources": {k: {"url": v[0], "sha256": v[1]} for k,v in SOURCES.items()},
        "alphabet": ALPHABET, "key": KEY, "zero_based_key_positions": KEY_SHIFTS, "seed": SEED,
        "training_paragraphs": len(train), "training_transitions": sum(len(p)-1 for p in train),
        "source_units": len(source), "target_permutations": TARGET_SHUFFLES,
        "control_permutations_each": CONTROL_SHUFFLES, "candidate_count": len(tests), "tests": tests,
        "known_answer_checks": {"reversed_alphabet": True, "qayyum_key": True,
                                "exact_restoration_both_transforms_on_aqdas_paragraph": num},
        "positive_control_summary": {"eligible": len(controls),
            "p_below_05": sum(row["p_upper"] < .05 for row in controls),
            "score_min_median_max": [min(positive_scores), statistics.median(positive_scores), max(positive_scores)]},
        "positive_controls": controls,
    }
    (HERE/"results.json").write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n",encoding="utf8")
    print(json.dumps({k:output[k] for k in ("training_transitions","tests","known_answer_checks","positive_control_summary")},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
