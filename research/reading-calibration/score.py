#!/usr/bin/env python3
"""Did two readers give the same assertion for the same numbered words?

    python3 -B score.py RAW OUT               check the rules on the artificial example
    python3 -B score.py RAW OUT ANSWERS.tsv   then score a real answer file as well

RAW is accepted because the runner passes it. It is never opened.
Columns and rules are explained in judgment.md. Python 3.9 standard library only.
"""
import json
import sys
from collections import Counter, defaultdict
from math import comb
from pathlib import Path

OPENING, LENGTH = 16, 24   # words shown at stage 1, words shown by stage 2
OVERLAP = 0.75             # least shared part of the two spans
MIN_PASSAGES = 24          # least number of passages for a comparison
MIN_CELL = 12              # least number of written cards for a statement about misses
ALPHA = 0.05

COLUMNS = tuple("passage cell quoted arm pair reader kind turn stage verdict span "
                "force neg voice pred subj obj sense link known".split())
SLOTS = ("force", "neg", "voice", "pred", "subj", "obj", "sense")
ANSWER = ("span",) + SLOTS + ("link",)
TIES = ("fill", "add", "tell", "why")

# Written by hand to exercise the rules. Nobody gave these answers and no text lies
# behind the positions. Spaces become tabs when the example is loaded.
EXAMPLE = """
passage cell         quoted arm pair reader kind    turn stage verdict span force  neg voice pred subj obj sense link      known
a1      ZZ-ar-tale   n      W   H1   r1     human   1    1     C       1-16 assert n   0     3    4    6   a     -         n
a1      ZZ-ar-tale   n      W   H1   r2     human   3    1     C       2-16 assert n   0     3    4    6   a     -         n
a1      ZZ-ar-tale   n      W   H1   r1     human   1    2     C       1-24 assert n   0     18   4    20  a     add:3>18  n
a1      ZZ-ar-tale   n      W   H1   r2     human   3    2     C       2-24 assert n   0     18   4    20  a     add:3>18  n
a1      ZZ-ar-tale   n      X   H2   r3     human   2    1     C       1-16 assert n   0     3    4    6   a     -         n
a1      ZZ-ar-tale   n      X   H2   r4     human   2    1     C       1-16 assert n   0     3    4    6   a     -         n
a1      ZZ-ar-tale   n      X   H2   r3     human   2    2     N       -    -      -   -     -    -    -   -     -         n
a1      ZZ-ar-tale   n      X   H2   r4     human   2    2     C       1-24 assert n   0     19   17   x   a     new       n
a1      ZZ-ar-tale   n      L   H3   r5     human   3    1     C       1-16 assert n   0     9    2    5   a     -         n
a1      ZZ-ar-tale   n      L   H3   r6     human   1    1     C       1-16 assert n   0     9    5    2   b     -         n
a2      ZZ-fa-prayer n      W   H3   r5     human   1    1     C       1-16 wish   n   0     7    A    9   a     -         n
a2      ZZ-fa-prayer n      W   H3   r6     human   3    1     C       1-16 wish   n   0     7    3    9   a     -         n
a2      ZZ-fa-prayer n      W   H3   r5     human   1    2     C       1-24 assert n   0     19   9    21  a     tell:9>19 n
a2      ZZ-fa-prayer n      W   H3   r6     human   3    2     C       1-24 assert n   0     19   9    21  a     add:7>19  n
a2      ZZ-fa-prayer n      X   H1   r1     human   2    1     C       1-16 wish   n   0     7    A    9   a     -         n
a2      ZZ-fa-prayer n      X   H1   r2     human   2    1     C       1-16 wish   n   0     7    A    9   a     -         n
a2      ZZ-fa-prayer n      X   H1   r1     human   2    2     C       1-24 assert n   0     18   9    x   a     why:7>18  n
a2      ZZ-fa-prayer n      X   H1   r2     human   2    2     C       1-24 assert n   0     18   9    x   a     why:7>18  n
a2      ZZ-fa-prayer n      L   H2   r3     human   1    1     C       1-16 wish   n   0     4    ?    11  a     -         n
a2      ZZ-fa-prayer n      L   H2   r4     human   3    1     U       1-16 wish   n   0     4    A    11  a     -         n
a3      ZZ-ar-prayer y      W   H2   r3     human   3    1     C       1-16 assert n   2     5    8    10  a     -         y
a3      ZZ-ar-prayer y      W   H2   r4     human   1    1     C       1-16 assert n   2     5    8    10  a     -         n
a3      ZZ-ar-prayer y      W   H2   r3     human   3    2     C       1-24 assert n   2     18   8    22  a     why:5>18  y
a3      ZZ-ar-prayer y      W   H2   r4     human   1    2     C       1-24 assert n   2     18   8    22  a     why:5>18  n
a3      ZZ-ar-prayer y      X   H3   r5     human   2    1     C       1-16 assert n   2     5    8    10  a     -         n
a3      ZZ-ar-prayer y      X   H3   r6     human   2    1     C       1-16 assert n   2     5    8    10  a     -         n
a3      ZZ-ar-prayer y      X   H3   r5     human   2    2     C       1-24 bid    n   0     17   A    20  a     new       n
a3      ZZ-ar-prayer y      X   H3   r6     human   2    2     C       1-24 bid    n   0     17   A    20  a     new       n
a3      ZZ-ar-prayer y      L   H1   r1     human   3    1     C       1-16 assert n   0     5    8    10  a     -         n
a3      ZZ-ar-prayer y      L   H1   r2     human   1    1     C       1-16 assert n   0     5    8    10  a     -         n
a1      ZZ-ar-tale   n      W   M1   m1     model-a 1    1     C       1-16 assert n   0     3    4    6   a     -         n
a1      ZZ-ar-tale   n      W   M1   m2     model-a 1    1     C       1-16 assert n   0     3    4    6   a     -         n
a1      ZZ-ar-tale   n      W   M1   m1     model-a 1    2     C       1-24 assert n   0     18   6    20  a     add:3>18  n
a1      ZZ-ar-tale   n      W   M1   m2     model-a 1    2     C       1-24 assert n   0     18   6    20  a     add:3>18  n
a1      ZZ-ar-tale   n      W   KEY  key    key     1    1     C       1-16 assert n   0     3    4    6   a     -         n
a1      ZZ-ar-tale   n      W   KEY  key    key     1    2     C       1-24 assert n   0     18   4    20  a     add:3>18  n
"""


def example_text():
    lines = EXAMPLE.strip().splitlines()
    return "\n".join("\t".join(line.split()) for line in lines) + "\n"


# ---------------------------------------------------------------- reading the file

def position(value):
    """The word number in a cell, or None for a code such as S, A, x, - or ?."""
    if value.isascii() and value.isdigit() and value == str(int(value)):
        return int(value)
    return None


def split_link(value):
    """'add:3>18' gives ('add', 3, 18). 'new' gives ('new', None, None)."""
    kind, _, places = value.partition(":")
    old, _, new = places.partition(">")
    return kind, position(old), position(new)


def span_of(row):
    low, _, high = row["span"].partition("-")
    return position(low), position(high)


def fault(row):
    """Say what is wrong with one row. An empty string means nothing is."""
    allowed = {"quoted": "y n", "arm": "W X L", "stage": "1 2",
               "verdict": "C U N M", "known": "y n"}
    for name, values in allowed.items():
        if row[name] not in values.split():
            return f"{name} is {row[name]!r}"
    if not position(row["turn"]):
        return "turn must be a whole number from 1"
    if row["kind"] == "key" and row["arm"] != "W":
        return "the source reading belongs to written cards only"
    if row["arm"] == "L" and row["stage"] == "2":
        return "a word list has no second stage"
    if row["verdict"] in ("N", "M"):
        empty = all(row[name] == "-" for name in ANSWER)
        return "" if empty else "an N or M row holds - in every answer cell"

    last = OPENING if row["stage"] == "1" else LENGTH
    low, high = span_of(row)
    if not low or not high or not low <= high <= last:
        return f"span is {row['span']!r}"
    if row["arm"] == "L" and (low, high) != (1, OPENING):
        return f"a word list has the span 1-{OPENING}"
    if row["force"] not in ("assert", "ask", "bid", "wish", "call", "?"):
        return f"force is {row['force']!r}"
    if row["neg"] not in ("y", "n", "?"):
        return f"neg is {row['neg']!r}"
    voice = position(row["voice"])
    if row["voice"] != "?" and (voice is None or voice > last):
        return f"voice is {row['voice']!r}"
    for name, codes in (("pred", ("?",)), ("subj", ("S", "A", "x", "?")),
                        ("obj", ("S", "A", "x", "?"))):
        place = position(row[name])
        if place is None and row[name] not in codes:
            return f"{name} is {row[name]!r}"
        if place is not None and not low <= place <= high:
            return f"{name} lies outside the span"
    if row["sense"] != "?" and not (len(row["sense"]) == 1 and "a" <= row["sense"] <= "z"):
        return f"sense is {row['sense']!r}"
    if row["stage"] == "1":
        return "" if row["link"] == "-" else "link belongs to stage 2"
    if row["link"] in ("new", "revise", "?"):
        return ""
    kind, old, new = split_link(row["link"])
    if kind not in TIES or not old or not new or not old <= OPENING < new <= LENGTH:
        return f"link is {row['link']!r}"
    return ""


def read_rows(text):
    lines = [line for line in text.splitlines() if line.strip()]
    if not lines or tuple(lines[0].split("\t")) != COLUMNS:
        raise ValueError("the first line must hold: " + " ".join(COLUMNS))
    rows = []
    for number, line in enumerate(lines[1:], 2):
        cells = line.split("\t")
        if len(cells) != len(COLUMNS):
            raise ValueError(f"line {number}: {len(cells)} cells, expected {len(COLUMNS)}")
        row = dict(zip(COLUMNS, cells))
        problem = fault(row)
        if problem:
            raise ValueError(f"line {number}: {problem}")
        rows.append(row)
    return rows


def check_design(rows):
    """Stop if a reader met one passage in two versions, or labels contradict."""
    for key, value in ((("passage",), ("cell", "quoted")),
                       (("reader",), ("kind",)),
                       (("reader", "passage"), ("arm", "turn", "pair")),
                       (("reader", "turn"), ("passage",))):
        seen = {}
        for row in rows:
            name = tuple(row[column] for column in key)
            found = tuple(row[column] for column in value)
            if seen.setdefault(name, found) != found:
                raise ValueError(f"{key} {name} has both {seen[name]} and {found}")


# ---------------------------------------------------------------- the definition

def overlap(a, b):
    (low_a, high_a), (low_b, high_b) = span_of(a), span_of(b)
    shared = min(high_a, high_b) - max(low_a, low_b) + 1
    return max(0, shared) / (max(high_a, high_b) - min(low_a, low_b) + 1)


def compare(a, b):
    """Return the outcome for two answers to one card and stage, and what differs."""
    verdicts = {a["verdict"], b["verdict"]}
    if "M" in verdicts:
        return "missing", []
    if verdicts == {"N"}:
        return "none", []
    if "N" in verdicts:
        return "one", []
    names = SLOTS + (("link",) if a["stage"] == "2" else ())
    decided = [name for name in names if "?" not in (a[name], b[name])]
    differ = [name for name in decided if a[name] != b[name]]
    if differ:
        return "conflict", differ
    named = {position(a[name]) for name in ("pred", "subj", "obj")} - {None}
    if ("U" in verdicts or len(decided) < len(names) or len(named) < 2
            or overlap(a, b) < OVERLAP):
        return "open", []
    if a["stage"] == "2" and split_link(a["link"])[0] not in TIES:
        return "unlinked", []
    return "same", []


# ---------------------------------------------------------------- exact statistics

def sign_test(wins, losses):
    """Two-sided exact test on the passages where only one version passed."""
    n = wins + losses
    tail = sum(comb(n, i) for i in range(min(wins, losses) + 1))
    return min(1.0, 2 * tail / 2 ** n)


def at_least(k, n, p):
    return sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


def solve(too_low):
    low, high = 0.0, 1.0
    for _ in range(60):
        middle = (low + high) / 2
        if too_low(middle):
            low = middle
        else:
            high = middle
    return low


def interval(k, n):
    """Exact (Clopper-Pearson) 95% interval for k passes in n."""
    low = 0.0 if k == 0 else solve(lambda p: at_least(k, n, p) < 0.025)
    high = 1.0 if k == n else solve(lambda p: 1 - at_least(k + 1, n, p) > 0.025)
    return low, high


# ---------------------------------------------------------------- the report

def pair_class(kinds):
    if kinds == ["human", "human"]:
        return "two humans"
    if "human" in kinds:
        return "human and machine"
    return "one model twice" if kinds[0] == kinds[1] else "two models"


def score_cards(rows):
    """One entry for each class of pair, passage and arm."""
    answers = defaultdict(dict)
    for row in rows:
        if row["kind"] != "key":
            given = answers[row["pair"], row["passage"], row["arm"]]
            if (row["reader"], row["stage"]) in given:
                raise ValueError(f"{row['reader']} answered {row['passage']} twice")
            given[row["reader"], row["stage"]] = row
    cards = {}
    for (pair, passage, arm), given in sorted(answers.items()):
        readers = sorted({reader for reader, _ in given})
        stages = ("1",) if arm == "L" else ("1", "2")
        if len(readers) != 2 or len(given) != 2 * len(stages):
            raise ValueError(f"{pair} {passage} {arm}: two readers must fill every stage")
        first, second = readers
        group = pair_class([given[first, "1"]["kind"], given[second, "1"]["kind"]])
        if (group, passage, arm) in cards:
            raise ValueError(f"{passage} {arm}: score a second pair in its own file")
        results = {s: compare(given[first, s], given[second, s]) for s in stages}
        opening = results["1"][0] == "same"
        cards[group, passage, arm] = {
            "rows": given,
            "first": first,
            "cell": given[first, "1"]["cell"],
            "results": results,
            "new": all(r["quoted"] == "n" and r["known"] == "n" for r in given.values()),
            "opening": opening,
            "continued": opening and "2" in results and results["2"][0] == "same",
        }
    return cards


def contrast(mine, control, measure, new_only):
    """Compare the written card with one control, passage by passage."""
    tally = Counter()
    for passage in sorted({passage for passage, _ in mine}):
        written, other = mine.get((passage, "W")), mine.get((passage, control))
        if written and other and (not new_only or (written["new"] and other["new"])):
            tally[written[measure], other[measure]] += 1
    wins, losses, total = tally[True, False], tally[False, True], sum(tally.values())
    p = sign_test(wins, losses)
    return {"passages": total, "only_written": wins, "only_control": losses,
            "both": tally[True, True], "neither": tally[False, False], "p": round(p, 6),
            "supported": total >= MIN_PASSAGES and wins > losses and p < ALPHA}


def cell_rates(mine):
    """Pass rates by cell, new passages only. Lists are scored on the opening."""
    passed = defaultdict(list)
    for (_, arm), card in sorted(mine.items()):
        if card["new"]:
            passed[card["cell"], arm].append(card["opening" if arm == "L" else "continued"])
    cells = defaultdict(dict)
    for (cell, arm), marks in sorted(passed.items()):
        low, high = interval(sum(marks), len(marks))
        cells[cell][arm] = {"passed": sum(marks), "cards": len(marks),
                            "low": round(low, 3), "high": round(high, 3)}
    for rates in cells.values():
        written = rates.get("W", {"cards": 0, "low": 0.0})
        rates["a_miss_counts"] = written["cards"] >= MIN_CELL and written["low"] > 0.5
    return dict(cells)


def against_source(mine, key):
    """Of the readings two readers shared, how many match the reading in context."""
    counts = {}
    for name, stage, measure in (("opening", "1", "opening"),
                                 ("continuation", "2", "continued")):
        checked = [(card["rows"][card["first"], stage], key[passage, stage])
                   for (passage, arm), card in sorted(mine.items())
                   if arm == "W" and card[measure] and (passage, stage) in key]
        matching = sum(compare(answer, source)[0] == "same" for answer, source in checked)
        counts[name] = {"shared": len(checked), "matching": matching}
    return counts


def by_half(mine):
    """Stage 1 acceptances in the first and second half of each reader's cards."""
    rows = [row for card in mine.values()
            for (_, stage), row in card["rows"].items() if stage == "1"]
    turns = defaultdict(list)
    for row in rows:
        turns[row["reader"]].append(int(row["turn"]))
    counts = defaultdict(lambda: {"accepted": 0, "cards": 0})
    for row in rows:
        order = sorted(turns[row["reader"]])
        early = 2 * (order.index(int(row["turn"])) + 1) <= len(order)
        cell = counts[row["arm"] + (" first" if early else " second")]
        cell["cards"] += 1
        cell["accepted"] += int(row["verdict"] == "C")
    return dict(sorted(counts.items()))


def report(rows):
    """Return the summary and a table with one line per card and stage."""
    check_design(rows)
    cards = score_cards(rows)
    key = {(r["passage"], r["stage"]): r for r in rows if r["kind"] == "key"}
    summary, table = {}, ["pairs\tpassage\tcell\tarm\tstage\toutcome\tdiffers"]
    for group in sorted({group for group, _, _ in cards}):
        mine = {(p, arm): card for (g, p, arm), card in cards.items() if g == group}
        outcomes, differs = defaultdict(Counter), Counter()
        for (passage, arm), card in sorted(mine.items()):
            for stage, (outcome, slots) in card["results"].items():
                outcomes[f"{arm} {stage}"][outcome] += 1
                differs.update(f"{arm} {stage} {slot}" for slot in slots)
                table.append("\t".join((group, passage, card["cell"], arm, stage,
                                        outcome, ",".join(slots) or "-")))
        comparisons = {
            label: {"opening_over_word_list": contrast(mine, "L", "opening", new_only),
                    "continued_over_exchanged_ending":
                        contrast(mine, "X", "continued", new_only)}
            for label, new_only in (("new_passages", True), ("all_passages", False))}
        summary[group] = {
            "comparisons": comparisons,
            "both_supported": all(result["supported"] for result
                                  in comparisons["new_passages"].values()),
            "cells": cell_rates(mine),
            "shared_readings_against_source": against_source(mine, key),
            "outcomes": {name: dict(count) for name, count in sorted(outcomes.items())},
            "differing_slots": dict(sorted(differs.items())),
            "accepted_by_half": by_half(mine),
        }
    return summary, "\n".join(table) + "\n"


# ---------------------------------------------------------------- assertions

def fails(action, *given):
    try:
        action(*given)
    except ValueError:
        return True
    return False


def verify():
    rows = read_rows(example_text())
    assert len(rows) == 36

    def pick(reader, passage, stage):
        found = [r for r in rows
                 if (r["reader"], r["passage"], r["stage"]) == (reader, passage, stage)]
        assert len(found) == 1
        return found[0]

    def result(row, left=None, **right):
        """Compare a row, with any changes in left, to the same row changed by right."""
        a, b = {**row, **(left or {})}, {**row, **right}
        assert not fault(a) and not fault(b), (fault(a), fault(b))
        assert compare(a, b) == compare(b, a)
        return compare(a, b)

    one, two = pick("r1", "a1", "1"), pick("r1", "a1", "2")
    assert result(one) == ("same", [])
    assert result(two) == ("same", [])

    # Shared topic: the same three words with the roles exchanged.
    assert result(one, subj="6", obj="4") == ("conflict", ["subj", "obj"])
    # Boundaries: 12 of 16 shared words are enough and 11 are not.
    assert result(one, span="1-12") == ("same", [])
    assert result(one, span="1-11") == ("open", [])
    # Speech: the same clause given to another voice, or with another force.
    assert result(one, voice="2") == ("conflict", ["voice"])
    assert result(one, force="ask") == ("conflict", ["force"])
    assert result(one, neg="y") == ("conflict", ["neg"])
    # Subjects: absent for both is no objection, but two words must still be named.
    assert result(one, subj="x") == ("conflict", ["subj"])
    assert result(one, {"subj": "x"}, subj="x") == ("same", [])
    assert result(one, {"subj": "x", "obj": "x"}, subj="x", obj="x") == ("open", [])
    assert result(one, {"subj": "S"}, subj="A") == ("conflict", ["subj"])
    # Ellipsis: an omitted verb is named by the word that supplies it.
    omitted = {"pred": "3", "subj": "18", "obj": "20"}
    assert result(two, omitted, **omitted) == ("same", [])
    assert result(two, omitted, **{**omitted, "pred": "9"}) == ("conflict", ["pred"])
    # Two languages: the sorters decide whether glosses can replace each other.
    assert result(one, sense="b") == ("conflict", ["sense"])
    assert result(one, sense="?") == ("open", [])
    # Continuation: the tie must match in kind and in both words.
    assert result(two, link="why:3>18") == ("conflict", ["link"])
    assert result(two, link="add:6>18") == ("conflict", ["link"])
    assert result(two, link="new") == ("conflict", ["link"])
    assert result(two, {"link": "new"}, link="new") == ("unlinked", [])
    # Verdicts.
    refusal = {name: "-" for name in ANSWER}
    assert result(one, verdict="U") == ("open", [])
    assert result(one, verdict="N", **refusal) == ("one", [])
    assert result(one, {"verdict": "N", **refusal}, verdict="N", **refusal) == ("none", [])
    assert result(one, verdict="M", **refusal) == ("missing", [])

    # Rows and designs that must be refused.
    assert fault({**one, "pred": "17"})
    assert fault({**one, "subj": "-"})
    assert fault({**one, "link": "add:3>18"})
    assert fault({**two, "link": "add:17>18"})
    assert fault({**one, "verdict": "N"})
    assert fails(read_rows, example_text().replace("\t", " "))
    assert fails(check_design, rows + [{**one, "arm": "X"}])
    assert fails(score_cards, rows[1:])
    assert fails(score_cards, rows + [one])

    # Statistics with known answers.
    assert sign_test(0, 0) == 1.0
    assert sign_test(5, 0) == 0.0625
    assert sign_test(6, 0) == sign_test(0, 6) == 0.03125
    assert round(sign_test(10, 2), 4) == 0.0386
    assert 0.515 < interval(10, 12)[0] < 0.517
    assert interval(0, 24)[0] == 0.0 and 0.142 < interval(0, 24)[1] < 0.143

    # The artificial example from end to end.
    summary, table = report(rows)
    assert sorted(summary) == ["one model twice", "two humans"]
    people, machine = summary["two humans"], summary["one model twice"]

    def counts(label, name):
        found = people["comparisons"][label][name]
        return [found[k] for k in ("passages", "only_written", "only_control",
                                   "both", "neither")]

    assert counts("new_passages", "opening_over_word_list") == [2, 1, 0, 0, 1]
    assert counts("new_passages", "continued_over_exchanged_ending") == [2, 1, 1, 0, 0]
    assert counts("all_passages", "opening_over_word_list") == [3, 1, 0, 1, 1]
    assert counts("all_passages", "continued_over_exchanged_ending") == [3, 2, 1, 0, 0]
    assert people["both_supported"] is False
    assert sorted(people["cells"]) == ["ZZ-ar-tale", "ZZ-fa-prayer"]
    assert people["cells"]["ZZ-fa-prayer"]["X"]["passed"] == 1
    assert people["outcomes"]["W 1"] == {"same": 2, "conflict": 1}
    assert people["outcomes"]["X 2"] == {"one": 1, "same": 1, "unlinked": 1}
    assert people["outcomes"]["L 1"] == {"conflict": 1, "open": 1, "same": 1}
    assert people["accepted_by_half"]["L second"] == {"accepted": 2, "cards": 3}
    # Two sessions of one model share a reading that the source does not support.
    assert people["shared_readings_against_source"]["continuation"] == {
        "shared": 1, "matching": 1}
    assert machine["shared_readings_against_source"]["continuation"] == {
        "shared": 1, "matching": 0}
    assert len(table.splitlines()) == 1 + 15 + 2


def main():
    if len(sys.argv) not in (3, 4):
        sys.exit("usage: python3 -B score.py RAW OUT [ANSWERS.tsv]")
    verify()
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    (out / "example.tsv").write_text(example_text(), encoding="utf-8")
    print("All assertions passed.")
    jobs = [("example", example_text())]
    if len(sys.argv) == 4:
        jobs.append(("answers", Path(sys.argv[3]).read_text(encoding="utf-8-sig")))
    for name, text in jobs:
        try:
            summary, table = report(read_rows(text))
        except ValueError as error:
            sys.exit(f"{name}: {error}")
        (out / f"{name}-scores.json").write_text(
            json.dumps(summary, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        (out / f"{name}-cards.tsv").write_text(table, encoding="utf-8")
        note = " (artificial, not a finding)" if name == "example" else ""
        print(f"Wrote {name}-scores.json and {name}-cards.tsv{note}.")


if __name__ == "__main__":
    main()
