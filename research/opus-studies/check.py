"""Try the parts of study.py on invented text, then on the three excluded families only.

From the repository root: python3 -B research/opus-studies/check.py .work/collection
Nothing is saved. The collection is loaded for its counts, but only excluded families are shown or joined.
"""

from collections import Counter
from itertools import product
from math import isclose, log
from pathlib import Path
import random
import sys
import tempfile

import study
from study import Counts, Join, Pool, Text, arabic_runs, find_joins, in_fives, known, order_sums


def alphabet():
    """spell() and written() agree with the project's normalize on every character of the basic plane."""
    for code in range(0x10000):
        if 0xD800 <= code < 0xE000:
            continue
        sample = f"ب{chr(code)}ب {chr(code)} و{chr(code)}"
        words = study.predict.normalize(sample).split()
        assert study.spell(sample) == words, hex(code)
        assert [study.spell(w) for w in study.written(sample)] == [[w] for w in words], hex(code)
    assert [study.bare(w) for w in "و والله وجه ولي هو".split()] == ["", "الله", "وجه", "ولي", "هو"]


def labels():
    """The run finder reaches the best total of every labelling, tried one by one."""
    rng = random.Random(1)
    for _ in range(400):
        lean = [round(rng.uniform(-4, 4), 2) for _ in range(rng.randint(1, 9))]
        words = range(len(lean))

        def total(choice):
            return sum(x for x, c in zip(lean, choice) if c) - study.CHANGE * sum(
                a != b for a, b in zip(choice, choice[1:]))

        mine = [0] * len(lean)
        for s, e in arabic_runs(words, lean):
            mine[s:e] = [1] * (e - s)
        assert isclose(total(mine), max(map(total, product((0, 1), repeat=len(lean)))), abs_tol=1e-9)
    assert arabic_runs([], []) == []


def text_of(pin, language, sentence, number, family=None):
    text = Text(pin, family or pin, language)
    for n, paragraph in enumerate(sentence, 1):
        start = len(text.words)
        for place, word in enumerate(paragraph.split(), 1):
            text.words.append(number.setdefault(word, len(number)))
            text.paragraph.append(n)
            text.place.append(place)
        text.spans.append((start, len(text.words)))
    return text


def scores():
    number = {}
    texts = [text_of("BH1", "Ara", ["ا ب ا ب ا ت", "ت ا"], number), text_of("BH2", "Per", ["ت پ پ"], number)]
    model = Counts(texts, list(number))
    kinds, words = 4, 8
    p = (2 + .5) / (words + kinds / 2)          # ب
    assert model.together(number["ا"], number["ب"]) == 2 and model.count[number["ا"]] == 4
    assert model.together(number["ت"], number["ت"]) == 0          # not across paragraphs
    assert isclose(model.score(number["ا"], number["ب"]), log((2 + 5 * p) / ((4 + 5) * p)))
    assert isclose(model.lean[number["ت"]], log((2.5 / 10) / (1.5 / 5)))
    assert model.lean[number["پ"]] == -study.LIMIT


def known_joins():
    number = {w: i for i, w in enumerate(study.spell(study.LISTED))}
    listed = set(number.values())
    host = text_of("BH1", "Per", ["a b c d e را از x y j k l m n"], number)
    join = Join(0, 0, 4, 9)
    cases = {
        "c d e j k l": True, "a b c d e x y j k l m n": True,
        "c d e 1 2 3 4 5 6 7 8 9 10 11 j k l": True, "c d e 1 2 3 4 5 6 7 8 9 10 11 12 j k l": False,
        "a b c 1 2 3 4 5 6 7 8 9 l m n": True, "c d e را j k l": False, "j k l c d e": False, "d e j k l": False,
    }
    for sentence, expected in cases.items():
        other = text_of("BH2", "Ara", [sentence], number)
        assert bool(known([host, other], [join], listed)) == expected, sentence
    assert not known([host], [join], listed)


def orders():
    assert [[len(g) for g in in_fives(list(range(n)))] for n in (0, 1, 2, 5, 6, 7, 11, 12)] == [
        [], [], [2], [5], [6], [5, 2], [5, 6], [5, 5, 2]]
    rng = random.Random(2)
    for n in range(2, 7):
        rows = [[rng.uniform(-3, 3) for _ in range(n)] for _ in range(n)]
        sums = order_sums(rows)
        assert isclose(sum(sums), 0, abs_tol=1e-6) and isclose(sums[0], study.excess(rows))
    number = {}
    pool = Pool([text_of("BH1", "Ara", ["a b c d e"], number), text_of("BH2", "Ara", ["a b c"], number, "X"),
                 text_of("BH3", "Ara", ["a b c d"], number)])
    seen = Counter((t.pin, at) for t, at in (pool.place(3, "X", rng) for _ in range(5000)))
    assert set(seen) == {("BH1", 0), ("BH1", 1), ("BH1", 2), ("BH3", 0), ("BH3", 1)} and min(seen.values()) > 850
    parts, records = pool.slices([2, 2, 2, 3], "X", rng)
    assert [len(x) for x in parts] == [2, 2, 2, 3] and records == 2


def invented(seed, threaded, hosts=160):
    """Two invented languages that share some words. A share of the hosts carries one Arabic text through."""
    rng = random.Random(seed)
    letters = "ابتجحدرسصطعفقكلمنهي"
    made = set(study.spell(study.LISTED))

    def coin(n):
        out = []
        while len(out) < n:
            word = "".join(rng.choices(letters, k=rng.randint(3, 6)))
            if word not in made:
                made.add(word)
                out.append(word)
        return out

    shared, arabic, persian = coin(150), coin(500), coin(350)
    voices = []
    for own in (arabic + shared, study.spell(study.LISTED) * 6 + persian + shared):
        weights = [1 / (i % 97 + 3) for i in range(len(own))]
        voices.append((own, weights, {w: rng.choices(own, weights, k=5) for w in own}))

    def speak(voice, n):
        own, weights, follow = voices[voice]
        out = rng.choices(own, weights)
        while len(out) < n:
            out.append(rng.choice(follow[out[-1]]) if rng.random() < .7 else rng.choices(own, weights)[0])
        return out

    raw, texts, number = {}, [], {}

    def add(language, words):
        pin = f"BH{len(texts):05}"
        raw[pin] = [" ".join(words[i:i + 60]) for i in range(0, len(words), 60)]
        texts.append(text_of(pin, language, raw[pin], number))

    for _ in range(150):
        add("Ara", speak(0, rng.randint(200, 1500)))
    for _ in range(100):
        add("Per", speak(1, rng.randint(200, 900)))
    for _ in range(hosts):
        lengths = [rng.randint(6, 40) for _ in range(rng.randint(2, 12))]
        whole = speak(0, sum(lengths)) if rng.random() < threaded else None
        words = speak(1, rng.randint(6, 60))
        for n in lengths:
            words += whole[:n] if whole else speak(0, n)
            whole = whole and whole[n:]
            words += speak(1, rng.randint(6, 60))
        add("mixed", words)
    return texts, list(number), raw


def whole_study():
    for threaded in (0, 0, 0, .1, .4):
        seed = f"{threaded}/{len(results)}"
        texts, names, raw = invented(seed, threaded)
        with tempfile.TemporaryDirectory() as folder:
            out = study.analyse(texts, names, lambda pins: raw, Path(folder), shuffles=9999, trials=5, controls=19,
                                say=lambda message: None)
            made = sorted(str(p.relative_to(folder)) for p in Path(folder).rglob("*") if p.is_file())
        results.append(out)
        print(f"  {threaded:4.0%} threaded: D {out['D']:+.4f}, p {out['p']:.4f}, above {out['beaten']} of 19 controls, "
              f"found {out['found']} of 5, {out['tested']} joins, {out['runs']} runs")
    print("  files:", ", ".join(made))


def excluded(collection):
    texts, names = study.load(collection)
    number = {name: i for i, name in enumerate(names)}
    listed = {number[w] for w in study.spell(study.LISTED)}
    families = {t.family for t in texts if t.pin in study.DEBUG}
    out = [t for t in texts if t.family in families]
    print(f"  {len(families)} families, {len(out)} records:", " ".join(t.pin for t in out))
    counts = [Counts([t for t in texts if t.half != h and t.family not in families], names) for h in (0, 1)]
    hosts = [t for t in out if t.language in ("mixed", "Per")]
    raw = study.paragraphs_of(collection, {t.pin for t in out})
    for text in out:
        for n, paragraph in enumerate(raw[text.pin], 1):
            assert [study.spell(w) for w in study.written(paragraph)] == [[w] for w in study.spell(paragraph)], n
    for text in hosts:
        pieces, joins = find_joins(text.words, counts[text.half].lean, listed)
        print(f"  {text.pin} ({text.language}): {len(text.words)} words, {len(pieces)} pieces, {len(joins)} joins, "
              f"{sum(e - s for s, e in pieces) / max(1, len(text.words)):.0%} in pieces")
    for pin, paragraph in (("BH00436", 14), ("BH00095", 23)):
        text = next(t for t in out if t.pin == pin)
        lean = counts[text.half].lean
        arabic = {i for s, e in arabic_runs(text.words, lean) for i in range(s, e)}
        where = [i for i, n in enumerate(text.paragraph) if n == paragraph]
        print(f"  {pin} ¶{paragraph}, words labelled Arabic in brackets")
        line, inside = [], False
        for i in where:
            if (i in arabic) != inside:
                line.append("]" if inside else "[")
                inside = not inside
            line.append(names[text.words[i]])
        print("   ", " ".join(line + ["]"] * inside))


if __name__ == "__main__":
    for part in (alphabet, labels, scores, known_joins, orders):
        part()
        print(part.__name__, "passed", flush=True)
    results = []
    print("the whole study on invented text", flush=True)
    whole_study()
    if len(sys.argv) == 2:
        print("excluded families", flush=True)
        excluded(sys.argv[1])
