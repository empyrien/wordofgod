"""Build positive-control pairs from the pinned corpus and frozen keys."""
from collections import defaultdict
import json
from pathlib import Path
from random import Random


def generate(module, folder, seed):
    rng = Random(seed)
    frozen = json.loads(Path(module.__file__).with_name("keys.json").read_text())
    cues = defaultdict(list)
    for label, row in sorted(frozen["book"].items()):
        cues[row["value"]].append((label, frozenset(row["cue"])))
    for label in ("circle", "table"):
        row = frozen[label]
        cues[row["value"]].append((label, frozenset(row["letters"])))

    donors = []
    carriers = defaultdict(lambda: defaultdict(list))
    for pin, _, raw in module.records(folder, "BH"):
        subset = module.split(pin)
        if subset not in (1, 2):
            continue
        for paragraph, text in enumerate(module.paragraphs(raw), 1):
            words = module.normalize(text).split()
            if len(words) < (13 if subset == 1 else 95):
                continue
            language = module.lang(words)
            if language not in ("ar", "fa"):
                continue
            if subset == 2:
                carriers[language][pin].append(words)
                continue
            for start in range(5, len(words) - 7):
                triple = tuple(words[start:start + 3])
                letters = "".join(triple)
                if not 8 <= len(letters) <= 12:
                    continue
                unique = frozenset(letters)
                if len(unique) != len(letters):
                    continue
                for label, cue in cues.get(module.abjad(letters), ()):
                    if cue <= unique:
                        donors.append((pin, paragraph, start + 1, language, label, triple))

    rng.shuffle(donors)
    carrier_pins = {language: sorted(pool) for language, pool in carriers.items()}
    for pins in carrier_pins.values():
        rng.shuffle(pins)
    challenge, answers = {}, {}
    donor_used, carrier_used, triple_used = set(), set(), set()
    for donor, paragraph, word, language, label, triple in donors:
        if donor in donor_used or triple in triple_used:
            continue
        possible_carriers = carrier_pins.get(language, [])
        while possible_carriers and possible_carriers[-1] in carrier_used:
            possible_carriers.pop()
        if not possible_carriers:
            continue
        carrier = possible_carriers.pop()
        words = rng.choice(carriers[language][carrier])
        start = rng.randrange(len(words) - 94)
        original = words[start:start + 95]
        altered = original.copy()
        while True:
            positions = [
                index + gap for gap, index in enumerate(sorted(rng.sample(range(93), 3)))
            ]
            if all(original[index] != replacement for index, replacement in zip(positions, triple)):
                break
        for index, replacement in zip(positions, triple):
            altered[index] = replacement
        side = rng.choice(("A", "B"))
        other = "B" if side == "A" else "A"
        case = f"{len(challenge) + 1:03d}"
        challenge[case] = {"label": label, "lang": language, side: altered, other: original}
        answers[case] = dict(
            side=side, positions=positions, donor=donor, paragraph=paragraph, word=word, carrier=carrier
        )
        donor_used.add(donor)
        carrier_used.add(carrier)
        triple_used.add(triple)
        if len(challenge) == 100:
            break
    return challenge, {"seed": seed, "keys": answers}


def encode(data):
    return (json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n").encode()
