#!/usr/bin/env python3
"""Do the words around a changing name choose the second half of its row?

Usage: python3 -B test.py RAW OUT
Reads RAW/records.csv and RAW/forms.tsv, plus study.py, eligible.csv and
summary.json beside this file. OUT must be new or empty.
The rule and the meaning of every result are fixed in protocol.md.
"""
import csv
import json
import math
import random
import sys
from collections import Counter, namedtuple
from functools import lru_cache
from itertools import combinations
from pathlib import Path

import study as s

SEED = "names-hidden-2026-12-24"
LEVEL = 0.05
PLANTINGS, PLANTINGS_FOUND = 5, 4    # sensitivity check
SLIP = 0.1                           # the invented link fails this often
MOST, FEWEST = 36, 24                # passages for readers
HIDDEN = "▢"
KINDS = ("outside", "name", "next")
RED = "BB00227"                      # named in petitions.md, not in eligible.csv
WEAK = frozenset(s.search_form("اوي"))
KAF, TA = "ك", "ت"

FIELDS = ("complete_intervals first_paragraph first_word terminal_paragraph "
          "terminal_word words left right").split()

CARD_NOTE = f"""Each card is part of a passage in its original letters. {HIDDEN} stands for one
removed word. Take each card on its own and look nothing up. For every card
write:

1. A literal reading, leaving each {HIDDEN} blank.
2. Any word on the card that makes you expect something particular next, and
   what you expect. Otherwise write none.
3. Any wording you recognize as a quotation.

Save all your answers before asking for the second sheet.
"""

NEXT_NOTE = """Give this sheet out only after the answers to the first sheet are saved.

Card numbers match the first sheet. One of the two pieces comes next in the
source and the other comes from a nearby place. Write X or Y for the one that
comes next. Choose even if unsure. Then quote the words on the card and in the
piece that decided it, or write guess.
"""


def formula(text):
    return tuple(s.search_form(word) for word in text.split())


def prayer(marker, turn):
    return {"group": "prayers", "marker": formula(marker),
            "turn": formula(turn), "span": (2, 29), "opening": True,
            "after": None, "pronoun": True}


# marker: the two words before the name. turn: where the second half starts.
# opening: whether words before the marker belong to the first half.
WORKS = {
    "BB00016": {"group": "summary", "marker": formula("قل الله"),
                "turn": formula("من احد"), "span": (47, 425),
                "opening": False, "after": s.search_form("فوق"),
                "pronoun": False},
    "BB00181": prayer("و كل", "عندك ثم"),
    "BB00212": prayer("اذ كل", "ثم في"),
    "BB00254": prayer("و كل", "ثم في"),
}

# cut and name are positions within words. core holds the name's root letters.
Row = namedtuple("Row", "words forms places name cut core first second")


# --- Names and the words related to them -----------------------------------

def strong(form):
    return "".join(letter for letter in form if letter not in WEAK)


def name_core(form, pronoun):
    """Letters of the name without weak letters or the ending -(t)k."""
    letters = strong(form)
    if pronoun and letters.endswith(KAF):
        letters = letters[:-1]
        if letters.endswith(TA) and len(letters) > 2:
            letters = letters[:-1]
    return letters


def in_order(part, letters):
    rest = iter(letters)
    return all(letter in rest for letter in part)


@lru_cache(maxsize=None)
def related(form, core):
    """True if the word has two letters of the name in the same order.

    Deliberately broad. A one-letter core needs that letter. An empty core
    counts as related to everything, so such a row supplies no evidence.
    """
    letters = strong(form)
    return any(in_order(part, letters)
               for part in combinations(core, min(2, len(core))))


def touches(form, cores):
    return any(related(form, core) for core in cores)


def alike(core, other):
    return related(core, other) or related(other, core)


def outside(forms, cores):
    return {form for form in forms if not touches(form, cores)}


# --- Rows and units --------------------------------------------------------

def read_rows(work, paragraphs):
    """One row per paragraph that has each marker once, name marker first."""
    rows, skipped = {}, Counter()
    low, high = work["span"]
    for number in sorted(n for n in paragraphs if low <= n <= high):
        kept = [(place, word) for place, word
                in enumerate(paragraphs[number], 1) if s.search_form(word)]
        forms = [s.search_form(word) for _, word in kept]
        markers, turns = (
            [i for i in range(len(forms) - 1)
             if (forms[i], forms[i + 1]) == work[name]]
            for name in ("marker", "turn"))
        if not markers and not turns:
            skipped["neither marker"] += 1
        elif len(markers) != 1 or len(turns) != 1:
            skipped["a marker is missing or repeated"] += 1
        elif turns[0] < markers[0] + 3:
            skipped["no name between marker and turn"] += 1
        elif work["after"] and forms[markers[0] + 3] != work["after"]:
            skipped["unexpected word after the name"] += 1
        else:
            start = 0 if work["opening"] else markers[0]
            cut, name = turns[0] - start, markers[0] + 2 - start
            forms = forms[start:]
            rows[number] = Row(
                words=[word for _, word in kept[start:]], forms=forms,
                places=[place for place, _ in kept[start:]],
                name=name, cut=cut,
                core=name_core(forms[name], work["pronoun"]),
                first=frozenset(forms[:cut]), second=frozenset(forms[cut:]))
    return rows, skipped


def pair_up(rows, span):
    """Paragraphs n and n+1, then n+2 and n+3. Prayers go side by side."""
    units = []
    for n in range(span[0], span[1], 2):
        members = [(pin, n, n + 1) for pin in rows
                   if n in rows[pin] and n + 1 in rows[pin]]
        if members:
            units.append(members)
    return units


# --- The test --------------------------------------------------------------

def arrangements(mine, i, j, measure):
    """Joins found in the source, joins after the exchange, and the names."""
    a, b, before = mine[i], mine[j], mine.get(i - 1)
    if measure == "pair":
        return ([(a.first, a.second), (b.first, b.second)],
                [(a.first, b.second), (b.first, a.second)],
                (a.core, b.core))
    source, exchanged = [(a.second, b.first)], [(b.second, a.first)]
    if before is None:
        return source, exchanged, (a.core, b.core)
    source.append((before.second, a.first))
    exchanged.append((before.second, b.first))
    return source, exchanged, (before.core, a.core, b.core)


def lessons(mine, n, measure):
    """What row n adds once it has been read."""
    row, before = mine[n], mine.get(n - 1)
    if measure == "pair":
        return [((row.core,), row.first, row.second)]
    if before is None:
        return []
    return [((before.core, row.core), before.second, row.first)]


def link(u, v, past):
    """Do u and v go together in earlier rows? A z score, work by work.

    Rows whose name is related to u or v are left out. Each word must occur
    in at least two of the remaining rows of a work and be absent from one.
    """
    difference = variance = 0.0
    for examples in past.values():
        n = with_u = with_v = both = 0
        for cores, left, right in examples:
            if touches(u, cores) or touches(v, cores):
                continue
            has_u, has_v = u in left, v in right
            n += 1
            with_u += has_u
            with_v += has_v
            both += has_u and has_v
        if 2 <= with_u < n and 2 <= with_v < n:
            difference += both - with_u * with_v / n
            variance += (with_u * (n - with_u) * with_v * (n - with_v)
                         / (n * n * (n - 1)))
    return difference / math.sqrt(variance) if variance else 0.0


def weigh(source, exchanged, cores, past):
    """Evidence for the source arrangement, one entry per pair of words."""
    balance = Counter()
    for sign, joins in ((1, source), (-1, exchanged)):
        for left, right in joins:
            for u in left:
                for v in right:
                    balance[u, v] += sign
    other_names = {
        pin: [example for example in examples
              if not any(alike(x, y) for x in example[0] for y in cores)]
        for pin, examples in past.items()}
    parts = []
    for (u, v), sign in sorted(balance.items()):
        if sign and not touches(u, cores) and not touches(v, cores):
            value = sign * link(u, v, other_names)
            if value:
                parts.append((value, u, v))
    return parts


def judge(units, rows, measure):
    """Score each unit from earlier units only. Above zero is right."""
    past = {pin: [] for pin in rows}
    scores, reasons = [], []
    for members in units:
        parts = []
        for pin, i, j in members:
            joined = arrangements(rows[pin], i, j, measure)
            parts += [(value, pin, i, j, u, v)
                      for value, u, v in weigh(*joined, past)]
        scores.append(round(math.fsum(part[0] for part in parts), 9))
        reasons.append(sorted(parts, key=lambda p: (-abs(p[0]), p[1:]))[:5])
        for pin, i, j in members:
            past[pin] += lessons(rows[pin], i, measure)
            past[pin] += lessons(rows[pin], j, measure)
    return scores, reasons


def sisters(units, rows):
    """Does the same name bring the same outside words in another prayer?"""
    scores = []
    for members in units:
        total = 0
        for (p, i, j), (q, _, _) in combinations(members, 2):
            a, b, c, d = rows[p][i], rows[p][j], rows[q][i], rows[q][j]
            if (alike(a.core, c.core) and alike(b.core, d.core)
                    and not alike(a.core, b.core)):
                cores = (a.core, b.core, c.core, d.core)
                total += len(outside(a.second & c.second, cores))
                total += len(outside(b.second & d.second, cores))
                total -= len(outside(a.second & d.second, cores))
                total -= len(outside(b.second & c.second, cores))
        scores.append(total)
    return scores


def tally(scores):
    """Counts and the exact one-sided chance of doing this well by coin toss."""
    right = sum(score > 0 for score in scores)
    wrong = sum(score < 0 for score in scores)
    n = right + wrong
    chance = sum(math.comb(n, k) for k in range(right, n + 1)) / 2 ** n
    return {"right": right, "wrong": wrong, "silent": len(scores) - n,
            "p": round(chance, 6)}


def draw(*parts):
    return random.Random("|".join(map(str, (SEED,) + parts))).random()


def plant(rows, shift, trial):
    """Add an invented word to each half that agree in nine rows of ten.

    With shift 1 the first half follows the previous row instead of its own.
    """
    planted = {}
    for pin, mine in rows.items():
        planted[pin] = {}
        for n, row in mine.items():
            sign = draw("coin", trial, pin, n) < 0.5
            cue = draw("coin", trial, pin, n - shift) < 0.5
            slip = draw("slip", trial, pin, n) < SLIP
            planted[pin][n] = row._replace(
                first=row.first | ({"+first"} if cue != slip else set()),
                second=row.second | ({"+second"} if sign else set()))
    return planted


def assess(units, rows, measure):
    scores, reasons = judge(units, rows, measure)
    result = tally(scores)
    shift = 0 if measure == "pair" else 1
    result["planted"] = [
        tally(judge(units, plant(rows, shift, trial), measure)[0])
        for trial in range(1, PLANTINGS + 1)]
    found = sum(trial["p"] <= LEVEL for trial in result["planted"])
    if found < PLANTINGS_FOUND:
        result["finding"] = "cannot tell"
    elif result["p"] <= LEVEL:
        result["finding"] = "link"
    else:
        result["finding"] = "no link found"
    return result, scores, reasons


def headline(findings):
    if all(finding == "link" for finding in findings):
        return "supported"
    return "not supported" if "no link found" in findings else "cannot tell"


# --- Comparisons that carry no verdict -------------------------------------

def neighbours(units, rows):
    """How often two neighbouring rows match once their names are set aside."""
    table = {}
    for members in units:
        for pin, i, j in members:
            a, b = rows[pin][i], rows[pin][j]
            cores = (a.core, b.core)
            entry = table.setdefault(pin, Counter())
            entry["compared"] += 1
            entry["same_outside_words_first_half"] += (
                outside(a.first, cores) == outside(b.first, cores))
            entry["same_outside_words_second_half"] += (
                outside(a.second, cores) == outside(b.second, cores))
    return table


def matching_names(rows):
    """Rows at the same paragraph number whose names share root letters."""
    table = {}
    for p, q in combinations(rows, 2):
        both = sorted(set(rows[p]) & set(rows[q]))
        table[f"{p} and {q}"] = {
            "compared": len(both),
            "alike": sum(alike(rows[p][n].core, rows[q][n].core)
                         for n in both)}
    return table


# --- Cards -----------------------------------------------------------------

def show(row, part, cores=()):
    start = row.cut if part == "second" else 0
    stop = row.cut if part == "first" else len(row.words)
    return " ".join(HIDDEN if touches(form, cores) else word for word, form
                    in zip(row.words[start:stop], row.forms[start:stop]))


def choose(units, rows):
    """One prayer per unit of the prayers, then rows of the Summary."""
    def order(member):
        return s.draw_key("|".join(map(str, (SEED,) + member)))

    def usable(member):
        pin, i, j = member
        a, b = rows[pin][i], rows[pin][j]
        cores = (a.core, b.core)
        return (outside(a.first, cores) != outside(b.first, cores)
                and outside(a.second, cores) != outside(b.second, cores))

    chosen = []
    for group in ("prayers", "summary"):
        pool = [sorted(filter(usable, members), key=order)[:1]
                for members in units[group]]
        pool = sorted((found[0] for found in pool if found), key=order)
        chosen += pool[:MOST - len(chosen)]
    return chosen


def versions(mine, shown, other):
    """For each kind of card: the card, the right piece and the wrong one."""
    a, b = mine[shown], mine[other]
    cores = (a.core, b.core)
    made = {
        "outside": (show(a, "first", cores), show(a, "second", cores),
                    show(b, "second", cores)),
        "name": (show(a, "first"), show(a, "second"), show(b, "second")),
    }
    before, after = mine.get(shown - 1), mine.get(shown + 1)
    if before and after:
        cores = (before.core, a.core, after.core)
        right, wrong = (show(row, "first", cores) for row in (after, before))
        if right != wrong:
            made["next"] = (show(a, "whole", cores), right, wrong)
    return made


def write_decks(out, chosen, rows):
    """Three decks. Each passage appears at most once in a deck."""
    rng, key, passages = random.Random(SEED), [], []
    for number, (pin, i, j) in enumerate(chosen, 1):
        shown, other = (i, j) if rng.random() < 0.5 else (j, i)
        passages.append((f"P{number:02d}", pin, shown, other,
                         versions(rows[pin], shown, other)))
    for deck in range(1, len(KINDS) + 1):
        cards = []
        for number, passage in enumerate(passages):
            kind = KINDS[(number + deck) % len(KINDS)]
            if kind in passage[4]:
                cards.append((passage, kind))
        rng.shuffle(cards)
        opening = [f"# Deck {deck}\n\n{CARD_NOTE}"]
        ending = [f"# Deck {deck}, second sheet\n\n{NEXT_NOTE}"]
        for number, (passage, kind) in enumerate(cards, 1):
            name, pin, shown, other, made = passage
            card = f"{deck}-{number:02d}"
            text, right, wrong = made[kind]
            correct = "X" if rng.random() < 0.5 else "Y"
            x, y = (right, wrong) if correct == "X" else (wrong, right)
            opening.append(f"## {card}\n\n{text}\n")
            ending.append(f"## {card}\n\nX: {x}\n\nY: {y}\n")
            key.append({
                "card": card, "passage": name, "kind": kind, "pin": pin,
                "paragraph": shown, "correct": correct,
                "wrong_piece_from": shown - 1 if kind == "next" else other})
        (out / "cards" / f"deck{deck}.md").write_text(
            "\n".join(opening), encoding="utf-8")
        (out / "withheld" / f"deck{deck}.md").write_text(
            "\n".join(ending), encoding="utf-8")
    return key


# --- Checks on the source --------------------------------------------------

def detect(paragraphs):
    """The longest alternation in study.py, described as in eligible.csv."""
    words, places = s.flatten(paragraphs)
    search = [s.search_form(word) for word in words]
    best = s.best_passage(search, places)
    if best is None:
        return None
    periods, length = best
    run = next(run for run in s.alternations(search, places)
               if len(run) == length and periods[0] in run)
    a, b, _ = periods[0]
    values = (length, *places[run[0][0]], *places[run[-1][2]], len(words),
              " ".join(search[a:a + 2]), " ".join(search[b:b + 2]))
    return dict(zip(FIELDS, map(str, values)))


def differences(pin, paragraphs, listed):
    """Fields that disagree with eligible.csv or with the markers used here."""
    seen, expected = detect(paragraphs) or {}, listed.get(pin, {})
    wrong = [name for name in FIELDS if seen.get(name) != expected.get(name)]
    markers = {" ".join(WORKS[pin][name]) for name in ("marker", "turn")}
    if markers != {expected.get("left"), expected.get("right")}:
        wrong.append("markers")
    return wrong


def closed_reason(record):
    """Why the Red prayer cannot be opened, or None if it can."""
    if record is None:
        return "not listed in records.csv"
    if record["pin"] != record["family"]:
        return "not a main record"
    if int(record["split"]) == s.RESERVED_SPLIT:
        return "in split 4, text not opened"
    return None


def read_table(path):
    with open(path, encoding="utf-8-sig", newline="") as handle:
        return {row["pin"]: row for row in csv.DictReader(handle)}


def write_table(path, header, lines):
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header.split())
        writer.writerows(lines)


def main(raw, out):
    if out.exists() and any(out.iterdir()):
        sys.exit("OUT must be new or empty")
    here = Path(__file__).resolve().parent
    records = read_table(raw / "records.csv")
    listed = read_table(here / "eligible.csv")
    for pin in WORKS:
        reason = closed_reason(records.get(pin))
        if reason:
            sys.exit(f"{pin}: {reason}")
    red = closed_reason(records.get(RED))
    texts, repeated = s.load(raw / "forms.tsv",
                             set(WORKS) | (set() if red else {RED}))
    missing = sorted(set(WORKS) - set(texts))
    if missing:
        sys.exit("No text for " + ", ".join(missing))
    if red is None:
        if RED not in texts:
            red = "main record without text"
        elif detect(texts[RED]) is None:
            red = "opened, no alternation of seven rounds"
        else:
            red = "opened, has an alternation although eligible.csv omits it"

    disagreements = {pin: differences(pin, texts[pin], listed)
                     for pin in WORKS}
    rows, skipped = {}, {}
    for pin, work in WORKS.items():
        rows[pin], skipped[pin] = read_rows(work, texts[pin])

    units, results, unit_lines, link_lines = {}, {}, [], []
    for group in ("summary", "prayers"):
        mine = {pin: rows[pin] for pin in WORKS
                if WORKS[pin]["group"] == group}
        units[group] = pair_up(mine, WORKS[next(iter(mine))]["span"])
        results[group] = {"units": len(units[group]),
                          "neighbours": neighbours(units[group], mine)}
        columns = []
        for measure in ("pair", "next"):
            result, scores, reasons = assess(units[group], mine, measure)
            results[group][measure] = result
            columns.append(scores)
            for number, parts in enumerate(reasons, 1):
                link_lines += [(group, number, measure, pin, i, j,
                                round(value, 4), u, v)
                               for value, pin, i, j, u, v in parts]
        if group == "prayers":
            columns.append(sisters(units[group], mine))
            results[group]["same_name_in_another_prayer"] = tally(columns[2])
            results[group]["names_at_same_paragraph"] = matching_names(mine)
        else:
            columns.append([""] * len(units[group]))
        for number, (members, *scores) in enumerate(
                zip(units[group], *columns), 1):
            unit_lines.append((group, number, members[0][1], members[0][2],
                               " ".join(pin for pin, _, _ in members),
                               *scores))

    for folder in ("cards", "withheld", "private"):
        (out / folder).mkdir(parents=True)
    chosen = choose(units, rows)
    key = write_decks(out, chosen, rows)
    s.write_json(out / "private" / "key.json", key)
    write_table(out / "private" / "links.csv",
                "group unit measure pin first_paragraph second_paragraph "
                "evidence earlier_word later_word", link_lines)
    write_table(out / "units.csv",
                "group unit first_paragraph second_paragraph works pair next "
                "same_name", unit_lines)
    write_table(out / "coordinates.csv",
                "pin paragraph first_word name_word turn_word last_word "
                "first_half_words second_half_words",
                [(pin, n, row.places[0], row.places[row.name],
                  row.places[row.cut], row.places[-1], row.cut,
                  len(row.words) - row.cut)
                 for pin in WORKS for n, row in rows[pin].items()])

    if any(disagreements.values()) or repeated & set(WORKS):
        status = "source differs, do not interpret"
    else:
        status = "ready" if len(chosen) >= FEWEST else "ready, cards pilot only"
    hashes = {name: s.sha256(raw / name)
              for name in ("records.csv", "forms.tsv")}
    earlier = json.loads((here / "summary.json").read_text(encoding="utf-8"))
    kinds = Counter(card["kind"] for card in key)
    outputs = sorted(path for path in out.rglob("*") if path.is_file())
    s.write_json(out / "summary.json", {
        "status": status,
        "outside_words_choose_the_second_half": headline(
            [results[group]["pair"]["finding"] for group in results]),
        "results": results,
        "rows": {pin: len(rows[pin]) for pin in WORKS},
        "paragraphs_skipped": skipped,
        "disagreements_with_eligible_csv": disagreements,
        "repeated_paragraph_numbers": sorted(repeated),
        "red_prayer_BB00227": red,
        "passages_for_readers": len(chosen),
        "passages_by_work": Counter(pin for pin, _, _ in chosen),
        "cards_by_kind": {kind: {"cards": kinds[kind],
                                 "needed_correct": s.needed_correct(kinds[kind])}
                          for kind in KINDS},
        "input_sha256": hashes,
        "same_input_as_earlier_summary": hashes == earlier["input_sha256"],
        "script_sha256": {name: s.sha256(here / name)
                          for name in ("test.py", "study.py", "protocol.md",
                                       "eligible.csv")
                          if (here / name).exists()},
        "output_sha256": {path.relative_to(out).as_posix(): s.sha256(path)
                          for path in outputs},
    })


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(Path(sys.argv[1]), Path(sys.argv[2]))
