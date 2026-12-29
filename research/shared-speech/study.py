#!/usr/bin/env python3
"""Where two voices part: a call-and-reply reading. See plan.md.

Usage: python3 -B study.py RAW OUT

Reads RAW/records.csv, RAW/forms.tsv and RAW/records.tsv (token totals only).
Writes a fresh OUT. Python 3.9 standard library, no network, no subprocesses.
"""
import bisect
import csv
import hashlib
import json
import random
import sys
import unicodedata
from array import array
from collections import Counter, defaultdict
from pathlib import Path

SEED = "counterpart-1"
SHARED = 3        # fewest spoken words both speeches share after the marker
PROBE = 40        # spoken words compared when ranking shared openings
REACH = 100       # words of the receiving text searched for each call
OPEN = 5          # pairs on a card
NEXT = 5          # pairs withheld
CALLS = 600       # most words of a source ever used as calls
BASES = 30        # passages wanted
FEWEST = 15       # fewer than this is insufficient material
PER_SOURCE = 3    # most passages from one source record
DONORS = 20       # usable comparison speeches considered per passage
OVERLAP = 2       # most opening pairs a comparison may share with the rule
RESERVED = "4"    # source split kept for a later confirmation

VARIANTS = ("R", "C", "S", "N", "J")
LABELS = {
    "R": "rule",
    "C": "another speech of the Bab, same receiving text and start",
    "S": "pairs of R in another order",
    "N": "uninterrupted prose",
    "J": "two intact runs joined once",
}

# Receiving texts discussed in dialogue.md and older.md.
SEEN = {"BH00505", "BH03400", "BH01217", "BH02517", "BH00033", "BH00243"}

SPEECH = (
    "قل قال قالت قالوا قلت قلنا يقول تقول نقول اقول يقولون تقولون قولوا قولي قيل "
    "بگو بگوئید گفت گفتم گفتند گوید گویند میگوید میگویند "
    "فرمود فرمودند فرماید فرمایند میفرماید میفرمایند"
).split()

FOLD = {
    "ٱ": "ا",  # alif wasla
    "ى": "ی",  # alif maqsura
    "ي": "ی",  # Arabic ya
    "ك": "ک",  # Arabic kaf
    "ة": "ه",  # ta marbuta
    "ۃ": "ه",
    "ە": "ه",
    "ہ": "ه",
    "ھ": "ه",
}
WAW, FA = "و", "ف"


# ---------------------------------------------------------------- words

def letters(token):
    """Search key: base letters only. NFKD splits hamza and madda off alif."""
    kept = []
    for ch in unicodedata.normalize("NFKD", token):
        if unicodedata.category(ch) == "Lo":
            kept.append(FOLD.get(ch, ch))
    return "".join(kept)


MARKS = {}
for _form in SPEECH:
    _base = letters(_form)
    for _lead in ("", WAW, FA):
        MARKS[_lead + _base] = _base

_WORDS = {}


def word(token):
    """Return (search key, written form without punctuation)."""
    got = _WORDS.get(token)
    if got is None:
        shown = "".join(
            ch for ch in token
            if unicodedata.category(ch)[0] in "LM" or ch == "‌"
        ).strip("‌")
        got = _WORDS[token] = (sys.intern(letters(token)), shown)
    return got


def units(tokens):
    """Yield (key, shown, first token number, tokens spanned) for a paragraph.

    A detached waw or fa is joined to the word after it. Tokens without
    Arabic-script letters are left out but still counted in the numbering.
    """
    held = None
    for number, token in enumerate(tokens, 1):
        key, shown = word(token)
        if not key:
            continue
        if held is not None:
            yield (sys.intern(held[0] + key), held[1] + " " + shown,
                   held[2], number - held[2] + 1)
            held = None
        elif key == WAW or key == FA:
            held = (key, shown, number)
        else:
            yield key, shown, number, 1
    if held is not None:
        yield held[0], held[1], held[2], 1


class Record:
    __slots__ = ("pin", "keys", "shown", "para", "token", "width", "marks")

    def __init__(self, pin):
        self.pin = pin
        self.keys = []
        self.shown = []
        self.para = array("I")
        self.token = array("I")
        self.width = array("I")
        self.marks = []

    def add(self, paragraph, tokens):
        for key, shown, number, width in units(tokens):
            if key in MARKS:
                self.marks.append(len(self.keys))
            self.keys.append(key)
            self.shown.append(shown)
            self.para.append(paragraph)
            self.token.append(number)
            self.width.append(width)

    def speech_end(self, at):
        """Position of the first speech marker after `at`, or the end."""
        place = bisect.bisect_right(self.marks, at)
        return self.marks[place] if place < len(self.marks) else len(self.keys)


# ---------------------------------------------------------------- input

def paragraphs(path):
    with open(path, encoding="utf-8-sig", newline="\n") as lines:
        for line in lines:
            cells = line.rstrip("\r\n").split("\t")
            if len(cells) < 3 or not any(c.strip() for c in cells[2:]):
                continue
            yield cells[0], int(cells[1]), cells[2:]


def read_meta(path):
    """Main records of the two authors in Arabic or Persian."""
    chosen, seen = {}, Counter()
    with open(path, encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            if row["pin"] != row["family"]:
                seen["not a main record"] += 1
            elif row["panel"] not in ("BB", "BH"):
                seen["other panel"] += 1
            elif row["lang"] not in ("ar", "fa"):
                seen["language not given"] += 1
            else:
                seen["read " + row["panel"] + " " + row["lang"]] += 1
                chosen[row["pin"]] = row
    return chosen, seen


def load(path, meta):
    records, totals = {}, Counter()
    for pin, number, tokens in paragraphs(path):
        if pin not in meta:
            continue
        record = records.get(pin)
        if record is None:
            record = records[pin] = Record(pin)
        record.add(number, tokens)
        totals[pin] += sum(1 for token in tokens if token.strip())
    return records, totals


def check_totals(path, totals):
    """Compare token totals with records.tsv. Diagnostic only."""
    result = Counter()
    with open(path, encoding="utf-8-sig", newline="\n") as lines:
        for line in lines:
            head = line.split(" ", 5)
            if head[0] not in totals:
                continue
            try:
                count = int(head[4])
                total = int(head[5].split(" ", count + 1)[count])
            except (IndexError, ValueError):
                result["unparsed"] += 1
                continue
            result["same" if total == totals[head[0]] else "different"] += 1
    return result


def digest(path):
    value = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            value.update(block)
    return value.hexdigest()


def tag(*parts):
    text = "|".join([SEED] + [str(part) for part in parts])
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------- the rule

def common(left, right):
    """Number of equal items at the start of two sequences."""
    count = 0
    for a, b in zip(left, right):
        if a != b:
            break
        count += 1
    return count


def walk(calls, stop, target, start, first=OPEN, total=OPEN + NEXT):
    """Follow the calls through the receiving text.

    Each step keeps target position q (the called word) and q + 1. The first
    `first` steps must use calls before `stop`. Returns (steps, passed over,
    refused) with steps as (call number, q), or None if the path is incomplete.
    """
    keys, para = target.keys, target.para
    last = len(keys) - 1
    steps, missed, refused = [], 0, 0
    at = start
    for number, call in enumerate(calls):
        if len(steps) < first and number >= stop:
            return None
        coming = calls[number + 1] if number + 1 < len(calls) else None
        hit = -1
        for q in range(at, min(at + REACH, last)):
            if keys[q] == call and para[q] == para[q + 1]:
                if keys[q + 1] == coming:
                    refused += 1
                else:
                    hit = q
                    break
        if hit < 0:
            missed += 1
            continue
        steps.append((number, hit))
        if len(steps) == total:
            return steps, missed, refused
        at = hit + 3
    return None


def self_check():
    """The invented example in plan.md."""
    target = Record("example")
    target.keys = ("say the lamp is yours we came in the night "
                   "in haste and the road was long").split()
    target.para = array("I", [1] * len(target.keys))
    path = walk("is lit in the house".split(), 5, target, 3, first=3, total=3)
    if path != ([(0, 3), (2, 10), (3, 13)], 1, 1):
        raise SystemExit("self-check failed: %r" % (path,))


def index_turns(records):
    """Sorted turns of the receiving texts: marker, then the words spoken."""
    rows = []
    for record in records:
        for at in record.marks:
            said = record.keys[at + 1:at + 1 + PROBE]
            if len(said) >= SHARED:
                rows.append(((MARKS[record.keys[at]],) + tuple(said),
                             record.pin, at))
    rows.sort()
    return [row[0] for row in rows], rows


def longest(turn, keys):
    """Longest shared opening and up to two turns that attain it."""
    at = bisect.bisect_left(keys, turn)
    best = 0
    for near in (at - 1, at):
        if 0 <= near < len(keys):
            best = max(best, common(turn, keys[near]))
    if best <= SHARED:  # the marker itself counts as one
        return best - 1, []
    found = []
    near = at - 1
    while near >= 0 and len(found) < 2 and common(turn, keys[near]) >= best:
        found.append(near)
        near -= 1
    near = at
    while (near < len(keys) and len(found) < 2
           and common(turn, keys[near]) >= best):
        found.append(near)
        near += 1
    return best - 1, found


def find_links(sources, records, meta, keys, rows, tally, reserved):
    links = []
    for source in sources:
        kept_back = meta[source.pin]["split"] == RESERVED
        count = reserved if kept_back else tally
        for t in source.marks:
            count["1 turns in the Bab"] += 1
            turn = ((MARKS[source.keys[t]],)
                    + tuple(source.keys[t + 1:t + 1 + PROBE]))
            shared, found = longest(turn, keys)
            if shared < SHARED:
                count["2 lost: opening not shared"] += 1
                continue
            if len(found) != 1:
                count["3 lost: more than one longest match"] += 1
                continue
            _, pin, u = rows[found[0]]
            if pin in SEEN:
                count["4 lost: receiving text already discussed"] += 1
                continue
            target = records[pin]
            while (t + 1 + shared < len(source.keys)
                   and u + 1 + shared < len(target.keys)
                   and source.keys[t + 1 + shared]
                   == target.keys[u + 1 + shared]):
                shared += 1
            if (t + 1 + shared >= len(source.keys)
                    or u + 1 + shared >= len(target.keys)):
                count["5 lost: a text ends with the shared words"] += 1
                continue
            begin = t + shared  # last shared word in the source
            calls = source.keys[begin:begin + CALLS]
            path = walk(calls, source.speech_end(begin) - begin,
                        target, u + shared)
            if path is None:
                count["6 lost: too few replies"] += 1
                continue
            count["7 usable pairs"] += 1
            if kept_back:
                continue
            links.append({
                "source": source.pin, "t": t, "begin": begin,
                "shared": shared, "marker": turn[0],
                "target": pin, "u": u, "path": path,
                "lang": meta[source.pin]["lang"],
                "tag": tag("link", source.pin, t),
            })
    return links


def arrange(links):
    """Every source's best link first, then second links, and so on."""
    by_source = defaultdict(list)
    for link in links:
        by_source[link["source"]].append(link)
    for group in by_source.values():
        group.sort(key=lambda link: (-link["shared"], link["tag"]))
        for rank, link in enumerate(group):
            link["rank"] = rank
    return sorted(links, key=lambda link: (link["rank"], -link["shared"],
                                           link["tag"]))


# ---------------------------------------------------------------- comparisons

def find_prose(target, spans):
    size = 2 * (OPEN + NEXT)
    for low, high in spans:
        for start in range(low, high - size + 1):
            if target.para[start] == target.para[start + size - 1]:
                return list(range(start, start + size))
    return None


def find_join(target, spans, taken):
    """OPEN intact words, then the words after a later use of the last one."""
    keys, para = target.keys, target.para
    after = 2 * (OPEN + NEXT) - OPEN
    for low, high in spans:
        for q in range(low + OPEN - 1, high - 1):
            if para[q - OPEN + 1] != para[q + 1]:
                continue
            for r in range(q + 2, min(q + REACH, high - after)):
                if (keys[r] == keys[q] and keys[r + 1] != keys[q + 1]
                        and para[r] == para[r + after]):
                    places = (list(range(q - OPEN + 1, q + 1))
                              + list(range(r + 1, r + 1 + after)))
                    if not taken.intersection(places):
                        return places
    return None


def reorder(size, rng):
    """An order in which no original neighbors stay next to each other."""
    order = list(range(size))
    while True:
        rng.shuffle(order)
        if all(b != a + 1 for a, b in zip(order, order[1:])):
            return list(order)


def pairs(path, locate):
    """Rows of (call position or None, target position), two per step."""
    rows = []
    for number, q in path[0]:
        rows.append((locate(number), q))
        rows.append((None, q + 1))
    return rows


def build(link, records, pool):
    """Return the five versions of one passage, or the reason for losing it."""
    source, target = records[link["source"]], records[link["target"]]
    t, begin, u, real = link["t"], link["begin"], link["u"], link["path"]
    start = u + link["shared"]
    opening = {q for _, q in real[0][:OPEN]}
    reach = real[0][-1][1]
    order = sorted(pool[(link["lang"], link["marker"])],
                   key=lambda d: tag("donor", source.pin, t, d[0], d[1]))
    done = []
    for pin, d in order:
        if pin == source.pin:
            continue
        donor = records[pin]
        if common(donor.keys[d + 1:d + 1 + SHARED],
                  target.keys[u + 1:u + 1 + SHARED]) == SHARED:
            continue
        first = d + 1 + SHARED
        calls = [source.keys[begin]] + donor.keys[first:first + CALLS - 1]
        path = walk(calls, 1 + donor.speech_end(d) - first, target, start)
        if path is None:
            continue
        if len(opening & {q for _, q in path[0][:OPEN]}) > OVERLAP:
            continue
        done.append((abs(path[0][-1][1] - reach), len(done), pin, first, path))
        if len(done) == DONORS:
            break
    if not done:
        return "no usable comparison speech"
    _, _, donor_pin, first, other = min(done)

    end = max(reach, other[0][-1][1]) + 1
    spans = ((end + 1, len(target.keys)), (0, u))
    prose = find_prose(target, spans)
    if prose is None:
        return "no room for uninterrupted prose"
    joined = find_join(target, spans, set(prose))
    if joined is None:
        return "no room for a single join"

    rule = pairs(real, lambda n: (source.pin, begin + n))
    rival = pairs(other, lambda n: ((source.pin, begin) if n == 0
                                    else (donor_pin, first + n - 1)))
    chunks = [rule[2 * k:2 * k + 2] for k in range(OPEN + NEXT)]
    rng = random.Random(tag("order", source.pin, t))
    mixed = []
    for k in reorder(OPEN, rng):
        mixed.extend(chunks[k])
    for k in reorder(NEXT, rng):
        mixed.extend(chunks[OPEN + k])
    return {
        "link": link, "donor": donor_pin, "donor_first": first,
        "other": other, "usable_donors": len(done),
        "versions": {
            "R": rule, "C": rival, "S": mixed,
            "N": [(None, place) for place in prose],
            "J": [(None, place) for place in joined],
        },
    }


# ---------------------------------------------------------------- known wording

def attested(path, sequences):
    """Longest run (3 or more words) of each sequence found intact anywhere."""
    longest_size = max(len(words) for words in sequences.values())
    wanted = defaultdict(set)
    for words in sequences.values():
        for size in range(3, len(words) + 1):
            for at in range(len(words) - size + 1):
                wanted[size].add(tuple(words[at:at + size]))
    triples = wanted[3]
    found = set()
    for _, _, tokens in paragraphs(path):
        keys = [unit[0] for unit in units(tokens)]
        for at in range(len(keys) - 2):
            if (keys[at], keys[at + 1], keys[at + 2]) not in triples:
                continue
            for size in range(3, longest_size + 1):
                run = tuple(keys[at:at + size])
                if len(run) < size or run not in wanted[size]:
                    break
                found.add(run)
    result = {}
    for name, words in sequences.items():
        result[name] = 0
        for size in range(len(words), 2, -1):
            if any(tuple(words[at:at + size]) in found
                   for at in range(len(words) - size + 1)):
                result[name] = size
                break
    return result


# ---------------------------------------------------------------- output

def write_table(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\t".join(header) + "\n")
        for row in rows:
            handle.write("\t".join(str(cell) for cell in row) + "\n")


def place(record, at):
    return record.pin, record.para[at], record.token[at], record.width[at]


def write_deck_files(out, bases, records, forms):
    cut = 2 * OPEN
    parts = (("card", 0, cut), ("withheld", cut, 2 * (OPEN + NEXT)))
    sequences, texts = {}, {}
    coordinates, trace = [], []
    for number, base in enumerate(bases, 1):
        name = "P%02d" % number
        target = records[base["link"]["target"]]
        for label in VARIANTS:
            rows = base["versions"][label]
            for part, low, high in parts:
                chosen = rows[low:high]
                sequences[(name, label, part)] = [
                    target.keys[at] for _, at in chosen]
                texts[(name, label, part)] = " ".join(
                    target.shown[at] for _, at in chosen)
                for step, (call, at) in enumerate(chosen, 1):
                    if call is None:
                        origin, called = ("-", "-", "-", "-"), "-"
                    else:
                        caller = records[call[0]]
                        origin = place(caller, call[1])
                        called = caller.shown[call[1]]
                    coordinates.append(
                        (name, label, part, step) + origin + place(target, at))
                    trace.append((name, label, part, step, called,
                                  target.shown[at]))

    known = attested(forms, sequences)

    rng = random.Random(tag("decks"))
    key = []
    for deck in range(len(VARIANTS)):
        cards = []
        for number in range(len(bases)):
            label = VARIANTS[(deck - number) % len(VARIANTS)]
            cards.append(("P%02d" % (number + 1), label))
        rng.shuffle(cards)
        front, back = [], []
        for position, (name, label) in enumerate(cards, 1):
            card = 100 * (deck + 1) + position
            front.append((card, texts[(name, label, "card")]))
            back.append((card, texts[(name, label, "withheld")]))
            key.append((card, deck + 1, name, label, LABELS[label],
                        known[(name, label, "card")],
                        known[(name, label, "withheld")]))
        filename = "deck-%d.tsv" % (deck + 1)
        write_table(out / "cards" / filename, ("card", "words"), front)
        write_table(out / "withheld" / filename, ("card", "next_words"), back)

    write_table(out / "coordinates.tsv",
                ("passage", "version", "part", "word",
                 "call_pin", "call_paragraph", "call_token", "call_width",
                 "pin", "paragraph", "token", "width"), coordinates)
    write_table(out / "private" / "trace.tsv",
                ("passage", "version", "part", "word", "call", "written"),
                trace)
    write_table(out / "private" / "key.tsv",
                ("card", "deck", "passage", "version", "meaning",
                 "longest_known_run_card", "longest_known_run_withheld"), key)

    rows = []
    for number, base in enumerate(bases, 1):
        link, other = base["link"], base["other"]
        source, donor = records[link["source"]], records[base["donor"]]
        target = records[link["target"]]
        start = link["u"] + link["shared"]
        rows.append(
            ("P%02d" % number, link["lang"], link["marker"], link["shared"])
            + place(source, link["t"])[:3] + place(target, link["u"])[:3]
            + place(donor, base["donor_first"])[:3]
            + (base["usable_donors"],
               link["path"][0][-1][1] - start, link["path"][1],
               link["path"][2], other[0][-1][1] - start, other[1], other[2]))
    write_table(out / "private" / "bases.tsv",
                ("passage", "lang", "marker", "shared_words",
                 "source_pin", "source_paragraph", "source_token",
                 "receiving_pin", "receiving_paragraph", "receiving_token",
                 "comparison_pin", "comparison_paragraph", "comparison_token",
                 "comparison_speeches_usable",
                 "rule_reach", "rule_passed_over", "rule_refused",
                 "comparison_reach", "comparison_passed_over",
                 "comparison_refused"), rows)

    runs = {}
    for label in VARIANTS:
        sizes = Counter(size for (_, version, part), size in known.items()
                        if version == label and part == "card")
        runs[label] = {("none of 3+" if size == 0 else str(size)): count
                       for size, count in sorted(sizes.items())}
    return runs


def main(raw, out):
    self_check()
    if out.exists() and any(out.iterdir()):
        raise SystemExit("OUT must be new or empty: %s" % out)
    out.mkdir(parents=True, exist_ok=True)
    forms = raw / "forms.tsv"

    meta, record_counts = read_meta(raw / "records.csv")
    records, totals = load(forms, meta)
    agreement = check_totals(raw / "records.tsv", totals)

    panels = defaultdict(list)
    markers = defaultdict(Counter)
    for pin in sorted(records):
        record, row = records[pin], meta[pin]
        panels[(row["panel"], row["lang"])].append(record)
        for at in record.marks:
            markers[row["panel"] + " " + row["lang"]][
                MARKS[record.keys[at]]] += 1

    tally, reserved, links = Counter(), Counter(), []
    pool = defaultdict(list)
    for lang in ("ar", "fa"):
        sources = panels[("BB", lang)]
        keys, rows = index_turns(panels[("BH", lang)])
        links.extend(find_links(sources, records, meta, keys, rows,
                                tally, reserved))
        for source in sources:
            if meta[source.pin]["split"] == RESERVED:
                continue
            for at in source.marks:
                if source.speech_end(at) - at - 1 >= SHARED + OPEN - 1:
                    pool[(lang, MARKS[source.keys[at]])].append(
                        (source.pin, at))

    bases, used, per_source = [], set(), Counter()
    losses = Counter()
    for link in arrange(links):
        if len(bases) == BASES:
            break
        if per_source[link["source"]] >= PER_SOURCE:
            losses["source already used %d times" % PER_SOURCE] += 1
            continue
        if link["target"] in used:
            losses["receiving text already used"] += 1
            continue
        base = build(link, records, pool)
        if isinstance(base, str):
            losses[base] += 1
            continue
        bases.append(base)
        used.add(link["target"])
        per_source[link["source"]] += 1

    built = len(bases)
    bases = bases[:built - built % len(VARIANTS)]
    enough = len(bases) >= FEWEST

    summary = {
        "status": "ready for readers" if enough else "insufficient material",
        "settings": {
            "seed": SEED, "shared_minimum": SHARED, "probe": PROBE,
            "reach": REACH, "pairs_on_card": OPEN, "pairs_withheld": NEXT,
            "most_calls": CALLS, "passages_wanted": BASES,
            "fewest_passages": FEWEST, "per_source": PER_SOURCE,
            "comparison_speeches": DONORS, "opening_overlap": OVERLAP,
            "reserved_source_split": RESERVED,
            "receiving_texts_excluded": sorted(SEEN),
            "speech_forms": SPEECH,
        },
        "input_sha256": {name: digest(raw / name) for name in
                         ("records.csv", "forms.tsv", "records.tsv")},
        "program_sha256": digest(Path(__file__)),
        "records": dict(record_counts),
        "records_with_text": len(records),
        "token_totals_against_records_tsv": dict(agreement),
        "turns_by_panel_and_form": {name: dict(count.most_common())
                                    for name, count in markers.items()},
        "search": dict(tally),
        "search_reserved_split": dict(reserved),
        "sources_with_a_usable_pair": len({link["source"] for link in links}),
        "receiving_texts_with_a_usable_pair":
            len({link["target"] for link in links}),
        "lost_while_building": dict(losses),
        "passages_built": built,
        "passages_used": len(bases) if enough else 0,
    }
    if enough:
        summary["passages_by_language"] = dict(
            Counter(base["link"]["lang"] for base in bases))
        summary["passages_by_form"] = dict(
            Counter(base["link"]["marker"] for base in bases))
        summary["distinct_sources"] = len(
            {base["link"]["source"] for base in bases})
        summary["shared_words"] = sorted(
            base["link"]["shared"] for base in bases)
        summary["longest_known_run_on_cards"] = write_deck_files(
            out, bases, records, forms)
    with open(out / "summary.json", "w", encoding="utf-8",
              newline="\n") as handle:
        json.dump(summary, handle, ensure_ascii=False, indent=2,
                  sort_keys=True)
        handle.write("\n")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: python3 -B study.py RAW OUT")
    main(Path(sys.argv[1]), Path(sys.argv[2]))
