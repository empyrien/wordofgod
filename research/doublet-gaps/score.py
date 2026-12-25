#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""python3 -I -B score.py KEY_DIR RESPONSES_DIR PUBLIC.csv      Python 3.9 stdlib, offline

KEY_DIR        holds private-key.json and withheld.json
RESPONSES_DIR  holds claude.psv and sol.psv
PUBLIC.csv     must not exist yet. It receives counts and word positions, never wording.

Criteria, as in study.py and read.txt
  Fill, readers and two-word links   every withheld word, in order
  Fill, same-root rule               the one predicted word stands somewhere in the blank
  Continue                           ordered overlap with the words after the blank (no pass mark)
Words are equal when they agree after the study's main folding. Everything else is reported
beside the criterion and never added to it.

Positions are written offered>actual, counted from 1.
  exact_at     equal words. The same number on both sides means the right place.
  partial_at   unequal words that are related:
                 attachment  same word, different attached particle (study.py's parse)
                 inflection  same word, different number, tense, definiteness or ending
                 root        a different word from the same root
               The last two are judged by hand, listed in HAND, and cover content words only.
  later_at     content words offered for the blank that stand in the text after it instead.
               The second number counts from the first word after the blank's right-hand
               neighbour. Such a word may also appear in partial_at.
"""
import csv
import json
import sys
import unicodedata
from pathlib import Path

READERS = ("claude", "sol")
AUTO = "automatic"
LEVELS = ("high", "medium", "low")
MAX_CONTINUE = 5

# Hand judgments for these two response files only: (responder, card) -> offered, actual, kind
HAND = {
    ("claude", "9"): ((2, 2, "inflection"),),
    ("claude", "19"): ((9, 7, "inflection"), (11, 11, "inflection")),
    ("sol", "1"): ((2, 2, "inflection"),),
    ("sol", "6"): ((4, 7, "inflection"),),
    ("sol", "9"): ((3, 2, "root"),),
    ("sol", "19"): ((7, 4, "root"),),
    (AUTO, "22"): ((1, 1, "root"),),
}

# Function words, in folded spelling. This list is the auditor's. The study's own list
# (the Bab's 150 commonest words) needs source files that are not supplied here.
PARTICLES = set(
    "و ف ب ل من في الي علي عن عند مع بين لدي لدن ان انه انها انهم بان لا الا ما بما لم لن لو قد "
    "اذ اذا لما كيف كما هو هي هم لهو انت انتم انا نحن له لها لهم لك لكم لنا لمن به بها بهم فيه فيها "
    "عليه عليها عليكم هذا هذه بهذا ذلك كذلك بذلك الذي التي الذين كل يا".split())

FIELDS = ("scope", "responder", "group", "card", "condition", "task", "confidence", "criterion",
          "cards", "target_words", "words_offered", "length_ok", "criterion_met",
          "exact_in_place", "particles_in_place", "exact_in_order", "exact_anywhere",
          "particles_anywhere", "same_written_letters_in_place", "partial_attachment",
          "partial_inflection", "partial_root", "later_words",
          "exact_at", "partial_at", "later_at")
COUNTS = FIELDS[FIELDS.index("cards"):FIELDS.index("exact_at")]

# ---------------------------------------------------- published normalization
# From study.py: MAIN and PREFIX (37-43), fold in "main" mode (46), written (58),
# parse (65), lcs (547). Behaviour is unchanged.
CODE = {ord("ی"): "ي", ord("ى"): "ي", ord("ې"): "ي", ord("ک"): "ك", ord("ڪ"): "ك"}
MAIN = dict(CODE)
MAIN.update({ord("ہ"): "ه", ord("ھ"): "ه", ord("ە"): "ه", ord("ة"): "ه",
             ord("ٱ"): "ا", ord("ء"): "", ord("ـ"): ""})
PREFIX = (("وبال", "وب"), ("ولل", "ول"), ("وال", "و"), ("فال", "ف"), ("بال", "ب"),
          ("كال", "ك"), ("لل", "ل"), ("ال", ""))
EXCLUDE = {"الذين", "اللذين", "اللتين", "اللذان", "اللتان", "اللهم", "الهنا", "الهكم", "الهيه"}


def fold(w):
    w = unicodedata.normalize("NFKD", w)
    return "".join(c for c in w if unicodedata.category(c) not in ("Mn", "Me", "Cf")).translate(MAIN)


def written(w):
    w = unicodedata.normalize("NFC", w)
    return "".join(c for c in w if unicodedata.category(c) not in ("Mn", "Me", "Cf")
                   and c != "ـ").translate(CODE)


def parse(k):
    for pre, c in PREFIX:
        if k.startswith(pre):
            stem = k[len(pre):]
            if len(stem) < 3 or "ال" + fold(stem) in EXCLUDE:
                return None, None
            return c, "ال" + stem
    return None, None


def lcs(a, b):
    prev = [0] * (len(b) + 1)
    for x in a:
        cur = [0]
        for n, y in enumerate(b):
            cur.append(prev[n] + 1 if x == y else max(prev[n + 1], cur[n]))
        prev = cur
    return prev[-1]


# ------------------------------------------------------------------- matching
def pair_up(offered, target):
    """One-to-one positions of equal words; the right place first, then the earliest."""
    pairs = [(g, g) for g, w in offered if g <= len(target) and target[g - 1] == w]
    done, used = {g for g, _ in pairs}, {a for _, a in pairs}
    for g, w in offered:
        if g in done:
            continue
        for a, v in enumerate(target, 1):
            if a not in used and v == w:
                pairs.append((g, a))
                used.add(a)
                break
    return sorted(pairs)


def related(who, card, guess, actual, exact):
    """Partial matches among words that have no exact match. Each word is used once."""
    done, used, out = {g for g, _ in exact}, {a for _, a in exact}, []

    def add(g, a, kind):
        out.append((g, a, kind))
        done.add(g)
        used.add(a)

    for g, w in enumerate(guess, 1):
        base = parse(w)[1]
        if g in done or base is None:
            continue
        for a, v in enumerate(actual, 1):
            if a not in used and parse(v)[1] == base:
                add(g, a, "attachment")
                break
    for g, a, kind in HAND.get((who, card), ()):
        if g > len(guess) or a > len(actual) or g in done or a in used:
            raise SystemExit("card %s, %s: the hand judgment does not fit these files" % (card, who))
        add(g, a, kind)
    return sorted(out)


def score(who, card, key, back, offered, level):
    fill, gap = key["prediction"] is not None, key["gap"]
    blank, after = back["missing_words"], back["continuation"]
    if len(blank) != (gap if fill else gap + 2):
        raise SystemExit("card %s: blank length differs between the key files" % card)
    raw = blank if fill else after
    guess, target = [fold(w) for w in offered], [fold(w) for w in raw]
    exact = pair_up(list(enumerate(guess, 1)), target)
    place = [g for g, a in exact if g == a]
    whole = fill and (who != AUTO or key["condition"].startswith("link"))
    row = dict.fromkeys(FIELDS)
    row.update({
        "scope": "card", "responder": who, "card": card, "condition": key["condition"],
        "task": "fill" if fill else "continue", "confidence": level, "cards": 1,
        "criterion": ("all words in order" if whole else "predicted word in blank" if fill
                      else "ordered overlap"),
        "target_words": len(target), "words_offered": len(guess),
        "exact_in_order": lcs(guess, target), "exact_anywhere": len(exact),
        "particles_anywhere": sum(guess[g - 1] in PARTICLES for g, _ in exact),
        "exact_at": " ".join("%d>%d" % p for p in exact)})
    if who != AUTO:
        row["length_ok"] = int(len(guess) == gap if fill else len(guess) <= MAX_CONTINUE)
    if whole:
        row["exact_in_place"] = len(place)
        row["particles_in_place"] = sum(guess[g - 1] in PARTICLES for g in place)
        if who != AUTO:      # the key holds predictions in folded spelling only
            row["same_written_letters_in_place"] = sum(
                written(offered[g - 1]) == written(raw[g - 1]) for g in place)
    if fill:
        row["criterion_met"] = int(guess == target if whole else bool(exact))
        part = related(who, card, guess, target, exact)
        for kind in ("attachment", "inflection", "root"):
            row["partial_" + kind] = sum(p[2] == kind for p in part)
        row["partial_at"] = " ".join("%d>%d:%s" % p for p in part)
        done = {g for g, _ in exact}
        later = pair_up([(g, w) for g, w in enumerate(guess, 1)
                         if g not in done and w not in PARTICLES], [fold(w) for w in after])
        row["later_words"] = len(later)
        row["later_at"] = " ".join("%d>%d" % p for p in later)
    return row


# --------------------------------------------------------------------- totals
def total(rows, who, group):
    out = dict.fromkeys(FIELDS)
    out.update({"scope": "total", "responder": who, "group": group})
    for f in COUNTS:
        v = [r[f] for r in rows]
        out[f] = None if None in v else sum(v)      # blank unless it applies to every card
    return out


def moved(who, answers, key, withheld):
    """Reference: each two-word answer tried on every other two-word blank (exact average)."""
    cards = [c for c in key if key[c]["prediction"] is not None and key[c]["gap"] == 2]
    guess = {c: [fold(w) for w in answers[c][0]] for c in cards}
    actual = {c: [fold(w) for w in withheld[c]["missing_words"]] for c in cards}
    words = whole = 0
    for c in cards:
        for d in cards:
            if c != d:
                words += sum(x == y for x, y in zip(guess[c], actual[d]))
                whole += guess[c] == actual[d]
    out = dict.fromkeys(FIELDS)
    out.update({"scope": "reference", "responder": who, "cards": len(cards),
                "group": "blanks of 2, answers moved to other cards", "target_words": 2 * len(cards),
                "criterion_met": round(whole / (len(cards) - 1), 4),
                "exact_in_place": round(words / (len(cards) - 1), 4)})
    return out


# ---------------------------------------------------------------------- input
def read_answers(path):
    out = {}
    for n, line in enumerate(path.read_text(encoding="utf-8-sig").split("\n"), 1):
        if not line.strip():
            continue
        q = [x.strip() for x in line.split("|")]
        level = (q[2].split() or [""])[0].lower() if len(q) == 4 else ""
        if level not in LEVELS or q[0] in out:
            raise SystemExit("%s line %d: cannot parse" % (path.name, n))
        out[q[0]] = ([] if q[1] == "NONE" else q[1].split(), level)
    return out


def main():
    if len(sys.argv) != 4:
        raise SystemExit("usage: python3 -I -B score.py KEY_DIR RESPONSES_DIR PUBLIC.csv")
    key_dir, response_dir, target = [Path(x) for x in sys.argv[1:]]
    if target.exists():
        raise SystemExit("PUBLIC.csv must be a new file")
    key = json.loads((key_dir / "private-key.json").read_text(encoding="utf-8"))["cards"]
    withheld = json.loads((key_dir / "withheld.json").read_text(encoding="utf-8"))
    answers = {who: read_answers(response_dir / (who + ".psv")) for who in READERS}
    for name, cards in [("withheld.json", withheld)] + sorted(answers.items()):
        if set(cards) != set(key):
            raise SystemExit("card numbers differ from the key: " + name)

    rows = []
    for card in sorted(key, key=int):
        for who in READERS:
            offered, level = answers[who][card]
            rows.append(score(who, card, key[card], withheld[card], offered, level))
        if key[card]["prediction"] is not None:
            rows.append(score(AUTO, card, key[card], withheld[card], key[card]["prediction"], None))

    totals = []
    for who in READERS + (AUTO,):
        mine = [r for r in rows if r["responder"] == who]
        fill = [r for r in mine if r["task"] == "fill"]
        groups = [("all fill", fill),
                  ("blanks of 2", [r for r in fill if r["target_words"] == 2]),
                  ("blanks of 4 or more", [r for r in fill if r["target_words"] >= 4]),
                  ("two-word link cards", [r for r in fill if r["condition"].startswith("link")])]
        groups += [("condition: " + c, [r for r in fill if r["condition"] == c])
                   for c in sorted({r["condition"] for r in fill})]
        groups += [("confidence: " + c, [r for r in fill if r["confidence"] == c]) for c in LEVELS]
        groups.append(("all continue", [r for r in mine if r["task"] == "continue"]))
        totals += [total(v, who, name) for name, v in groups if v]
        if who != AUTO:
            totals.append(moved(who, answers[who], key, withheld))

    table = [["" if r[f] is None else str(r[f]) for f in FIELDS] for r in rows + totals]
    if not all(cell.isascii() for line in table for cell in line):
        raise SystemExit("stopped: the output would contain original-script text")
    with open(target, "x", encoding="ascii", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(FIELDS)
        w.writerows(table)

    def show(x):
        return "-" if x is None else x

    print("responder | group | cards | criterion met | words in place / target | anywhere")
    for r in totals:
        print("%s | %s | %s | %s | %s / %s | %s" % (
            r["responder"], r["group"], r["cards"], show(r["criterion_met"]),
            show(r["exact_in_place"]), r["target_words"], show(r["exact_anywhere"])))


if __name__ == "__main__":
    main()
