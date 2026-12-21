"""Count letters, ordinary joins and written orders of two fixed formulas."""

from collections import Counter
from itertools import accumulate, permutations
from math import factorial, prod
from pathlib import Path
import argparse
import csv
import unicodedata

HERE = Path(__file__).resolve().parent
FORMS = {
    "four": "لا إله إلا الله",
    "five": "الله لا إله إلا هو",
}
# Among these base letters, alif and waw cannot join the following letter.
RIGHT_JOINING = "او"


def base_words(form):
    expanded = unicodedata.normalize("NFKC", form)
    return (
        "".join(
            char for char in expanded if not unicodedata.category(char).startswith("M")
        )
        .translate(str.maketrans("آأإٱ", "اااا"))
        .split()
    )


def components(word):
    start = 0
    for stop, char in enumerate(word[:-1], 1):
        if char in RIGHT_JOINING:
            yield word[start:stop]
            start = stop
    yield word[start:]


def orders(repeats, size):
    if size == 0:
        yield ""
        return
    for letter in repeats:
        if repeats[letter]:
            repeats[letter] -= 1
            for ending in orders(repeats, size - 1):
                yield letter + ending
            repeats[letter] += 1


def enumerate_letters(words):
    letters = "".join(words)
    inventory = Counter(letters)
    ends = set(accumulate(map(len, words))) - {len(letters)}
    breaks = (
        set(j for j, letter in enumerate(letters[:-1], 1) if letter in RIGHT_JOINING)
        | ends
    )
    inside = set(range(1, len(letters))) - ends
    all_orders = joined = ordered_breaks = exact = 0
    for proposed in orders(inventory.copy(), len(letters)):
        all_orders += 1
        proposed_breaks = {j for j in inside if proposed[j - 1] in RIGHT_JOINING} | ends
        joined += len(proposed_breaks) == len(breaks)
        ordered_breaks += proposed_breaks == breaks
        exact += proposed == letters
    assert all_orders == factorial(len(letters)) // prod(
        factorial(n) for n in inventory.values()
    )
    return all_orders, joined, ordered_breaks, exact


def csv_write(path, rows, columns=None):
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, columns or list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    stats, word_orders = [], []
    for label, formula in FORMS.items():
        words = base_words(formula)
        words_as_written = formula.split()
        orders_at_word_level = sorted(set(permutations(words_as_written)))
        for order in orders_at_word_level:
            word_orders.append(
                dict(
                    formula=label,
                    order=" ".join(order),
                    exact=int(order == tuple(words_as_written)),
                )
            )
        letters = Counter("".join(words))
        components_by_word = [list(components(word)) for word in words]
        ligatures = sum(word.count("لا") for word in words)
        trial_count, by_join_count, by_join_locations, exact = enumerate_letters(words)
        stats.append(
            dict(
                formula=label,
                written=formula,
                words=len(words),
                word_lengths=" ".join(map(str, map(len, words))),
                letters=letters.total(),
                inventory=" ".join(
                    f"{letter}={count}" for letter, count in sorted(letters.items())
                ),
                distinct_letters=len(letters),
                lam_alif=ligatures,
                units_with_lam_alif_as_one=letters.total() - ligatures,
                components=sum(map(len, components_by_word)),
                components_by_word=" | ".join(
                    " / ".join(word) for word in components_by_word
                ),
                word_orders=len(orders_at_word_level),
                letter_orders_at_same_word_lengths=trial_count,
                letter_orders_with_equal_component_total=by_join_count,
                letter_orders_with_same_component_lengths_at_every_word=by_join_locations,
                exact_letter_orders=exact,
            )
        )
    csv_write(out / "orthography.csv", stats)
    csv_write(out / "word-orders.csv", word_orders)
    return stats, word_orders


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE)
    main(parser.parse_args().out)
