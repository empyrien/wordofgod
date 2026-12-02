"""Count exact readings when every word can be drawn from a corpus vocabulary."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import permutations, product
import json
from math import factorial, prod
from pathlib import Path
from statistics import median

from make_challenge import load_score

number_tools = load_score("book-pointers")
page_tools = load_score("healing-key")


def range_summary(items):
    return dict(minimum=min(items), median=median(items), maximum=max(items))


def ordered_count(bag, vocabulary_counts):
    multiplicity = Counter(bag)
    value_orders = factorial(len(bag)) // prod(factorial(m) for m in multiplicity.values())
    word_choices = prod(vocabulary_counts.get(number, 0) ** m
                        for number, m in multiplicity.items())
    return value_orders * word_choices


def hinted_count(bag, initials, by_initial):
    return sum(prod(by_initial.get((number, initial), 0)
                    for number, initial in zip(order, initials))
               for order in set(permutations(bag)))


def check_small_example():
    words = {"aa": 1, "ab": 1, "ba": 1, "ac": 2, "bb": 2}
    bag = (1, 1, 2, 2)
    brute_force = [row for row in product(words, repeat=4)
                   if tuple(sorted(words[word] for word in row)) == bag]
    assert len(brute_force) == 216 == ordered_count(bag, Counter(words.values()))
    fixed_first = [row for row in brute_force if row[0] == "aa"]
    assert len(fixed_first) == 36 == ordered_count(bag[1:], Counter(words.values()))
    initials = ("a", "b", "b")
    by_initial = Counter((number, word[0]) for word, number in words.items())
    assert sum(tuple(w[0] for w in row[1:]) == initials for row in fixed_first) == (
        hinted_count(bag[1:], initials, by_initial)
    )


def evaluate(corpus, challenges, answers):
    vocabulary = {word for _, words in corpus for word in words}
    by_value = defaultdict(set)
    for word in vocabulary:
        number = number_tools.value(word)
        if number is not None:
            by_value[number].add(word)
    counts = {number: len(words) for number, words in by_value.items()}
    initials = Counter((number, word[0]) for number, words in by_value.items() for word in words)

    rows = []
    for challenge in challenges:
        row_id, bag = challenge["id"], challenge["values"]
        words = answers[row_id]
        values = list(map(number_tools.value, words))
        if sorted(values) != bag:
            raise ValueError(f"Answer words do not match the numerical bag for row {row_id}")
        first = words[0]
        first_in_corpus = first in vocabulary
        remaining = list(bag)
        remaining.remove(values[0])
        correct = all(word in vocabulary for word in words)
        total = ordered_count(bag, counts)
        with_first = ordered_count(remaining, counts) if first_in_corpus else 0
        with_hints = hinted_count(remaining, [word[0] for word in words[1:]], initials) if first_in_corpus else 0
        rows.append(dict(
            id=row_id,
            bag=bag,
            vocabulary_per_value={number: counts.get(number, 0) for number in sorted(set(bag))},
            ordered_tuples=total,
            other_ordered_tuples=total - correct,
            first_word_present=first_in_corpus,
            ordered_given_first=with_first,
            other_ordered_given_first=with_first - correct,
            ordered_given_first_and_remaining_initials=with_hints,
            other_ordered_given_first_and_remaining_initials=with_hints - correct,
            correct_tuple_possible=correct,
            correct_words=words,
            correct_ordered_values=values,
        ))
    metrics = ("ordered_tuples", "ordered_given_first", "ordered_given_first_and_remaining_initials")
    return dict(
        vocabulary=len(vocabulary),
        vocabulary_with_values=sum(counts.values()),
        first_word_present=sum(row["first_word_present"] for row in rows),
        correct_tuple_possible=sum(row["correct_tuple_possible"] for row in rows),
        summary={metric: range_summary([row[metric] for row in rows]) for metric in metrics},
        rows=rows,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ("challenges", "answers", "volume", "additional"):
        parser.add_argument(argument, type=Path)
    args = parser.parse_args()
    check_small_example()
    challenges = json.loads(args.challenges.read_text())
    answers = {row["id"]: row["words"] for row in json.loads(args.answers.read_text())["answers"]}
    corpora = {"inba49": page_tools.pages(args.volume),
               "additional": number_tools.tablets(args.additional)}
    print(json.dumps(dict(
        input_sha256={name: sha256(path.read_bytes()).hexdigest() for name, path in vars(args).items()},
        example_id=8,
        results={name: evaluate(corpus, challenges, answers) for name, corpus in corpora.items()},
    ), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
