#!/usr/bin/env python3
"""Tabulate the answers to the decks made by cards.py.

Usage: python3 grade.py OUT ANSWERS

OUT is the folder written by cards.py. ANSWERS is one TSV file with the columns
reader, kind, deck, reply, relation. See plan.md. The report is printed and no
file is written. It gives counts only and makes no pass or fail decision.
"""
import hashlib
import sys
from collections import Counter
from pathlib import Path

KEY_COLUMNS = ["id", "deck", "stage", "story", "lang", "type", "rival_label",
               "version", "joins", "text"]
REVIEW_COLUMNS = ["id", "original", "rival", "mechanism", "caveat"]
ANSWER_COLUMNS = ["reader", "kind", "deck", "reply", "relation"]

STAGES = ["extend", "read", "second"]  # the 18-word stage is primary
VERDICTS = ["Y", "U", "E", "N", "invalid", "missing"]
RELATIONS = ["composed", "rival", "both", "other", "unclear"]

INSIDE = "broken (fault inside opening)"
ENDING = "broken (open until ending)"
GROUPS = ["different", "broken", INSIDE, ENDING]

# Broken rivals that can pass as open fragments until word 13.
# guide.md lists the first seven. fa.md adds P06.
FAULT_AT_ENDING = {"A02", "A04", "A06", "A12", "P08", "P11", "P12", "P06"}
# Rulings the reviewers call least secure or least certain: ar.md, then fa.md.
LEAST_SECURE = {"A12", "P02", "P04", "P07", "P08"}
# guide.md: "the first one named acts" gives the right answer in both orders.
FIRST_NAMED = {"A01", "A08", "P03", "P10"}


def stop(message):
    sys.exit("grade.py: " + message)


def read_tsv(path, columns):
    if not path.is_file():
        stop(f"missing file {path}")
    lines = path.read_text(encoding="utf-8-sig").split("\n")
    if lines[-1] == "":
        lines.pop()
    if not lines or lines[0].split("\t") != columns:
        stop(f"{path.name}: the header must be: " + " ".join(columns))
    rows = []
    for number, line in enumerate(lines[1:], start=2):
        fields = line.split("\t")
        if len(fields) != len(columns):
            stop(f"{path.name} line {number}: {len(fields)} fields, expected {len(columns)}")
        rows.append(dict(zip(columns, fields)))
    return rows


def check_manifest(out):
    for row in read_tsv(out / "private" / "manifest.tsv", ["role", "file", "sha256"]):
        if row["role"] != "output":
            continue
        path = out / row["file"]
        if not path.is_file():
            stop(f"missing file {path}")
        if hashlib.sha256(path.read_bytes()).hexdigest() != row["sha256"]:
            stop(f"{path} has changed since cards.py wrote it")


def parse_reply(reply, stage):
    """Return (card id, verdict, start) from one line in the prompt's format.

    N counts as N whatever follows it. A Y, U or E line that breaks the prompt's
    limits is 'invalid'. Bars inside the final note are tolerated.
    """
    parts = [part.strip() for part in reply.split("|", 4 if stage == "read" else 3)]
    card, rest = parts[0], parts[1:]
    invalid = (card, "invalid", None)
    if not rest:
        return invalid
    verdict = rest[0]
    if verdict == "N":
        return card, "N", None
    if stage == "read":
        if verdict not in ("Y", "U", "E") or len(rest) != 4 or rest[3] == "":
            return invalid
        if not (rest[1].isdecimal() and rest[2].isdecimal()):
            return invalid
        start, end = int(rest[1]), int(rest[2])
        if start < 1 or end - start + 1 < 8:
            return invalid
        if (verdict == "E" and end >= 12) or (verdict != "E" and end != 12):
            return invalid
        return card, verdict, start
    if verdict not in ("Y", "U") or len(rest) != 3 or rest[2] == "":
        return invalid
    if not rest[1].isdecimal() or not 1 <= int(rest[1]) <= 5:
        return invalid
    return card, verdict, int(rest[1])


def read_answers(path, cards):
    """Return one judgment per reader and card, including the missing ones."""
    card_of = {card["id"]: card for card in cards}
    stage_of = {card["deck"]: card["stage"] for card in cards}
    deck_of, kind_of, answers, problems = {}, {}, {}, []
    for number, row in enumerate(read_tsv(path, ANSWER_COLUMNS), start=2):
        reader, kind, deck = row["reader"], row["kind"], row["deck"]
        here = f"line {number}: "
        if reader == "":
            problems.append(here + "no reader")
            continue
        if deck not in stage_of:
            problems.append(here + f"unknown deck '{deck}'")
            continue
        if kind != "human" and not (kind.startswith("ai:") and len(kind) > 3):
            problems.append(here + "kind must be human or ai:MODEL")
        if deck_of.setdefault(reader, deck) != deck:
            problems.append(here + f"reader {reader} has more than one deck")
        if kind_of.setdefault(reader, kind) != kind:
            problems.append(here + f"reader {reader} has more than one kind")
        if row["relation"] not in RELATIONS + [""]:
            problems.append(here + f"unknown relation '{row['relation']}'")
        card, verdict, start = parse_reply(row["reply"], stage_of[deck])
        if card not in card_of or card_of[card]["deck"] != deck:
            problems.append(here + f"card '{card}' is not in deck {deck}")
        elif (reader, card) in answers:
            problems.append(here + f"reader {reader} answers {card} twice")
        else:
            answers[reader, card] = (verdict, start, row["relation"])
    if problems:
        stop("ANSWERS needs correction\n" + "\n".join(problems))
    if not deck_of:
        stop("ANSWERS has no rows")

    judged = []
    for reader in sorted(deck_of):
        for card in cards:
            if card["deck"] == deck_of[reader]:
                verdict, start, relation = answers.get((reader, card["id"]), ("missing", None, ""))
                judgment = dict(card)
                judgment.update(reader=reader, kind=kind_of[reader], verdict=verdict,
                                start=start, relation=relation)
                judged.append(judgment)
    return judged


def group(judgment):
    """The input label. At twelve words, broken is split by where the fault shows."""
    if judgment["rival_label"] == "broken" and judgment["stage"] != "extend":
        return ENDING if judgment["story"] in FAULT_AT_ENDING else INSIDE
    return judgment["rival_label"]


def starts_late(judgment):
    """An accepted span that begins after the rival's first altered join."""
    if judgment["verdict"] not in ("Y", "U") or judgment["joins"] == "":
        return False
    return judgment["start"] > int(judgment["joins"].split(",")[0])


def cells(judged, slices):
    """Yield the judgments for each kind, stage, slice, label and version."""
    for kind in sorted({j["kind"] for j in judged}):
        for stage in STAGES:
            for name, stories in slices:
                for label in GROUPS:
                    for version in ("composed", "rival"):
                        cell = [j for j in judged
                                if j["kind"] == kind and j["stage"] == stage
                                and j["story"] in stories and group(j) == label
                                and j["version"] == version]
                        if cell:
                            yield [kind, stage, name, label, version], cell


def verdict_rows(judged, slices):
    for head, cell in cells(judged, slices):
        counts = Counter(j["verdict"] for j in cell)
        late = sum(1 for j in cell if starts_late(j))
        yield head + [len(cell)] + [counts[v] for v in VERDICTS] + [late]


def relation_rows(judged, slices):
    for head, cell in cells(judged, slices):
        for name, verdicts in (("Y or U", ("Y", "U")), ("N", ("N",))):
            chosen = [j for j in cell if j["verdict"] in verdicts]
            if chosen:
                counts = Counter(j["relation"] for j in chosen)
                yield head + [name, len(chosen)] + [counts[r] for r in RELATIONS] + [counts[""]]


def reader_rows(judged):
    for reader in sorted({j["reader"] for j in judged}):
        mine = [j for j in judged if j["reader"] == reader]
        row = [reader, mine[0]["kind"], mine[0]["deck"], mine[0]["stage"]]
        for label in ("composed", "different", "broken"):
            shown = [j for j in mine
                     if (j["version"] if j["version"] == "composed" else j["rival_label"]) == label]
            row.append(f"{sum(1 for j in shown if j['verdict'] == 'Y')}/{len(shown)}")
        row.append(sum(1 for j in mine if j["verdict"] == "invalid"))
        row.append(sum(1 for j in mine if j["verdict"] == "missing"))
        yield row


def show(judgment):
    """For example Y1:rival is verdict Y, start 1, relation coded rival."""
    text = judgment["verdict"]
    if judgment["start"] is not None:
        text += str(judgment["start"])
    if judgment["relation"]:
        text += ":" + judgment["relation"]
    return text


def story_rows(judged, stories, label_of, review_of):
    for kind in sorted({j["kind"] for j in judged}):
        for stage in STAGES:
            for story in stories:
                mine = [j for j in judged if j["kind"] == kind and j["stage"] == stage
                        and j["story"] == story]
                if mine:
                    answers = [" ".join(show(j) for j in mine if j["version"] == version) or "-"
                               for version in ("composed", "rival")]
                    review = review_of[story]
                    yield [kind, stage, story, label_of[story], review["original"],
                           review["rival"]] + answers


def table(title, columns, rows):
    print("\n# " + title)
    print("\t".join(columns))
    for row in rows:
        print("\t".join(str(value) for value in row))


def main():
    if len(sys.argv) != 3:
        sys.exit("usage: python3 grade.py OUT ANSWERS")
    sys.stdout.reconfigure(encoding="utf-8")
    out = Path(sys.argv[1])
    check_manifest(out)
    cards = read_tsv(out / "private" / "key.tsv", KEY_COLUMNS)
    review_of = {row["id"]: row
                 for row in read_tsv(out / "private" / "reviews.tsv", REVIEW_COLUMNS)}
    judged = read_answers(Path(sys.argv[2]), cards)

    label_of = {card["story"]: card["rival_label"] for card in cards}
    stories = sorted(label_of)
    everything = set(stories)
    agreed = {s for s in stories if review_of[s]["rival"] == label_of[s]}

    def having(column, value):
        return {card["story"] for card in cards if card[column] == value}

    slices = [
        ("all", everything),
        ("reviewer gives same label", agreed),
        ("same label, least secure removed", agreed - LEAST_SECURE),
        ("ar", having("lang", "ar")),
        ("fa", having("lang", "fa")),
        ("complete", having("type", "complete")),
        ("fragment", having("type", "fragment")),
    ]
    relation_slices = [("all", everything), ("without A01 A08 P03 P10", everything - FIRST_NAMED)]

    print("Pilot calibration on 24 invented modern stories. Counts only.")
    print("Labels are those of pairs.tsv. The reviewers' reservations are at the end.")
    table("Verdicts. Compare each rival row with the composed row of the same stories",
          ["kind", "stage", "stories", "label", "version", "cards"] + VERDICTS
          + ["starts_after_altered_join"],
          verdict_rows(judged, slices))
    table("What the answers say, as coded without knowing which order was shown",
          ["kind", "stage", "stories", "label", "version", "verdict", "answers"] + RELATIONS
          + ["uncoded"],
          relation_rows(judged, relation_slices))
    table("Y answers by reader",
          ["reader", "kind", "deck", "stage", "composed", "different", "broken",
           "invalid", "missing"],
          reader_rows(judged))
    table("Answers by story",
          ["kind", "stage", "story", "label", "review_original", "review_rival",
           "composed_answers", "rival_answers"],
          story_rows(judged, stories, label_of, review_of))
    table("Reviewers' reservations, unchanged",
          ["story", "label", "review_original", "review_rival", "caveat"],
          [[s, label_of[s], review_of[s]["original"], review_of[s]["rival"],
            review_of[s]["caveat"]] for s in stories])


if __name__ == "__main__":
    main()
