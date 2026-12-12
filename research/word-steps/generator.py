from collections import defaultdict
from random import Random


def generate(inputs, folder, seed):
    rng = Random(seed)
    covers = list(inputs.tails(folder))
    cover_pins = {pin for pin, _, _ in covers}
    assert len(covers) == len(cover_pins)
    donors = defaultdict(dict)
    for pin, _, raw in inputs.records(folder):
        if pin in cover_pins or inputs.split(pin) == 0:
            continue
        for paragraph_number, paragraph in enumerate(inputs.paragraphs(raw), 1):
            words = inputs.normalize(paragraph).split()
            if len(words) < 35:
                continue
            language = inputs.lang(words)
            if language == "-":
                continue
            unvalued = [0]
            for word in words:
                unvalued.append(unvalued[-1] + (not inputs.abjad(word)))
            starts = [
                start for start in range(5, len(words) - 29)
                if unvalued[start + 25] == unvalued[start]
            ]
            if starts:
                donors[language].setdefault(pin, []).append(
                    (paragraph_number, words, starts)
                )

    challenge = {}
    keys = {}
    for pin, language, words in covers:
        base = rng.choice((4, 7, 10, 19))
        start = rng.randrange(19)
        donor = rng.choice(sorted(donors[language]))
        paragraph, source, starts = rng.choice(donors[language][donor])
        word = rng.choice(starts)
        fragment = source[word:word + 25]
        altered = list(words)
        position = start
        for token in fragment:
            altered[position] = token
            position += 1 + (inputs.abjad(token) - 1) % base

        path = inputs.trace(altered, base, start, size=25)
        assert len(altered) == 475
        assert [altered[index] for index in path] == fragment
        challenge[pin] = altered
        keys[pin] = {
            "base": base, "start": start, "donor": donor,
            "paragraph": paragraph, "word": word + 1,
        }
    return challenge, {"seed": seed, "keys": keys}
