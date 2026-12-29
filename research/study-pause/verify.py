#!/usr/bin/env python3
"""Look for copies of the supplied passages by a route insert.py does not use.

    python3 -B verify.py RAW OUT
    python3 -B verify.py RAW OUT --open 0,1,2,3

The rules and their reasons are in insert.md. Nothing is taken from insert.py or
its output. Standard library only, offline. OUT must be new or empty.
Output files hold coordinates and counts, never source text. Copies in splits
that are not open are counted but not located.
"""

import csv
import hashlib
import json
import random
import sys
import unicodedata
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import accumulate
from pathlib import Path

VERSION = "verify-1"
SEED = "verify-1:"

# ---- Rules fixed before any run -------------------------------------------

SEQ = 20              # letters in a shared sequence, spaces ignored
MIN_LETTERS = 160     # fewest shared letters
MIN_LONGEST = 48      # longest unbroken shared run
OF_WINDOW = 0.5       # shared letters / letters in the passage
OF_OTHER = 0.8        # shared letters / letters in the other record
FLANK = 240           # letters on each side examined for shared context
LOSS = 0.10           # words removed from the thinned control
SAMPLE = 40           # real prayers read from each kind of family
SAMPLE_LETTERS = (600, 6000)
SIGN_EVERY = 600      # a sampled prayer has a call to God at least this often
MIN_WITH_COPY = 10    # fewer sampled prayers with a copy decide nothing
FAMILY_LOSS = 0.5     # share of copies hidden by the family rule that matters

# Settings of insert.py, repeated here only to measure their effect.
INSERT_MAX_FAMILIES = 4
INSERT_RECORD_EDGE = 6
INSERT_PARAGRAPH_EDGE = 2

RULES = ("SEQ", "MIN_LETTERS", "MIN_LONGEST", "OF_WINDOW", "OF_OTHER", "FLANK",
         "LOSS", "SAMPLE", "SAMPLE_LETTERS", "SIGN_EVERY", "MIN_WITH_COPY",
         "FAMILY_LOSS", "INSERT_MAX_FAMILIES", "INSERT_RECORD_EDGE",
         "INSERT_PARAGRAPH_EDGE")

# The first three are the coordinates in insert.py. The fourth is the text
# after the instruction, which insert.py does not report as a target.
WINDOWS = (
    ("D1", "BH00085", 38, 38),
    ("D2", "BH00085", 42, 58),
    ("D3", "BH00018", 73, 76),
    ("D3_next", "BH00018", 77, 81),
)

# A shared passage already reported in two.md: (record, paragraph, word) twice.
KNOWN = (("BH00085", 26, 20), ("BH00018", 65, 61))

SAME = str.maketrans({
    "ى": "ي", "ی": "ي", "ے": "ي", "ک": "ك", "گ": "ك", "پ": "ب", "چ": "ج",
    "ژ": "ز", "ة": "ه", "ە": "ه", "ہ": "ه", "ھ": "ه", "ٱ": "ا", "ء": None,
})


def letters(word):
    """Letters only. Hamzas, vowels, digits, joiners and strokes are dropped."""
    word = unicodedata.normalize("NFKD", word).translate(SAME)
    return "".join(c for c in word if unicodedata.category(c) == "Lo")[:255]


SIGNS = tuple(letters(sign) for sign in ("اللهم", "سبحانک", "یاالهی", "الهیالهی"))


# ---- Loading --------------------------------------------------------------

class Record:
    def __init__(self, pin, family, lang, split, ends, panel):
        self.pin, self.family, self.lang = pin, family, lang
        self.split, self.ends, self.panel = split, ends, panel
        self.text, self.sizes = "", b""        # letters, letters in each word
        self.words_to, self.letters_to = [0], [0]
        self.uneven = 0


def load_records(raw):
    with open(raw / "records.csv", encoding="utf-8-sig", newline="") as handle:
        panels = {row["pin"]: row["panel"] for row in csv.DictReader(handle)}
    records = {}
    with open(raw / "records.tsv", encoding="utf-8-sig") as handle:
        for line in handle:
            cells = line.split(None, 5)
            if len(cells) < 6:
                continue
            count = int(cells[4])
            ends = [int(x) for x in cells[5].split(None, count)[:count]]
            pin = cells[0]
            records[pin] = Record(pin, cells[1], cells[2], cells[3], ends,
                                  panels.get(pin) or pin[:2])
    return records


def load_forms(raw, records):
    """Fill the records from the written words, not from the word numbers."""
    cache, pieces, notes = {}, defaultdict(dict), Counter()
    with open(raw / "forms.tsv", encoding="utf-8-sig") as handle:
        for line in handle:
            cells = line.rstrip("\r\n").split("\t")
            if len(cells) < 3:
                continue
            record = records.get(cells[0])
            number = int(cells[1]) if cells[1].isdigit() else 0
            if record is None or not 1 <= number <= len(record.ends):
                notes["rows_without_a_place"] += 1
                continue
            words = []
            for token in cells[2:]:
                if token:
                    if token not in cache:
                        cache[token] = letters(token)
                    words.append(cache[token])
            text, sizes = pieces[cells[0]].get(number, ("", b""))
            pieces[cells[0]][number] = (text + "".join(words),
                                        sizes + bytes(map(len, words)))
    for pin, record in records.items():
        rows, texts, sizes, previous = pieces.pop(pin, {}), [], [], 0
        for number, end in enumerate(record.ends, 1):
            text, size = rows.get(number, ("", b""))
            record.uneven += len(size) != end - previous
            previous = end
            texts.append(text)
            sizes.append(size)
            record.words_to.append(record.words_to[-1] + len(size))
            record.letters_to.append(record.letters_to[-1] + len(text))
        record.text, record.sizes = "".join(texts), b"".join(sizes)
        notes["records"] += 1
        notes["words"] += len(record.sizes)
        notes["letters"] += len(record.text)
        notes["records_without_words"] += not record.text
        notes["paragraphs_with_another_length"] += record.uneven
    return notes


def load_catalogue(raw, pins):
    csv.field_size_limit(10 ** 9)
    with open(raw / "catalog.csv", encoding="utf-8-sig", newline="") as handle:
        return {row["PIN"]: row for row in csv.DictReader(handle)
                if row.get("PIN") in pins}


def field(row, name):
    return " ".join((row.get(name) or "").split())[:40]


# ---- Places ---------------------------------------------------------------

def cuts(record):
    return list(accumulate(record.sizes, initial=0))


def spot(record, at):
    """Paragraph and word of a letter, both counted from 1."""
    paragraph = bisect_right(record.letters_to, at)
    word = bisect_right(cuts(record), at) - record.words_to[paragraph - 1]
    return "%d.%d" % (paragraph, word)


def start_of(record, paragraph, word):
    return cuts(record)[record.words_to[paragraph - 1] + word - 1]


def edge_count(ends):
    """Word positions insert.py would accept as a start at an edge, and all."""
    size = ends[-1] if ends else 0
    near = set(range(min(size, INSERT_RECORD_EDGE + 1)))
    for end in ends:
        near.update(range(max(0, end - INSERT_PARAGRAPH_EDGE),
                          min(size, end + INSERT_PARAGRAPH_EDGE + 1)))
    return len(near), size


# ---- Shared letters -------------------------------------------------------

def make_table(queries):
    table = defaultdict(list)
    for k, query in enumerate(queries):
        text = query["text"]
        for q in range(len(text) - SEQ + 1):
            table[text[q:q + SEQ]].append((k, q))
    return dict(table)


def shared_runs(text, table):
    """Unbroken shared runs: {query: [(place there, place here, length)]}."""
    live, found = {}, defaultdict(list)
    for w in [w for w in range(len(text) - SEQ + 1) if text[w:w + SEQ] in table]:
        for k, q in table[text[w:w + SEQ]]:
            run = live.get((k, q - w))
            if run and run[1] + run[2] == w:
                run[2] += 1
            else:
                live[k, q - w] = run = [q, w, 1]
                found[k].append(run)
    return {k: [(q, w, n + SEQ - 1) for q, w, n in runs]
            for k, runs in found.items()
            if max(run[2] for run in runs) + SEQ - 1 >= MIN_LONGEST}


def tile(runs, q_size, w_size):
    """Greedy tiling, longest first. Each letter is used once, in any order.

    A repeated formula therefore counts only as often as both texts have it,
    and a copy with its parts rearranged is still found.
    """
    used_q, used_w, tiles = bytearray(q_size), bytearray(w_size), []
    for q, w, n in sorted(runs, key=lambda r: (-r[2], r[0], r[1])):
        start = 0
        for i in range(n + 1):
            if i < n and not used_q[q + i] and not used_w[w + i]:
                continue
            if i - start >= SEQ:
                tiles.append((q + start, w + start, i - start))
                used_q[q + start:q + i] = b"\x01" * (i - start)
                used_w[w + start:w + i] = b"\x01" * (i - start)
            start = i + 1
    return sorted(tiles)


def shared_share(tiles, begin, end):
    if end <= begin:
        return None
    return sum(max(0, min(q + n, end) - max(q, begin))
               for q, _, n in tiles) / (end - begin)


def in_order(tiles):
    """Largest share of the shared letters that keeps one order in both."""
    best = []
    for i, (_, w, n) in enumerate(tiles):
        best.append(n + max((best[j] for j in range(i) if tiles[j][1] < w),
                            default=0))
    return max(best) / sum(n for _, _, n in tiles)


def weigh(tiles, begin, end, w_size):
    """Judge one passage against one record. None if too little is shared."""
    inside = []
    for q, w, n in tiles:
        a, b = max(q, begin), min(q + n, end)
        if a < b:
            inside.append((a, w + a - q, b - a))
    covered = sum(n for _, _, n in inside)
    longest = max((n for _, _, n in inside), default=0)
    if covered < MIN_LETTERS or longest < MIN_LONGEST:
        return None
    copy = covered >= OF_WINDOW * (end - begin) or covered >= OF_OTHER * w_size
    return {"status": "copy" if copy else "part", "shared_letters": covered,
            "longest_run": longest, "share_of_window": covered / (end - begin),
            "share_of_other": covered / w_size, "in_order": in_order(inside),
            "inside": inside}


# ---- Real prayers for the retrieval check ---------------------------------

def rank(pin):
    return hashlib.sha256((SEED + pin).encode()).hexdigest()


def pick_sample(records, opened, skip):
    """Up to SAMPLE prayers from families of several and of one, one each."""
    members = Counter(record.family for record in records.values())
    chosen, used = {"several": [], "one": []}, set(skip)
    for record in sorted(records.values(), key=lambda r: rank(r.pin)):
        size = len(record.text)
        if (record.panel not in ("BH", "BB") or record.split not in opened
                or record.family in used
                or not SAMPLE_LETTERS[0] <= size <= SAMPLE_LETTERS[1]):
            continue
        signs = sum(record.text.count(sign) for sign in SIGNS)
        kind = "several" if members[record.family] > 1 else "one"
        if signs >= 2 and signs * SIGN_EVERY >= size and len(chosen[kind]) < SAMPLE:
            used.add(record.family)
            chosen[kind].append(record)
    return chosen


def visibility(own, families):
    """What insert.py's exclusions would do with the copies found here."""
    if len(families) >= INSERT_MAX_FAMILIES:     # with its own, more than four
        return "too_many_families"
    if families:
        return "visible"
    return "own_family_only" if own else "no_copy"


# ---- Checks on invented material ------------------------------------------

def self_check():
    rng = random.Random(1)
    a, b = ("".join(rng.choice("ابتجدرسعفلمن") for _ in range(100))
            for _ in range(2))
    other = "ق" * 30 + b + "ق" * 30 + a
    runs = shared_runs(other, make_table([{"text": a + b}])).get(0, [])
    tiles = tile(runs, 200, len(other))
    moved = weigh(tiles, 0, 200, len(other))
    record = Record("X", "X", "-", "0", [2, 3], "")
    record.sizes = bytes([3, 2, 4])
    record.words_to, record.letters_to = [0, 2, 3], [0, 5, 9]
    tests = {
        "spelling": letters("إلـٰهِی") == letters("الهي") != "",
        "digits": letters("۱۲،") == "",
        "tiles": tiles == [(0, 160, 100), (100, 30, 100)],
        "rearranged_copy": (moved is not None and moved["status"] == "copy"
                            and moved["in_order"] == 0.5),
        "too_little": weigh(tiles, 0, 100, 1000) is None,
        "part": (weigh(tiles, 0, 600, 10000) or {}).get("status") == "part",
        "places": (spot(record, 4), spot(record, 5)) == ("1.2", "2.1"),
        "word_start": start_of(record, 2, 1) == 5,
        "edges": edge_count([10, 20]) == (14, 20),
        "hidden": (visibility(1, set()), visibility(0, set("abcd")),
                   visibility(1, set("a"))) == (
                       "own_family_only", "too_many_families", "visible"),
    }
    return {name: bool(value) for name, value in tests.items()}


# ---- Output ---------------------------------------------------------------

def write_table(path, columns, rows):
    def cell(value):
        if value is None:
            return ""
        return "%.3f" % value if isinstance(value, float) else str(value)

    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(columns)
        for row in rows:
            writer.writerow([cell(row.get(column)) for column in columns])


def finish(out, report, status):
    report["status"] = status
    with open(out / "verify.json", "w", encoding="utf-8") as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    print("%s: %s" % (VERSION, status))
    for name, window in report.get("windows", {}).items():
        print("%s: %s" % (name, window["verdict"]))
    return 0 if status == "done" else 1


COPY_COLUMNS = (
    "window", "status", "relation", "hidden_from_insert_by", "pin", "family",
    "panel", "split", "shared_letters", "longest_run", "share_of_window",
    "share_of_other", "in_order", "shared_before", "shared_after", "host_from",
    "host_to", "other_from", "other_to", "other_letters_before",
    "other_letters_after", "date", "extract", "manuscripts_listed")

HIDDEN_BY = {"same_family": "family_rule", "other_work": "two_works_rule"}


def copy_line(window, record, relation, found, tiles):
    host, inside = window["record"], found["inside"]
    begin, end = window["begin"], window["end"]
    first = min(w for _, w, _ in inside)
    last = max(w + n for _, w, n in inside)
    line = {key: found[key] for key in (
        "status", "shared_letters", "longest_run", "share_of_window",
        "share_of_other", "in_order")}
    line.update({
        "window": window["name"], "relation": relation, "pin": record.pin,
        "hidden_from_insert_by": HIDDEN_BY.get(relation, ""),
        "family": record.family, "panel": record.panel, "split": record.split,
        "shared_before": shared_share(tiles, max(0, begin - FLANK), begin),
        "shared_after": shared_share(tiles, end, min(len(host.text), end + FLANK)),
        "host_from": spot(host, inside[0][0]),
        "host_to": spot(host, inside[-1][0] + inside[-1][2] - 1),
        "other_from": spot(record, first), "other_to": spot(record, last - 1),
        "other_letters_before": first,
        "other_letters_after": len(record.text) - last})
    return line


def verdict(window, counts, thinned, shuffled):
    def copies(relation):
        return counts[window["name"], "copy", relation, "open"]

    if window["end"] - window["begin"] < MIN_LETTERS:
        return "too_short_to_test"
    if shuffled:
        return "not_tested_word_order_does_not_matter"
    if copies("other_family"):
        return "copy_in_another_family"
    if copies("same_family"):
        return "copy_in_own_family"
    if copies("other_work"):
        return "copy_in_other_work"
    if any(n and key[0] == window["name"] and key[1] == "copy"
           for key, n in counts.items()):
        return "copy_in_masked_split"
    if not thinned:
        return "not_tested_thinned_copy_missed"
    if any(n and key[0] == window["name"] for key, n in counts.items()):
        return "parts_only"
    return "none_found"


# ---- Run ------------------------------------------------------------------

def run(raw, out, opened):
    out.mkdir(parents=True, exist_ok=True)
    checks = self_check()
    report = {"version": VERSION, "status": "", "self_check": checks,
              "rules": {name: globals()[name] for name in RULES}}
    if not all(checks.values()):
        return finish(out, report, "self_check_failed")

    records = load_records(raw)
    report["inputs"] = dict(load_forms(raw, records))
    absent = [name for name, pin, _, last in WINDOWS
              if pin not in records or len(records[pin].ends) < last]
    if absent:
        report["windows_not_found"] = absent
        return finish(out, report, "supplied_coordinates_not_found")
    hosts = {pin: records[pin] for _, pin, _, _ in WINDOWS}
    if any(host.uneven for host in hosts.values()):
        return finish(out, report, "host_words_do_not_match_records")

    named = opened is not None
    opened = opened if named else {host.split for host in hosts.values()}
    two = {host.family for host in hosts.values()}
    report["splits"] = {"open": sorted(opened), "named_by_supervisor": named}

    # The two whole records, the controls and the sampled prayers
    windows = [{"name": name, "record": records[pin], "first": first,
                "last": last, "begin": records[pin].letters_to[first - 1],
                "end": records[pin].letters_to[last]}
               for name, pin, first, last in WINDOWS]
    queries = [{"kind": "host", "name": pin, "record": host, "text": host.text}
               for pin, host in hosts.items()]
    for window in windows:
        host, at = window["record"], cuts(window["record"])
        words = [host.text[at[i]:at[i + 1]] for i in range(
            host.words_to[window["first"] - 1], host.words_to[window["last"]])]
        rng = random.Random(SEED + window["name"])
        thinned = [word for word in words if rng.random() >= LOSS]
        rng.shuffle(words)
        for kind, chosen in (("thinned", thinned), ("shuffled", words)):
            queries.append({"kind": kind, "name": window["name"],
                            "record": host, "text": "".join(chosen)})
    sample = pick_sample(records, opened, two)
    for stratum, chosen in sample.items():
        for record in chosen:
            queries.append({"kind": "sample", "name": stratum, "record": record,
                            "text": record.text, "own": 0, "families": set()})

    table = make_table(queries)
    counts, controls, lines, profile = Counter(), Counter(), [], {}
    families, known = defaultdict(set), False
    known_q = start_of(records[KNOWN[0][0]], *KNOWN[0][1:])
    known_w = start_of(records[KNOWN[1][0]], *KNOWN[1][1:])
    for record in records.values():
        for k, runs in shared_runs(record.text, table).items():
            query = queries[k]
            kind, host = query["kind"], query["record"]
            if (host is record) == (kind in ("host", "sample")) and kind != "shuffled":
                continue
            tiles = tile(runs, len(query["text"]), len(record.text))
            if kind != "host":
                found = weigh(tiles, 0, len(query["text"]), len(record.text))
                if not found or found["status"] != "copy":
                    continue
                if kind != "sample":
                    controls[query["name"], kind] += 1
                elif record.family == host.family:
                    query["own"] += 1
                else:
                    query["families"].add(record.family)
                continue

            if (host.pin, record.pin) == (KNOWN[0][0], KNOWN[1][0]):
                known = any(q <= known_q < q + n and q - w == known_q - known_w
                            for q, w, n in tiles)
            relation = ("same_family" if record.family == host.family else
                        "other_work" if record.family in two else "other_family")
            state = "open" if record.split in opened else "masked"
            for window in windows:
                if window["record"] is not host:
                    continue
                found = weigh(tiles, window["begin"], window["end"],
                              len(record.text))
                if not found:
                    continue
                counts[window["name"], found["status"], relation, state] += 1
                if found["status"] == "copy":
                    families[window["name"]].add(record.family)
                if state == "open":
                    lines.append(copy_line(window, record, relation, found, tiles))
            if state == "open":
                for number in range(1, len(host.ends) + 1):
                    share = shared_share(tiles, host.letters_to[number - 1],
                                         host.letters_to[number])
                    if share:
                        cell = profile.setdefault((host.pin, number), {})
                        cell[relation] = max(share, cell.get(relation, 0.0))
                        if share >= OF_WINDOW:
                            cell.setdefault("families", set()).add(record.family)

    # Catalogue facts for located copies only
    pins = {line["pin"] for line in lines if line["status"] == "copy"} | set(hosts)
    catalogue = load_catalogue(raw, pins)
    for line in lines:
        row = catalogue.get(line["pin"])
        if row:
            line.update({"date": field(row, "Date"), "extract": field(row, "Extract"),
                         "manuscripts_listed": "yes" if field(row, "Manuscripts")
                         else "no"})

    report["known_overlap_found"] = known
    members = Counter(record.family for record in records.values())
    report["windows"] = {}
    for window in windows:
        name, host = window["name"], window["record"]
        thinned, shuffled = controls[name, "thinned"], controls[name, "shuffled"]
        report["windows"][name] = {
            "verdict": verdict(window, counts, thinned, shuffled),
            "pin": host.pin,
            "paragraphs": "%d-%d" % (window["first"], window["last"]),
            "letters": window["end"] - window["begin"],
            "letters_after_it_in_the_record": len(host.text) - window["end"],
            "host_language_label": host.lang,
            "host_date": field(catalogue.get(host.pin, {}), "Date"),
            "other_records_in_host_family": members[host.family] - 1,
            "families_with_a_copy": len(families[name]),
            "found": {" ".join(key[1:]): n for key, n in sorted(counts.items())
                      if key[0] == name},
            "thinned_copy_recognized": bool(thinned),
            "records_matching_shuffled_words": shuffled}

    # How often the exclusions in insert.py would hide a real copy
    sample_rows, retrieval = [], {}
    for query in queries:
        if query["kind"] == "sample":
            sample_rows.append({
                "family_kind": query["name"], "pin": query["record"].pin,
                "family": query["record"].family, "letters": len(query["text"]),
                "copies_in_own_family": query["own"],
                "other_families_with_a_copy": len(query["families"]),
                "for_insert": visibility(query["own"], query["families"])})
    for stratum in sample:
        kinds = Counter(row["for_insert"] for row in sample_rows
                        if row["family_kind"] == stratum)
        retrieval[stratum] = {"prayers": sum(kinds.values()),
                              "with_a_copy": sum(kinds.values()) - kinds["no_copy"],
                              **kinds}
    several = retrieval["several"]
    if several["with_a_copy"] < MIN_WITH_COPY:
        reading = "too_few_copies_to_say"
    elif several.get("own_family_only", 0) >= FAMILY_LOSS * several["with_a_copy"]:
        reading = "family_rule_hides_most_copies"
    else:
        reading = "family_rule_hides_a_minority"
    report["retrieval"] = {"by_family_kind": retrieval, "reading": reading}

    # How easily any position passes insert.py's test for a start at an edge
    near = total = 0
    for record in records.values():
        if (record.split in opened and record.panel in ("BH", "BB")
                and len(record.ends) > 1):
            a, b = edge_count(record.ends)
            near, total = near + a, total + b
    shares = {pin: edge_count(host.ends) for pin, host in hosts.items()}
    shares["open_BH_and_BB_records"] = (near, total)
    report["share_of_word_positions_insert_accepts_as_an_edge"] = {
        name: round(a / b, 4) if b else None for name, (a, b) in shares.items()}

    order = {"copy": 0, "part": 1}
    lines.sort(key=lambda l: (l["window"], order[l["status"]],
                              -l["shared_letters"], l["pin"]))
    write_table(out / "copies.tsv", COPY_COLUMNS, lines)
    write_table(out / "sample.tsv",
                ("family_kind", "pin", "family", "letters", "copies_in_own_family",
                 "other_families_with_a_copy", "for_insert"), sample_rows)
    paragraphs = []
    for pin, host in hosts.items():
        for number in range(1, len(host.ends) + 1):
            cell = profile.get((pin, number), {})
            paragraphs.append({
                "pin": pin, "paragraph": number,
                "letters": host.letters_to[number] - host.letters_to[number - 1],
                "windows": " ".join(w["name"] for w in windows if w["record"] is host
                                    and w["first"] <= number <= w["last"]),
                "best_same_family": cell.get("same_family", 0.0),
                "best_other_work": cell.get("other_work", 0.0),
                "best_other_family": cell.get("other_family", 0.0),
                "families_sharing_half": len(cell.get("families", ()))})
    write_table(out / "paragraphs.tsv",
                ("pin", "paragraph", "letters", "windows", "best_same_family",
                 "best_other_work", "best_other_family", "families_sharing_half"),
                paragraphs)
    return finish(out, report, "done" if known else "known_overlap_not_found")


def main(argv):
    if len(argv) not in (3, 5) or (len(argv) == 5 and argv[3] != "--open"):
        print(__doc__, file=sys.stderr)
        return 2
    raw, out = Path(argv[1]).resolve(), Path(argv[2]).resolve()
    opened = None
    if len(argv) == 5:
        opened = set(argv[4].split(","))
        if not opened <= set("01234"):
            print("--open takes split numbers from 0 to 4", file=sys.stderr)
            return 2
    lacking = [name for name in ("records.csv", "records.tsv", "forms.tsv",
                                 "catalog.csv") if not (raw / name).is_file()]
    if lacking:
        print("Missing from RAW: " + ", ".join(lacking), file=sys.stderr)
        return 2
    if out == raw or raw in out.parents:
        print("OUT must be outside RAW", file=sys.stderr)
        return 2
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        print("OUT must be new or empty", file=sys.stderr)
        return 2
    return run(raw, out, opened)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
