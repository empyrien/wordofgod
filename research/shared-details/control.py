#!/usr/bin/env python3
"""Do two Tablets divide one earlier passage between them?

Usage: python3 -B control.py RAW OUT

The earlier passages are the Báb's (panel BB). A "place" is one where two
Tablets of Bahá'u'lláh (panel BH) quote overlapping or touching parts of the
same passage. It "fits" when each Tablet has at least five consecutive words
that the other lacks, no third Tablet has them, and the two parts together
leave no gap. See independent.md. Python 3.9, standard library only.
"""
import csv
import hashlib
import json
import sys
import unicodedata
from array import array
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path

A, B = "BH00085", "BH00018"
# Paragraphs named in inspection.md. They helped suggest the test, so they are
# hidden from it, along with their neighbours.
SEEN = {A: (25, 26), B: (65, 86, 87, 88)}
BOOK_IN = {A: (25, 26), B: (86, 87, 88)}
QUOTE_IN = {A: 26, B: 65}
BOOK, TERM = "هيكل", "مستغاث"

K = 5                     # words in the shortest quotation, and in each part
MOST_TABLETS = 10         # a starting run known to more Tablets is a formula
MOST_SOURCES = 20         # likewise for places in the Báb's works
NEARBY, ALIKE = 8, 3      # guard against a quotation broken by a variant
PLACES_NEEDED = 2
PAIRS_NEEDED = 50
RATE = 0.02
HALVES_FROM = 2000        # words in a work before it is cut for calibration
HALVES_NEEDED, HALF_FITS_NEEDED, HALF_RATIO = 30, 5, 3
QUOTE_CHECK = 4
CONTEXT, READER_COMPARISONS = 15, 20

BREAK, HIDDEN = -1, -2    # never equal to each other or to a word
SLOTS = 67108859
OUTPUTS = ("result.json", "places.tsv", "passages.tsv", "key.tsv")
INPUTS = ("records.csv", "records.tsv", "forms.tsv", "forms-index.tsv")


# ---------------------------------------------------------------- reading files

def load(raw, problems, notes):
    info = {}
    with open(raw / "records.csv", encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            if row["pin"] in info:
                problems.append("records.csv lists %s twice" % row["pin"])
            info[row["pin"]] = row
    tablets, sources, seen, holes = defaultdict(list), [], set(), 0
    with open(raw / "records.tsv", encoding="utf-8-sig") as handle:
        for at, line in enumerate(handle, 1):
            part = line.split()
            if not part:
                continue
            try:
                pin, family, count = part[0], part[1], int(part[4])
                ends = [int(value) for value in part[5:5 + count]]
                total = int(part[5 + count])
                words = array("i", [int(value) for value in part[6 + count:]])
            except (IndexError, ValueError, OverflowError):
                problems.append("records.tsv line %d cannot be read" % at)
                continue
            rising = all(x <= y for x, y in zip([0] + ends, ends))
            last = ends[-1] if ends else 0
            if len(ends) != count or not rising or not last == total == len(words):
                problems.append("records.tsv line %d has inconsistent counts" % at)
                continue
            if pin in seen or pin not in info or info[pin]["family"] != family:
                problems.append("%s does not match records.csv" % pin)
                continue
            seen.add(pin)
            panel = info[pin]["panel"]
            if panel not in ("BH", "BB") or not words:
                continue
            if min(words) < 0:
                hole = HIDDEN if panel == "BH" else BREAK
                for i, word in enumerate(words):
                    if word < 0:
                        words[i] = hole
                        holes += 1
            if panel == "BH":
                tablets[family].append((pin, ends, words))
            else:
                sources.append((pin, ends, words))
    if holes:
        notes.append("%d negative word IDs treated as gaps" % holes)
    if len(seen) != len(info):
        notes.append("%d rows of records.csv have no usable line in records.tsv"
                     % (len(info) - len(seen)))
    return tablets, sources


def load_index(raw):
    index = {}
    with open(raw / "forms-index.tsv", encoding="utf-8-sig") as handle:
        for line in handle:
            part = line.rstrip("\r\n").split("\t")
            if len(part) >= 3:
                index[int(part[0])] = part[2]
    return index


def written(raw, records, index, notes):
    """Written forms for the given {pin: (ends, words)}, at the same positions."""
    rows = {pin: {} for pin in records}
    with open(raw / "forms.tsv", encoding="utf-8-sig") as handle:
        for line in handle:
            part = line.rstrip("\r\n").split("\t")
            if part[0] in rows and len(part) > 2:
                tokens = [token for token in part[2:] if token.strip()]
                if tokens:
                    rows[part[0]][int(part[1])] = tokens
    result = {}
    for pin, (ends, words) in records.items():
        flat, same = [], True
        for paragraph in range(1, len(ends) + 1):
            low, high = span(ends, paragraph)
            tokens = rows[pin].get(paragraph, [])
            same = same and len(tokens) == high - low
            flat.extend(tokens)
        if not same or len(flat) != len(words):
            notes.append("%s: written forms do not line up, search spelling shown" % pin)
            flat = [index.get(word, "?") for word in words]
        result[pin] = flat
    return result


def span(ends, paragraph):
    return (ends[paragraph - 2] if paragraph > 1 else 0), ends[paragraph - 1]


def address(ends, offset):
    paragraph = bisect_right(ends, offset) + 1
    return "%d:%d" % (paragraph, offset - span(ends, paragraph)[0] + 1)


def digest(*parts):
    return hashlib.sha256("|".join(map(str, parts)).encode("utf-8")).hexdigest()


# --------------------------------------------------- hiding what was already seen

def fold(word):
    word = "".join(c for c in unicodedata.normalize("NFKD", word)
                   if unicodedata.category(c) != "Mn" and c != "ـ")
    return (word.replace("ی", "ي").replace("ى", "ي")
                .replace("ک", "ك"))


def longest_shared(one, two):
    best, previous = 0, [0] * (len(two) + 1)
    for x in one:
        current = [0]
        for j, y in enumerate(two):
            current.append(previous[j] + 1 if x == y and x >= 0 else 0)
        best = max(best, max(current))
        previous = current
    return best


def hide(name, words, ends, index):
    """Copy a Tablet with every exposed paragraph replaced by gaps."""
    filled = [p for p in range(1, len(ends) + 1) if span(ends, p)[0] < span(ends, p)[1]]
    chosen = set(filled[:2] + filled[-2:])
    for paragraph in SEEN[name]:
        chosen.update((paragraph - 1, paragraph, paragraph + 1))
    for paragraph in filled:
        low, high = span(ends, paragraph)
        spelled = [fold(index.get(word, "")) for word in words[low:high]]
        if any(BOOK in word or TERM in word for word in spelled):
            chosen.add(paragraph)
    chosen = sorted(p for p in chosen if 1 <= p <= len(ends))
    text = array("i", words)
    for paragraph in chosen:
        for i in range(*span(ends, paragraph)):
            text[i] = HIDDEN
    return text, chosen


def check_seen(texts, index, problems):
    """Is the paragraph numbering the one used in inspection.md?"""
    for name in (A, B):
        ends, words = texts[name]
        if len(ends) < max(SEEN[name]):
            problems.append("%s has only %d paragraphs" % (name, len(ends)))
            return None
        if not any(BOOK in fold(index.get(word, ""))
                   for p in BOOK_IN[name] for word in words[slice(*span(ends, p))]):
            problems.append("%s: the Book of the Temple is not named where expected" % name)
    quote = [words[slice(*span(ends, QUOTE_IN[name]))]
             for name, (ends, words) in ((A, texts[A]), (B, texts[B]))]
    size = longest_shared(*quote)
    if size < QUOTE_CHECK:
        problems.append("the known shared quotation has a run of only %d words" % size)
    return size


# ------------------------------------------------------------- finding quotations

def number(words, base):
    value = 0
    for word in words:
        value = value * base + word
    return value


def grams(words, base):
    """Yield (position, number) for each run of K words without a gap."""
    top, key, run = base ** (K - 1), 0, 0
    for i, word in enumerate(words):
        if word < 0:
            key = run = 0
            continue
        key = (key % top) * base + word
        run += 1
        if run >= K:
            yield i - K + 1, key


def make_index(source, groups, base, slots=SLOTS):
    """groups: one (tablet, [texts]) per catalogue family.

    owners[key] is (how many families have the run, the last one seen), so a
    count of 1 also names the only family that has it.
    """
    mark = bytearray(slots)
    for _, texts in groups:
        for text in texts:
            for _, key in grams(text, base):
                mark[key % slots] = 1
    spots = defaultdict(list)
    for at, key in grams(source, base):
        if mark[key % slots]:
            spots[key].append(at)
    owners = {}
    for tablet, texts in groups:
        for text in texts:
            for _, key in grams(text, base):
                if key in spots:
                    held = owners.get(key)
                    if held is None:
                        owners[key] = (1, tablet)
                    elif held[1] != tablet:
                        owners[key] = (held[0] + 1, tablet)
    starts = {key: where for key, where in spots.items()
              if key in owners and owners[key][0] <= MOST_TABLETS
              and len(where) <= MOST_SOURCES}
    return starts, owners


def pieces(tablet, words, source, starts, base):
    """Longest exact matches: (source first, source last, tablet, start, half)."""
    found, reached, size = [], {}, len(words)
    for x, key in grams(words, base):
        for t in starts.get(key, ()):
            if reached.get(t - x, -1) >= x:
                continue
            start, first = x, t
            while start and words[start - 1] == source[first - 1]:
                start -= 1
                first -= 1
            end, last = x + K - 1, t + K - 1
            while end + 1 < size and words[end + 1] == source[last + 1]:
                end += 1
                last += 1
            reached[t - x] = end
            found.append((first, last, tablet, start, 0))
    return found


# --------------------------------------------------------------- comparing Tablets

def meetings(found):
    """Pairs of pieces that overlap or touch and are not the same stretch."""
    live = []
    for piece in sorted(found):
        live = [old for old in live if old[1] + 1 >= piece[0]]
        for old in live:
            if (old[2], old[4]) != (piece[2], piece[4]) and old[:2] != piece[:2]:
                yield old, piece
        live.append(piece)


def alike(five, nearby):
    return sum((Counter(five) & Counter(nearby)).values()) >= ALIKE


def fits(left, right, source, owners, texts, base, sides=None):
    if right[0] - left[0] < K or right[1] - left[1] < K:
        return False
    before = source[right[0] - K:right[0]]
    after = source[left[1] + 1:left[1] + 1 + K]
    # One changed word can make a full quotation look like a part of one.
    start = right[3]
    if alike(before, texts[right[2]][max(0, start - NEARBY):start]):
        return False
    stop = left[3] + left[1] - left[0] + 1
    if alike(after, texts[left[2]][stop:stop + NEARBY]):
        return False
    before, after = number(before, base), number(after, base)
    if owners.get(before) != (1, left[2]) or owners.get(after) != (1, right[2]):
        return False
    if left[2] == right[2]:
        return sides.get(before) == left[4] + 1 and sides.get(after) == right[4] + 1
    return True


def apart(one, two):
    return (one[3] + one[1] - one[0] < two[3]) or (two[3] + two[1] - two[0] < one[3])


def distinct(rows):
    """Count a quotation once, however many copies of its source exist."""
    kept = []
    for row in sorted(rows):
        if all(apart(row[4], old[4]) and apart(row[5], old[5]) for old in kept):
            kept.append(row)
    return kept


def gather(found, order, test):
    pairs = defaultdict(list)
    for left, right in meetings(found):
        one, two = sorted((left, right), key=order)
        if order(one) == order(two):
            continue
        length = max(left[1], right[1]) - left[0] + 1
        pairs[one[2], two[2]].append(
            (not test(left, right), -length, one[3], two[3], one, two))
    return {pair: distinct(rows) for pair, rows in pairs.items()}


def count_fits(rows):
    return sum(not row[0] for row in rows)


def compare(pairs, focal, names):
    """Other pairs with at least as many places, each Tablet used once."""
    ours = pairs.get(focal, [])
    choices = sorted((len(rows), digest(names[x], names[y]), x, y)
                     for (x, y), rows in pairs.items()
                     if len(rows) >= len(ours) and x not in focal and y not in focal)
    used, taken = set(), []
    for _, _, x, y in choices:
        if x not in used and y not in used:
            used.update((x, y))
            taken.append((x, y))
    as_many = sum(count_fits(pairs[pair]) >= count_fits(ours) for pair in taken)
    return taken, as_many, (as_many + 1) / (len(taken) + 1)


def calibrate(found, texts, ends, focal, source, owners, base):
    """Do two halves of one work divide passages more than unrelated halves do?"""
    cuts = {}
    for tablet, words in texts.items():
        if tablet in focal or len(words) < HALVES_FROM:
            continue
        cut = min(ends[tablet], key=lambda end: (abs(2 * end - len(words)), end))
        if 0.4 * len(words) <= cut <= 0.6 * len(words):
            cuts[tablet] = cut
    sides = defaultdict(int)
    for tablet, cut in cuts.items():
        for x, key in grams(texts[tablet], base):
            if owners.get(key, (0, 0))[0] == 1:
                sides[key] |= 1 if x + K <= cut else 2 if x >= cut else 3
    halves = []
    for first, last, tablet, start, _ in found:
        if tablet in cuts:
            # A quotation running across the cut would be a false success.
            if start + last - first < cuts[tablet]:
                halves.append((first, last, tablet, start, 0))
            elif start >= cuts[tablet]:
                halves.append((first, last, tablet, start, 1))
    pairs = gather(halves, lambda piece: piece[4],
                   lambda left, right: fits(left, right, source, owners, texts, base, sides))
    own = [rows for (x, y), rows in pairs.items() if x == y]
    other = [rows for (x, y), rows in pairs.items() if x != y]

    def share(group):
        return sum(count_fits(rows) / len(rows) for rows in group) / len(group) if group else 0.0

    own_share, other_share = share(own), share(other)
    own_with = sum(count_fits(rows) > 0 for rows in own)
    ready = (len(own) >= HALVES_NEEDED and own_with >= HALF_FITS_NEEDED and bool(other)
             and own_share >= HALF_RATIO * other_share)
    return {
        "works_cut": len(cuts),
        "same_work": {"pairs_meeting": len(own), "pairs_with_a_fit": own_with,
                      "average_share_of_places_that_fit": own_share},
        "different_works": {"pairs_meeting": len(other),
                            "pairs_with_a_fit": sum(count_fits(rows) > 0 for rows in other),
                            "average_share_of_places_that_fit": other_share},
        "weight_of_a_fit": own_share / other_share if other_share else None,
        "weight_of_a_miss": (1 - own_share) / (1 - other_share) if other_share < 1 else None,
        "ready": ready,
    }


def decide(problems, places, fitting, ready, compared, rate):
    if problems:
        return "NOT_READY"
    if places < PLACES_NEEDED:
        return "TOO_LITTLE_SHARED"
    if not ready or compared < PAIRS_NEEDED:
        return "MEASURE_TOO_WEAK"
    if fitting == 0:
        return "NO_DIVISION"
    if fitting >= PLACES_NEEDED and rate <= RATE:
        return "UNUSUAL_DIVISION"
    return "NOT_UNUSUAL"


# ------------------------------------------------------------------ invented cases

def self_check():
    """Invented numbers with answers worked out by hand."""
    def run(low, high):
        return list(range(low, high + 1))

    source = array("i", [BREAK])
    # The first passage appears twice, as it might in two works of the Báb.
    for low in (1, 1, 31, 61, 81, 201):
        source.extend(run(low, low + 19))
        source.append(BREAK)
    bodies = [
        run(1, 10), run(8, 17),                      # 0, 1: each completes the other
        run(31, 50), run(35, 42), run(31, 50),       # 2, 3, 4: one contains the other
        run(61, 68), run(70, 78),                    # 5, 6: one word missing between
        run(81, 90), run(81, 86) + [999] + run(88, 97),   # 7, 8: broken by a variant
        run(201, 210), run(208, 217), run(211, 215),      # 9, 10, 11: a third holder
    ]
    texts = {}
    for i, body in enumerate(bodies):
        filler = 1000 + 20 * i
        texts[i] = array("i", run(filler, filler + 8) + body + run(filler + 9, filler + 17))
    base = 2000
    starts, owners = make_index(source, [(i, [text]) for i, text in texts.items()], base, 1009)
    found = [piece for i, text in texts.items()
             for piece in pieces(i, text, source, starts, base)]
    pairs = gather(found, lambda piece: piece[2],
                   lambda left, right: fits(left, right, source, owners, texts, base))
    answer = {pair: (len(rows), count_fits(rows)) for pair, rows in pairs.items()}
    expected = {(0, 1): (1, 1), (2, 3): (1, 0), (3, 4): (1, 0), (7, 8): (1, 0),
                (9, 10): (1, 0), (9, 11): (1, 0), (10, 11): (1, 0)}
    failures = []
    if answer != expected:
        failures.append("invented cases gave %s" % sorted(answer.items()))
    if [address([3, 3, 5], i) for i in (0, 2, 3, 4)] != ["1:1", "1:3", "3:1", "3:2"]:
        failures.append("paragraph addresses are wrong")
    if longest_shared([1, 2, 3, 4], [9, 2, 3, 4, 1]) != 3:
        failures.append("shared run length is wrong")
    return failures


# ----------------------------------------------------------------------- the study

def write_rows(path, header, rows):
    with open(path, "x", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def study(raw, out, problems, notes):
    result = {}
    tablets, sources = load(raw, problems, notes)
    # A family name may belong to a different panel. Retain the whole
    # family for rarity counts, always score the identified focal text.
    for name in (A, B):
        hits = [f for f, group in tablets.items() if any(r[0] == name for r in group)]
        if len(hits) == 1 and hits[0] != name:
            assert name not in tablets
            notes.append(f"Represent {hits[0]} by {name} for the named comparison.")
            tablets[name] = tablets.pop(hits[0])
        if name not in tablets:
            problems.append("%s is missing" % name)
    if not sources:
        problems.append("there are no BB records")
    if problems:
        return result
    index = load_index(raw)
    names = sorted(tablets)
    place_of = {name: i for i, name in enumerate(names)}
    focal = tuple(sorted((place_of[A], place_of[B])))

    # One text per family is compared. Every text counts when asking who has a run.
    pins, texts, ends = {}, {}, {}
    for name in names:
        pin, stops, words = min(tablets[name], key=lambda row: (name in (A,B) and row[0] != name, -len(row[2]), row[0]))
        i = place_of[name]
        pins[i], ends[i], texts[i] = pin, stops, words
    known = {name: (ends[place_of[name]], texts[place_of[name]]) for name in (A, B)}
    result["known_quotation_run"] = check_seen(known, index, problems)
    if problems:
        return result
    masked = {}
    result["tablets"] = {}
    for name in (A, B):
        i = place_of[name]
        masked[i], paragraphs = hide(name, texts[i], ends[i], index)
        result["tablets"][name] = {
            "pin": pins[i], "words": len(texts[i]), "paragraphs": len(ends[i]),
            "hidden_paragraphs": paragraphs,
            "words_left": sum(word >= 0 for word in masked[i])}

    source, begins = array("i", [BREAK]), []
    for _, _, words in sources:
        begins.append(len(source))
        source.extend(words)
        source.append(BREAK)
    base = 1 + max(max(source), max(max(row[2]) for rows in tablets.values() for row in rows))
    groups = [(place_of[name], [row[2] for row in tablets[name]]) for name in names]
    starts, owners = make_index(source, groups, base)
    found = []
    for i in range(len(names)):
        found.extend(pieces(i, masked.get(i, texts[i]), source, starts, base))
    pairs = gather(found, lambda piece: piece[2],
                   lambda left, right: fits(left, right, source, owners, texts, base))
    ours = pairs.get(focal, [])
    taken, as_many, rate = compare(pairs, focal, names)
    scale = calibrate(found, texts, ends, focal, source, owners, base)
    answer = decide(problems, len(ours), count_fits(ours), scale["ready"], len(taken), rate)
    result.update({
        "answer": answer,
        "pair": {"places": len(ours), "places_that_fit": count_fits(ours)},
        "comparison": {"pairs_that_meet": len(pairs), "pairs_used": len(taken),
                       "with_as_many_fits": as_many, "rate": rate},
        "calibration": scale,
        "size": {"BH_families": len(names), "BB_records": len(sources),
                 "BB_words": len(source) - len(sources) - 1, "quotations_found": len(found)},
    })

    # Written forms for reading. Only now is any wording looked up.
    def locate(at):
        record = bisect_right(begins, at) - 1
        return record, at - begins[record]

    packet = []
    if answer == "UNUSUAL_DIVISION":
        packet = [(focal, row) for row in ours if not row[0]]
        others = [(pair, pairs[pair][0]) for pair in taken if count_fits(pairs[pair])]
        others.sort(key=lambda item: digest("choose", names[item[0][0]], names[item[0][1]]))
        packet += others[:READER_COMPARISONS]
        packet.sort(key=lambda item: digest("show", names[item[0][0]], names[item[0][1]],
                                            item[1][4][0], item[1][5][0]))
    wanted = {pins[i]: (ends[i], texts[i]) for i in focal}
    for row in ours + [row for _, row in packet]:
        pin, stops, words = sources[locate(row[4][0])[0]]
        wanted[pin] = (stops, words)
    spelled = written(raw, wanted, index, notes)

    rows = []
    for count, row in enumerate(ours, 1):
        low, high = min(row[4][0], row[5][0]), max(row[4][1], row[5][1])
        record, offset = locate(low)
        pin, stops, _ = sources[record]
        line = [count, "no" if row[0] else "yes", pin, address(stops, offset), high - low + 1,
                " ".join(spelled[pin][offset:offset + high - low + 1])]
        by_tablet = {piece[2]: piece for piece in row[4:6]}
        for name in (A, B):
            i = place_of[name]
            first, last, _, start, _ = by_tablet[i]
            line += [address(ends[i], start), first - low + 1, last - low + 1,
                     " ".join(spelled[pins[i]][start:start + last - first + 1])]
        rows.append(line)
    header = ["place", "fits", "source", "source_at", "source_words", "source_text"]
    for name in (A, B):
        header += [name + "_at", name + "_first_word", name + "_last_word", name + "_text"]
    write_rows(out / "places.tsv", header, rows)

    if packet:
        shown, key = [], []
        for count, (pair, row) in enumerate(packet, 1):
            left, right = sorted(row[4:6])
            record, offset = locate(left[0])
            pin, _, words = sources[record]
            low = max(0, offset - CONTEXT)
            high = min(len(words), offset + max(left[1], right[1]) - left[0] + 1 + CONTEXT)
            shift = begins[record] + low
            label = "P%02d" % count
            shown.append([label, high - low, " ".join(spelled[pin][low:high])])
            key.append([label, "ours" if pair == focal else "comparison",
                        names[left[2]], names[right[2]], pin,
                        right[0] - shift, left[1] - shift + 1])
        write_rows(out / "passages.tsv", ["passage", "words", "text"], shown)
        write_rows(out / "key.tsv", ["passage", "group", "has_first_part", "has_second_part",
                                     "source", "second_part_starts_after_word",
                                     "first_part_stops_after_word"], key)
    return result


def file_hash(path):
    value = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            value.update(block)
    return value.hexdigest()


def main():
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python3 -B control.py RAW OUT")
    raw, out = Path(sys.argv[1]), Path(sys.argv[2])
    missing = [name for name in INPUTS if not (raw / name).is_file()]
    if missing:
        raise SystemExit("Missing from RAW: " + ", ".join(missing))
    out.mkdir(parents=True, exist_ok=True)
    present = [name for name in OUTPUTS if (out / name).exists()]
    if present:
        raise SystemExit("Already in OUT: " + ", ".join(present))
    problems, notes = self_check(), []
    result = {} if problems else study(raw, out, problems, notes)
    result.setdefault("answer", "NOT_READY")
    report = {"usable": not problems, "answer": result.pop("answer"),
              "problem_count": len(problems), "problems": problems[:20], "notes": notes}
    report.update(result)
    report["settings"] = {
        "K": K, "MOST_TABLETS": MOST_TABLETS, "MOST_SOURCES": MOST_SOURCES,
        "NEARBY": NEARBY, "ALIKE": ALIKE, "PLACES_NEEDED": PLACES_NEEDED,
        "PAIRS_NEEDED": PAIRS_NEEDED, "RATE": RATE, "HALVES_FROM": HALVES_FROM,
        "HALVES_NEEDED": HALVES_NEEDED, "HALF_FITS_NEEDED": HALF_FITS_NEEDED,
        "HALF_RATIO": HALF_RATIO, "QUOTE_CHECK": QUOTE_CHECK}
    report["sha256"] = {name: file_hash(raw / name) for name in INPUTS}
    report["sha256"]["control.py"] = file_hash(Path(__file__))
    with open(out / "result.json", "x", encoding="utf-8") as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    print(report["answer"])


if __name__ == "__main__":
    main()
