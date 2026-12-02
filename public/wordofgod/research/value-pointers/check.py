"""Run masked recovery and then score against the Persian Bayán witness."""

import argparse
import hashlib
import itertools
import json
from pathlib import Path
import re
import unicodedata

WITNESS = "1a9a5f093ed47f4655da50ab9362791f864c505181340743e1ef269348bd29cd"
LETTERS = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
VALUES = dict(zip(LETTERS, (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 30,
                            40, 50, 60, 70, 80, 90, 100, 200, 300, 400, 500,
                            600, 700, 800, 900, 1000)))
FOLD = str.maketrans("یکى", "يكي")
HELD_OUT = {252, 253, 296}


def normalize(text):
    return "".join(ch for ch in text.translate(FOLD)
                   if unicodedata.category(ch) != "Mn")


def abjad(word):
    return sum(VALUES[letter] for letter in word)


def load_pages(path):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != WITNESS:
        raise ValueError("Witness hash differs from protocol")
    segments = re.split(r"(?m)^ص\s+([٠-٩]+)\s*$", data.decode("utf-8-sig"))
    return {int(number): page for number, page in zip(segments[1::2], segments[2::2])}


def predict(pages):
    vocabulary = set()
    for number, page in pages.items():
        if number in HELD_OUT:
            continue
        tokens = re.findall(r"\w+", normalize(page))
        vocabulary.update(right for left, right in zip(tokens, tokens[1:])
                          if left == "اسم" and right and set(right) <= VALUES.keys())
    divisor, deficit, excess, article = map(abjad, ("اللهم", "احد", "حي", "ال"))
    ranked = sorted(((word, abjad(word)) for word in vocabulary),
                    key=lambda pair: (-pair[1], pair[0]))
    residue = [pair for pair in ranked if (pair[1] + deficit) % divisor == 0]
    both = [pair for pair in residue if (pair[1] + article - excess) % divisor == 0]
    return dict(divisor=divisor, deficit=deficit, excess=excess, article=article,
                equivalent=all((value + deficit) % divisor ==
                               (value + article - excess) % divisor
                               for value in range(divisor)),
                candidate_count=len(ranked), candidates=ranked,
                residue=residue, both=both,
                residue_maximum=[pair for pair in both if pair[1] == both[0][1]],
                inventory_maximum=[pair for pair in ranked if pair[1] == ranked[0][1]],
                ghiyath=abjad("غياث"),
                letter_reading=abjad("ذ"), letter_name_spelling=abjad("ذال"))


def score(pages, prediction):
    first, second, letter = (normalize(pages[page]) for page in (252, 253, 296))
    target = re.search(r"تعادل نميكند عدد آن با اسم (\w+)", first)[1]
    literal = re.search(r"در هيكلي\s+(\S+ و \S+) اسم", second)[1]
    numeral_map = {"دوهزار و يك": 2001, "سبعماة": 700, "هفتصد": 700}
    recitations = [re.search(pattern, letter)[1] for pattern in (
        r"ليلة (\S+) آية", r"الله (\S+) مرة",
        r"(\S+) آيه از بيان تلاوت نمايد",
        r"نتواند (\S+) مرتبه الله اظهر بگويد",
    )]
    anchor = numeral_map[literal]
    exact = [word for word, value in prediction["candidates"] if value == anchor]
    permutations = {"".join(chars) for chars in itertools.permutations(target)}
    divisor = prediction["divisor"]
    return dict(masked_name=target, count_wording=literal, count=anchor,
                exact_value_names=exact,
                recovered_by_residue_maximum=prediction["residue_maximum"] == [(target, anchor)],
                recovered_by_inventory_maximum=prediction["inventory_maximum"] == [(target, anchor)],
                permutation_count=len(permutations),
                permutations_satisfying_both=sum(
                    (abjad(word) + prediction["deficit"]) % divisor == 0
                    and (abjad(word) + prediction["article"] - prediction["excess"]) % divisor == 0
                    for word in permutations),
                count_wordings=recitations, count_values=[numeral_map[word] for word in recitations],
                recitation_hits=sum(numeral_map[word] == prediction["letter_reading"]
                                    for word in recitations))


def contextual_diagnostic(pages, prediction):
    words = {
        word for number, page in pages.items() if number not in HELD_OUT
        for word in re.findall(r"\w+", normalize(page)) if set(word) <= VALUES.keys()
    }
    ranked = sorted(((word, abjad(word)) for word in words),
                    key=lambda pair: (-pair[1], pair[0]))
    residue = [pair for pair in ranked
               if (pair[1] + prediction["deficit"]) % prediction["divisor"] == 0]
    return dict(candidate_count=len(words), residue_count=len(residue), residue=residue,
                residue_maximum=[pair for pair in residue if pair[1] == residue[0][1]],
                exact_value_names=[pair for pair in ranked if pair[1] == 2001])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("witness", type=Path)
    parser.add_argument("predictions", type=Path)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--score", action="store_true")
    modes.add_argument("--compare-context", action="store_true")
    args = parser.parse_args()
    pages = load_pages(args.witness)
    prediction = predict(pages)
    frozen = json.dumps(prediction, ensure_ascii=False, indent=2) + "\n"
    if args.score or args.compare_context:
        if args.predictions.read_text() != frozen:
            raise ValueError("Saved predictions do not match the frozen procedure")
        result = (contextual_diagnostic(pages, prediction) if args.compare_context
                  else score(pages, prediction))
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        with args.predictions.open("x") as file:
            file.write(frozen)
        print(hashlib.sha256(frozen.encode()).hexdigest())


if __name__ == "__main__":
    main()
