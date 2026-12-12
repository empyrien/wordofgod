"""Generate a deterministic calibration challenge and its sealed key."""
from collections import defaultdict
from itertools import combinations
import json
from pathlib import Path
import random
import sys

sys.dont_write_bytecode = True
LANGUAGES = ("ar", "fa")
TARGET = 60
WINDOW = 95
MARGIN = 5
SLOTS = tuple(
    offsets
    for offsets in combinations(range(WINDOW), 3)
    if offsets[1] - offsets[0] > 1 and offsets[2] - offsets[1] > 1
)


def generate(model, folder, seed):
    rng = random.Random(seed)
    model_dir = Path(model.__file__).parent
    source = json.loads((model_dir / "source.json").read_bytes())
    answers = json.loads((model_dir / "calibration.json").read_bytes())["answers"]
    excluded = {row[field] for row in answers.values() for field in ("donor", "carrier")}
    by_value = defaultdict(list)
    for name, entry in sorted(source["names"].items()):
        by_value[entry["value"]].append(name)
    examples = {
        phrase
        for bag in source["bags"]["3"].values()
        for phrase in bag["examples"]
    }
    donors = {language: defaultdict(list) for language in LANGUAGES}
    carriers = {language: defaultdict(list) for language in LANGUAGES}
    for pin, _, raw in model.records(folder, "BH"):
        if pin in excluded:
            continue
        partition = model.split(pin)
        if partition not in (1, 2):
            continue
        minimum = 21 if partition == 1 else WINDOW + 2 * MARGIN
        for paragraph, raw_paragraph in enumerate(model.paragraphs(raw), 1):
            tokens = model.normalize(raw_paragraph).split()
            if len(tokens) < minimum:
                continue
            language = model.lang(tokens)
            if language not in LANGUAGES:
                continue
            if partition == 2:
                carriers[language][pin].append(tokens)
                continue
            for start in range(5, len(tokens) - 7):
                triple = tokens[start:start + 3]
                flat = "".join(triple)
                if not 8 <= len(flat) <= 12 or len(set(flat)) != len(flat):
                    continue
                value = model.abjad(flat)
                phrase = " ".join(triple)
                if value in by_value and phrase not in examples:
                    donors[language][pin].append((phrase, paragraph, start + 1, value))

    challenge = {}
    keys = {}
    donor_pins_used = set()
    carrier_pins_used = set()
    phrases_used = set()
    for language in LANGUAGES:
        donor_pins = sorted(donors[language])
        carrier_pins = sorted(carriers[language])
        rng.shuffle(donor_pins)
        rng.shuffle(carrier_pins)
        available_carriers = iter(pin for pin in carrier_pins if pin not in carrier_pins_used)
        count = 0
        for donor in donor_pins:
            if count == TARGET:
                break
            if donor in donor_pins_used:
                continue
            options = [row for row in donors[language][donor] if row[0] not in phrases_used]
            if not options:
                continue
            phrase, paragraph, word, value = rng.choice(options)
            carrier = next(available_carriers, None)
            if carrier is None:
                raise ValueError(f"Insufficient eligible carrier PINs for {language}")
            tokens = rng.choice(carriers[language][carrier])
            start = rng.randint(MARGIN, len(tokens) - WINDOW - MARGIN)
            clean = tokens[start:start + WINDOW]
            words = clean.copy()
            positions = rng.choice(SLOTS)
            triple = phrase.split()
            for position, token in zip(positions, triple):
                words[position] = token
            full = "".join(sorted("".join(triple)))
            case_id = f"{len(challenge) + 1:03d}"
            challenge[case_id] = {
                "name": rng.choice(by_value[value]),
                "lang": language,
                "words": words,
                "partial": "".join(sorted(rng.sample(full, 3))),
                "full": full,
            }
            keys[case_id] = {
                "positions": list(positions),
                "donor": donor,
                "paragraph": paragraph,
                "word": word,
                "carrier": carrier,
                "clean": clean,
            }
            donor_pins_used.add(donor)
            carrier_pins_used.add(carrier)
            phrases_used.add(phrase)
            count += 1
    return challenge, {"seed": seed, "keys": keys}


def encode(data):
    return (json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n").encode()
