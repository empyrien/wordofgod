#!/usr/bin/env python3
"""Can agreement alone rejoin two halves, and what is left to read without it?

Usage: python3 -B study.py RAW OUT
Reads RAW/records.csv and RAW/forms.tsv. OUT must be new or empty.
The rules and the meaning of every result are fixed in design.md.
"""
import csv
import hashlib
import json
import math
import sys
import unicodedata
from collections import Counter, namedtuple
from functools import lru_cache
from itertools import combinations, groupby
from pathlib import Path
from statistics import median

SEED = "agreement-and-thought-2026-12-24"
AUDIT_SPLIT, RESERVED_SPLIT = 0, 4      # the test uses splits 1, 2 and 3
# Bahá'u'lláh's works cited by number in this folder. Add others only before
# the first run.
EXCLUDED = "BH00018 BH00603 BH00843 BH03676 BH04088 BH08342".split()

BEFORE = (5, 12)                        # fewest and most words in an opening
AFTER = (6, 10)                         # fewest and most words in a second half
NEAR = 3                                # the pronoun is this close to the cut
LATER = 12                              # width of the later comparison window
RUN, SEAM = 8, 5                        # shared runs that disqualify a clause
CLAUSES_PER_WORK = 60                   # considered when pairing within a work

LEVEL = 0.05
AUDIT_SIZE, AUDIT_NEEDED = 40, 36
FORCED_FEWEST, FORCED_RIGHT = 30, 0.8
MISMATCH_LIMIT = 0.01
SHORTCUT_LEVEL = LEVEL / 4              # two shortcuts, two kinds of card
PACKET = {"thought": (40, 48), "neither": (40, 48), "form": (12, 12)}
HIDDEN = "▢"

FIRST_NOTE = f"""Each card is the start of a passage in its original letters. {HIDDEN} stands for a
removed word or part of a word. Take each card on its own and look nothing up.
For every card write:

1. A literal reading, leaving each {HIDDEN} blank.
2. One sentence saying what you expect to be said next, or nothing.
3. The source or the next words, if you recognize the passage.

Save all your answers before asking for the second sheet.
"""

SECOND_NOTE = """Give this sheet out only after the answers to the first sheet are saved.

Card numbers match the first sheet. One piece comes next in the source. The
other comes from elsewhere in the same work. Write X or Y for the one that
comes next. Choose even if unsure. Then quote the words that decided it, or
write guess.
"""

AUDIT_NOTE = f"""Answer yes, no or unclear for each entry. Unclear counts as no. Each list needs
{AUDIT_NEEDED} yes answers out of {AUDIT_SIZE}. Otherwise the study stops.
"""


# --- Spelling --------------------------------------------------------------

LETTERS = frozenset("ءابةتثجحخدذرزسشصضطظعغفقكلمنهويپچژگ")
PERSIAN_LETTERS = frozenset("پچژگ")
WEAK = frozenset("اويء")
MADDA = chr(0x0653)
# Code points, because several of these letters look alike in print.
VARIANTS = {
    0x0671: 0x0627,                                 # alif wasla to alif
    0x0649: 0x064A, 0x06CC: 0x064A,                 # other forms of yeh
    0x06A9: 0x0643,                                 # Persian kaf
    0x06D5: 0x0647, 0x06C1: 0x0647, 0x06BE: 0x0647,  # other forms of heh
    0x06C3: 0x0629,                                 # teh marbuta
}


@lru_cache(maxsize=None)
def fold(char):
    """The plain letter behind a written character, or nothing for a mark."""
    plain = unicodedata.normalize("NFKD", char).translate(VARIANTS)
    return "".join(letter for letter in plain if letter in LETTERS)


@lru_cache(maxsize=None)
def search_form(word):
    return "".join(map(fold, word))


def listed(text):
    return frozenset(search_form(word) for word in text.split())


MASCULINE = listed("به له منه عنه فيه عليه اليه عنده لديه معه")
FEMININE = listed("بها لها منها عنها فيها عليها اليها عندها لديها معها")
RELATIVE = {search_form("الذي"): "m", search_form("التي"): "f"}
JOINS = {search_form("لكن"): "but", search_form("ولكن"): "but",
         search_form("بل"): "rather", search_form("لان"): "because"}
GENDERED = {**dict.fromkeys(MASCULINE | listed("هو هذا ذلك الذي"), "m"),
            **dict.fromkeys(FEMININE | listed("هي هذه تلك التي"), "f")}
FIXED = {**GENDERED, search_form("انا"): "1s", search_form("نحن"): "1p"}
# ending, shortest word it applies to, what it marks. The first match counts.
ENDINGS = (("ها", 4, "f"), ("هما", 3, "p"), ("هم", 2, "p"), ("كم", 3, "2p"),
           ("تم", 4, "2p"), ("وا", 3, "p"), ("ون", 5, "p"), ("ين", 5, "p"),
           ("نا", 3, "1p"), ("ني", 3, "1s"), ("ة", 2, "f"), ("ت", 4, "f"),
           ("ه", 3, "m"), ("ك", 3, "2s"))
CENSORED_ENDINGS = (("ها", 4), ("ه", 3), ("ة", 2), ("ت", 4))
FUNCTION = MASCULINE | FEMININE | listed(
    "و ف من عن في علي الي ما لا لم لن ان انه انها اني انا انك انكم انهم انت "
    "انتم هو هي هم نحن هذا هذه ذلك تلك كل قد لقد ثم او ام بل لكن لان الا اذا "
    "اذ لو كما بما مما كان كانت كانوا يكون تكون الذي التي الذين يا ايها قل حين "
    "بعد قبل عند مع بين حتي ليس غير هل اي")
NAMES = listed(
    "الله لله اللهم الهي الهنا اله الاله الرحمن الرحيم العزيز الحكيم العليم "
    "الخبير الغفور الكريم القدير المقتدر القيوم المهيمن البهاء ادم نوح ابراهيم "
    "الخليل موسي الكليم هارون فرعون عيسي المسيح مريم محمد فاطمة الحسين يوسف "
    "يعقوب داود سليمان يحيي")
VOCATIVE = listed("يا ايها")
PERSIAN = listed("كه را از است در")
PETITION = listed("اسألك اسئلك")

ARTICLES = ("وال", "فال", "بال", "كال", "لل", "ال")
TAILS = ("هما", "ها", "هم", "كم", "نا", "ون", "ين", "ات", "وا", "ة", "ه", "ك",
         "ت")


@lru_cache(maxsize=None)
def is_function(form):
    return form in FUNCTION or (form[0] in "وف" and form[1:] in FUNCTION)


@lru_cache(maxsize=None)
def is_name(form):
    """A listed name, with up to two attached particles before it."""
    return any(form[k:] in NAMES for k in range(3)
               if all(letter in "وفبلك" for letter in form[:k]))


def pronoun(word, form):
    """Gender of a preposition with a third-person singular pronoun."""
    if form in MASCULINE:
        return "m"
    if form in FEMININE and MADDA not in unicodedata.normalize("NFD", word):
        return "f"                      # a madda would suggest Bahá
    return ""


@lru_cache(maxsize=None)
def agreement(form):
    """Person, number or gender shown by the spelling. Rough by design."""
    if form in FIXED:
        return FIXED[form]
    return next((mark for ending, least, mark in ENDINGS
                 if len(form) >= least and form.endswith(ending)), "")


def marks(forms):
    return {agreement(form) for form in forms if not is_name(form)} - {""}


# --- Shared roots ----------------------------------------------------------

@lru_cache(maxsize=None)
def skeleton(form):
    for article in ARTICLES:
        if form.startswith(article) and len(form) - len(article) >= 2:
            form = form[len(article):]
            break
    for tail_ in TAILS:
        if form.endswith(tail_) and len(form) - len(tail_) >= 3:
            form = form[:-len(tail_)]
            break
    return "".join(letter for letter in form if letter not in WEAK)


def common(x, y):
    """Most letters that x and y share in the same order."""
    row = [0] * (len(y) + 1)
    for letter in x:
        corner = 0
        for j, other in enumerate(y, 1):
            above = row[j]
            row[j] = corner + 1 if letter == other else max(above, row[j - 1])
            corner = above
    return row[-1]


@lru_cache(maxsize=None)
def related(x, y):
    """Three strong letters in order, or a two-letter root closing the word."""
    short, long = sorted((x, y), key=len)
    if len(short) < 2:
        return False
    if len(short) == 2:
        return long.endswith(short)
    return common(short, long) >= 3


def content(forms):
    return {skeleton(form) for form in forms
            if not is_function(form) and not is_name(form)}


# --- Clauses ---------------------------------------------------------------

# kind is m or f after a relative, and but, rather or because after a join.
# start and stop count kept words. places are word numbers in the source.
Clause = namedtuple("Clause", "pin split seam kind paragraph start stop places "
                              "before before_forms word after after_forms "
                              "cue distance later")


def find_clauses(pin, split, paragraphs):
    """Every usable cut, and the number of paragraphs set aside as Persian."""
    clauses, persian = [], 0
    for number, written in paragraphs:
        kept = [(place, word, search_form(word))
                for place, word in enumerate(written, 1) if search_form(word)]
        places = [place for place, _, _ in kept]
        words = tuple(sys.intern(word) for _, word, _ in kept)
        forms = tuple(form for _, _, form in kept)
        if any(form in PERSIAN or not PERSIAN_LETTERS.isdisjoint(form)
               for form in forms):
            persian += 1
            continue
        seams = [i for i, form in enumerate(forms)
                 if form in RELATIVE or form in JOINS]
        for i, limit in zip(seams, seams[1:] + [len(forms)]):
            start = max(0, i - BEFORE[1])
            stop = min(i + 1 + AFTER[1], limit)
            if i - start < BEFORE[0] or stop - i - 1 < AFTER[0]:
                continue
            relative = forms[i] in RELATIVE
            if relative and is_function(forms[i - 1]):
                continue                # no noun before the relative
            cue, distance, later = "", "", ""
            if relative:
                for step in range(1, NEAR + 1):
                    cue = pronoun(words[i + step], forms[i + step])
                    if cue:
                        distance = step
                        break
                far = i + 1 + AFTER[1]
                later = next(filter(None, map(
                    pronoun, words[far:far + LATER], forms[far:far + LATER])),
                    "")
            clauses.append(Clause(
                pin, split, "relative" if relative else "join",
                RELATIVE[forms[i]] if relative else JOINS[forms[i]],
                number, start, stop,
                (places[start], places[i], places[stop - 1]),
                words[start:i], forms[start:i], words[i],
                words[i + 1:stop], forms[i + 1:stop], cue, distance, later))
    return clauses, persian


def where(clause):
    return clause.pin, clause.paragraph, clause.places[1]


def overlap(a, b):
    return (a.paragraph == b.paragraph
            and a.start < b.stop and b.start < a.stop)


# --- Fixed draws -----------------------------------------------------------

def draw(*parts):
    text = "|".join(map(str, (SEED,) + parts))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def coin(*parts):
    return int(draw(*parts), 16) % 2 == 0


def ranked(clauses):
    return sorted(clauses, key=lambda c: draw("clause", *where(c)))


# --- Wording shared with another work --------------------------------------

BITS = 24                               # room for every word in the corpus
LONG_MASK = (1 << BITS * RUN) - 1
SHORT_MASK = (1 << BITS * SEAM) - 1
MANY = "*"
VOCABULARY = {}


def number_of(form):
    return VOCABULARY.setdefault(form, len(VOCABULARY) + 1)


def pack(numbers):
    key = 0
    for number in numbers:
        key = key << BITS | number
    return key


def keys(clause):
    """Every run of eight words, and the five words around the cut."""
    forms = (clause.before_forms + (search_form(clause.word),)
             + clause.after_forms)
    numbers = [number_of(form) for form in forms]
    cut = len(clause.before)
    return ({pack(numbers[i:i + RUN]) for i in range(len(numbers) - RUN + 1)},
            pack(numbers[cut - 2:cut + 3]))


def note(table, key, family):
    if table[key] is None:
        table[key] = family
    elif table[key] != family:
        table[key] = MANY


def scan(paragraphs, family, runs, seams):
    """Record which listed runs this work contains. Return its word count."""
    total = 0
    for _, written in paragraphs:
        total += sum(1 for word in written if word)
        key = 0
        numbers = (number_of(form) for form in map(search_form, written)
                   if form)
        for n, number in enumerate(numbers, 1):
            key = (key << BITS | number) & LONG_MASK
            if n >= SEAM and key & SHORT_MASK in seams:
                note(seams, key & SHORT_MASK, family)
            if n >= RUN and key in runs:
                note(runs, key, family)
    return total


def shared(clause, runs, seams):
    long_keys, short_key = keys(clause)
    return seams[short_key] == MANY or any(runs[key] == MANY
                                           for key in long_keys)


# --- Pairs of clauses ------------------------------------------------------

def neighbours(relatives):
    """One pair of successive relative clauses, whatever their gender."""
    pairs, i = [], 0
    while i + 1 < len(relatives):
        if overlap(relatives[i], relatives[i + 1]):
            i += 1
        else:
            pairs.append((relatives[i], relatives[i + 1]))
            i += 2
    return min(pairs, key=lambda pair: draw("natural", *where(pair[0])),
               default=None)


def opposite(relatives):
    """One masculine and one feminine clause, each with a nearby pronoun."""
    cued = ranked(c for c in relatives if c.cue)[:CLAUSES_PER_WORK]
    return next(((a, b) for a in cued if a.kind == "m"
                 for b in cued if b.kind == "f" and not overlap(a, b)), None)


def sizes(a, b):
    return (min(len(a.before), len(b.before)), min(len(a.after), len(b.after)))


STAGES = ("no two clauses of one kind", "overt agreement always differs",
          "a root or the wording is always shared", "usable")


def tied(clauses, card):
    """The first pair that agreement, roots and length cannot rejoin.

    Also says how far the closest pair got, as a position in STAGES.
    """
    reached = 0
    for a, b in combinations(ranked(clauses)[:CLAUSES_PER_WORK], 2):
        if a.kind != b.kind or overlap(a, b):
            continue
        before, after = sizes(a, b)
        halves = a.after_forms[:after], b.after_forms[:after]
        if marks(halves[0]) != marks(halves[1]):
            reached = max(reached, 1)
            continue
        reached = 2
        openings = a.before_forms[-before:], b.before_forms[-before:]
        left, right = content(sum(openings, ())), content(sum(halves, ()))
        if any(related(x, y) for x in left for y in right):
            continue
        if any(show(a, side, card, size) == show(b, side, card, size)
               for side, size in (("opening", before), ("half", after))):
            continue
        return 3, (a, b)
    return reached, None


def verdict(a, b, field="cue"):
    """Above zero if agreement favors the source over the exchanged halves."""
    def fit(opening, half):
        gender = getattr(half, field)
        return 0 if not gender else 1 if gender == opening.kind else -1
    return fit(a, a) + fit(b, b) - fit(a, b) - fit(b, a)


def candidates(relatives):
    """In one work, how many halves does agreement leave for one opening?"""
    read = [c for c in ranked(relatives) if c.cue == c.kind]
    if len(relatives) < 4 or not read:
        return None
    return len(relatives), sum(c.cue in ("", read[0].kind) for c in relatives)


# --- Counting --------------------------------------------------------------

def tail(k, n):
    """Chance of k or more heads in n fair tosses."""
    return sum(math.comb(n, i) for i in range(k, n + 1)) / 2 ** n


@lru_cache(maxsize=None)
def needed(n):
    return next((k for k in range(n + 1) if tail(k, n) <= LEVEL), None)


def tally(scores):
    scores = list(scores)
    right = sum(score > 0 for score in scores)
    wrong = sum(score < 0 for score in scores)
    return {"units": len(scores), "right": right, "wrong": wrong,
            "silent": len(scores) - right - wrong,
            "p": round(tail(right, right + wrong), 6)}


def power(units, accuracy):
    """Chance of passing if each card is answered correctly this often."""
    right, wrong = accuracy ** 2, (1 - accuracy) ** 2
    decided, share = right + wrong, right / (right + wrong)
    total = 0.0
    for n in range(units + 1):
        if needed(n) is not None:
            win = sum(math.comb(n, i) * share ** i * (1 - share) ** (n - i)
                      for i in range(needed(n), n + 1))
            total += (math.comb(units, n) * decided ** n
                      * (1 - decided) ** (units - n) * win)
    return round(total, 3)


# --- Cards -----------------------------------------------------------------

def censor(word, form):
    """Hide a gendered word, or the part of a word that can show gender."""
    if form in GENDERED:
        return HIDDEN
    parts = []
    for char in word:
        plain = fold(char)
        if plain:
            parts.append([char, plain])
        elif parts:
            parts[-1][0] += char
    if any(len(plain) != 1 for _, plain in parts):
        return HIDDEN                   # joined characters cannot be divided
    shown = [text for text, _ in parts]
    for ending, least in CENSORED_ENDINGS:
        if len(form) >= least and form.endswith(ending):
            shown[-len(ending):] = [HIDDEN]
            break
    if form[0] in "يت" and len(form) >= 4:
        shown[0] = HIDDEN
    return "".join(shown)


def show(clause, side, card, size):
    """Text for a card. Only form cards leave gender visible."""
    if side == "opening":
        words, forms = clause.before[-size:], clause.before_forms[-size:]
    else:
        words, forms = clause.after[:size], clause.after_forms[:size]
    shown = []
    for n, (word, form) in enumerate(zip(words, forms)):
        if is_name(form) or (n and forms[n - 1] in VOCATIVE):
            shown.append(HIDDEN)
        else:
            shown.append(word if card == "form" else censor(word, form))
    if side == "opening":
        if clause.seam == "relative":
            shown[-2:] = [HIDDEN, HIDDEN]
        shown.append(HIDDEN if card == "neither" else clause.word)
    return " ".join(shown)


def shortcuts(card, pairs):
    """Would counting blanks or repeating small words rejoin the halves?"""
    blanks, small = [], []
    for a, b in pairs:
        before, after = sizes(a, b)
        openings = [show(c, "opening", card, before).count(HIDDEN)
                    for c in (a, b)]
        halves = [show(c, "half", card, after).count(HIDDEN) for c in (a, b)]
        blanks.append((openings[0] - openings[1]) * (halves[0] - halves[1]))
        oa, ob, ha, hb = (
            {form for form in forms
             if is_function(form) and form not in GENDERED}
            for forms in (a.before_forms[-before:], b.before_forms[-before:],
                          a.after_forms[:after], b.after_forms[:after]))
        small.append(len(oa & ha) + len(ob & hb) - len(oa & hb) - len(ob & ha))
    results = {}
    for name, scores in (("blanks", blanks), ("small words", small)):
        result = tally(scores)
        n = result["right"] + result["wrong"]
        result["p"] = round(min(1.0, 2 * min(tail(result["right"], n),
                                             tail(result["wrong"], n))), 6)
        results[name] = result
    return results


def assign(available):
    """Give each work to one kind of card, starting with the scarcest kind."""
    chosen, used = {}, set()
    for card in sorted(PACKET, key=lambda c: (len(available[c])
                                              / PACKET[c][0], c)):
        pins = sorted((pin for pin in available[card] if pin not in used),
                      key=lambda pin: draw("packet", card, pin))
        pins = pins[:PACKET[card][1]]
        used.update(pins)
        chosen[card] = {pin: available[card][pin] for pin in pins}
    return chosen


def write_packet(out, chosen):
    """Two decks. Each unit is in both, with a different opening in each."""
    for folder in ("cards", "withheld", "private"):
        (out / folder).mkdir(parents=True)
    units = sorted(((card, pin) for card in chosen for pin in chosen[card]),
                   key=lambda unit: draw("unit", unit[1]))
    names = {pin: f"U{n:03d}" for n, (_, pin) in enumerate(units, 1)}
    key = []
    for deck in (1, 2):
        opening = [f"# Deck {deck}\n\n{FIRST_NOTE}"]
        ending = [f"# Deck {deck}, second sheet\n\n{SECOND_NOTE}"]
        order = sorted(units, key=lambda unit: draw("order", deck, unit[1]))
        for n, (card, pin) in enumerate(order, 1):
            a, b = chosen[card][pin]
            before, after = sizes(a, b)
            own, other = (a, b) if coin("deck", pin) == (deck == 1) else (b, a)
            right, wrong = (show(c, "half", card, after) for c in (own, other))
            correct = "X" if coin("options", deck, pin) else "Y"
            x, y = (right, wrong) if correct == "X" else (wrong, right)
            label = f"{deck}-{n:03d}"
            text = show(own, "opening", card, before)
            opening.append(f"## {label}\n\n{text}\n")
            ending.append(f"## {label}\n\nX: {x}\n\nY: {y}\n")
            key.append({"card": label, "unit": names[pin], "kind": card,
                        "correct": correct, "pin": pin,
                        "paragraph": own.paragraph, "cut_word": own.places[1],
                        "wrong_paragraph": other.paragraph,
                        "wrong_cut_word": other.places[1],
                        "opening_words": before, "half_words": after})
        (out / "cards" / f"deck{deck}.md").write_text(
            "\n".join(opening), encoding="utf-8")
        (out / "withheld" / f"deck{deck}.md").write_text(
            "\n".join(ending), encoding="utf-8")
    write_json(out / "private" / "key.json", key)


def write_audit(path, relatives, joins):
    """Clauses from the audit split, with the cut and the pronoun marked."""
    lines = [f"# Is the parser right?\n\n{AUDIT_NOTE}"]
    for letter, title, clauses in (
            ("R", "Does the word marked *so* refer back to the noun before "
                  "the bracket?", relatives),
            ("J", "Does the bracketed word join a clause before it to a "
                  "clause after it?", joins)):
        lines.append(f"## {letter}. {title}\n")
        for n, c in enumerate(clauses, 1):
            after = [f"*{word}*" if step == c.distance else word
                     for step, word in enumerate(c.after, 1)]
            text = " ".join(c.before + (f"[{c.word}]",) + tuple(after))
            lines.append(f"{letter}{n:02d} {c.pin} ¶{c.paragraph} word "
                         f"{c.places[1]}\n\n{text}\n\nAnswer:\n")
    path.write_text("\n".join(lines), encoding="utf-8")


# --- Files -----------------------------------------------------------------

def read_records(path):
    with open(path, encoding="utf-8-sig", newline="") as handle:
        return {row["pin"]: row for row in csv.DictReader(handle)}


def works(path, wanted):
    """Yield each wanted record with its numbered paragraphs."""
    seen = set()
    with open(path, encoding="utf-8-sig") as handle:
        rows = (line.rstrip("\r\n").split("\t") for line in handle)
        rows = (row for row in rows if len(row) > 2 and any(row[2:]))
        for pin, group in groupby(rows, key=lambda row: row[0]):
            if pin not in wanted:
                continue
            if pin in seen:
                sys.exit(f"{pin} appears in two places in forms.tsv")
            seen.add(pin)
            yield pin, [(int(row[1]), row[2:]) for row in group]


def write_table(path, header, lines):
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header.split())
        writer.writerows(lines)


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8")


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def self_check():
    """Invented sentences about a house and a tree. Stop if a rule misfires."""
    house = "و نظر الرجل القديم الى البيت الذي فيه كتب والده منذ سنين طويلة"
    tree = "و جلس الولد الصغير تحت الشجرة التي عليها طيور تغني منذ الصباح الباكر"
    found, persian = find_clauses(
        "example", 0, [(1, house.split()), (2, tree.split())])
    good = len(found) == 2 and not persian
    if good:
        a, b = found
        swapped = a._replace(cue=b.cue), b._replace(cue=a.cue)
        good = ((a.kind, a.cue, b.kind, b.cue) == ("m", "m", "f", "f")
                and verdict(a, b) > 0 and verdict(*swapped) < 0
                and verdict(a, a._replace(paragraph=3)) == 0)
    good = good and all((
        search_form("بهآء") != search_form("بها"),
        pronoun("بهآ", search_form("بهآ")) == "",
        censor("الشجرة", search_form("الشجرة")) == "الشجر" + HIDDEN,
        censor("يقول", "يقول") == censor("تقول", "تقول"),
        related(skeleton("المشركين"), skeleton("يشركون")),
        not related(skeleton("البيت"), skeleton("الشجرة")),
        needed(24) == 17,
    ))
    if not good:
        sys.exit("The built-in examples failed. Nothing was written.")


# --- The study -------------------------------------------------------------

def main(raw, out):
    if out.exists() and any(out.iterdir()):
        sys.exit("OUT must be new or empty")
    self_check()
    out.mkdir(parents=True, exist_ok=True)
    forms_path = raw / "forms.tsv"
    records = read_records(raw / "records.csv")
    barred = set(EXCLUDED) | {records[pin]["family"] for pin in EXCLUDED
                              if pin in records}
    open_works = {pin: record for pin, record in records.items()
                  if pin == record["family"]
                  and int(record["split"]) != RESERVED_SPLIT}
    studied = {pin for pin, record in open_works.items()
               if record["panel"] == "BH" and record["lang"] == "ar"
               and pin not in barred}

    # First reading: find the clauses. Second: find their wording elsewhere.
    found, persian, runs, seams = {}, {}, {}, {}
    for pin, paragraphs in works(forms_path, studied):
        found[pin], persian[pin] = find_clauses(
            pin, int(records[pin]["split"]), paragraphs)
        for clause in found[pin]:
            long_keys, short_key = keys(clause)
            runs.update(dict.fromkeys(long_keys))
            seams[short_key] = None
    mismatched = []
    for pin, paragraphs in works(forms_path, open_works):
        total = scan(paragraphs, pin, runs, seams)
        if pin in studied and total != int(records[pin]["words"]):
            mismatched.append(pin)

    clause_lines, kept = [], {}
    for pin in sorted(found):
        kept[pin] = []
        for c in found[pin]:
            copied = shared(c, runs, seams)
            if not copied:
                kept[pin].append(c)
            clause_lines.append((pin, c.split, c.seam, c.kind, c.paragraph,
                                 *c.places, c.cue, c.distance, c.later,
                                 int(copied)))

    # Units: at most one of each kind per work, outside the audit split.
    natural, forced, neither, thought = {}, {}, {}, {}
    closeness, left_open, work_lines = Counter(), [], []
    reached = {"neither": Counter(), "thought": Counter()}
    for pin in sorted(kept):
        split = int(records[pin]["split"])
        relatives = [c for c in kept[pin] if c.seam == "relative"]
        joins = [c for c in kept[pin] if c.seam == "join"]
        stages = {}
        if split != AUDIT_SPLIT:
            for table, pair in ((natural, neighbours(relatives)),
                                (forced, opposite(relatives))):
                if pair:
                    table[pin] = pair
            for card, table, clauses in (("neither", neither, relatives),
                                         ("thought", thought, joins)):
                stage, pair = tied(clauses, card)
                stages[card] = STAGES[stage]
                reached[card][STAGES[stage]] += 1
                if pair:
                    table[pin] = pair
            cued = ranked(c for c in relatives if c.cue)
            if cued:
                agrees = "agrees" if cued[0].cue == cued[0].kind else "differs"
                closeness[f"word {cued[0].distance}, {agrees}"] += 1
            counts = candidates(relatives)
            if counts:
                left_open.append(counts)
        work_lines.append((
            pin, split, len(found[pin]), len(kept[pin]), len(relatives),
            sum(1 for c in relatives if c.cue), len(joins), persian[pin],
            int(pin in natural), int(pin in forced),
            stages.get("neither", "audit split"),
            stages.get("thought", "audit split")))

    def petition(pair):
        return all(PETITION & set(c.before_forms) for c in pair)

    form = {
        "opposite_gender": tally(verdict(*p) for p in forced.values()),
        "opposite_gender_both_petitions": tally(
            verdict(*p) for p in forced.values() if petition(p)),
        "opposite_gender_other_prose": tally(
            verdict(*p) for p in forced.values() if not petition(p)),
        "same_units_with_a_later_pronoun": tally(
            verdict(*p, "later") for p in forced.values()),
        "successive_clauses_of_any_gender": tally(
            verdict(*p) for p in natural.values()),
        "first_cued_clause_per_work": dict(sorted(closeness.items())),
        "choosing_among_all_halves_of_a_work": {
            "works_with_four_or_more": len(left_open),
            "median_halves": median(n for n, _ in left_open)
            if left_open else None,
            "median_left_by_agreement": median(m for _, m in left_open)
            if left_open else None,
            "works_with_one_half_left": sum(m == 1 for _, m in left_open)},
    }
    main_test = form["opposite_gender"]
    if main_test["units"] < FORCED_FEWEST:
        finding = "too few works"
    elif main_test["right"] < FORCED_RIGHT * main_test["units"]:
        finding = "agreement not read reliably"
    else:
        finding = "agreement rejoins halves of opposite gender"

    # The audit sheet and the reading packet.
    pool = ranked(c for pin in kept for c in kept[pin]
                  if c.split == AUDIT_SPLIT)
    audit = ([c for c in pool if c.cue][:AUDIT_SIZE],
             [c for c in pool if c.seam == "join"][:AUDIT_SIZE])
    write_audit(out / "audit_sheet.md", *audit)

    available = {"thought": thought, "neither": neither,
                 "form": {pin: pair for pin, pair in forced.items()
                          if verdict(*pair) > 0}}
    chosen = assign(available)
    checks = {card: shortcuts(card, chosen[card].values())
              for card in ("thought", "neither")}
    obstacles = []
    if len(mismatched) > MISMATCH_LIMIT * len(studied):
        obstacles.append("word totals differ from records.csv")
    if min(map(len, audit)) < AUDIT_SIZE:
        obstacles.append("too few clauses to audit the parser")
    if finding != "agreement rejoins halves of opposite gender":
        obstacles.append(f"form test: {finding}")
    for card, (fewest, _) in PACKET.items():
        if len(chosen[card]) < fewest:
            obstacles.append(f"{card} cards: {len(chosen[card])} works, "
                             f"{fewest} needed")
    for card, results in checks.items():
        for name, result in results.items():
            if result["p"] <= SHORTCUT_LEVEL:
                obstacles.append(f"{card} cards: {name} rejoin the halves")
    if not obstacles:
        write_packet(out, chosen)

    write_table(out / "clauses.csv",
                "pin split seam kind paragraph first_word cut_word last_word "
                "cue cue_distance later_cue shared", clause_lines)
    write_table(out / "works.csv",
                "pin split clauses unshared relatives relatives_with_cue joins "
                "persian_paragraphs successive_pair opposite_pair "
                "neither_stage thought_stage", work_lines)
    write_table(out / "pairs.csv",
                "kind pin split paragraph_a cut_a kind_a cue_a paragraph_b "
                "cut_b kind_b cue_b both_petitions agreement later_agreement "
                "chosen_for_cards",
                [(kind, pin, a.split, a.paragraph, a.places[1], a.kind, a.cue,
                  b.paragraph, b.places[1], b.kind, b.cue,
                  int(petition((a, b))),
                  verdict(a, b) if a.seam == "relative" else "",
                  verdict(a, b, "later") if a.seam == "relative" else "",
                  int(card is not None and pin in chosen[card]))
                 for kind, card, table in (
                     ("successive", None, natural),
                     ("opposite", "form", forced),
                     ("neither", "neither", neither),
                     ("thought", "thought", thought))
                 for pin, (a, b) in table.items()])

    outputs = sorted(path for path in out.rglob("*") if path.is_file())
    here = Path(__file__).resolve().parent
    write_json(out / "summary.json", {
        "status": "no packet" if obstacles
                  else "packet written, hold until the audit passes",
        "obstacles": obstacles,
        "form_test": finding,
        "form": form,
        "works": {"studied": len(studied), "with_text": len(found),
                  "word_totals_differ": mismatched,
                  "excluded_by_number": sorted(barred)},
        "clauses": {"found": len(clause_lines),
                    "sharing_words_with_another_work":
                        sum(line[-1] for line in clause_lines)},
        "how_far_works_got": reached,
        "works_available": {card: len(available[card]) for card in PACKET},
        "works_chosen": {card: len(chosen[card]) for card in PACKET},
        "shortcuts": checks,
        "audit_clauses": {"relative": len(audit[0]), "join": len(audit[1])},
        "right_needed_by_units_decided": {n: needed(n) for n in range(5, 49)},
        "power_with_40_units": {str(q): power(40, q)
                                for q in (0.55, 0.6, 0.65, 0.7, 0.75)},
        "input_sha256": {name: sha256(raw / name)
                         for name in ("records.csv", "forms.tsv")},
        "script_sha256": {name: sha256(here / name)
                          for name in ("study.py", "design.md")
                          if (here / name).exists()},
        "output_sha256": {path.relative_to(out).as_posix(): sha256(path)
                          for path in outputs},
    })


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(Path(sys.argv[1]), Path(sys.argv[2]))
