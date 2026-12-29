#!/usr/bin/env python3
"""Score the reading decks against the key, passage by passage.

Usage: python3 -B score.py KEY STUDY OUT
KEY holds key.json. STUDY holds preliminary/ and choices/. OUT must be new or
empty. Writes OUT/summary.json with numbers, IDs and labels, no quoted text.

It counts answers. It does not judge whether a quoted reason is a good one.
"""
import json
import math
import re
import sys
from itertools import combinations
from pathlib import Path

DECKS = "123"
READERS = "abc"
KINDS = ("name", "outside", "next")
LEVEL = 0.05
BLANK = re.compile(r"▢|_{3,}|\[ \]")    # the readers' three blank signs


def stop(message):
    sys.exit("Stopped: " + message)


# --- Reading and checking the files ----------------------------------------

def read_key(path):
    """Cards by three-digit ID. A passage has each kind of card at most once."""
    cards, passages = {}, {}
    for entry in json.loads(path.read_text(encoding="utf-8")):
        card = entry["card"].replace("-", "")
        if not re.fullmatch(r"[123][0-9][0-9]", card) or card in cards:
            stop(f"bad or repeated card {card} in the key")
        if entry["kind"] not in KINDS or entry["correct"] not in ("X", "Y"):
            stop(f"unknown kind or answer for card {card}")
        place = (entry["pin"], entry["paragraph"])
        first_place, kinds = passages.setdefault(entry["passage"],
                                                 (place, set()))
        if place != first_place or entry["kind"] in kinds:
            stop(f"passage {entry['passage']} is inconsistent")
        kinds.add(entry["kind"])
        cards[card] = entry
    return cards


def read_sheet(path, expected, width):
    """One reader's sheet. Every card must be there once and in order."""
    if not path.is_file():
        stop(f"missing {path.parent.name}/{path.name}")
    rows = [line.split("|") for line
            in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if [row[0] for row in rows] != expected:
        stop(f"card IDs differ in {path.parent.name}/{path.name}")
    if any(len(row) != width or not all(field.strip() for field in row)
           for row in rows):
        stop(f"wrong or empty fields in {path.parent.name}/{path.name}")
    return {row[0]: row[1:] for row in rows}


def read_answers(study, cards):
    first = {reader: {} for reader in READERS}
    second = {reader: {} for reader in READERS}
    for deck in DECKS:
        expected = sorted(card for card in cards if card[0] == deck)
        for reader in READERS:
            name = f"d{deck}{reader}.psv"
            first[reader].update(
                read_sheet(study / "preliminary" / name, expected, 4))
            second[reader].update(
                read_sheet(study / "choices" / name, expected, 3))
            for card in expected:
                if second[reader][card][0] not in ("X", "Y"):
                    stop(f"card {card} in {name} is not X or Y")
    return first, second


# --- Arithmetic ------------------------------------------------------------

def tail(right, n, rate=0.5):
    """Chance of at least this many right out of n."""
    return sum(math.comb(n, k) * rate ** k * (1 - rate) ** (n - k)
               for k in range(right, n + 1))


def needed(n):
    """Fewest right answers that a coin reaches no more than LEVEL of the time."""
    return next((k for k in range(n + 1) if tail(k, n) <= LEVEL), None)


def result(right, n):
    return {"right": right, "of": n, "p": round(tail(right, n), 6)}


# --- Scores ----------------------------------------------------------------

def score_card(card, entry, first, second):
    """A card is challenged if a reader wrote guess or the readers split."""
    right = [reader for reader in READERS
             if second[reader][card][0] == entry["correct"]]
    guessed = [reader for reader in READERS
               if "guess" in second[reader][card][1].lower()]
    return {
        "card": card,
        "right": len(right),
        "readers_right": "".join(right),
        "readers_guessing": "".join(guessed),
        "challenged": bool(guessed) or 0 < len(right) < len(READERS),
        "blanks_in_opening": {
            reader: len(BLANK.findall(first[reader][card][0]))
            for reader in READERS},
    }


def score_kind(kind, cards, scores, second):
    mine = [card for card in cards if cards[card]["kind"] == kind]
    n = len(mine)
    target = needed(n)
    votes = [(reader in scores[card]["readers_right"],
              reader in scores[card]["readers_guessing"])
             for card in mine for reader in READERS]
    challenged = [scores[card]["right"] for card in mine
                  if scores[card]["challenged"]]
    rights = [scores[card]["right"] for card in mine]
    return {
        "cards": n,
        "needed_right": target,
        "chance_of_reaching_needed_if_true_rate_is": {
            str(rate): round(tail(target, n, rate), 4) if target else None
            for rate in (0.7, 0.8)},
        "readers": {
            reader: result(sum(reader in scores[card]["readers_right"]
                               for card in mine), n)
            for reader in READERS},
        "passages_by_majority": result(sum(k >= 2 for k in rights), n),
        "passages_all_right": rights.count(len(READERS)),
        "passages_all_wrong": rights.count(0),
        "passages_split": sum(0 < k < len(READERS) for k in rights),
        "answers_marked_guess": {
            "right": sum(ok for ok, guess in votes if guess),
            "of": sum(guess for _, guess in votes)},
        "answers_with_reason_only": {
            "right": sum(ok for ok, guess in votes if not guess),
            "of": sum(not guess for _, guess in votes)},
        "challenged_cards": {
            "cards": len(challenged),
            "answers_right": sum(challenged),
            "answers": len(challenged) * len(READERS)},
        "same_answer_by_reader_pair": {
            p + q: sum(second[p][card][0] == second[q][card][0]
                       for card in mine)
            for p, q in combinations(READERS, 2)},
        "right_if_always_the_same_letter": {
            letter: sum(cards[card]["correct"] == letter for card in mine)
            for letter in "XY"},
    }


def score_passages(cards, scores):
    table = {}
    for card, entry in sorted(cards.items(),
                              key=lambda item: item[1]["passage"]):
        row = table.setdefault(entry["passage"], {
            "pin": entry["pin"], "paragraph": entry["paragraph"],
            **{kind: None for kind in KINDS}})
        row[entry["kind"]] = scores[card]
    return table


def same_openings(cards, first):
    """Cards in one deck whose literal readings are word for word the same."""
    found = {}
    for deck in DECKS:
        for reader in READERS:
            groups = {}
            for card in sorted(card for card in cards if card[0] == deck):
                groups.setdefault(first[reader][card][0].strip(),
                                  []).append(card)
            for group in groups.values():
                if len(group) > 1:
                    found.setdefault(tuple(group), []).append(reader)
    return [{"cards": list(group), "readers": "".join(readers)}
            for group, readers in sorted(found.items())]


def main(key, study, out):
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        stop("OUT must be new or empty")
    cards = read_key(key / "key.json")
    first, second = read_answers(study, cards)
    scores = {card: score_card(card, entry, first, second)
              for card, entry in cards.items()}
    summary = {
        "cards": len(cards),
        "passages": len({entry["passage"] for entry in cards.values()}),
        "readers": len(READERS),
        "by_kind": {kind: score_kind(kind, cards, scores, second)
                    for kind in KINDS},
        "by_passage": score_passages(cards, scores),
        "same_literal_reading": same_openings(cards, first),
    }
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="ascii")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*(Path(argument) for argument in sys.argv[1:]))
