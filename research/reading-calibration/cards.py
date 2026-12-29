#!/usr/bin/env python3
"""Build six blind reading decks from pairs.tsv.

Usage: python3 cards.py STUDY OUT

STUDY holds pairs.tsv, ar.tsv, fa.tsv, read.txt, second.txt and extend.txt.
OUT must be new or empty. No input file is changed. See plan.md.
"""
import hashlib
import sys
from collections import Counter
from pathlib import Path

# Changing the seed changes every deck. Fix it before any deck is read.
SEED = "calibrate-pilot-1"

LANGS = ["ar", "fa"]
TYPES = ["complete", "fragment"]
LABELS = ["different", "broken"]
CHUNKS = ["opening1", "opening2", "opening3", "opening4", "end1", "end2"]
PAIR_COLUMNS = ["id", "lang", "type"] + CHUNKS + ["order", "rival", "meaning", "contrast"]
REVIEW_COLUMNS = ["id", "original", "rival", "mechanism", "caveat"]
KEY_COLUMNS = ["id", "deck", "stage", "story", "lang", "type", "rival_label",
               "version", "joins", "text"]
CODER_COLUMNS = ["id", "meaning", "contrast", "mechanism", "caveat"]

# Deck letter, stage (the prompt is stage + ".txt"), words shown, form.
DECKS = [
    ("K", "read", 12, 0),
    ("M", "read", 12, 1),
    ("R", "second", 12, 0),
    ("T", "second", 12, 1),
    ("V", "extend", 18, 0),
    ("W", "extend", 18, 1),
]
INPUTS = ["pairs.tsv", "ar.tsv", "fa.tsv", "read.txt", "second.txt", "extend.txt"]


def stop(message):
    sys.exit("cards.py: " + message)


def read_tsv(path, columns):
    lines = path.read_text(encoding="utf-8").split("\n")
    if lines[-1] == "":
        lines.pop()
    if not lines or lines[0].split("\t") != columns:
        stop(f"{path.name}: unexpected header")
    rows = []
    for number, line in enumerate(lines[1:], start=2):
        fields = line.split("\t")
        if len(fields) != len(columns):
            stop(f"{path.name} line {number}: {len(fields)} fields, expected {len(columns)}")
        rows.append(dict(zip(columns, fields)))
    return rows


def write_text(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def write_tsv(path, columns, rows):
    lines = ["\t".join(columns)]
    lines += ["\t".join(row[name] for name in columns) for row in rows]
    write_text(path, "\n".join(lines) + "\n")


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rank(*parts):
    """A fixed pseudo-random sort key. It does not depend on the Python version."""
    return hashlib.sha256("|".join((SEED,) + parts).encode("utf-8")).hexdigest()


def check_pairs(pairs):
    if len({row["id"] for row in pairs}) != len(pairs):
        stop("pairs.tsv: repeated id")
    for row in pairs:
        for name in CHUNKS:
            words = row[name].split()
            if len(words) != 3 or " ".join(words) != row[name]:
                stop(f"{row['id']} {name}: expected three words with single spaces")
        if sorted(row["order"]) != list("1234") or row["order"] == "1234":
            stop(f"{row['id']}: bad order {row['order']}")
    cells = Counter((row["lang"], row["rival"], row["type"]) for row in pairs)
    expected = {(a, b, c): 3 for a in LANGS for b in LABELS for c in TYPES}
    if dict(cells) != expected:
        stop("pairs.tsv: expected three stories for each language, label and type")


def check_reviews(pairs, reviews):
    for lang in LANGS:
        wanted = [row["id"] for row in pairs if row["lang"] == lang]
        found = [row["id"] for row in reviews[lang]]
        if sorted(wanted) != sorted(found):
            stop(f"{lang}.tsv: ids do not match pairs.tsv")
        for row in reviews[lang]:
            if row["original"] not in ("OK", "ambiguous"):
                stop(f"{lang}.tsv {row['id']}: unexpected value in original")
            if row["rival"] not in LABELS + ["ambiguous"]:
                stop(f"{lang}.tsv {row['id']}: unexpected value in rival")


def altered_joins(order):
    """Word positions after which the rival leaves the composed sequence."""
    steps = [int(digit) for digit in order] + [5]  # 5 stands for the ending
    return [3 * (i + 1) for i in range(4) if steps[i + 1] != steps[i] + 1]


def assign_forms(pairs):
    """Map each story to the form (0 or 1) that shows its rival.

    The other form shows the composed order. Alternating through each group of
    six gives each form three rivals and three composed stories per group.
    """
    form_with_rival = {}
    for lang in LANGS:
        for label in LABELS:
            group = []
            for kind in TYPES:
                ids = [row["id"] for row in pairs
                       if (row["lang"], row["rival"], row["type"]) == (lang, label, kind)]
                group += sorted(ids, key=lambda story: rank("form", story))
            first = int(rank("first", lang, label), 16) % 2
            for i, story in enumerate(group):
                form_with_rival[story] = (i + first) % 2
    return form_with_rival


def build_cards(pairs, form_with_rival):
    cards = []
    for deck, stage, length, form in DECKS:
        shuffled = sorted(pairs, key=lambda row: rank("place", deck, row["id"]))
        for place, row in enumerate(shuffled, start=1):
            if form_with_rival[row["id"]] == form:
                version, order = "rival", row["order"]
                joins = [j for j in altered_joins(order) if j < length]
            else:
                version, order, joins = "composed", "1234", []
            names = ["opening" + digit for digit in order] + ["end1", "end2"]
            words = " ".join(row[name] for name in names).split(" ")[:length]
            cards.append({
                "id": f"{deck}{place:02d}",
                "deck": deck,
                "stage": stage,
                "story": row["id"],
                "lang": row["lang"],
                "type": row["type"],
                "rival_label": row["rival"],
                "version": version,
                "joins": ",".join(str(j) for j in joins),
                "text": " ".join(words),
            })
    return cards


def check_cards(pairs, cards):
    composed = {row["id"]: " ".join(row[name] for name in CHUNKS).split(" ") for row in pairs}
    for deck, stage, length, form in DECKS:
        mine = [card for card in cards if card["deck"] == deck]
        if sorted(card["story"] for card in mine) != sorted(composed):
            stop(f"deck {deck}: every story must appear exactly once")
        shown = Counter("composed" if card["version"] == "composed" else card["rival_label"]
                        for card in mine)
        if dict(shown) != {"composed": 12, "different": 6, "broken": 6}:
            stop(f"deck {deck}: unbalanced: {dict(shown)}")
        for card in mine:
            words = card["text"].split(" ")
            source = composed[card["story"]][:length]
            if sorted(words) != sorted(source):
                stop(f"{card['id']}: words differ from the source")
            if (words == source) != (card["version"] == "composed"):
                stop(f"{card['id']}: order does not match its version")
    versions = {}
    for card in cards:
        versions.setdefault((card["stage"], card["story"]), []).append(card["version"])
    if any(sorted(pair) != ["composed", "rival"] for pair in versions.values()):
        stop("each stage must show each order of a story in a different deck")


def main():
    if len(sys.argv) != 3:
        sys.exit("usage: python3 cards.py STUDY OUT")
    study, out = Path(sys.argv[1]), Path(sys.argv[2])
    for name in INPUTS:
        if not (study / name).is_file():
            stop(f"missing input {study / name}")
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        stop(f"{out} already exists and is not empty; choose a new folder")

    pairs = read_tsv(study / "pairs.tsv", PAIR_COLUMNS)
    reviews = {lang: read_tsv(study / (lang + ".tsv"), REVIEW_COLUMNS) for lang in LANGS}
    check_pairs(pairs)
    check_reviews(pairs, reviews)
    cards = build_cards(pairs, assign_forms(pairs))
    check_cards(pairs, cards)

    for deck, stage, length, form in DECKS:
        prompt = (study / (stage + ".txt")).read_text(encoding="utf-8").rstrip("\n")
        lines = [card["id"] + "\t" + card["text"] for card in cards if card["deck"] == deck]
        write_text(out / "readers" / (deck + ".txt"), prompt + "\n\n" + "\n".join(lines) + "\n")

    all_reviews = reviews["ar"] + reviews["fa"]
    write_tsv(out / "private" / "key.tsv", KEY_COLUMNS, cards)
    write_tsv(out / "private" / "reviews.tsv", REVIEW_COLUMNS, all_reviews)

    # The coder sees what each order would mean, but not which order was shown.
    pair_of = {row["id"]: row for row in pairs}
    review_of = {row["id"]: row for row in all_reviews}
    coder = []
    for card in cards:
        pair, review = pair_of[card["story"]], review_of[card["story"]]
        coder.append({"id": card["id"], "meaning": pair["meaning"], "contrast": pair["contrast"],
                      "mechanism": review["mechanism"], "caveat": review["caveat"]})
    write_tsv(out / "coder" / "cards.tsv", CODER_COLUMNS, coder)

    outputs = sorted(path for path in out.rglob("*") if path.is_file())
    manifest = [{"role": "input", "file": name, "sha256": sha256(study / name)}
                for name in INPUTS]
    manifest += [{"role": "output", "file": path.relative_to(out).as_posix(),
                  "sha256": sha256(path)} for path in outputs]
    write_tsv(out / "private" / "manifest.tsv", ["role", "file", "sha256"], manifest)
    print(f"Wrote {len(DECKS)} decks, {len(cards)} cards, to {out}")


if __name__ == "__main__":
    main()
