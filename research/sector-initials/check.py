"""Exact bounds on consecutive matches between a letter ring and nineteen fields.

Usage: python3 -B check.py RAW OUT

RAW holds forms.tsv. OUT is a directory (check.json is written inside it) or a
file name with a suffix. An existing result is never overwritten.
Use ../alignments/results/placements.json and initial.tsv beside this script.

The argument is in proof.md. Every bound is found by an ordered-subsequence
certificate, audited letter by letter, and recomputed by a table that does not
use the argument. Small artificial cases are also checked by listing every
division. No selected words are printed or saved.
"""

import csv
import json
import sys
import unicodedata
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
PIN = "BB00381"
PRAYER = 5
RINGS = (8, 9, 10)
FIELDS = 19
TARGET = 8
LIMITS = (0, 1, 2, None)  # None: cuts may stand anywhere
REPORTED = {8: 2, 9: 1, 10: 2}  # guided runs stated in bounds-plan.md
ANY = None  # an uncertain ring letter, allowed to match every unit
WAW = "و"
ARTICLE = "ال"
# Alif with hamza above, hamza below or madda becomes alif; alif maqsura becomes ya.
SAME = str.maketrans({"أ": "ا", "إ": "ا",
                      "آ": "ا", "ى": "ي"})


def require(condition, message):
    if not condition:
        raise SystemExit("check failed: " + message)


# Definitions. A division is a list of cuts 0 = c0 < c1 < ... < cK = units.
# Field k holds units c(k-1)+1 to c(k), counted from 1.

def matches(letter, unit):
    return letter is ANY or letter == unit


def filled(text, ring, cuts):
    return [any(matches(letter, unit) for unit in text[cuts[k]:cuts[k + 1]])
            for k, letter in enumerate(ring)]


def longest_run(flags):
    best = run = 0
    for flag in flags:
        run = run + 1 if flag else 0
        best = max(best, run)
    return best


def ranges(guided, units, limit):
    """Lowest and highest place of each cut within the allowed displacement."""
    fields = len(guided) - 1
    low = list(range(fields + 1))
    high = [units - fields + k for k in range(fields + 1)]
    if limit is not None:
        low = [max(a, g - limit) for a, g in zip(low, guided)]
        high = [min(b, g + limit) for b, g in zip(high, guided)]
    low[0] = high[0] = 0
    low[-1] = high[-1] = units
    return low, high


# First method: earliest ordered matches.

def next_match(text, letter, after):
    for position in range(after + 1, len(text) + 1):
        if matches(letter, text[position - 1]):
            return position
    return None


def trace(text, ring, low, high, first):
    """Earliest matches from field `first` until one field cannot be filled.

    The second value is None, or [field, begin, end]: no unit from begin to
    end has the letter needed by that field.
    """
    cut, positions = low[first - 1], []
    for field in range(first, len(ring) + 1):
        position = next_match(text, ring[field - 1], cut)
        if position is None or position > high[field]:
            return positions, [field, cut + 1, high[field]]
        positions.append(position)
        cut = max(low[field], position)
    return positions, None


def witness(low, first, positions, fields):
    """A complete division that attains the traced run."""
    cuts = [0]
    for field in range(1, fields + 1):
        place = field - first
        inside = 0 <= place < len(positions)
        needed = positions[place] if inside else cuts[-1] + 1
        cuts.append(max(low[field], needed))
    return cuts


def audit(text, ring, low, high, longest, starts, cuts):
    """Check the certificate and the witness without searching."""
    require(len(starts) == len(ring), "a starting field is missing")
    for first, (positions, block) in enumerate(starts, 1):
        require(len(positions) <= longest, "a traced run exceeds the bound")
        cut = low[first - 1]
        for field, position in enumerate(positions, first):
            letter = ring[field - 1]
            require(cut < position <= high[field], "a position is out of range")
            require(matches(letter, text[position - 1]), "a position does not match")
            require(not any(matches(letter, unit) for unit in text[cut:position - 1]),
                    "an earlier match was skipped")
            cut = max(low[field], position)
        if block is None:
            require(first + len(positions) - 1 == len(ring), "a trace stopped early")
        else:
            field, begin, end = block
            require(field == first + len(positions), "the wrong field is blocked")
            require(begin == cut + 1 and end == high[field], "the empty stretch is wrong")
            require(not any(matches(ring[field - 1], unit) for unit in text[cut:end]),
                    "a blocked field has a match")
    require(cuts[0] == 0 and cuts[-1] == len(text), "the witness has wrong ends")
    require(len(cuts) == len(ring) + 1, "the witness has the wrong number of fields")
    require(all(a < b for a, b in zip(cuts, cuts[1:])), "the witness has an empty field")
    require(all(a <= c <= b for a, c, b in zip(low, cuts, high)),
            "the witness moves a cut too far")
    require(longest_run(filled(text, ring, cuts)) == longest,
            "the witness does not attain the bound")


def solve(text, ring, guided, limit):
    low, high = ranges(guided, len(text), limit)
    starts = [trace(text, ring, low, high, first)
              for first in range(1, len(ring) + 1)]
    longest = max(len(positions) for positions, _ in starts)
    first = 1 + next(i for i, (positions, _) in enumerate(starts)
                     if len(positions) == longest)
    cuts = witness(low, first, starts[first - 1][0], len(ring))
    audit(text, ring, low, high, longest, starts, cuts)
    return longest, starts, cuts


def fewest_misses(text, ring, guided, limit, length):
    """Fewest unfilled fields in any `length` consecutive fields."""
    low, high = ranges(guided, len(text), limit)
    best = length
    for first in range(1, len(ring) - length + 2):
        least = {0: low[first - 1]}  # misses so far -> lowest possible cut
        for field in range(first, first + length):
            following = {}
            for missed, cut in least.items():
                match = next_match(text, ring[field - 1], cut)
                for total, position in ((missed, match), (missed + 1, cut + 1)):
                    if position is None:
                        continue
                    reached = max(low[field], position)
                    if reached <= high[field] and reached < following.get(total, reached + 1):
                        following[total] = reached
            least = following
        best = min(best, min(least))
    return best


def smallest_move(text, ring, guided, length):
    """Smallest maximum displacement that allows the run, and its cuts."""
    if solve(text, ring, guided, None)[0] < length:
        return None, None
    for limit in range(len(text) - len(ring) + 1):
        longest, _, cuts = solve(text, ring, guided, limit)
        if longest >= length:
            require(max(abs(c - g) for c, g in zip(cuts, guided)) == limit,
                    "the smallest displacement is not attained")
            return limit, cuts
    raise SystemExit("check failed: displacement search ended without a result")


# Second method: tables over every pair of neighbouring cuts.

def prefix_counts(text, ring):
    rows = []
    for letter in ring:
        row = [0]
        for unit in text:
            row.append(row[-1] + int(matches(letter, unit)))
        rows.append(row)
    return rows


def choices(guided, units, limit):
    inner = [[c for c in range(1, units) if limit is None or abs(c - g) <= limit]
             for g in guided[1:-1]]
    return [[0]] + inner + [[units]]


def table_longest(text, ring, guided, limit):
    seen = prefix_counts(text, ring)
    cuts = choices(guided, len(text), limit)
    finish = [set(row) for row in cuts]
    for k in range(len(ring) - 1, -1, -1):
        last = max(finish[k + 1])
        finish[k] = {c for c in cuts[k] if c < last}
    state, longest = {0: 0}, 0
    for k, row in enumerate(seen):
        smallest = min(state)
        state = {c: max((run + 1 if row[c] > row[b] else 0)
                        for b, run in state.items() if b < c)
                 for c in cuts[k + 1] if c > smallest and c in finish[k + 1]}
        longest = max(longest, max(state.values()))
    return longest


def table_misses(text, ring, guided, limit, length):
    seen = prefix_counts(text, ring)
    cuts = choices(guided, len(text), limit)
    best = length
    for first in range(len(ring) - length + 1):
        state = {0: 0}
        for k, row in enumerate(seen):
            inside = first <= k < first + length
            smallest = min(state)
            state = {c: min(missed + int(inside and row[c] == row[b])
                            for b, missed in state.items() if b < c)
                     for c in cuts[k + 1] if c > smallest}
        best = min(best, state[len(text)])
    return best


def table_move(text, ring, guided, length):
    seen = prefix_counts(text, ring)
    cuts = choices(guided, len(text), None)
    best = None
    for first in range(len(ring) - length + 1):
        state = {0: 0}
        for k, row in enumerate(seen):
            inside = first <= k < first + length
            following = {}
            for c in cuts[k + 1]:
                options = [moved for b, moved in state.items()
                           if b < c and (not inside or row[c] > row[b])]
                if options:
                    following[c] = max(min(options), abs(c - guided[k + 1]))
            state = following
        if len(text) in state and (best is None or state[len(text)] < best):
            best = state[len(text)]
    return best


def measure(text, ring, guided, limit, length):
    """Both methods for one displacement limit."""
    longest, starts, cuts = solve(text, ring, guided, limit)
    misses = fewest_misses(text, ring, guided, limit, length)
    require(longest == table_longest(text, ring, guided, limit),
            "the two methods give different runs")
    require(misses == table_misses(text, ring, guided, limit, length),
            "the two methods give different mismatches")
    require((misses == 0) == (longest >= length), "run and mismatches conflict")
    return longest, misses, starts, cuts


def move(text, ring, guided, length):
    limit, cuts = smallest_move(text, ring, guided, length)
    require(limit == table_move(text, ring, guided, length),
            "the two methods give different displacements")
    return limit, cuts


# Artificial cases.

def rehearse():
    """Compare both methods with a list of every division."""
    cases = 0
    for units, fields, length, marks in ((6, 3, 2, ("a", "b", ANY)),
                                         (6, 4, 3, ("a", "b"))):
        every = [(0,) + inner + (units,)
                 for inner in combinations(range(1, units), fields - 1)]
        distance = {(g, c): max(abs(x - y) for x, y in zip(g, c))
                    for g in every for c in every}
        for rest in product("ab", repeat=units - 1):
            text = ("a",) + rest
            for ring in product(marks, repeat=fields):
                score = {}
                for cuts in every:
                    flags = filled(text, ring, cuts)
                    score[cuts] = (longest_run(flags),
                                   min(flags[i:i + length].count(False)
                                       for i in range(fields - length + 1)))
                for guided in every:
                    for limit in LIMITS:
                        near = [score[c] for c in every
                                if limit is None or distance[guided, c] <= limit]
                        found = measure(text, ring, guided, limit, length)
                        require(found[0] == max(run for run, _ in near),
                                "exhaustive run differs")
                        require(found[1] == min(missed for _, missed in near),
                                "exhaustive mismatches differ")
                    reach = [distance[guided, c] for c in every
                             if score[c][0] >= length]
                    require(move(text, ring, guided, length)[0] ==
                            (min(reach) if reach else None),
                            "exhaustive displacement differs")
                    cases += 1
    return cases


def planted():
    """Nineteen fields whose matches all begin after a shift of three units."""
    ring = [str(k) for k in range(1, FIELDS + 1)]
    text = ["x"] * 80
    for k in range(1, FIELDS + 1):
        text[4 * k + 2] = str(k)  # unit 4k+3, counted from 1
    guided = [4 * k for k in range(FIELDS)] + [80]
    for limit in LIMITS:
        expected = (FIELDS, 0) if limit is None else (1, TARGET - 1)
        require(measure(text, ring, guided, limit, TARGET)[:2] == expected,
                "planted run differs")
    require(move(text, ring, guided, TARGET)[0] == 3, "planted displacement differs")


# Source material.

def bare(token):
    """Remove marks and tatweel, then apply the two spelling rules in SAME."""
    text = unicodedata.normalize("NFC", token)
    kept = "".join(ch for ch in text
                   if ch != "ـ" and unicodedata.category(ch) not in ("Mn", "Cf"))
    return kept.translate(SAME)


def read_rows(path):
    wanted = {str(number) for number in (PRAYER,) + RINGS}
    rows = {}
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            if not line.startswith(PIN + "\t"):
                continue
            fields = line.rstrip("\r\n").split("\t")
            tokens = [token for token in fields[2:] if token]
            if len(fields) < 3 or fields[1] not in wanted or not tokens:
                continue
            number = int(fields[1])
            require(number not in rows, "paragraph %d occurs twice" % number)
            rows[number] = tokens
    require(len(rows) == len(wanted), "a required paragraph is missing")
    return rows


def compare_tables(rows):
    """If the study tables are beside the script, they must equal the source."""
    compared = []
    for name in ("line.tsv", "bands.tsv"):
        path = HERE / name
        if not path.exists():
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                pin, number, *tokens = line.split("\t")
                require(pin == PIN and rows.get(int(number)) == tokens,
                        "%s differs from forms.tsv" % name)
        compared.append(name)
    return compared


def prepare(rows):
    words = rows[PRAYER]
    with open(HERE / "initial.tsv", encoding="utf-8", newline="") as handle:
        parse = list(csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE))
    with open(HERE.parent / "alignments/results/placements.json", encoding="utf-8") as handle:
        sectors = json.load(handle)["sectors"]
    require([row["index"] for row in parse] ==
            [str(i) for i in range(1, len(words) + 1)],
            "initial.tsv does not number the prayer's words")
    require([sector["sector"] for sector in sectors] == list(range(1, FIELDS + 1)),
            "placements.json does not list nineteen fields in order")

    text, ends = [], []
    for index, (word, row) in enumerate(zip(words, parse), 1):
        letters = bare(word)
        require(letters, "word %d has no letters" % index)
        require(row["conjunction"] in ("waw", "-") and row["article"] in ("0", "1"),
                "unknown label at word %d" % index)
        if row["conjunction"] == "waw":
            require(letters == WAW, "word %d is not a detached waw" % index)
            continue
        if row["article"] == "1":
            require(letters.startswith(ARTICLE) and len(letters) > 2,
                    "word %d has no article" % index)
            letters = letters[2:]
        text.append(letters[0])
        ends.append(index)
    require(ends and ends[-1] == len(words), "the prayer ends in a detached waw")

    guided = [0]
    for sector in sectors:
        require(sector["outer_end"] in ends, "a guided cut splits a unit")
        guided.append(ends.index(sector["outer_end"]) + 1)
        require(guided[-1] - guided[-2] == sector["outer_joined"] > 0,
                "guided unit counts disagree")
    require(guided[-1] == len(text), "the guided division is incomplete")

    rings, uncertain = {}, {}
    for column, number in enumerate(RINGS):
        ring = [bare(token) for token in rows[number][:FIELDS]]
        require(len(ring) == FIELDS and all(len(letter) == 1 for letter in ring),
                "paragraph %d does not begin with nineteen letters" % number)
        require(ring == [sector["transcription"][column] for sector in sectors],
                "paragraph %d differs from placements.json" % number)
        rings[number] = ring
        uncertain[number] = [k for k, sector in enumerate(sectors, 1)
                             if sector["guided_caution"][column]]
    return text, guided, rings, uncertain


# Report.

def name(limit):
    return "all" if limit is None else str(limit)


def destination(out):
    if out.is_dir() or (not out.exists() and not out.suffix):
        out.mkdir(parents=True, exist_ok=True)
        out = out / "check.json"
    require(not out.exists() or out.stat().st_size == 0,
            "%s already exists and will not be overwritten" % out)
    out.parent.mkdir(parents=True, exist_ok=True)
    return out


def analyse(text, ring, guided):
    limits = {}
    for limit in LIMITS:
        longest, misses, starts, cuts = measure(text, ring, guided, limit, TARGET)
        limits[name(limit)] = {
            "longest_run": longest,
            "fewest_mismatches_in_eight": misses,
            "cuts_attaining_run": cuts,
            "certificate": [{"first_field": first, "earliest_units": positions,
                             "blocked_field_and_empty_stretch": block}
                            for first, (positions, block) in enumerate(starts, 1)],
        }
    limit, cuts = move(text, ring, guided, TARGET)
    return {"displacement": limits,
            "smallest_displacement_for_eight": limit,
            "cuts_attaining_eight": cuts}


def main(arguments):
    require(len(arguments) == 2, "usage: python3 -B check.py RAW OUT")
    raw, out = Path(arguments[0]), destination(Path(arguments[1]))
    planted()
    cases = rehearse()
    rows = read_rows(raw / "forms.tsv")
    compared = compare_tables(rows)
    text, guided, rings, uncertain = prepare(rows)

    report = {
        "scope": "Sensitivity of run length to the placement of cuts. "
                 "The cuts shown are witnesses for a bound, not proposed readings.",
        "source": {"pin": PIN, "prayer_paragraph": PRAYER, "words": len(rows[PRAYER]),
                   "units": len(text), "tables_compared": compared},
        "guided_cuts_in_units": guided,
        "artificial_cases_listed_exhaustively": cases,
        "rings": {},
    }
    print("artificial cases checked: %d" % cases)
    print("units: %d; displacement in units" % len(text))
    print("ring  letters     longest run 0/1/2/all  mismatches in 8, 0/1/2/all  move for 8")
    for number in RINGS:
        ring = rings[number]
        relaxed = [ANY if k in uncertain[number] else letter
                   for k, letter in enumerate(ring, 1)]
        entry = {"uncertain_fields": uncertain[number],
                 "literal": analyse(text, ring, guided),
                 "optimistic": analyse(text, relaxed, guided)}
        guided_run = entry["literal"]["displacement"]["0"]["longest_run"]
        entry["guided_run_in_plan"] = REPORTED[number]
        entry["guided_run_agrees_with_plan"] = guided_run == REPORTED[number]
        report["rings"][str(number)] = entry
        for label in ("literal", "optimistic"):
            limits = entry[label]["displacement"].values()
            runs = "/".join(str(item["longest_run"]) for item in limits)
            misses = "/".join(str(item["fewest_mismatches_in_eight"]) for item in limits)
            needed = entry[label]["smallest_displacement_for_eight"]
            print("%-4d  %-10s  %-21s  %-26s  %s" % (
                number, label, runs, misses,
                "impossible" if needed is None else needed))
        if not entry["guided_run_agrees_with_plan"]:
            print("      note: guided literal run differs from bounds-plan.md (%d)"
                  % REPORTED[number])

    with open(out, "w", encoding="utf-8") as handle:
        json.dump(report, handle, ensure_ascii=False, indent=1)
        handle.write("\n")
    print("written: %s" % out)


if __name__ == "__main__":
    main(sys.argv[1:])
