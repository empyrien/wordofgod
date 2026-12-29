#!/usr/bin/env python3
"""Make blind cards for reading undotted words in order. The rules are in final-plan.md.

    python3 -B final.py RAW OUT

RAW holds forms.tsv (pin, paragraph, word, word, ...) and records.csv. OUT must be absent
or empty. Every choice comes from SHA-256 of a fixed seed, so a rerun gives the same files.
All checks finish before anything is written. The console shows counts, never text.
"""
import csv
import hashlib
import io
import json
import sys
import unicodedata
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

SEED = "1357556"                        # the draft's seed
CLASSES = ("undotted", "dotted")        # primary test, secondary test
QUOTA = {"BH": 14, "BB": 10, "AB": 6}   # examples per class
PRIOR = ("BB00432", "BH00002", "BH00012", "BH00031")
SHORTEST, LONGEST = 8, 16               # words in an example
INTERRUPTIONS = 3                       # separate interruptions, at least
AHEAD = 6                               # withheld words
BLANK_LINES = 2                         # known blank lines in RAW
FORMS = ("candidate", "shuffle", "reversal", "run_swap", "prose", "spacing")
VERSIONS = ("next", "next_shuffled", "next_elsewhere")
PAIRED = ("same_words", "other_words", "primary_only", "draft_only", "neither")
LABELS = ("undotted", "dotted", "mixed", "unresolved", "none")
PRIMARY, DRAFT = 2, 3                   # where lettered() puts each label
DESIGN = ("final-plan.md", "final.py", "instructions.txt")

# Primary letter table: the letters old.py permits, extended to their written variants.
UNDOTTED = set("اآأإٱ"              # ا آ أ إ ٱ
               "ءؤئٴ"                    # ء ؤ ئ ٴ
               "حدرسصطع"  # ح د ر س ص ط ع
               "كکگلمو"        # ك ک گ ل م و
               "هھہەۀۂ")       # ه ھ ہ ە ۀ ۂ
YA = set("يیى")                               # ي ی ى, undotted only when last
DOTTED = set("بتثجخذز"    # ب ت ث ج خ ذ ز
             "شضظغفقن"    # ش ض ظ غ ف ق ن
             "پچژةۃ")               # پ چ ژ ة ۃ

# The literal sets of study.py, used only for the sensitivity replay.
DRAFT_UNDOTTED = set("اآأإٱءوؤ"
                     "هھحدرسصطع"
                     "لمكکى")
DRAFT_DOTTED = set("بتثجخذزشضظ"
                   "غفقنيیئة"
                   "پچژگ")

# Variant alef, kaf, ya and heh made alike, only to recognise a repeated string.
FOLD = str.maketrans(
    "آأإٱکیىھہەۀۂۃ",
    "ااااكييهههههة")

# Software check: two artificial sentences, woven so that each interrupts the other.
QA_TEXT = {"undotted": "سار ولد هادئ إلى دار عمه علي وسأل أهله ماء وطعاما".split(),
           "dotted": "زينب بنت شفيق خبزت بخفة خبز تين فنضج فذقت".split()}
QA_RUNS = (2, 1, 1, 2, 3, 1, 1, 3, 2, 1, 2, 1)  # undotted, dotted, undotted, ...
QA_WORDS = (  # word, primary label, draft label
    ("گل", "undotted", "mixed"),                    # gaf
    ("سائل", "undotted", "mixed"),        # hamza seat
    ("سایٔل", "undotted", "mixed"),  # the seat as ya and a hamza mark
    ("علي", "undotted", "mixed"),              # final ya
    ("علی", "undotted", "mixed"),              # final Persian ya
    ("على", "undotted", "undotted"),           # final alef maqsura
    ("سيد", "mixed", "mixed"),                 # ya inside a word
    ("في", "mixed", "dotted"),                      # dotted letter, then final ya
    ("بيت", "dotted", "dotted"),
    ("رحمة", "mixed", "mixed"),           # ta marbuta
    ("19", "none", "none"))


def stop(why):
    raise SystemExit("Stopped. Nothing was written: " + why)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def digest(*parts):
    """SHA-256 of seed|part|part|... as a number."""
    return int(sha("|".join(map(str, (SEED,) + parts)).encode("utf-8")), 16)


# Letters and words (plan, section 1)

def letters(word):
    """Letters of a written word. Marks, tatweel and joiners go; ya under a hamza is a seat."""
    out = []
    for ch in unicodedata.normalize("NFKC", word):
        kind = unicodedata.category(ch)
        if ch in "ٕٔ" and out and out[-1] in YA:
            out[-1] = "ئ"
        elif kind[0] == "L" and kind != "Lm":
            out.append(ch)
    return out


def verdict(sides):
    """The label of a word, from the set of labels of its letters."""
    if not sides:
        return "none"
    if "unresolved" in sides:
        return "unresolved"
    return "mixed" if len(sides) == 2 else min(sides)


def primary(word):
    """Label by the primary table, where ya is undotted only as the last letter."""
    row, sides = letters(word), set()
    for place, ch in enumerate(row, 1):
        if ch in UNDOTTED or (ch in YA and place == len(row)):
            sides.add("undotted")
        elif ch in DOTTED or ch in YA:
            sides.add("dotted")
        else:
            sides.add("unresolved")
    return verdict(sides)


def draft(word):
    """Label by the letter test and literal sets of study.py."""
    sides = set()
    for ch in word:
        if ("؀" <= ch <= "ۿ" and ch != "ـ"
                and unicodedata.category(ch) in ("Lo", "Lm")):
            sides.add("undotted" if ch in DRAFT_UNDOTTED
                      else "dotted" if ch in DRAFT_DOTTED else "unresolved")
    return verdict(sides)


@lru_cache(maxsize=None)
def labels(word):
    return primary(word), draft(word)


def lettered(cells):
    """Cells with letters, as (place in the row, written word, primary label, draft label)."""
    return [(place, word) + labels(word) for place, word in enumerate(cells, 1)
            if labels(word)[0] != "none"]


def stream(line, name, by=PRIMARY):
    """Positions in line of every word with this label."""
    return [k for k, word in enumerate(line) if word[by] == name]


def runs(picks):
    """Split picks wherever a word was passed over."""
    out = []
    for k in picks:
        if out and out[-1][-1] + 1 == k:
            out[-1].append(k)
        else:
            out.append([k])
    return out


def fits(picks):
    return SHORTEST <= len(picks) <= LONGEST and len(runs(picks)) > INTERRUPTIONS


def fold(word):
    return "".join(letters(word)).translate(FOLD)


# Reading RAW

def load_records(path):
    """pin -> row of records.csv, and the number of blank rows."""
    with path.open(encoding="utf-8-sig", newline="") as source:
        rows = [[cell.strip() for cell in row] for row in csv.reader(source)]
    full = [row for row in rows if any(row)]
    if not full or not {"pin", "family", "panel", "lang"} <= set(full[0]):
        stop("records.csv needs the columns pin, family, panel and lang.")
    head, records = full[0], {}
    for row in full[1:]:
        entry = dict(zip(head, row + [""] * len(head)))
        if not entry["pin"] or records.setdefault(entry["pin"], entry) != entry:
            stop(f"records.csv has a row with no pin, or two different rows for {entry['pin']!r}.")
    return records, len(rows) - len(full)


def load_forms(path):
    """pin -> paragraph number -> cells. A word's place is its place in the row, from 1."""
    works, known, tally = defaultdict(dict), {}, Counter()
    with path.open(encoding="utf-8-sig") as source:
        for row, text in enumerate(source, 1):
            cells = [cell.strip() for cell in text.split("\t")]
            if row == 1 and cells[0] == "pin":
                continue
            if not any(cells[2:]):
                tally["blank_lines"] += 1
                continue
            pin, number = cells[:2]
            if not pin or not number.isdecimal():
                stop(f"forms.tsv line {row} has words but no pin or paragraph number.")
            while not cells[-1]:
                cells.pop()
            words = [known.setdefault(cell, cell) for cell in cells[2:]]
            earlier = works[pin].setdefault(int(number), words)
            if earlier is words:
                tally["paragraphs"] += 1
                tally["empty_cells"] += words.count("")
            elif earlier == words:
                tally["repeated_rows"] += 1
            else:
                stop(f"forms.tsv line {row} repeats {pin} paragraph {number} with other text.")
    return works, tally


def about(records, pin):
    """Panel, family and language of a work. A work without a family is its own family."""
    entry = records.get(pin, {})
    panel = entry.get("panel")
    return {"panel": panel if panel in QUOTA else "other",
            "family": entry.get("family") or pin, "lang": entry.get("lang", "")}


# Choosing examples (sections 2 and 7)

def compare(new, old):
    """How one paragraph fares under the primary table and under the draft's sets."""
    a, b = fits(new), fits(old)
    if a and b:
        return "same_words" if new == old else "other_words"
    return "primary_only" if a else "draft_only" if b else "neither"


def scan(works, records, barred):
    """Test every paragraph under both letter tables."""
    counts = {name: defaultdict(Counter) for name in CLASSES}
    eligible = {name: [] for name in CLASSES}
    moved, strange = Counter(), Counter()
    for pin in sorted(works):
        info = about(records, pin)
        kept = info["family"] not in barred
        for number in sorted(works[pin]):
            line = lettered(works[pin][number])
            if kept:
                moved.update(word[2:] for word in line)
                strange.update(f"U+{ord(ch):04X}" for word in line if word[PRIMARY] == "unresolved"
                               for ch in letters(word[1]) if ch not in UNDOTTED | DOTTED | YA)
            for name in CLASSES:
                tally = counts[name][info["panel"]]
                tally["scanned"] += 1
                if not kept:
                    tally["removed"] += 1
                    continue
                change = compare(stream(line, name), stream(line, name, DRAFT))
                tally[change] += 1
                if change in ("same_words", "other_words", "primary_only"):
                    eligible[name].append((digest(pin, number), pin, number))
    return counts, eligible, moved, strange


def tabulate(tally):
    both = tally["same_words"] + tally["other_words"]
    return {"scanned": tally["scanned"], "removed": tally["removed"],
            "eligible": both + tally["primary_only"],
            "eligible_with_draft_sets": both + tally["draft_only"],
            "paired": {change: tally[change] for change in PAIRED}}


def ahead(work, pin, number, name):
    """Up to six next words of the class, from later paragraphs of the work."""
    out = []
    for later in sorted(n for n in work if n > number):
        line = lettered(work[later])
        out += [(pin, later) + line[k][:2] for k in stream(line, name)]
        if len(out) >= AHEAD:
            break
    return out[:AHEAD]


def choose(eligible, name, works, records):
    """Go up the hashes, one paragraph per family and per string, until the panels are full."""
    room, families, strings, chosen = Counter(QUOTA), set(), set(), []
    for _, pin, number in sorted(eligible):
        info = about(records, pin)
        if not room[info["panel"]] or info["family"] in families:
            continue
        cells = works[pin][number]
        line = lettered(cells)
        picks = stream(line, name)
        text = " ".join(fold(line[k][1]) for k in picks)
        if text in strings:
            continue
        room[info["panel"]] -= 1
        families.add(info["family"])
        strings.add(text)
        chosen.append({
            **info, "example": f"{name[0].upper()}{len(chosen) + 1:02d}", "class": name,
            "pin": pin, "paragraph": number, "line": line, "picks": picks,
            "ahead": ahead(works[pin], pin, number, name),
            "ellipsis": int(any("…" in cell or "..." in cell for cell in cells))})
    return chosen


def describe(chosen, eligible, records):
    supply, panels = defaultdict(set), Counter(ex["panel"] for ex in chosen)
    for _, pin, _ in eligible:
        info = about(records, pin)
        supply[info["panel"]].add(info["family"])
    return {
        "eligible_families": {panel: len(supply[panel]) for panel in QUOTA},
        "selected": {panel: panels[panel] for panel in QUOTA},
        "short_of_quota": {panel: QUOTA[panel] - panels[panel] for panel in QUOTA},
        "languages": dict(Counter(ex["lang"] for ex in chosen)),
        "paragraph_has_ellipsis": sum(ex["ellipsis"] for ex in chosen),
        "with_draft_sets": dict(Counter(
            compare(ex["picks"], stream(ex["line"], ex["class"], DRAFT)) for ex in chosen))}


# Matched forms (sections 3 and 6)

def reorder(row, say, avoid, *tag):
    """The first hash order of row whose text is not in avoid, or None."""
    for turn in range(1000):
        new = sorted(row, key=lambda k: digest(*tag, turn, k))
        if say(new) not in avoid:
            return new
    return None


def swap_runs(picks, say, *tag):
    """Exchange two whole runs, the first pair by hash that changes the text, or None."""
    parts = runs(picks)
    pairs = [(i, j) for j in range(len(parts)) for i in range(j)]
    for i, j in sorted(pairs, key=lambda pair: digest(*tag, *pair)):
        new = parts[:]
        new[i], new[j] = new[j], new[i]
        row = [k for part in new for k in part]
        if say(row) != say(picks):
            return row
    return None


def matched(line, picks, *tag):
    """Every form of one example, as positions in line in reading order. None if impossible."""
    def say(row):
        return " ".join(line[k][1] for k in row)

    size, span = len(picks), picks[-1] - picks[0]
    forms = {"candidate": picks, "reversal": picks[::-1],
             "run_swap": swap_runs(picks, say, *tag, "run_swap")}
    avoid = {say(row) for row in forms.values() if row}
    forms["shuffle"] = reorder(picks, say, avoid, *tag, "shuffle")
    start = digest(*tag, "prose") % (len(line) - size + 1)
    forms["prose"] = list(range(start, start + size))
    starts = [k for k in range(len(line) - span) if k != picks[0]]
    forms["spacing"] = None
    if starts:
        shift = starts[digest(*tag, "spacing") % len(starts)] - picks[0]
        forms["spacing"] = [k + shift for k in picks]
    return forms


def verify(line, picks, forms):
    """Stop unless every form is what the plan says it is."""
    def steps(row):
        return [b - a for a, b in zip(row, row[1:])]

    prose, spacing = forms["prose"], forms["spacing"]
    sound = (fits(picks) and forms["candidate"] == picks == sorted(picks)
             and all(sorted(forms[form] or picks) == picks
                     for form in ("shuffle", "reversal", "run_swap"))
             and sorted(runs(forms["run_swap"] or picks)) == runs(picks)
             and len(prose) == len(picks) and len(runs(prose)) == 1
             and (spacing is None or (spacing != picks and steps(spacing) == steps(picks)))
             and all(0 <= k < len(line) for k in prose + (spacing or [])))
    if not sound:
        stop("a matched form does not follow the plan.")


def continuations(i, chosen):
    """The next six words, the same six reordered, and the six that follow another example."""
    ex, tail = chosen[i], chosen[i]["ahead"]

    def say(order):
        return " ".join(tail[k][3] for k in order)

    out = {"next": tail}
    if len(tail) == AHEAD:
        order = reorder(range(AHEAD), say, {say(range(AHEAD))},
                        ex["class"], ex["pin"], ex["paragraph"], "next")
        if order:
            out["next_shuffled"] = [tail[k] for k in order]
        others = [other for other in chosen[i + 1:] + chosen[:i]
                  if other["lang"] == ex["lang"] and len(other["ahead"]) == AHEAD]
        if others:  # min keeps the first of equals, so the same panel wins, then list order
            out["next_elsewhere"] = min(
                others, key=lambda other: other["panel"] != ex["panel"])["ahead"]
    return out


# Cards, decks and files (sections 4 and 9)

def turns(prefix, block, size, start):
    """The decks of one class, with an item's own turn first and the others as fallbacks."""
    return [f"{prefix}-{block * size + (start + step) % size + 1:02d}" for step in range(size)]


def lay_out(chosen, block):
    """First-round items, follow-up items and withheld words of one class."""
    first, follow, withheld = [], [], []
    for i, ex in enumerate(chosen):
        here, line = (ex["pin"], ex["paragraph"]), ex["line"]
        forms = matched(line, ex["picks"], ex["class"], *here)
        verify(line, ex["picks"], forms)
        for t, form in enumerate(FORMS):
            if forms[form]:
                first.append({"ex": ex, "form": form,
                              "words": [here + line[k][:2] for k in forms[form]],
                              "decks": turns("deck", block, len(FORMS), i + t)})
        tails = continuations(i, chosen)
        for t, version in enumerate(VERSIONS):
            tail = tails.get(version, [])
            withheld += [(ex["example"], version, order) + word
                         for order, word in enumerate(tail, 1)]
            if len(tail) == AHEAD:
                follow.append({"ex": ex, "form": version,
                               "words": [here + line[k][:2] for k in ex["picks"]] + tail,
                               "decks": turns("next", block, len(VERSIONS), i + t)})
    return first, follow, withheld


def deal(items, used):
    """One numbered card per distinct string, in a deck with no other form of its examples."""
    cards, busy, clashes = defaultdict(list), defaultdict(set), 0
    for item in items:
        cards[" ".join(word[3] for word in item["words"])].append(item)
    # Shared strings go first, because they have the fewest decks open to them.
    for text in sorted(cards, key=lambda text: (-len(cards[text]), digest("card", text))):
        turn = 0
        while 100000 + digest("card", text, turn) % 900000 in used:
            turn += 1
        number = 100000 + digest("card", text, turn) % 900000
        used.add(number)
        taken = set().union(*(busy[item["ex"]["example"]] for item in cards[text]))
        choices = cards[text][0]["decks"]
        deck = next((choice for choice in choices if choice not in taken), choices[0])
        clashes += deck in taken
        for item in cards[text]:
            busy[item["ex"]["example"]].add(deck)
            item.update(card=number, deck=deck)
    return cards, clashes


def stock(cards, clashes):
    decks = Counter(items[0]["deck"] for items in cards.values())
    return {"cards": len(cards), "mappings": sum(len(items) for items in cards.values()),
            "per_deck": dict(sorted(decks.items())), "clashes": clashes}


def sheets(folder, cards):
    """One file per deck. Each line is a card number, a tab and the written string."""
    rows = defaultdict(list)
    for text, items in cards.items():
        rows[items[0]["deck"]].append((items[0]["card"], text))
    return {f"{folder}/{deck}.tsv":
            "".join(f"{card}\t{text}\n" for card, text in sorted(rows[deck])).encode("utf-8")
            for deck in sorted(rows)}


def table(head, rows):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(head.split())
    writer.writerows(rows)
    return out.getvalue().encode("utf-8")


def key_row(item):
    ex = item["ex"]
    return (item["card"], item["deck"], ex["example"], ex["class"], item["form"], ex["panel"],
            ex["lang"], ex["family"], ex["pin"], ex["paragraph"], ex["ellipsis"])


# Software check (section 8)

def rehearse():
    """Label test words, then weave and recover artificial text. Nothing here is from RAW."""
    if UNDOTTED & DOTTED or YA & (UNDOTTED | DOTTED):
        stop("the letter tables overlap.")
    for word, *wanted in QA_WORDS:
        if labels(word) != tuple(wanted):
            stop(f"test word {ascii(word)} is labelled {labels(word)}.")
    cells, places = [], {name: [] for name in CLASSES}
    unused = {name: iter(QA_TEXT[name]) for name in CLASSES}
    for turn, size in enumerate(QA_RUNS):
        name = CLASSES[turn % 2]
        for _ in range(size):
            cells.append(next(unused[name]))
            places[name].append(len(cells))
    line = lettered(cells)
    report = {"note": "Artificial text. Not from RAW and on no card.", "woven": " ".join(cells)}
    for name in CLASSES:
        picks = stream(line, name)
        words, found = [line[k][1] for k in picks], [line[k][0] for k in picks]
        if words != QA_TEXT[name] or found != places[name]:
            stop(f"the woven {name} sentence was not recovered.")
        after = [("QA", 2, place, word) for place, word in zip(found, words)][:AHEAD]
        if ahead({1: cells, 2: cells}, "QA", 1, name) != after:
            stop(f"the next {name} words of the woven text are wrong.")
        verify(line, picks, matched(line, picks, "QA", name))
        report[name] = {"sentence": " ".join(QA_TEXT[name]), "recovered": " ".join(words),
                        "places": found, "exact": True}
    return report


def main(argv):
    if len(argv) != 3:
        raise SystemExit("usage: python3 -B final.py RAW OUT")
    raw, out, here = Path(argv[1]), Path(argv[2]), Path(__file__).resolve().parent
    inputs = {name: raw / name for name in ("forms.tsv", "records.csv")}
    for path in inputs.values():
        if not path.is_file():
            stop(f"{path} is missing.")
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        stop(f"{out} is not an empty folder.")

    check = rehearse()
    records, blank_rows = load_records(inputs["records.csv"])
    works, intake = load_forms(inputs["forms.tsv"])
    absent = [pin for pin in PRIOR if pin not in records]
    if absent:
        stop(f"records.csv lacks {', '.join(absent)}, so earlier families cannot be removed.")
    barred = {about(records, pin)["family"] for pin in PRIOR}
    counts, eligible, moved, strange = scan(works, records, barred)

    first, follow, withheld, examples = [], [], [], {}
    for block, name in enumerate(CLASSES):
        chosen = choose(eligible[name], name, works, records)
        examples[name] = describe(chosen, eligible[name], records)
        opening, later, tails = lay_out(chosen, block)
        first.extend(opening)
        follow.extend(later)
        withheld.extend(tails)
    used = set()
    cards, clashes = deal(first, used)
    follow_cards, follow_clashes = deal(follow, used)

    files = {
        "public/coordinates.csv": table(
            "example class panel form order pin paragraph place",
            [(item["ex"]["example"], item["ex"]["class"], item["ex"]["panel"], item["form"], order)
             + word[:3] for item in first for order, word in enumerate(item["words"], 1)]),
        "private/key.csv": table(
            "card deck example class form panel lang family pin paragraph ellipsis",
            sorted(key_row(item) for item in first + follow)),
        "private/withheld/next_six.csv": table(
            "example version order pin paragraph place written", withheld),
        **sheets("private/cards", cards),
        **sheets("private/withheld", follow_cards)}

    blank = intake["blank_lines"] + blank_rows
    made = Counter((item["ex"]["class"], item["form"]) for item in first + follow)
    scanned = {name: {panel: tabulate(counts[name][panel]) for panel in (*QUOTA, "other")}
               for name in CLASSES}
    forms = {}
    for name in CLASSES:
        scanned[name]["BH+BB+AB"] = tabulate(
            sum((counts[name][panel] for panel in QUOTA), Counter()))
        total = sum(examples[name]["selected"].values())
        forms[name] = {form: {"made": made[name, form], "missing": total - made[name, form]}
                       for form in FORMS + VERSIONS}
    summary = {
        "settings": {"seed": SEED, "words": [SHORTEST, LONGEST], "quota_per_class": QUOTA,
                     "interruptions_at_least": INTERRUPTIONS, "next_words": AHEAD},
        "letters": {"undotted": " ".join(sorted(UNDOTTED)),
                    "undotted_only_when_last": " ".join(sorted(YA)),
                    "dotted": " ".join(sorted(DOTTED))},
        "design_sha256": {name: sha((here / name).read_bytes())
                          for name in DESIGN if (here / name).is_file()},
        "raw_sha256": {name: sha(path.read_bytes()) for name, path in inputs.items()},
        "raw": {"works": len(works), "paragraphs": intake["paragraphs"],
                "works_without_a_record": sum(pin not in records for pin in works),
                "blank_lines_ignored": blank, "blank_lines_expected": BLANK_LINES,
                "repeated_rows_ignored": intake["repeated_rows"],
                "empty_cells": intake["empty_cells"]},
        "removed_works": [pin for pin in sorted(works) if about(records, pin)["family"] in barred],
        "scan": scanned,
        "word_labels_primary_then_draft": {
            new: {old: moved[new, old] for old in LABELS if moved[new, old]}
            for new in LABELS if new != "none"},
        "unresolved_letters": dict(strange.most_common()),
        "examples": examples,
        "forms": forms,
        "first_round": stock(cards, clashes),
        "follow_up": stock(follow_cards, follow_clashes),
        "software_check": check,
        "files_sha256": {name: sha(data) for name, data in files.items()}}
    files["summary.json"] = (
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n").encode("utf-8")

    for name, data in files.items():
        path = out / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    if blank != BLANK_LINES:
        print(f"Note: {blank} blank lines ignored, {BLANK_LINES} expected.", file=sys.stderr)
    print(json.dumps({"selected": {name: examples[name]["selected"] for name in CLASSES},
                      "first_round_cards": len(cards), "follow_up_cards": len(follow_cards)}))


if __name__ == "__main__":
    main(sys.argv)
