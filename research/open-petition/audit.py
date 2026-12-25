#!/usr/bin/env python3
"""Recompute the figures in review.md from the two frozen result folders.

    python3 -B audit.py FOLDER

FOLDER holds initial/ and reserved/, each with summary.json and positions.csv.
Reads those four files and prints. Writes nothing and starts no other program.
"Points" are percentage points of joins held open.
"""

import csv
import json
import math
import os
import random
import sys
from collections import Counter, defaultdict

PARTS = ("initial", "reserved")
SPANS = ("1-8 words", "9-16 words", "17-32 words", "33-64 words")
FOUR = (8, 16, 32, 64)               # the plan's bands, by upper edge
FIVE = (8, 16, 22, 32, 64)           # the same, with 17-32 cut as in notes.md
EXACT = tuple(range(1, 65))          # one cell for each word distance
PAIR = ("carried", "repeated")
BARE = "repeated without by-phrase"
DRAWS, SEED = 1000, "petition audit"
FRAGILE = ("BH00361", "BH00247", "BH07721")   # chosen after seeing the cells, to stress the result


# ---------------------------------------------------------------- reading

def load(folder, part):
    with open(os.path.join(folder, part, "summary.json"), encoding="utf-8") as handle:
        summary = json.load(handle)
    rows = []
    with open(os.path.join(folder, part, "positions.csv"), encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            rows.append({
                "work": row["pin"], "author": row["author"], "form": row["form"],
                "paragraph": row["paragraph"], "opening": int(row["opening_word"]),
                "join": int(row["join_word"]), "gap": int(row["words_between"]),
                "request": int(row["request_word"]) if row["request_word"] else None,
                "before": int(row["complete_before_join"]), "held": int(row["held_open"])})
    return summary, rows


def cell_of(gap, edges):
    return next(place for place, high in enumerate(edges) if gap <= high)


# ---------------------------------------------------------------- measuring

def by_work(rows, edges, one_vote=False):
    """For each work, its [joins, held open] in every (form, distance cell)."""
    table = defaultdict(dict)
    for row in rows:
        cell = table[row["work"]].setdefault((row["form"], cell_of(row["gap"], edges)), [0, 0])
        cell[0] += 1
        cell[1] += row["held"]
    if one_vote:
        for work in table:
            table[work] = {key: [1, held / joins] for key, (joins, held) in table[work].items()}
    return table


def add_up(table, works=None):
    cells = {}
    for work in table if works is None else works:
        for key, (joins, held) in table[work].items():
            cell = cells.setdefault(key, [0, 0])
            cell[0] += joins
            cell[1] += held
    return cells


def shared_places(cells):
    return sorted(place for form, place in cells if form == PAIR[0] and (PAIR[1], place) in cells)


def compare(cells):
    """Carried minus repeated with the plan's weights, and each cell's contribution."""
    gains, weight = {}, 0.0
    for place in shared_places(cells):
        (n1, held1), (n2, held2) = cells[PAIR[0], place], cells[PAIR[1], place]
        w = n1 * n2 / (n1 + n2)
        gains[place] = w * (held1 / n1 - held2 / n2)
        weight += w
    if not weight:
        return None, {}
    return sum(gains.values()) / weight, {place: gain / weight for place, gain in gains.items()}


def interval(table, label):
    """Middle 95 per cent after drawing whole works with replacement."""
    works, rng, values = sorted(table), random.Random(SEED + " " + label), []
    for _ in range(DRAWS):
        value = compare(add_up(table, rng.choices(works, k=len(works))))[0]
        if value is not None:
            values.append(value)
    values.sort()
    return values[int(0.025 * len(values))], values[min(len(values) - 1, int(0.975 * len(values)))]


def without_each(table):
    """The lowest and highest difference after removing one work."""
    results = []
    for work in sorted(table):
        value = compare(add_up(table, [other for other in table if other != work]))[0]
        if value is not None:
            results.append((value, work))
    return min(results), max(results)


def same_distance_test(cells):
    """Mantel-Haenszel test: is held-open unrelated to form within each cell? Joins as independent."""
    top = variance = 0.0
    for place in shared_places(cells):
        (n1, held1), (n2, held2) = cells[PAIR[0], place], cells[PAIR[1], place]
        n, held = n1 + n2, held1 + held2
        top += held1 - n1 * held / n
        variance += n1 * n2 * held * (n - held) / (n * n * (n - 1))
    z = top / math.sqrt(variance)
    return z, math.erfc(abs(z) / math.sqrt(2))


def points(value):
    return "none" if value is None else "%+.1f" % (100 * value)


def share(values):
    values = list(values)
    return "%d of %d (%.1f%%)" % (sum(values), len(values), 100 * sum(values) / len(values)) \
        if values else "none"


# ---------------------------------------------------------------- reports

def check_tables(part, summary, rows):
    """Do the positions agree with the summary and with the definition of held open?"""
    problems = []
    for row in rows:
        reach = row["request"] is not None and 0 < row["request"] - row["join"] <= 64
        if row["gap"] != row["join"] - row["opening"]:
            problems.append("distance: " + row["work"])
        if row["held"] != int(reach and not row["before"]):
            problems.append("held open: " + row["work"])
    for author, result in summary["authors"].items():
        mine = [row for row in rows if row["author"] == author]
        cells = add_up(by_work(mine, FOUR))
        for form in PAIR + (BARE, "parallel only"):
            for place, span in enumerate(SPANS):
                joins, held = cells.get((form, place), (0, 0))
                stated = result["forms"][form]["by distance"][span]
                rate = round(held / joins, 3) if joins else None
                if (joins, rate) != (stated["units"], stated["held open"]):
                    problems.append("%s %s %s" % (author, form, span))
        value = compare(cells)[0]
        stated = result["differences"]["carried minus repeated"]["difference"]
        if (None if value is None else round(value, 3)) != stated:
            problems.append(author + " main difference")
    print("%s: %d rows, %d disagreements %s" % (part, len(rows), len(problems), problems[:5]))


def score_ten(summary, rows):
    result = summary["authors"]["BH"]
    gaps = {name: {key: 100 * value for key, value in item.items()}
            for name, item in result["differences"].items()}
    main = gaps["carried minus repeated"]
    mine = [row for row in rows if row["author"] == "BH"]
    cells = add_up(by_work(mine, FOUR))
    parts = compare(cells)[1]
    (n1, held1), (n2, held2) = cells["carried", 2], cells["repeated", 2]
    band = 100 * (held1 / n1 - held2 / n2)
    near = [row["held"] for row in mine if row["form"] == "repeated" and row["gap"] <= 16]
    far = [row["held"] for row in mine if row["form"] == "repeated" and row["gap"] > 16]
    still = 100 * result["main difference under other choices"]["still open at the join"]
    mixed = 100 * result["clauses shuffled"]["share reaching the real order"]
    none = gaps["carried minus no join yet"]["difference"]
    verb = gaps["repeated minus no join yet"]["difference"]
    pairs = gaps["carried minus parallel only"]["difference"]
    lines = (
        ("main difference", "+3 to +19.5", "%+.1f" % main["difference"],
         3 <= main["difference"] <= 19.5),
        ("sign and interval", "positive, above 0", "%+.1f to %+.1f" % (main["low"], main["high"]),
         main["difference"] > 0 and main["low"] > 0),
        ("17-32 words alone", "+15 to +52, largest", "%+.1f; %s" % (
            band, ", ".join(points(parts[place]) for place in sorted(parts))),
         15 <= band <= 52 and max(parts, key=lambda place: abs(parts[place])) == 2),
        ("repeated, 1-16 words", "at least 75%", share(near), sum(near) >= 0.75 * len(near)),
        ("repeated, 17-64 words", "at most 8%", share(far), sum(far) <= 0.08 * len(far)),
        ("still open at the join", "-10 to +10", "%+.1f" % still, -10 <= still <= 10),
        ("carried minus no join", "+20 to +30", "%+.1f" % none, 20 <= none <= 30),
        ("repeated minus no join", "0 to +13", "%+.1f" % verb, 0 <= verb <= 13),
        ("carried minus parallel", "+53 to +79", "%+.1f" % pairs, 53 <= pairs <= 79),
        ("shuffles reaching it", "at most 5%", "%.1f%%" % mixed, mixed <= 5))
    for number, (name, forecast, found, met) in enumerate(lines, 1):
        print("%2d  %-23s %-20s %-34s %s" % (number, name, forecast, found, "met" if met else "MISSED"))
    print("    verdict of the fixed rule: %s (forecast: undecided)" % result["verdict"])


def outside_the_ten(tables):
    """The Bab's repeated joins (forecast: about 5, range 1-10), and repeats while still open."""
    works = {}
    for part in PARTS:
        repeats = [row for row in tables[part][1]
                   if row["author"] == "BB" and row["form"] == "repeated"]
        works[part] = Counter(row["work"] for row in repeats)
        print("BB repeated, %s: %d joins in %d works; most from %s; held open %s" % (
            part, len(repeats), len(works[part]), works[part].most_common(2),
            share(row["held"] for row in repeats)))
    both = works["initial"] + works["reserved"]
    print("BB repeated, both parts: %d joins in %d works" % (sum(both.values()), len(both)))
    for part in PARTS:
        still = [row for row in tables[part][1]
                 if row["author"] == "BH" and row["form"] in PAIR and not row["before"]]
        print("BH %s, repeated among joins still open, by band: %s" % (part, "; ".join(
            share(row["form"] == "repeated" for row in still if cell_of(row["gap"], FOUR) == place)
            for place in range(4))))
        for form in PAIR:
            print("BH %s, %s and still open, then completed: %s" % (
                part, form, share(row["held"] for row in still if row["form"] == form)))
        met = {(row["work"], row["paragraph"], row["request"]) for row in still
               if row["form"] == "repeated" and row["held"]}
        print("BH %s, separate requests behind held-open repeats: %d" % (part, len(met)))


def within_works(part, rows):
    """Works that have both forms in the same band: which form is held open more?"""
    signs = Counter()
    for cells in by_work(rows, FOUR).values():
        places = shared_places(cells)
        if places:
            value = compare(cells)[0]
            signs["carried" if value > 0 else "repeated" if value < 0 else "tie"] += 1
    print("%s: works with both forms in one band: %s" % (part, dict(signs)))


def distance(tables):
    found, joined = {}, {}
    for part in PARTS:
        everything = [row for row in tables[part][1] if row["author"] == "BH"]
        rows = [row for row in everything if row["form"] in PAIR]
        held = {form: [row["held"] for row in rows if row["form"] == form] for form in PAIR}
        raw = sum(held[PAIR[0]]) / len(held[PAIR[0]]) - sum(held[PAIR[1]]) / len(held[PAIR[1]])
        print("\n%s part, Baha'u'llah" % part)
        print("  no matching                     %s" % points(raw))
        for name, edges, one_vote in (("the plan's four bands", FOUR, False),
                                      ("17-32 cut at 22/23", FIVE, False),
                                      ("exact distance", EXACT, False),
                                      ("exact distance, one vote", EXACT, True)):
            table = by_work(rows, edges, one_vote)
            value = compare(add_up(table))[0]
            low, high = interval(table, part + name)
            found[part, name] = value, low
            print("  %-30s  %s  interval %s to %s" % (name, points(value), points(low), points(high)))
        lowest, highest = without_each(table)
        print("  one vote, one work removed      %s (%s) to %s (%s)" % (
            points(lowest[0]), lowest[1], points(highest[0]), highest[1]))
        if part == "reserved":
            left = compare(add_up(table, [work for work in table if work not in FRAGILE]))[0]
            print("  one vote, without %s  %s" % (", ".join(FRAGILE), points(left)))
        cells = add_up(by_work(rows, EXACT))
        places = shared_places(cells)
        print("  joins with a partner at the same distance: %s" % ", ".join(
            "%s %d of %d" % (form, sum(cells[form, place][0] for place in places), len(held[form]))
            for form in PAIR))
        print("  same-distance test: z = %.2f, p = %.3f" % same_distance_test(cells))
        joined.update({(form, (part, place)): cell for (form, place), cell in cells.items()})
        for place, span in enumerate(SPANS):
            words = [[row["gap"] for row in rows if row["form"] == form
                      and cell_of(row["gap"], FOUR) == place] for form in PAIR]
            print("  mean distance in %-12s carried %.1f, repeated %.1f" % (
                (span,) + tuple(sum(group) / len(group) for group in words)))
        merged = [dict(row, form="repeated") if row["form"] == BARE else row for row in everything]
        print("  four bands, bare verbs counted as repeated: %s" % points(
            compare(add_up(by_work(merged, FOUR)))[0]))
        within_works("  " + part, rows)
    print("\nboth parts, exact distance: %s" % points(compare(joined)[0]))
    print("both parts, same-distance test: z = %.2f, p = %.3f" % same_distance_test(joined))
    return found


def reading(found):
    """The rule written down in review.md before the diagnostic was worked out."""
    name = "exact distance, one vote"
    value, low = found["reserved", name]
    if value <= 0 or low <= 0:
        print("CHANGE OF MIND: withdraw the claim that the reserved difference goes beyond distance.")
    elif found["initial", name][0] <= 0 or found["initial", name][1] <= 0:
        print("Direction beyond distance: supported in the reserved part, not in the initial part.")
    else:
        print("Direction beyond distance: supported in both parts.")
    if value >= 0.15:
        print("Size: at least 15 points; the bands were hiding the effect.")
    elif value < found["reserved", "the plan's four bands"][0] / 2:
        print("Size: under half the banded figure; mostly an artefact of the bands.")
    else:
        print("Size: at least half the banded figure, and below 15 points.")


def main(argv):
    if len(argv) != 2:
        sys.exit("usage: python3 -B audit.py FOLDER")
    tables = {part: load(argv[1], part) for part in PARTS}
    print("1. TABLES AGAINST SUMMARIES")
    for part in PARTS:
        check_tables(part, *tables[part])
    print("\n2. THE TEN RESERVED PREDICTIONS")
    score_ten(*tables["reserved"])
    print("\n3. OUTSIDE THE TEN")
    outside_the_ten(tables)
    print("\n4. DISTANCE, BANDS AND REPEATED WORKS")
    found = distance(tables)
    print("\n5. READING FIXED IN ADVANCE")
    reading(found)


if __name__ == "__main__":
    main(sys.argv)
