#!/usr/bin/env python3
"""Lift one leaf from passages in which two formulas take turns.

Usage: python3 -B study.py RAW OUT
Reads RAW/records.csv and RAW/forms.tsv. OUT must be new or empty.
The rule, the controls and the analysis are fixed in plan.md.
"""
import csv
import hashlib
import json
import math
import random
import sys
import unicodedata
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

SEED = "one-leaf-2026-12-24"
PANELS = ("BB", "BH", "AB")
RESERVED_SPLIT = 4       # never searched or described here
PERIODS = 7              # five limbs to read, two held back
LIMB_MIN, LIMB_MAX = 4, 24
OWN_WORDS = 2            # words found in no other limb of the same leaf
COPY_RUN = 12            # a shared run this long counts as a copy
PER_PANEL, TARGET, MINIMUM = 12, 36, 24

# Works cited by catalogue number in the guide, map or evidence files.
EXCLUDED = {
    "BB00005", "BB00029", "BB00032", "BB00038", "BB00381", "BH00018",
    "BH00132", "BH00603", "BH00843", "BH03676", "BH04088", "BH08342",
}

# Variant: limbs shown, limb that comes next, limb that comes after it.
VARIANTS = {
    "leaf": (("A1", "A2", "A3", "A4", "A5"), "A6", "A7"),
    "turned": (("A1", "A4", "A3", "A2", "A5"), "A6", "A7"),
    "straight": (("A1", "B1", "A2", "B2", "A3"), "B3", "B4"),
}

CARD_NOTE = """Each card is Arabic or Persian in its original letters. Some cards are
uninterrupted prose and some may not be. Take each card on its own and look
nothing up. For every card write:

1. A literal reading, saying who does what.
2. Breaks. Wherever the grammar or sense fails to carry over, quote the last
   two words before the break and the first two after it. Otherwise write none.
3. One of: No connected reading / List or familiar expression / Connected
   fragment / Coherent passage.
4. Any wording you recognize as a quotation.

Save all your answers before asking for the second sheet.
"""

NEXT_NOTE = """Give this sheet out only after the answers to the first sheet are saved.

Card numbers match the first sheet. One of the two pieces comes next and the
other comes later. Write X or Y for the one that comes next. Choose even if
unsure. Then say whether the card and that piece still read as one connected
passage, and quote any break as before.
"""

LETTERS = {
    "ک": "ك", "ی": "ي", "ى": "ي", "ے": "ي", "ہ": "ه", "ھ": "ه",
    "ە": "ه", "ة": "ه", "ۃ": "ه", "ٱ": "ا",
}


@lru_cache(maxsize=None)
def search_form(word):
    """Spelling used only to find formulas and compare words."""
    kept = []
    for char in unicodedata.normalize("NFKD", word):
        if unicodedata.category(char) == "Lo" and char != "ء":
            kept.append(LETTERS.get(char, char))
    return "".join(kept)


def load(path, wanted):
    """Return {pin: {paragraph: tokens}} and pins with a repeated paragraph."""
    texts, repeated = defaultdict(dict), set()
    with open(path, encoding="utf-8-sig") as handle:
        for line in handle:
            pin, _, rest = line.rstrip("\n").partition("\t")
            if pin not in wanted:
                continue
            number, *tokens = rest.split("\t")
            tokens = [sys.intern(token.strip()) for token in tokens]
            if not any(tokens):
                continue
            if int(number) in texts[pin]:
                repeated.add(pin)
                continue
            texts[pin][int(number)] = tokens
    return texts, repeated


def flatten(paragraphs):
    """One running text, with (paragraph, word) for every token."""
    words, places = [], []
    for number in sorted(paragraphs):
        for index, word in enumerate(paragraphs[number], 1):
            if word:
                words.append(word)
                places.append((number, index))
    return words, places


def word_runs(search, start, end):
    return {tuple(search[i:i + COPY_RUN])
            for i in range(start, end - COPY_RUN + 1)}


def alternations(search, places):
    """Find every stretch in which two two-word formulas take strict turns.

    A period is (a, b, end): formula A starts at a, formula B starts at b,
    and the next A starts at end. B occurs exactly once in the period.
    """
    formula, starts = [None] * len(search), defaultdict(list)
    for i in range(len(search) - 1):
        same_paragraph = places[i][0] == places[i + 1][0]
        if search[i] and search[i + 1] and same_paragraph:
            formula[i] = (search[i], search[i + 1])
            starts[formula[i]].append(i)

    found = []
    for positions in starts.values():
        if len(positions) <= PERIODS:
            continue
        active = {}
        for a, end in zip(positions, positions[1:]):
            turns = {}
            if 2 * LIMB_MIN <= end - a <= 2 * LIMB_MAX:
                inside = Counter(formula[a + 1:end])
                first = max(a + LIMB_MIN, end - LIMB_MAX)
                last = min(a + LIMB_MAX, end - LIMB_MIN)
                for b in range(first, last + 1):
                    if formula[b] and inside[formula[b]] == 1:
                        turns[formula[b]] = b
            for second in [f for f in active if f not in turns]:
                found.append(active.pop(second))
            for second, b in turns.items():
                active.setdefault(second, []).append((a, b, end))
        found.extend(active.values())
    return [run for run in found if len(run) >= PERIODS]


def varied(limbs):
    """True if every limb has enough words of its own within its leaf."""
    sets = [{word for word in limb if word} for limb in limbs]
    spread = Counter(word for words in sets for word in words)
    return all(sum(spread[word] == 1 for word in words) >= OWN_WORDS
               for words in sets)


def best_passage(search, places):
    """Longest alternation first, then earliest. Return (periods, run length)."""
    runs = alternations(search, places)
    runs.sort(key=lambda run: (-len(run), run[0][0], run[0][1]))
    for run in runs:
        for start in range(len(run) - PERIODS + 1):
            periods = run[start:start + PERIODS]
            if (varied([search[a:b] for a, b, _ in periods])
                    and varied([search[b:end] for _, b, end in periods])):
                return periods, len(run)
    return None


def draw_key(family):
    return hashlib.sha256(f"{SEED}|{family}".encode()).hexdigest()


def choose(passages, seen):
    """Up to PER_PANEL from each panel, then fill to TARGET. Skip copies."""
    pending = sorted(passages, key=lambda p: draw_key(p["family"]))
    chosen, taken, copies = [], Counter(), 0
    for limit in (PER_PANEL, TARGET):
        later = []
        for passage in pending:
            if len(chosen) == TARGET or taken[passage["panel"]] >= limit:
                later.append(passage)
            elif passage["word_runs"] & seen:
                copies += 1
            else:
                seen |= passage["word_runs"]
                taken[passage["panel"]] += 1
                chosen.append(passage)
        pending = later
    chosen.sort(key=lambda p: (p["panel"], draw_key(p["family"])))
    for number, passage in enumerate(chosen, 1):
        passage["id"] = f"P{number:02d}"
    return chosen, copies


def needed_correct(n):
    """Smallest score whose one-sided probability at 1/2 is at most .05."""
    tail = 0
    for score in range(n, -1, -1):
        tail += math.comb(n, score)
        if tail * 20 > 2 ** n:
            return score + 1
    return 0


def text_of(passage, labels):
    return " ".join(word for label in labels
                    for word in passage["limbs"][label]["words"])


def write_decks(out, chosen):
    """Three decks. Each passage appears once per deck, in a new variant."""
    rng, key = random.Random(SEED), []
    names = list(VARIANTS)
    for deck in range(len(names)):
        cards = [(passage, names[(number + deck) % len(names)])
                 for number, passage in enumerate(chosen)]
        rng.shuffle(cards)
        opening = [f"# Deck {deck + 1}\n\n{CARD_NOTE}"]
        ending = [f"# Deck {deck + 1}, second sheet\n\n{NEXT_NOTE}"]
        for number, (passage, variant) in enumerate(cards, 1):
            card = f"{deck + 1}-{number:02d}"
            shown, following, later = VARIANTS[variant]
            options = [following, later]
            if rng.random() < 0.5:
                options.reverse()
            opening.append(f"## {card}\n\n{text_of(passage, shown)}\n")
            ending.append(f"## {card}\n\nX: {text_of(passage, options[:1])}\n\n"
                          f"Y: {text_of(passage, options[1:])}\n")
            key.append({
                "card": card, "passage": passage["id"],
                "pin": passage["family"], "panel": passage["panel"],
                "variant": variant, "limbs": list(shown),
                "X": options[0], "Y": options[1],
                "correct": "XY"[options.index(following)],
            })
        (out / "cards" / f"deck{deck + 1}.md").write_text(
            "\n".join(opening), encoding="utf-8")
        (out / "withheld" / f"deck{deck + 1}.md").write_text(
            "\n".join(ending), encoding="utf-8")
    return key


def write_coordinates(path, chosen):
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator='\n')
        writer.writerow(["passage", "pin", "panel", "limb", "first_paragraph",
                         "first_word", "last_paragraph", "last_word", "words"])
        for passage in chosen:
            for label, limb in passage["limbs"].items():
                writer.writerow([passage["id"], passage["family"],
                                 passage["panel"], label, *limb["from"],
                                 *limb["to"], len(limb["words"])])


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8")


def main(raw, out):
    if out.exists() and any(out.iterdir()):
        sys.exit("OUT must be new or empty")
    with open(raw / "records.csv", encoding="utf-8-sig", newline="") as handle:
        mains = {row["pin"]: row for row in csv.DictReader(handle)
                 if row["pin"] == row["family"] and row["panel"] in PANELS}
    excluded = EXCLUDED & set(mains)
    reserved = {pin for pin, row in mains.items()
                if int(row["split"]) == RESERVED_SPLIT} - excluded
    searched = set(mains) - excluded - reserved
    texts, repeated = load(raw / "forms.tsv", searched | excluded)

    seen = set()
    for pin in sorted(excluded & set(texts)):
        search = [search_form(word) for word in flatten(texts[pin])[0]]
        seen |= word_runs(search, 0, len(search))

    passages, total_words, different_totals = [], 0, 0
    for pin in sorted((searched & set(texts)) - repeated):
        row = mains[pin]
        words, places = flatten(texts[pin])
        search = [search_form(word) for word in words]
        total_words += len(words)
        different_totals += len(words) != int(row["words"])
        best = best_passage(search, places)
        if best is None:
            continue
        periods, run_length = best
        limbs = {}
        for number, (a, b, end) in enumerate(periods, 1):
            for label, start, stop in ((f"A{number}", a, b),
                                       (f"B{number}", b, end)):
                limbs[label] = {"words": words[start:stop],
                                "from": places[start], "to": places[stop - 1]}
        first_a, first_b, _ = periods[0]
        passages.append({
            "family": pin, "panel": row["panel"], "lang": row["lang"],
            "run_length": run_length, "limbs": limbs,
            "formula_a": " ".join(search[first_a:first_a + 2]),
            "formula_b": " ".join(search[first_b:first_b + 2]),
            "word_runs": word_runs(search, first_a, periods[-1][2]),
        })

    chosen, copies = choose(passages, seen)
    for passage in chosen:
        leaf, turned = (Counter(text_of(passage, VARIANTS[name][0]).split())
                        for name in ("leaf", "turned"))
        assert leaf == turned, passage["id"]

    for folder in ("cards", "withheld", "private"):
        (out / folder).mkdir(parents=True)
    key = write_decks(out, chosen)
    write_coordinates(out / "coordinates.csv", chosen)
    write_json(out / "private" / "key.json", {
        "cards": key,
        "passages": [{name: passage[name] for name in
                      ("id", "family", "panel", "lang", "run_length",
                       "formula_a", "formula_b")} for passage in chosen],
    })

    outputs = sorted(path for path in out.rglob("*") if path.is_file())
    write_json(out / "summary.json", {
        "status": "ready" if len(chosen) >= MINIMUM else "insufficient",
        "minimum_passages": MINIMUM,
        "passages": len(chosen),
        "passages_by_panel": Counter(p["panel"] for p in chosen),
        "needed_correct": needed_correct(len(chosen)),
        "main_records": len(mains),
        "excluded_records": sorted(excluded),
        "reserved_records": len(reserved),
        "searched_records": len(searched),
        "searched_without_text": len(searched - set(texts)),
        "skipped_for_repeated_paragraph_number": sorted(repeated),
        "searched_words": total_words,
        "word_total_differs_from_records_csv": different_totals,
        "qualifying_records_by_panel": Counter(p["panel"] for p in passages),
        "qualifying_records_by_run_length": {
            str(length): count for length, count in
            sorted(Counter(p["run_length"] for p in passages).items())},
        "skipped_as_copies": copies,
        "opening_words": {name: [len(text_of(p, shown).split())
                                 for p in chosen]
                          for name, (shown, _, _) in VARIANTS.items()},
        "input_sha256": {name: sha256(raw / name)
                         for name in ("records.csv", "forms.tsv")},
        "output_sha256": {path.relative_to(out).as_posix(): sha256(path)
                          for path in outputs},
    })


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(Path(sys.argv[1]), Path(sys.argv[2]))
