#!/usr/bin/env python3
"""Independent check of the BB00675 survey. See review.md.

    python3 -B check.py RAW OUT

Four questions, each of which can come out against the survey:

1. Completeness. Do forms.tsv, records.csv and records.tsv agree record by
   record? The survey asserted the grand total of tokens and the presence of
   the two BB00675 paragraphs, nothing finer.
2. Boundaries. Do the letter counts of BB00675 fit the six reported windows,
   and which windows leave part of the line out?
3. Missed places. Does either line of BB00675 occur elsewhere? The query here
   is the inventory text, not the Princeton transcription. There is no filter,
   no word-boundary rule and no paragraph limit, and every separate place is
   listed instead of the best one in each paragraph.
4. Threshold. How close does unrelated text come? The nearest distances in all
   other records are tabulated, with the same words in reverse order beside
   them.

This cannot test whether BB00675 comes from the poem: no poem text is in RAW.
Finding BB00675 with its own words is only a check that the search works.

Python 3.9 standard library, offline. Existing files are never overwritten.
"""

import csv
import random
import sys
import unicodedata
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import groupby
from pathlib import Path

TARGET = "BB00675"
SURVEY_TOKENS = 8260110      # asserted in full.py
NEARBY = 4                   # words tried either side in survey_rule()
OUTPUTS = ["report.txt", "completeness.csv", "boundaries.csv", "places.csv",
           "nearest.csv"]

# From matches.csv: paragraph, version, cell, first word, last word, edits, length
REPORTED = [
    (1, "first", 3, 1, 11, 1, 45),
    (1, "second", 3, 1, 11, 1, 45),
    (1, "third", 3, 1, 11, 1, 45),
    (2, "first", 55, 1, 9, 9, 36),
    (2, "second", 30, 1, 10, 9, 41),
    (2, "third", 71, 1, 9, 8, 40),
]
# From one.tsv, two.tsv and three.tsv: edits and longer length, whole line
WHOLE = {
    (1, "first"): (1, 45), (1, "second"): (1, 45), (1, "third"): (1, 45),
    (2, "first"): (13, 41), (2, "second"): (9, 41), (2, "third"): (9, 41),
}

# The equivalences documented in align.py, written out again.
SAME = {
    "ى": "ي",  # alef maksura    -> yeh
    "ی": "ي",  # Farsi yeh       -> yeh
    "ک": "ك",  # keheh           -> kaf
    "ٱ": "ا",  # alef wasla      -> alef
    "ہ": "ه",  # heh goal        -> heh
    "ھ": "ه",  # heh doachashmee -> heh
    "ە": "ه",  # ae              -> heh
}
FOLDED = {}


def fold(word):
    """Letters only, with marks removed and the pairs in SAME joined."""
    if word not in FOLDED:
        FOLDED[word] = "".join(
            SAME.get(c, c) for c in unicodedata.normalize("NFKD", word)
            if unicodedata.category(c) in ("Lo", "Ll", "Lu"))
    return FOLDED[word]


def join(words):
    return "".join([fold(w) for w in words])


# ---------------------------------------------------------------- 1. files

def paragraphs(path):
    """Yield (pin, paragraph number, words as written)."""
    with path.open(encoding="utf-8-sig", newline="\n") as handle:
        for line in handle:
            fields = line.rstrip("\r\n").split("\t")
            if len(fields) >= 3 and any(fields[2:]):
                yield fields[0], int(fields[1]), fields[2:]


def whole_number(text):
    return int(text) if text.isdigit() else text


def completeness(raw):
    sizes, numbers = defaultdict(list), defaultdict(list)
    blocks, target, last = Counter(), {}, None
    for pin, number, words in paragraphs(raw / "forms.tsv"):
        if pin != last:
            blocks[pin] += 1
            last = pin
        sizes[pin].append(len(words))
        numbers[pin].append(number)
        if pin == TARGET:
            target[number] = words

    problems = []

    def compare(pin, item, forms, other):
        if forms != other:
            problems.append([pin, item, forms, other])

    for pin, found in numbers.items():
        compare(pin, "blocks of rows in forms.tsv", blocks[pin], 1)
        for expected, number in enumerate(found, 1):
            if number != expected:
                problems.append([pin, "first paragraph number out of sequence",
                                 number, expected])
                break

    meta = {}
    with (raw / "records.csv").open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            pin = row["pin"]
            meta[pin] = row
            here = sizes.get(pin, [])
            compare(pin, "words, records.csv", sum(here), whole_number(row["words"]))
            compare(pin, "paragraphs, records.csv", len(here),
                    whole_number(row["paragraphs"]))

    seen = set()
    with (raw / "records.tsv").open(encoding="utf-8-sig", newline="\n") as handle:
        for line in handle:
            fields = line.split()
            if not fields:
                continue
            pin, count = fields[0], int(fields[4])
            endings = {int(x) for x in fields[5:5 + count]}
            total = int(fields[5 + count])
            seen.add(pin)
            here = sizes.get(pin, [])
            compare(pin, "tokens, records.tsv", sum(here), total)
            compare(pin, "ids present against total, records.tsv",
                    len(fields) - 6 - count, total)
            running, mine = 0, set()
            for size in here:
                running += size
                mine.add(running)
            if mine != endings - {0}:
                problems.append([pin, "paragraph endings differ, records.tsv",
                                 len(mine), len(endings - {0})])

    for pin in sizes:
        if pin not in meta:
            problems.append([pin, "absent from records.csv", sum(sizes[pin]), "-"])
        if pin not in seen:
            problems.append([pin, "absent from records.tsv", sum(sizes[pin]), "-"])

    totals = {
        "records": len(sizes),
        "paragraphs": sum(len(s) for s in sizes.values()),
        "tokens": sum(sum(s) for s in sizes.values()),
    }
    return problems, totals, meta, target


# ----------------------------------------------------------- 2. boundaries

def geometry(target):
    rows = []
    for paragraph, version, cell, first, last, edits, length in REPORTED:
        sizes = [len(fold(w)) for w in target[paragraph]]
        window, whole = sum(sizes[first - 1:last]), sum(sizes)
        whole_edits, whole_length = WHOLE[paragraph, version]
        rows.append([
            paragraph, version, cell, "%d-%d" % (first, last), len(sizes),
            window, whole, whole - window,
            # The length is the longer of window and cell pair, so a shorter
            # window reveals the exact size of the cell pair.
            str(length) if window < length else "<=%d" % length,
            "%d/%d" % (edits, length), length // 4 - edits,
            "yes" if 4 * edits <= length else "no",
            "%d/%d" % (whole_edits, whole_length),
            "yes" if 4 * whole_edits <= whole_length else "no",
            "yes" if window <= length and whole <= whole_length else "NO",
        ])
    return rows


# --------------------------------------------------------------- 3. search

def table(pattern, text, free_start):
    """Textbook edit distance, one value for every end position in text.

    free_start=False: distance from pattern to text[:end].
    free_start=True:  distance to the best stretch of text ending there.
    """
    column = list(range(len(pattern) + 1))
    ends = [column[-1]]
    for place, letter in enumerate(text, 1):
        new = [0 if free_start else place]
        for j, wanted in enumerate(pattern, 1):
            new.append(min(new[-1] + 1, column[j] + 1,
                           column[j - 1] + (wanted != letter)))
        column = new
        ends.append(column[-1])
    return ends


class Lanes(dict):
    """Look up which queries own a set of top bits."""

    def __init__(self, tops):
        super().__init__()
        self.tops = tops

    def __missing__(self, mask):
        self[mask] = tuple(i for i, t in enumerate(self.tops) if mask & t)
        return self[mask]


def build(patterns):
    """Lay the queries side by side in one integer, a spare bit after each."""
    masks, full, tops, place = {}, 0, [], 0
    for pattern in patterns:
        for j, letter in enumerate(pattern):
            masks[letter] = masks.get(letter, 0) | (1 << (place + j))
        full |= ((1 << len(pattern)) - 1) << place
        tops.append(1 << (place + len(pattern) - 1))
        place += len(pattern) + 1
    return masks, full, sum(tops), Lanes(tops)


def search(text, engine, lengths, cuts):
    """Score every query at every letter of text, without a filter.

    Myers's bit-parallel form of table(..., free_start=True).
    Returns the least distance for each query, and one (query, distance, end)
    for each unbroken run of end positions at or under that query's cut.
    """
    masks, full, top, lanes = engine
    now, best = list(lengths), list(lengths)
    current = [None] * len(lengths)
    runs = []
    plus, minus = full, 0
    for end, letter in enumerate(text, 1):
        equal = masks.get(letter, 0)
        xv = equal | minus
        xh = ((((equal & plus) + plus) ^ plus) | equal) & full
        up = minus | (full ^ (xh | plus))
        down = plus & xh
        for i in lanes[up & top]:
            now[i] += 1
            if current[i] is not None and now[i] > cuts[i]:
                runs.append((i,) + current[i])
                current[i] = None
        for i in lanes[down & top]:
            now[i] -= 1
            if now[i] < best[i]:
                best[i] = now[i]
            if now[i] <= cuts[i] and (current[i] is None
                                      or now[i] < current[i][0]):
                current[i] = (now[i], end)
        up = (up << 1) & full
        down = (down << 1) & full
        plus = down | (full ^ (xv | up))
        minus = up & xv
    runs.extend((i,) + run for i, run in enumerate(current) if run is not None)
    return best, runs


def locate(query, text, starts, edits, end):
    """First and last word of the stretch that ends at this letter."""
    piece = text[max(0, end - len(query) - edits):end]
    costs = table(query[::-1], piece[::-1], False)
    size = min((j for j, cost in enumerate(costs) if cost == edits),
               key=lambda j: (abs(j - len(query)), j))
    return (bisect_right(starts, end - size) - 1,
            bisect_right(starts, end - 1) - 1)


def survey_rule(query, words, first, last):
    """Best nearby window under the survey's own rule, or None.

    Whole words, one paragraph, edits at most a quarter of the longer string.
    """
    best = None
    for u in range(max(0, first - NEARBY), min(len(words), first + NEARBY + 1)):
        for v in range(max(u, last - NEARBY), min(len(words), last + NEARBY + 1)):
            if words[u][0] != words[v][0]:
                continue
            window = join(w for _, _, w in words[u:v + 1])
            longer = max(len(query), len(window))
            if 4 * abs(len(query) - len(window)) > longer:
                continue
            edits = table(query, window, False)[-1]
            if 4 * edits <= longer:
                row = (Fraction(edits, longer), edits, u, v, longer)
                if best is None or row < best:
                    best = row
    return best


def halves(words):
    """Divide at the word boundary nearest the middle letter; earlier if tied.

    This is a neutral split. It need not be the metrical one.
    """
    sizes = [len(fold(w)) for w in words]
    cut = min(range(1, len(words)),
              key=lambda k: abs(2 * sum(sizes[:k]) - sum(sizes)))
    return words[:cut], words[cut:]


def make_queries(target):
    queries = []
    for number in (1, 2):
        line = target[number]
        left, right = halves(line)
        for name, words in (("line%d" % number, line),
                            ("line%d-a" % number, left),
                            ("line%d-b" % number, right)):
            for kind, order in (("text", words), ("reversed", words[::-1])):
                letters = join(order)
                whole = words is line
                # If 4e <= longer and e >= longer - n, then e <= n/3. The cut
                # for a line therefore admits all that the survey rule admits.
                queries.append({
                    "name": name, "kind": kind, "whole": whole,
                    "letters": letters,
                    "cut": len(letters) // (3 if whole else 4),
                })
    return queries


# --------------------------------------------------------------- self-test

def self_test():
    """The fast search must equal the textbook table on random strings."""
    assert fold("كتّبى") == fold("کتبی")
    assert table("abc", "abxc", False)[-1] == 1
    assert table("abc", "zzabczz", True)[5] == 0
    rng = random.Random(675)
    for _ in range(80):
        patterns = ["".join(rng.choice("abcd") for _ in range(rng.randint(3, 30)))
                    for _ in range(5)]
        text = "".join(rng.choice("abcde") for _ in range(rng.randint(0, 90)))
        if rng.random() < 0.7:
            planted = list(rng.choice(patterns))
            planted[rng.randrange(len(planted))] = "e"
            place = rng.randint(0, len(text))
            text = text[:place] + "".join(planted) + text[place:]
        lengths = [len(p) for p in patterns]
        cuts = [n // 3 for n in lengths]
        best, runs = search(text, build(patterns), lengths, cuts)
        wanted = []
        for i, pattern in enumerate(patterns):
            ends = table(pattern, text, True)
            assert best[i] == min(ends)
            for low, group in groupby(enumerate(ends),
                                      key=lambda item: item[1] <= cuts[i]):
                if low:
                    distance, end = min((d, e) for e, d in group)
                    wanted.append((i, distance, end))
        assert sorted(runs) == sorted(wanted)


# ------------------------------------------------------------------ output

def write_csv(path, header, rows):
    with path.open("x", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main(raw, out):
    for name in OUTPUTS:
        if (out / name).exists():
            sys.exit("check.py: %s already exists; choose a new OUT" % (out / name))
    self_test()
    problems, totals, meta, target = completeness(raw)
    if sorted(target) != [1, 2]:
        sys.exit("check.py: expected paragraphs 1 and 2 in %s, found %s"
                 % (TARGET, sorted(target)))
    shape = geometry(target)

    queries = make_queries(target)
    engine = build([q["letters"] for q in queries])
    lengths = [len(q["letters"]) for q in queries]
    cuts = [q["cut"] for q in queries]
    nearest = defaultdict(Counter)   # (query, inside target?) -> edits -> records
    hits = []
    for pin, group in groupby(paragraphs(raw / "forms.tsv"), key=lambda r: r[0]):
        words = [(number, k, w) for _, number, row in group
                 for k, w in enumerate(row, 1)]
        text = join(w for _, _, w in words)
        record = meta.get(pin, {})
        family = record.get("family", pin)
        inside = TARGET in (pin, family)
        best, runs = search(text, engine, lengths, cuts)
        for i, value in enumerate(best):
            nearest[i, inside][value] += 1
        if not runs:
            continue
        starts, offset = [], 0
        for _, _, w in words:
            starts.append(offset)
            offset += len(fold(w))
        for i, edits, end in runs:
            query = queries[i]
            first, last = locate(query["letters"], text, starts, edits, end)
            rule = "-"
            if query["whole"] and query["kind"] == "text":
                found = survey_rule(query["letters"], words, first, last)
                rule = "no" if found is None else "%d/%d at %d.%d-%d.%d" % (
                    (found[1], found[4]) + words[found[2]][:2] + words[found[3]][:2])
            hits.append([
                query["name"], query["kind"], "yes" if inside else "no", pin,
                family, record.get("panel", "-"), edits, lengths[i],
                "yes" if 4 * edits <= lengths[i] else "no",
                "%d.%d" % words[first][:2], "%d.%d" % words[last][:2],
                "yes" if words[first][0] != words[last][0] else "no", rule,
                " ".join(w for _, _, w in words[first:last + 1])])
    hits.sort(key=lambda r: (r[0], r[1], r[6], r[3]))

    lines = [
        "1. COMPLETENESS",
        "records %(records)d, paragraphs %(paragraphs)d, tokens %(tokens)d" % totals,
        "tokens asserted by the survey: %d (%s)" % (
            SURVEY_TOKENS,
            "same" if totals["tokens"] == SURVEY_TOKENS else "DIFFERENT"),
        "disagreements between files: %d (completeness.csv)" % len(problems),
        "",
        "2. BOUNDARIES",
    ]
    for number in (1, 2):
        lines.append("paragraph %d, letters per word: %s" % (
            number, " ".join(str(len(fold(w))) for w in target[number])))
        lines.append("last word: " + target[number][-1])
    for row in shape:
        lines.append(
            "paragraph %d, %s version: window %s leaves out %d letters, spare "
            "edits %d; whole line %s passes a quarter: %s; lengths fit: %s"
            % (row[0], row[1], row[9], row[7], row[10], row[12], row[13], row[14]))
    lines += ["", "3 AND 4. SEARCH WITH THE INVENTORY TEXT",
              "query, order, letters, quarter, nearest in %s, nearest elsewhere, "
              "places elsewhere within a quarter" % TARGET]
    for i, query in enumerate(queries):
        near = sum(1 for h in hits if h[0] == query["name"]
                   and h[1] == query["kind"] and h[2] == "no" and h[8] == "yes")
        lines.append("%s, %s, %d, %d, %s, %s, %d" % (
            query["name"], query["kind"], lengths[i], lengths[i] // 4,
            min(nearest[i, True], default="-"),
            min(nearest[i, False], default="-"), near))
    other = [h for h in hits if h[2] == "no" and h[12] != "-"]
    lines += [
        "",
        "whole-line places elsewhere, up to a third of the line: %d" % len(other),
        "  that also pass the survey's rule: %d" % sum(h[12] != "no" for h in other),
        "  that cross a paragraph boundary: %d" % sum(h[11] == "yes" for h in other),
        "",
        "A place listed elsewhere needs to be read. It is not automatically a",
        "survey error, because the survey's queries came from the poem. If none",
        "is listed, the lines were not found; other lines of the poem and single",
        "half-lines quoted in prose remain untested here.",
    ]

    out.mkdir(parents=True, exist_ok=True)
    write_csv(out / "completeness.csv",
              ["pin", "item", "forms_tsv", "other_or_expected"], problems)
    write_csv(out / "boundaries.csv", [
        "paragraph", "version", "cell", "words", "words_in_line",
        "window_letters", "line_letters", "letters_left_out",
        "cell_pair_letters", "window_edits", "spare_edits", "window_passes",
        "line_edits", "line_passes", "lengths_fit"], shape)
    write_csv(out / "places.csv", [
        "query", "order", "in_target", "pin", "family", "panel", "edits",
        "query_letters", "within_quarter", "from", "to", "crosses_paragraph",
        "survey_rule", "words"], hits)
    write_csv(out / "nearest.csv",
              ["query", "order", "letters", "in_target", "edits", "records"],
              [[queries[i]["name"], queries[i]["kind"], lengths[i],
                "yes" if inside else "no", edits, count]
               for (i, inside), counts in sorted(nearest.items())
               for edits, count in sorted(counts.items())])
    with (out / "report.txt").open("x", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")
    print("check.py: wrote report.txt and four tables to", out)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: python3 -B check.py RAW OUT")
    main(Path(sys.argv[1]), Path(sys.argv[2]))
