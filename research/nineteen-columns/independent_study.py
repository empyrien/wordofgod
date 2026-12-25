#!/usr/bin/env python3
"""Does one block of nineteen rows explain the closings in BB00016?

Usage: python3 -B independent_study.py RAW OUT
Reads records.csv, forms.tsv, records.tsv and forms-index.tsv in RAW. OUT must
be new or empty. Nothing is taken from diagnostic.py or its results. The
questions and the meaning of each answer are in plan.md. Keep OUT/private
private.
"""
import csv
import hashlib
import json
import sys
import unicodedata
from collections import Counter, defaultdict, namedtuple
from pathlib import Path

PIN = "BB00016"
SIZE = 19                        # groups, and places in a group
FIRST_HEADING, STEP = 46, 20     # published rule: 46 + 20 per group + place
CLAIMED = {3, 11}                # places said to lack h
CLAIMED_WAWS = 19
FRAME_MIN = 19                   # a frame word occurs in this many rows
PLACES = range(1, SIZE + 1)

AN, ANHU, KAN, ALLAH, WAW, HEH = "ان", "انه", "كان", "الله", "و", "ه"
# Every accepted closing word, and whether it has h.
OPENERS = {prefix + stem: stem == ANHU
           for prefix in ("", "و", "ف") for stem in (AN, ANHU)}
# The same closings with every space removed.
STREAMS = {"h": ANHU + KAN, "no h": AN + KAN, "no h, Allah": AN + ALLAH + KAN}
MARKERS = set("باب الباب واحد الواحد شهر الشهر يوم اليوم الاول الثاني الثالث "
              "الرابع الخامس السادس السابع الثامن التاسع العاشر الحادي".split())

# Letters with more than one code point. Ta marbuta stays apart from h.
FOLD = {
    "ک": "ك",                                          # kaf
    "ی": "ي", "ى": "ي", "ے": "ي",  # ya
    "ہ": "ه", "ھ": "ه", "ە": "ه",  # h
    "ٱ": "ا",                                          # alif
}

Word = namedtuple("Word", "index shown plain")
Paragraph = namedtuple("Paragraph", "words raw bare")


# --- Reading ----------------------------------------------------------------

def letters(text):
    """Base letters only, without hamza, vowels, joiners or punctuation."""
    kept = []
    for char in unicodedata.normalize("NFKD", text):
        if unicodedata.category(char) == "Lo" and char != "ء":
            kept.append(FOLD.get(char, char))
    return "".join(kept)


def read_work(path):
    """Return {paragraph number: Paragraph} and any repeated numbers."""
    paragraphs, repeated = {}, []
    with open(path, encoding="utf-8-sig") as handle:
        for line in handle:
            pin, _, rest = line.rstrip("\r\n").partition("\t")
            if pin != PIN:
                continue
            number, *tokens = rest.split("\t")
            filled = [(index, token) for index, token in enumerate(tokens, 1)
                      if token.strip()]
            if not filled:
                continue
            number = int(number)
            if number in paragraphs:
                repeated.append(number)
                continue
            words = [Word(index, token, letters(token))
                     for index, token in filled]
            words = [word for word in words if word.plain]
            paragraphs[number] = Paragraph(
                words, "".join(token for _, token in filled),
                len(filled) - len(words))
    return paragraphs, repeated


def address(number):
    """(group, place). Place 0 is a heading. None is outside the table."""
    group, place = divmod(number - FIRST_HEADING, STEP)
    return (group + 1, place) if 0 <= group < SIZE else None


def number_of(cell):
    return FIRST_HEADING + STEP * (cell[0] - 1) + cell[1]


def label(cell):
    return f"{number_of(cell)} ({cell[0]}.{cell[1]})"


def labels(cells):
    return [label(cell) for cell in sorted(cells)]


def code(char):
    return f"U+{ord(char):04X}"


def codes(text):
    return " ".join(code(char) for char in text)


# --- The closing ------------------------------------------------------------

def closing(words):
    """List position of the last closing word in a paragraph, or None."""
    for i in range(len(words) - 1, -1, -1):
        if words[i].plain in OPENERS:
            return i
    return None


def second_half(words):
    """List position of من احد, or the end of the row if it is absent."""
    for i in range(len(words) - 1):
        if (words[i].plain, words[i + 1].plain) == ("من", "احد"):
            return i
    return len(words)


def followed_by(words, i):
    """What comes after word i. A lone h would mean a split انه."""
    if i + 1 == len(words):
        return "end"
    names = {KAN: "kan", ALLAH: "Allah", HEH: "lone h"}
    return names.get(words[i + 1].plain, "other")


def kan_near(words, i):
    return KAN in [word.plain for word in words[i + 1:i + 3]]


def closing_in_stream(words):
    """The same question asked of the letters with all spaces removed."""
    stream = "".join(word.plain for word in words)
    last = {name: stream.rfind(text) for name, text in STREAMS.items()}
    name = max(last, key=last.get)
    return name if last[name] >= 0 else "none"


def name_of(words):
    """The word after قل الله, used only to find a row on a page."""
    for i in range(len(words) - 2):
        if (words[i].plain, words[i + 1].plain) == ("قل", ALLAH):
            return words[i + 2].shown
    return ""


# --- Features of a row ------------------------------------------------------

def join_waws(plains):
    """Attach each detached waw to the word after it."""
    joined, waiting = [], ""
    for plain in plains:
        if plain == WAW:
            waiting += plain
        else:
            joined.append(waiting + plain)
            waiting = ""
    return joined + [waiting] if waiting else joined


def find_features(rows, frame):
    """{(kind, label): cells} for everything that varies among the rows."""
    plain_words = {word.plain for row in rows.values() for word in row.words}
    found = defaultdict(set)
    forms = defaultdict(lambda: defaultdict(set))
    for cell, row in rows.items():
        for word in row.words:
            if word.plain in frame:
                found["word", word.plain].add(cell)
                forms[word.plain][word.shown].add(cell)
        for a, b in zip(row.words, row.words[1:]):
            if a.plain + b.plain in plain_words:
                found["division", f"{a.plain} | {b.plain}"].add(cell)
        for char in set(row.raw):
            if letters(char) != char:
                found["character", code(char)].add(cell)
    for plain, shown in forms.items():
        commonest = min(shown, key=lambda form: (-len(shown[form]), form))
        for form, cells in shown.items():
            if form != commonest:
                found["spelling", f"{form} for {commonest}"] |= cells
    return {key: cells for key, cells in sorted(found.items())
            if len(cells) < len(rows)}


def errors(cells, rows):
    """Mistakes when each row is guessed from other rows.

    same_place: the same place in the other groups.
    always_usual: every row of the other groups, ignoring place.
    same_group: the other places of the same group.
    """
    in_group = Counter(group for group, _ in cells)
    in_place = Counter(place for _, place in cells)
    group_size = Counter(group for group, _ in rows)
    place_size = Counter(place for _, place in rows)
    wrong = {"same_place": 0, "always_usual": 0, "same_group": 0}
    for group, place in rows:
        here = (group, place) in cells
        guesses = {
            "same_place":
                2 * (in_place[place] - here) > place_size[place] - 1,
            "always_usual":
                2 * (len(cells) - in_group[group])
                > len(rows) - group_size[group],
            "same_group":
                2 * (in_group[group] - here) > group_size[group] - 1,
        }
        for rule, guess in guesses.items():
            wrong[rule] += guess != here
    return wrong


def exceptions(cells):
    """Rows that differ from most groups at the same place."""
    odd = set()
    for place in PLACES:
        here = {(group, place) for group in PLACES}
        odd |= min(here & cells, here - cells, key=len)
    return odd


def patterns(cells):
    """The places marked in each group. Groups that agree are listed once."""
    groups = defaultdict(list)
    for group in PLACES:
        marked = tuple(place for place in PLACES if (group, place) in cells)
        groups[marked].append(group)
    ordered = sorted(groups.items(), key=lambda item: (-len(item[1]), item[0]))
    return [{"places": list(places), "groups": members}
            for places, members in ordered]


def usual(values):
    """The commonest value. The smaller one wins a tie."""
    counts = Counter(values)
    return min(counts, key=lambda value: (-counts[value], value))


def nearest_places(rows, frame):
    """Compare each row's frame words with every place in the other groups.

    Returns {cell: (distance to own place, least distance, nearest places)}.
    """
    counts = {cell: Counter(word.plain for word in row.words
                            if word.plain in frame)
              for cell, row in rows.items()}
    result = {}
    for group, place in rows:
        distance = {}
        for other in PLACES:
            sample = [counts[g, other] for g in PLACES if g != group]
            distance[other] = sum(
                abs(counts[group, place][word]
                    - usual(one[word] for one in sample)) for word in frame)
        least = min(distance.values())
        result[group, place] = (distance[place], least, [
            other for other in PLACES if distance[other] == least])
    return result


# --- The rest of the work ---------------------------------------------------

def other_openers(paragraphs, rows):
    """Every ان or انه that is not the closing word of one of the rows."""
    lines = []
    for number in sorted(paragraphs):
        words, cell = paragraphs[number].words, address(number)
        region = ("outside" if cell is None
                  else "row" if cell in rows else "heading")
        last = closing(words) if region == "row" else None
        for i, word in enumerate(words):
            if word.plain in OPENERS and i != last:
                lines.append((number, word.index, region,
                              int(OPENERS[word.plain]), followed_by(words, i),
                              int(kan_near(words, i))))
    return lines


def outside_runs(paragraphs):
    """Consecutive paragraphs outside the table that have such a closing."""
    runs = []
    for number in sorted(n for n in paragraphs if address(n) is None):
        words = paragraphs[number].words
        i = closing(words)
        if i is None or not kan_near(words, i):
            continue
        if not runs or number != runs[-1][-1][0] + 1:
            runs.append([])
        runs[-1].append((number, OPENERS[words[i].plain]))
    result = []
    for run in runs:
        without = [k for k, (_, has_h) in enumerate(run, 1) if not has_h]
        result.append({
            "first": run[0][0], "last": run[-1][0], "length": len(run),
            "places_without_h": without,
            "first_nineteen_match_3_and_11": (
                {k for k in without if k <= SIZE} == CLAIMED
                if len(run) >= SIZE else "too short to test")})
    return result


def second_copy(raw, numbers):
    """Read the closings again from records.tsv and forms-index.tsv."""
    fields = None
    with open(raw / "records.tsv", encoding="utf-8-sig") as handle:
        for line in handle:
            if line.startswith((PIN + " ", PIN + "\t")):
                fields = line.split()
                break
    if fields is None:
        return "record not found", {}
    count = int(fields[4])
    values = [int(field) for field in fields[5:]]
    ends, ids = values[:count], values[count:]
    if not ends:
        return "no paragraphs listed", {}
    if len(ids) == ends[-1] + 1 and ids[0] == ends[-1]:
        ids = ids[1:]
    if len(ids) != ends[-1]:
        return "unexpected layout", {}
    if count == numbers[-1]:
        order = list(range(1, count + 1))
    elif count == len(numbers):
        order = numbers
    else:
        return "paragraph counts differ from forms.tsv", {}

    wanted, vocabulary = set(ids), {}
    with open(raw / "forms-index.tsv", encoding="utf-8-sig") as handle:
        for line in handle:
            parts = line.rstrip("\r\n").split("\t")
            if len(parts) == 3 and int(parts[0]) in wanted:
                vocabulary[int(parts[0])] = (letters(parts[2]), parts[1])
    found, start = {}, 0
    for number, end in zip(order, ends):
        cell = address(number)
        if cell and cell[1]:
            for identifier in reversed(ids[start:end]):
                plain, value = vocabulary.get(identifier, ("", ""))
                if plain in OPENERS:
                    found[cell] = (plain, value)
                    break
        start = end
    return "read", found


# --- Writing ----------------------------------------------------------------

def write_csv(path, header, lines):
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header.split())
        writer.writerows(lines)


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def joined(values):
    return " ".join(map(str, values))


def main(raw, out):
    if out.exists() and any(out.iterdir()):
        sys.exit("OUT must be new or empty")
    with open(raw / "records.csv", encoding="utf-8-sig", newline="") as handle:
        record = next((row for row in csv.DictReader(handle)
                       if row["pin"] == PIN), None)
    paragraphs, repeated = read_work(raw / "forms.tsv")

    # Rows come from position alone.
    cells = [(group, place) for group in PLACES for place in PLACES]
    missing = [label(cell) for cell in cells
               if number_of(cell) not in paragraphs]
    if missing:
        sys.exit("The stated layout fails. No text at " + ", ".join(missing))
    rows = {cell: paragraphs[number_of(cell)] for cell in cells}
    headings = {group: paragraphs[number_of((group, 0))] for group in PLACES
                if number_of((group, 0)) in paragraphs}

    # The same rows sought by their opening letters, ignoring position.
    by_opening = set()
    for number, paragraph in paragraphs.items():
        stream = "".join(word.plain for word in paragraph.words)
        _, opening, rest = stream.partition("قل" + ALLAH)
        if opening and "فوق" in rest:
            by_opening.add(number)
    by_position = {number_of(cell) for cell in cells}

    # Closings, read from words and again from unspaced letters.
    last = {cell: closing(rows[cell].words) for cell in cells}
    has_h = {cell: OPENERS[rows[cell].words[i].plain]
             for cell, i in last.items() if i is not None}
    no_h = {cell for cell in has_h if not has_h[cell]}
    streams = {cell: closing_in_stream(rows[cell].words) for cell in cells}
    expected_no_h = {cell for cell in cells if cell[1] in CLAIMED}
    disagree = {cell for cell in cells if cell in has_h
                and (streams[cell] == "none"
                     or (streams[cell] == "h") != has_h[cell])}
    second_status, second = second_copy(raw, sorted(paragraphs))

    # Frame words, detached waws and everything else that varies.
    rows_with = Counter(plain for row in rows.values()
                        for plain in {word.plain for word in row.words})
    frame = sorted(word for word, n in rows_with.items() if n >= FRAME_MIN)
    turns = {cell: second_half(rows[cell].words) for cell in cells}
    every_waw = {cell: [i for i, word in enumerate(rows[cell].words)
                        if word.plain == WAW] for cell in cells}
    waws = {cell: [i for i in every_waw[cell] if i >= turns[cell]]
            for cell in cells}
    waw_cells = {cell for cell in cells if waws[cell]}
    waw_joins = []
    for cell in sorted(waw_cells):
        words = rows[cell].words
        for i in waws[cell]:
            whole = WAW + words[i + 1].plain if i + 1 < len(words) else ""
            waw_joins.append(rows_with[whole])
    features = {("closing", "without h"): no_h,
                ("waw", "detached"): waw_cells}
    features.update(find_features(rows, frame))
    ids = {key: f"F{n:03d}" for n, key in enumerate(features, 1)}
    wrong = {key: errors(found, rows) for key, found in features.items()}
    nearest = nearest_places(rows, frame)

    # Rows with every word outside the frame replaced by a dot.
    known = set(frame)
    frames = {"as_displayed": {}, "letters_only": {}, "waw_joined": {}}
    for cell in cells:
        words = rows[cell].words
        plains = [word.plain for word in words]
        frames["as_displayed"][cell] = tuple(
            word.shown if word.plain in known else "." for word in words)
        frames["letters_only"][cell] = tuple(
            plain if plain in known else "." for plain in plains)
        frames["waw_joined"][cell] = tuple(
            plain if plain in known else "." for plain in join_waws(plains))

    others = other_openers(paragraphs, rows)
    runs = outside_runs(paragraphs)
    (out / "private").mkdir(parents=True)

    # Coordinates and letter counts.
    write_csv(out / "cells.csv",
              "paragraph group place words tokens_without_letters letters "
              "closing_word closing_words_from_end has_h followed_by "
              "unspaced_reading waw_words distance_own_place least_distance "
              "nearest_places",
              [(number_of(cell), *cell, len(rows[cell].words), rows[cell].bare,
                sum(len(word.plain) for word in rows[cell].words),
                *(("", "", "", "") if last[cell] is None else
                  (rows[cell].words[last[cell]].index,
                   len(rows[cell].words) - last[cell], int(has_h[cell]),
                   followed_by(rows[cell].words, last[cell]))),
                streams[cell],
                joined(rows[cell].words[i].index for i in waws[cell]),
                *nearest[cell][:2], joined(nearest[cell][2]))
               for cell in cells])
    letter_counts = {cell: Counter("".join(word.plain for word
                                           in rows[cell].words))
                     for cell in cells}
    totals = sum(letter_counts.values(), Counter())
    alphabet = sorted(totals)
    write_csv(out / "letters.csv",
              "paragraph group place " + " ".join(alphabet),
              [(number_of(cell), *cell,
                *(letter_counts[cell][letter] for letter in alphabet))
               for cell in cells])

    # Code points as they appear in the source.
    table = {"rows": Counter(), "headings": Counter(), "outside": Counter()}
    for number, paragraph in paragraphs.items():
        cell = address(number)
        region = ("outside" if cell is None
                  else "rows" if cell[1] else "headings")
        table[region].update(paragraph.raw)
    write_csv(out / "codepoints.csv",
              "code name in_rows rows_with_it in_headings outside",
              [(code(char), unicodedata.name(char, "unnamed"),
                table["rows"][char],
                sum(char in row.raw for row in rows.values()),
                table["headings"][char], table["outside"][char])
               for char in sorted(set().union(*table.values()))])

    # What varies, by place and by group. The words themselves are private.
    feature_lines, by_kind = [], defaultdict(Counter)
    for key, found in features.items():
        in_place = Counter(place for _, place in found)
        score = wrong[key]
        by_kind[key[0]].update({
            "varying": 1,
            "better_from_same_place":
                int(score["same_place"] < score["always_usual"]),
            "exact_from_same_place": int(score["same_place"] == 0),
            "better_from_same_group":
                int(score["same_group"] < score["always_usual"])})
        feature_lines.append(
            (ids[key], key[0], len(found),
             joined(p for p in PLACES if in_place[p] == SIZE),
             joined(p for p in PLACES if 0 < in_place[p] < SIZE),
             score["same_place"], score["always_usual"], score["same_group"],
             joined(sorted(map(number_of, exceptions(found))))
             if score["same_place"] < score["always_usual"] else ""))
    write_csv(out / "features.csv",
              "id kind rows places_in_every_group places_in_some_groups "
              "errors_same_place errors_always_usual errors_same_group "
              "exceptions_where_place_helps", feature_lines)
    write_csv(out / "private" / "features.csv", "id kind label",
              [(ids[key], *key) for key in features])

    place_lines = []
    for place in PLACES:
        here = [(group, place) for group in PLACES]
        line = [place, sum(cell in no_h for cell in here),
                sum(cell in waw_cells for cell in here)]
        for view in frames.values():
            kinds = Counter(view[cell] for cell in here)
            line += [len(kinds), max(kinds.values())]
        place_lines.append(line)
    write_csv(out / "places.csv",
              "place rows_without_h rows_with_waw "
              "displayed_frames displayed_commonest "
              "letter_frames letter_commonest "
              "waw_joined_frames waw_joined_commonest", place_lines)

    write_csv(out / "elsewhere.csv",
              "paragraph word region has_h followed_by kan_within_two", others)

    # Private table for comparing the display with a page.
    check = []
    for cell in cells:
        words, i, place = rows[cell].words, last[cell], cell[1]
        reasons = []
        if place in CLAIMED:
            reasons.append("claimed without h")
        if place - 1 in CLAIMED:
            reasons.append("control")
        if i is None or (cell in no_h) != (place in CLAIMED):
            reasons.append("closing exception")
        if cell in waw_cells:
            reasons.append("detached waw")
        if place not in nearest[cell][2]:
            reasons.append("nearer another place")
        if reasons:
            check.append((
                number_of(cell), *cell, name_of(words), "; ".join(reasons),
                "" if i is None else " ".join(
                    word.shown for word in words[i:i + 3]),
                "" if i is None else codes(words[i].shown),
                " / ".join(" ".join(word.shown for word
                                    in words[max(0, k - 1):k + 2])
                           for k in waws[cell]),
                "", "", "", "", ""))
    write_csv(out / "private" / "check.csv",
              "paragraph group place name reason closing closing_codes "
              "around_waw witness_page written_in_full witness_closing "
              "witness_waw reader", check)
    write_csv(out / "private" / "headings.csv", "paragraph group first_words",
              [(number_of((group, 0)), group,
                " ".join(word.shown for word in heading.words[:8]))
               for group, heading in headings.items()])

    # Summary.
    problems = []
    if repeated:
        problems.append("repeated paragraph numbers")
    if by_opening & by_position != by_position:
        problems.append("rows without the expected opening")
    if len(has_h) != len(cells):
        problems.append("rows without a closing word")
    if any(turns[cell] == len(rows[cell].words) for cell in cells):
        problems.append("rows without a second half, waws not counted there")
    if disagree:
        problems.append("words and unspaced letters disagree")
    if len(headings) != SIZE:
        problems.append("a heading is missing")

    def marked(paragraph):
        return any(word.plain in MARKERS for word in paragraph.words)

    def digits(paragraph):
        return any(unicodedata.category(char) == "Nd"
                   for char in paragraph.raw)

    everything = set(cells)
    moves_with_h = [
        ids[key] for key, found in features.items()
        if key != ("closing", "without h")
        and found in (no_h, everything - no_h)]
    summary = {
        "work": PIN,
        "status": "ready" if not problems else "check first",
        "problems": problems,
        "record": {
            "listed": record,
            "words_read": sum(len(p.words) + p.bare
                              for p in paragraphs.values()),
            "paragraphs_read": len(paragraphs),
            "last_paragraph": max(paragraphs),
            "repeated_numbers": repeated},
        "rows": {
            "by_position": len(rows),
            "lacking_the_opening": sorted(by_position - by_opening),
            "same_opening_elsewhere": sorted(by_opening - by_position)},
        "closing": {
            "claim_holds": (len(has_h) == len(cells)
                            and no_h == expected_no_h),
            "exceptions": labels((no_h ^ expected_no_h)
                                 | (everything - set(has_h))),
            "rows_without_h": len(no_h),
            "patterns": patterns(no_h),
            "forms": Counter(codes(rows[cell].words[last[cell]].shown)
                             for cell in has_h),
            "next_word_with_h": Counter(
                followed_by(rows[cell].words, last[cell])
                for cell in has_h if has_h[cell]),
            "next_word_without_h": Counter(
                followed_by(rows[cell].words, last[cell]) for cell in no_h),
            "words_from_end": Counter(
                len(rows[cell].words) - last[cell] for cell in has_h),
            "unspaced_readings": Counter(streams.values()),
            "unspaced_disagreements": labels(disagree),
            "errors": wrong["closing", "without h"],
            "features_that_move_with_it": moves_with_h},
        "detached_waw": {
            "claimed": CLAIMED_WAWS,
            "waws": len(waw_joins),
            "rows": len(waw_cells),
            "earlier_in_the_rows_not_counted":
                sum(map(len, every_waw.values())) - len(waw_joins),
            "patterns": patterns(waw_cells),
            "exceptions": labels(exceptions(waw_cells)),
            "joined_form_occurs_in_rows": sorted(waw_joins),
            "errors": wrong["waw", "detached"]},
        "what_varies": by_kind,
        "distinct_frames": {name: len(set(view.values()))
                            for name, view in frames.items()},
        "frame_words": len(frame),
        "rows_nearer_another_place": [
            {"row": label(cell), "own": own, "least": least, "places": best}
            for cell, (own, least, best) in nearest.items()
            if cell[1] not in best],
        "same_transcription_in_records_tsv": {
            "status": second_status,
            "rows_compared": len(set(second) & set(has_h)),
            "disagreements": labels(
                cell for cell in set(second) & set(has_h)
                if OPENERS[second[cell][0]] != has_h[cell]),
            "values_with_h": Counter(
                value for plain, value in second.values() if OPENERS[plain]),
            "values_without_h": Counter(
                value for plain, value in second.values()
                if not OPENERS[plain])},
        "explicit_markers": {
            "headings_with_marker_word": [
                group for group, p in headings.items() if marked(p)],
            "headings_with_digits": [
                group for group, p in headings.items() if digits(p)],
            "rows_with_marker_word": labels(
                cell for cell in cells if marked(rows[cell])),
            "rows_with_digits": labels(
                cell for cell in cells if digits(rows[cell]))},
        "elsewhere": {
            "tally": [
                {"region": region, "has_h": has, "followed_by": after,
                 "kan_within_two": near, "count": n}
                for (region, has, after, near), n in sorted(
                    Counter(line[2:] for line in others).items())],
            "runs_outside_the_table": runs},
        "letter_totals_in_rows": {letter: totals[letter]
                                  for letter in alphabet},
        "sha256": {
            **{name: sha256(raw / name) for name in
               ("records.csv", "forms.tsv", "records.tsv", "forms-index.tsv")},
            "script": sha256(Path(__file__).resolve())},
    }
    (out / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    print(summary["status"], "| closing claim holds:",
          summary["closing"]["claim_holds"], "| detached waws:",
          summary["detached_waw"]["waws"])


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(Path(sys.argv[1]), Path(sys.argv[2]))
