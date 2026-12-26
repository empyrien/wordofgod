"""Score the archived masked-reader responses with the fixed rubric (Python 3.9+)."""
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load_ratings(path):
    ratings = {}
    with path.open(encoding="utf-8", newline="") as handle:
        for item, level, relation, speaker, guess, recognised in csv.reader(handle, delimiter="|"):
            if item in ratings or guess not in ("Y", "N") or recognised not in ("Y", "N"):
                raise ValueError(f"Invalid rating: {item}")
            if int(level) not in range(5):
                raise ValueError(f"Invalid level: {item}")
            ratings[item] = dict(level=int(level), speaker=speaker, guess=guess, recognised=recognised)
    return ratings


def tail(correct, total):
    return sum(math.comb(total, i) for i in range(correct, total + 1)) / 2 ** total


def pass_mark(total):
    return next((i for i in range(total + 1) if tail(i, total) <= .05), None)


def guesses(pairs, ratings, recognised):
    excluded = sorted(i for i, items in pairs.items() if recognised.intersection(items))
    retained = [item for number, items in pairs.items() if number not in excluded for item in items]
    correct = sum(ratings[item]["guess"] == ("Y" if KEY[item]["noun"] == "sahifa" else "N")
                  for item in retained)
    mark = pass_mark(len(retained))
    return dict(excluded_pairs=excluded, correct=correct, total=len(retained), pass_mark=mark,
                fair_guess_tail=tail(correct, len(retained)), passed=mark is not None and correct >= mark)


def score(prefix, suffix):
    items = [item for item in KEY if item.startswith(prefix)]
    ratings = {reader: load_ratings(ROOT / f"{reader}{suffix}.psv") for reader in ("first", "second")}
    if any(set(values) != set(items) for values in ratings.values()):
        raise ValueError("Rating packet does not match key")
    pairs = defaultdict(list)
    for item in items:
        if int(KEY[item]["match"]):
            pairs[int(KEY[item]["pair"])].append(item)
    for pair in pairs.values():
        if len(pair) != 2 or sum(KEY[i]["noun"] == "sahifa" for i in pair) != 1:
            raise ValueError(f"Invalid matched pair: {pair}")
    recognised = {r: {i for i in items if values[i]["recognised"] == "Y"}
                  for r, values in ratings.items()}
    union = set.union(*recognised.values())
    disagreements = {}
    for item in items:
        first, second = (ratings[r][item] for r in ratings)
        different = {k: [first[k], second[k]] for k in first if first[k] != second[k]}
        if different:
            disagreements[item] = different
    both_four = [i for i in items if all(ratings[r][i]["level"] == 4 for r in ratings)]
    return dict(
        items=len(items), matched_pairs=len(pairs), unmatched=[i for i in items if not int(KEY[i]["match"])],
        level_agreement=sum(ratings["first"][i]["level"] == ratings["second"][i]["level"] for i in items),
        both_level_four=both_four,
        both_level_four_author=[i for i in both_four if all(ratings[r][i]["speaker"] == "author" for r in ratings)],
        disagreements=disagreements,
        readers={r: dict(
            level_counts={n: sum(v["level"] == n for v in values.values()) for n in range(5)},
            recognised=sorted(recognised[r]),
            all_matches=guesses(pairs, values, set()),
            reader_exclusions=guesses(pairs, values, recognised[r]),
            shared_exclusions=guesses(pairs, values, union))
                 for r, values in ratings.items()})


if __name__ == "__main__":
    with (ROOT / "labels.csv").open(encoding="utf-8", newline="") as handle:
        KEY = {r["item"]: r for r in csv.DictReader(handle)}
    print(json.dumps({"first": score("R", ""), "reserved": score("V", "-later")}, indent=2))
