"""Exploratory run of alternatives.md on one guided sector division.

Usage: python3 -B test.py RAW OUT

RAW/forms.tsv     rows of work, paragraph, then written tokens (BB00381: 5, 8, 9, 10)
initial.tsv       beside this script: index, conjunction, article, note
placements.json   in ../alignments/results: outer_end boundaries and caution flags

OUT/summary.json  indices, counts and proportions only, no source text
OUT/private.tsv   written words for local reading

Existing output is never overwritten. Offline, standard library only.
"""

import hashlib
import json
import os
import sys
import unicodedata

WORK = "BB00381"
LINE = "5"
FIRST_RING = "8"
PAIR = ("9", "10")
# Column of each ring in the placements.json "transcription" and
# "guided_caution" lists: invocation, names, verse.
COLUMN = {"8": 0, "9": 1, "10": 2}

SECTORS = 19
RUN_NEEDED = 8
PAIRS_ALLOWED = 18  # of 361, counting the drawing's own pair

ALIF = "ا"
YA = "ي"
WAW = "و"
FA = "ف"
ARTICLE = "ال"
CONJUNCTIONS = (WAW, FA)
DASHES = ("-", "–", "—")
# Comparison only. Written forms are never altered.
FOLD = {
    "أ": ALIF,  # alif with hamza above
    "إ": ALIF,  # alif with hamza below
    "آ": ALIF,  # alif with madda
    "ى": YA,    # alif maqsura
}


def need(condition, message):
    """Stop with a message. Messages give positions, never source text."""
    if not condition:
        sys.exit("stopped: " + message)


# ---------------------------------------------------------------- letters

def bare(text):
    """Letters only: drops vowel marks, shadda and tatweel."""
    return "".join(c for c in text if unicodedata.category(c) == "Lo")


def fold(letter):
    return FOLD.get(letter, letter)


def ring_letter(token, where):
    letters = bare(token)
    need(len(letters) == 1, where + " is not a single letter")
    return fold(letters)


# ------------------------------------------------------------------- rule

def read_units(words, parse, start, end):
    """Joined units in tokens start..end (1-based, inclusive).

    Each unit is (first token, main token, initial). The two token numbers
    differ only when a detached conjunction is joined to the next word.
    """
    units = []
    i = start
    while i <= end:
        first = i
        conjunction, article = parse[i - 1]
        letters = bare(words[i - 1])
        if letters in CONJUNCTIONS:
            need(conjunction == letters and article == 0,
                 "token %d is a detached conjunction; mark it so, article 0" % i)
            i += 1
            need(i <= end, "token %d is a conjunction ending a sector" % first)
            conjunction, article = parse[i - 1]
            letters = bare(words[i - 1])
            need(conjunction == "-",
                 "token %d follows a detached conjunction; mark a dash" % i)
        elif conjunction != "-":
            need(letters[:1] == conjunction,
                 "token %d does not begin with its marked conjunction" % i)
            letters = letters[1:]
        if article:
            need(letters[:2] == ARTICLE,
                 "token %d has no written article where one is marked" % i)
            letters = letters[2:]
        need(letters, "token %d has no letter left" % i)
        units.append((first, i, fold(letters[0])))
        i += 1
    return units


def align(sectors, ring, turn, gaps):
    """After a turn of r, sector k receives the letter r places later.

    A letter marked as a gap stays a gap wherever it is turned.
    Returns the first match in each sector, and any later matches.
    """
    selected, others = [], []
    size = len(sectors)
    for k in range(size):
        j = (k + turn) % size
        hits = []
        if not gaps[j]:
            hits = [main for _, main, initial in sectors[k] if initial == ring[j]]
        selected.append(hits[0] if hits else None)
        others.append(hits[1:])
    return selected, others


def longest_run(selected):
    """(first sector, length) of the longest filled run; the earlier on a tie."""
    best = (None, 0)
    start = 0
    for k, item in enumerate(list(selected) + [None]):
        if item is None:
            if k - start > best[1]:
                best = (start + 1, k - start)
            start = k + 1
    return best


def filled(selected):
    return sum(item is not None for item in selected)


# --------------------------------------------------------------- examples

def check_examples():
    # The invented example printed in alternatives.md.
    words = "الكتاب على الطاولة في البيت نور والقمر طالع".split()
    parse = [("-", 1), ("-", 0), ("-", 1),
             ("-", 0), ("-", 1), ("-", 0),
             (WAW, 1), ("-", 0)]
    sectors = [read_units(words, parse, a, b) for a, b in ((1, 3), (4, 6), (7, 8))]
    initials = [[u[2] for u in s] for s in sectors]
    need(initials == [["ك", "ع", "ط"], ["ف", "ب", "ن"], ["ق", "ط"]],
         "example initials differ")
    ring = [ring_letter(t, "example ring") for t in "ك ن ق".split()]
    results = [align(sectors, ring, r, [False] * 3)[0] for r in range(3)]
    need(results[0] == [1, 6, 7], "example selection differs")
    need([filled(s) for s in results] == [3, 0, 0], "example counts differ")
    need(longest_run(results[0]) == (1, 3), "example run differs")

    # A second invented case for features the first one lacks: a detached
    # conjunction, hamza folding, tatweel, a second match and a gap letter.
    words = "قلم و أمل هدى هلال".split()
    parse = [("-", 0), (WAW, 0), ("-", 0), ("-", 0), ("-", 0)]
    sectors = [read_units(words, parse, 1, 3), read_units(words, parse, 4, 5)]
    need(sectors[0] == [(1, 1, "ق"), (2, 3, ALIF)], "second example units differ")
    ring = [ring_letter(t, "example ring") for t in (ALIF, "هـ")]
    need(align(sectors, ring, 0, [False, False]) == ([3, 4], [[], [5]]),
         "second example selection differs")
    need(filled(align(sectors, ring, 1, [False, False])[0]) == 0,
         "second example turn differs")
    need(align(sectors, ring, 0, [False, True])[0] == [3, None],
         "second example gap differs")
    need(longest_run([None, 1, None, 2]) == (2, 1), "run tie differs")
    need(longest_run([None, None]) == (None, 0), "empty run differs")


# ------------------------------------------------------------------ input

def read_rows(path):
    need(os.path.isfile(path), "missing " + os.path.basename(path))
    with open(path, encoding="utf-8-sig") as handle:
        return [line.rstrip("\n").split("\t") for line in handle if line.strip()]


def paragraph(rows, number):
    found = [row[2:] for row in rows if row[:2] == [WORK, number]]
    need(len(found) == 1, "paragraph %s: %d rows, expected 1" % (number, len(found)))
    need(found[0] and all(found[0]), "paragraph %s has an empty field" % number)
    return found[0]


def read_parse(path, size):
    rows = read_rows(path)
    need(rows and rows[0] == ["index", "conjunction", "article", "note"],
         "initial.tsv header must be index, conjunction, article, note")
    rows = rows[1:]
    need(len(rows) == size, "initial.tsv has %d rows, expected %d" % (len(rows), size))
    parse = []
    for i, row in enumerate(rows, 1):
        need(len(row) in (3, 4), "initial.tsv row %d needs four fields" % i)
        need(row[0] == str(i), "initial.tsv row %d is out of order" % i)
        conjunction = "-" if row[1] in DASHES else row[1]
        # The blind parse used the transliterated labels documented in parse.md.
        conjunction = {"waw": WAW, "fa": FA}.get(conjunction, conjunction)
        need(conjunction in ("-",) + CONJUNCTIONS, "row %d: bad conjunction" % i)
        need(row[2] in ("0", "1"), "row %d: article must be 0 or 1" % i)
        parse.append((conjunction, int(row[2])))
    return parse


def read_sectors(places, words, parse):
    """Divide by outer_end. The other saved counts are only cross-checks."""
    need([p["sector"] for p in places] == list(range(1, SECTORS + 1)),
         "sectors are not 1 to 19")
    need(places[-1]["outer_end"] == len(words), "last boundary is not the last word")
    sectors, bounds = [], []
    start = 1
    for p in places:
        end = p["outer_end"]
        need(end >= start, "sector %d is empty" % p["sector"])
        units = read_units(words, parse, start, end)
        letters = sum(len(bare(w)) for w in words[start - 1:end])
        need((end - start + 1, len(units), letters)
             == (p["outer_words"], p["outer_joined"], p["letters"]),
             "sector %d differs from its saved counts" % p["sector"])
        sectors.append(units)
        bounds.append((start, end))
        start = end + 1
    return sectors, bounds


def read_ring(rows, number, places):
    tokens = paragraph(rows, number)
    need(len(tokens) > SECTORS and all(len(bare(t)) > 1 for t in tokens[SECTORS:]),
         "paragraph %s: joined words should start at token 20" % number)
    ring = [ring_letter(t, "paragraph %s token %d" % (number, i))
            for i, t in enumerate(tokens[:SECTORS], 1)]
    column = COLUMN[number]
    need(ring == [p["transcription"][column] for p in places],
         "paragraph %s differs from placements.json" % number)
    return tokens[:SECTORS], ring, [p["guided_caution"][column] for p in places]


def parse_review(words, parse):
    """Tokens a reader may wish to recheck. Not used in any count."""
    no_conjunction, no_article = [], []
    for i, (word, (conjunction, article)) in enumerate(zip(words, parse), 1):
        letters = bare(word)
        if conjunction == "-" and letters[:1] in CONJUNCTIONS:
            no_conjunction.append(i)
        rest = letters if conjunction == "-" else letters[1:]
        if not article and rest[:2] == ARTICLE:
            no_article.append(i)
    return {"begins_with_conjunction_letter_marked_dash": no_conjunction,
            "begins_with_article_letters_marked_0": no_article}


# ---------------------------------------------------------------- scoring

def share(as_good, total):
    return {"as_good_including_drawing": as_good, "of": total,
            "proportion": round(as_good / total, 4)}


def score(sectors, rings, gaps):
    result = {"rings": {}}
    counts = {}
    for number in (FIRST_RING,) + PAIR:
        turns = []
        for turn in range(SECTORS):
            selected, others = align(sectors, rings[number], turn, gaps[number])
            start, length = longest_run(selected)
            turns.append({"turn": turn, "filled": filled(selected),
                          "run_start": start, "run_length": length,
                          "selected": selected, "later_matches": others})
        counts[number] = [t["filled"] for t in turns]
        as_good = sum(c >= counts[number][0] for c in counts[number])
        result["rings"][number] = {
            "filled_by_turn": counts[number],
            "at_drawing": share(as_good, SECTORS),
            "alone_in_first_place": as_good == 1,
            "run_reaches_eight": turns[0]["run_length"] >= RUN_NEEDED,
            "turns": turns,
        }
    a, b = (counts[number] for number in PAIR)
    sums = [[x + y for y in b] for x in a]
    as_good = sum(v >= sums[0][0] for row in sums for v in row)
    result["pair_9_10"] = {
        "rows": "turn of 9", "columns": "turn of 10", "sums": sums,
        "at_drawing": share(as_good, SECTORS * SECTORS),
        "within_18_pairs": as_good <= PAIRS_ALLOWED,
    }
    first = result["rings"][FIRST_RING]
    result["plan_failures"] = {
        "alignment": not (first["alone_in_first_place"] and as_good <= PAIRS_ALLOWED),
        "production": not first["run_reaches_eight"],
    }
    return result


# ----------------------------------------------------------------- output

def written(words, unit):
    return " ".join(words[unit[0] - 1:unit[1]])


def private_rows(words, sectors, ring_tokens, gaps, main):
    """One row per ring and sector at the drawing's own alignment."""
    rows = [["ring", "sector", "ring_letter", "insecure", "sector_words",
             "initials", "selected_index", "selected_word",
             "later_indices", "later_words"]]
    for number in (FIRST_RING,) + PAIR:
        drawing = main["rings"][number]["turns"][0]
        for k, units in enumerate(sectors):
            by_index = {u[1]: written(words, u) for u in units}
            chosen = drawing["selected"][k]
            later = drawing["later_matches"][k]
            rows.append([
                number, str(k + 1), ring_tokens[number][k],
                "yes" if gaps[number][k] else "no",
                " | ".join(written(words, u) for u in units),
                " | ".join(u[2] for u in units),
                "-" if chosen is None else str(chosen),
                "-" if chosen is None else by_index[chosen],
                " | ".join(str(i) for i in later) or "-",
                " | ".join(by_index[i] for i in later) or "-",
            ])
    return rows


def digest(path):
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def main():
    need(len(sys.argv) == 3, "usage: python3 -B test.py RAW OUT")
    raw, out = sys.argv[1:]
    check_examples()
    print("invented examples reproduced")

    here = os.path.dirname(os.path.abspath(__file__))
    paths = {
        "forms.tsv": os.path.join(raw, "forms.tsv"),
        "initial.tsv": os.path.join(here, "initial.tsv"),
        "placements.json": os.path.join(here, "..", "alignments", "results", "placements.json"),
        "test.py": os.path.abspath(__file__),
    }
    for name, path in paths.items():
        need(os.path.isfile(path), "missing " + name)
    summary_path = os.path.join(out, "summary.json")
    private_path = os.path.join(out, "private.tsv")
    for path in (summary_path, private_path):
        need(not os.path.exists(path), os.path.basename(path) + " already exists in OUT")

    with open(paths["forms.tsv"], encoding="utf-8") as handle:
        forms = [row.rstrip("\n").split("\t") for row in handle if row.startswith(WORK+"\t")]
    with open(paths["placements.json"], encoding="utf-8") as handle:
        places = json.load(handle)["sectors"]
    words = paragraph(forms, LINE)
    parse = read_parse(paths["initial.tsv"], len(words))
    sectors, bounds = read_sectors(places, words, parse)

    ring_tokens, rings, insecure = {}, {}, {}
    for number in (FIRST_RING,) + PAIR:
        ring_tokens[number], rings[number], insecure[number] = read_ring(
            forms, number, places)
    none = {number: [False] * SECTORS for number in rings}

    all_letters = score(sectors, rings, none)
    without_insecure = score(sectors, rings, insecure)

    summary = {
        "status": "exploratory; one guided sector division; no independent image readers",
        "conventions": {
            "index": "1-based token of paragraph 5; a joined unit uses its main word",
            "turn": "0 is the drawing; after turn r sector k receives letter k+r",
            "selected": "first match in sectors 1 to 19; null is a gap",
        },
        "sha256": {name: digest(path) for name, path in paths.items()},
        "totals": {
            "tokens": len(words),
            "units": sum(len(s) for s in sectors),
            "conjunctions_marked": sum(c != "-" for c, _ in parse),
            "articles_marked": sum(a for _, a in parse),
        },
        "sectors": [{"sector": k, "first": a, "last": b, "units": len(units)}
                    for k, ((a, b), units) in enumerate(zip(bounds, sectors), 1)],
        "insecure_sectors": {number: [k for k, flag in enumerate(flags, 1) if flag]
                             for number, flags in insecure.items()},
        "parse_review": parse_review(words, parse),
        "all_letters": all_letters,
        "insecure_as_gaps": without_insecure,
        "insecure_letters_change_plan_failures":
            all_letters["plan_failures"] != without_insecure["plan_failures"],
        "not_run": [
            "second sector division",
            "Cambridge names check",
            "Throne Verse check",
            "reader packet and reading stage",
        ],
    }
    text = json.dumps(summary, ensure_ascii=False, indent=1, sort_keys=True) + "\n"
    need(text.isascii(), "summary would contain source text")
    rows = private_rows(words, sectors, ring_tokens, insecure, all_letters)

    os.makedirs(out, exist_ok=True)
    with open(private_path, "x", encoding="utf-8", newline="\n") as handle:
        handle.writelines("\t".join(row) + "\n" for row in rows)
    with open(summary_path, "x", encoding="ascii", newline="\n") as handle:
        handle.write(text)
    print("wrote summary.json and private.tsv (keep private.tsv local)")


if __name__ == "__main__":
    main()
