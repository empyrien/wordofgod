#!/usr/bin/env python3
"""The words a work addresses to its hearers, read across its calls. Prepares paired cards.

    python3 -B breath.py RAW OUT

A call is a vocative particle (yā in Arabic, ay in Persian) followed by an addressed word.
The measured phrase is the two words after the addressed word. The first four calls of a
work give the opening; calls five and six are held back. The control keeps the same work,
the same six call anchors, the same two-word local grammar and the same spacing, but reads
the two words before each particle instead. The plan and its limits are in breath.md.

results.json holds counts and no source words. OUT/private holds the key and the cards.
The script judges no reading. Python 3.9 standard library only; offline; no subprocess.
"""
import csv
import hashlib
import json
import sys
import time
from array import array
from collections import Counter
from math import comb
from pathlib import Path
from statistics import median

# Fixed before any run. Change SALT if any setting is changed.
SALT = "breath/vocative-anchor/v1"
PANELS = ("BB", "BH")          # the Bab and Baha'u'llah
LANGS = ("ar", "fa")
RESERVED = "4"                 # split kept out of the cards, for a repetition
AQDAS = "BH00001"              # family excluded as heavily studied
CALLS = 6                      # calls taken from each work
OPEN = 4                       # phrases judged first
LATER = CALLS - OPEN           # phrases held back
AFTER = (2, 3)                 # intact: the two words after the addressed word
BEFORE = (-2, -1)              # control: the two words before the particle
MIN_GAP = 6                    # least distance between accepted particles; keeps phrases apart
SHORTLIST = 600                # works whose written forms are loaded
ITEMS = 24
MIN_ITEMS = 12                 # fewer items are described without a comparison
PROSE = 6                      # unbroken excerpts that check the readers
INPUTS = ("records.csv", "records.tsv", "forms-index.tsv", "forms.tsv")


def stop(message):
    raise SystemExit("breath.py: " + message)


def digest(*parts):
    data = "|".join((SALT,) + parts).encode("utf-8")
    return int.from_bytes(hashlib.sha256(data).digest(), "big")


def file_sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for part in iter(lambda: f.read(1 << 20), b""):
            h.update(part)
    return h.hexdigest()


# ---------------------------------------------------------------- normalization

# Arabic marks removed before matching the particle, with the tatweel.
_MARKS = (list(range(0x610, 0x61B)) + list(range(0x64B, 0x660)) + [0x670]
          + list(range(0x6D6, 0x6DD)) + list(range(0x6DF, 0x6E9))
          + list(range(0x6EA, 0x6EE)) + [0x640])
_STRIP = {c: None for c in _MARKS}
# Alef shapes to bare alef; alef-maksura and Persian yeh to Arabic yeh.
_FOLD = {0x623: "ا", 0x625: "ا", 0x622: "ا", 0x671: "ا",
         0x649: "ي", 0x6cc: "ي"}


def normalize(word):
    return word.translate(_STRIP).translate(_FOLD)


TARGET = {"ar": normalize("يا"),   # يا
          "fa": normalize("ای")}    # ای  ->  ا + ي


def particle_ids(path):
    """Ids whose normalized spelling is the vocative particle, by language."""
    out = {lang: set() for lang in LANGS}
    with path.open(encoding="utf-8-sig") as f:
        for line in f:
            parts = line.rstrip("\r\n").split("\t")
            if len(parts) < 3 or not parts[0].strip():
                continue
            try:
                ident = int(parts[0])
            except ValueError:
                continue
            n = normalize(parts[2])
            for lang in LANGS:
                if n == TARGET[lang]:
                    out[lang].add(ident)
    return out


# ---------------------------------------------------------------- input

def load(raw, stats):
    with (raw / "records.csv").open(encoding="utf-8-sig", newline="") as f:
        meta = {r["pin"]: (r["family"], r["lang"], r["split"], r["panel"])
                for r in csv.DictReader(f)}
    works, split_of = [], {}
    with (raw / "records.tsv").open(encoding="utf-8-sig") as f:
        for line in f:
            t = line.split()
            if not t:
                continue
            stats["records_read"] += 1
            try:
                pin, family, lang, split = t[:4]
                n = int(t[4])
                ends = array("i", map(int, t[5:5 + n]))
                total = int(t[5 + n])
                ids = array("i", map(int, t[6 + n:]))
            except (ValueError, IndexError):
                stats["records_malformed"] += 1
                continue
            if (n < 1 or len(ends) != n or len(ids) != total or ends[-1] != total
                    or any(b < a for a, b in zip(ends, ends[1:]))):
                stats["records_malformed"] += 1
                continue
            m = meta.get(pin)
            if m is None or m[:3] != (family, lang, split):
                stats["records_not_matching_catalogue"] += 1
                continue
            if split_of.setdefault(family, split) != split:
                stop("family %s occurs in two splits" % family)
            panel = m[3]
            if pin != family or lang not in LANGS or panel not in PANELS:
                continue
            if family == AQDAS:
                stats["excluded_aqdas"] += 1
                continue
            if split == RESERVED:
                stats["reserved_works"] += 1
                continue
            works.append({"pin": pin, "family": family, "lang": lang,
                          "split": split, "panel": panel, "ends": ends, "ids": ids})
    stats["eligible_works"] = len(works)
    return works


def locate(rec, i):
    """Paragraph number from 1, offset from 0 and paragraph length for a word."""
    ends = rec["ends"]
    lo, hi = 0, len(ends)
    while lo < hi:                      # bisect_right without importing for one call
        mid = (lo + hi) // 2
        if i < ends[mid]:
            hi = mid
        else:
            lo = mid + 1
    begin = ends[lo - 1] if lo else 0
    return lo + 1, i - begin, ends[lo] - begin


def load_forms(path, needed):
    pins = {pin for pin, _ in needed}
    forms = {}
    with path.open(encoding="utf-8-sig", newline="\n") as f:
        for line in f:
            head = line.split("\t", 2)
            if len(head) == 3 and head[0] in pins:
                key = (head[0], int(head[1]))
                if key in needed:
                    forms[key] = head[2].rstrip("\r\n").split("\t")
    return forms


# ---------------------------------------------------------------- the rule

def find_calls(rec, particles):
    """Particle positions of the first six well-spaced calls with room on both sides."""
    ids, out, last, begin = rec["ids"], [], -MIN_GAP, 0
    for end in rec["ends"]:
        for i in range(begin, end):
            if (ids[i] in particles and i - 2 >= begin and i + 3 < end
                    and i - last >= MIN_GAP):
                out.append(i)
                last = i
                if len(out) == CALLS:
                    return out
        begin = end
    return out


def phrase_words(calls, offsets):
    """Flat list of word positions, two per call, in call order."""
    return [p + d for p in calls for d in offsets]


def self_check():
    """The invented example in breath.md, with one made-up particle."""
    text = ("dawn broke here O friend keep the lamp then O seeker open the gate "
            "now O guide hold the rope so O helper lift the stone and O warden "
            "shut the door now O keeper guard the flame yes").split()
    number = {w: i for i, w in enumerate(sorted(set(text)), 1)}
    name = {i: w for w, i in number.items()}
    rec = {"ids": array("i", [number[w] for w in text]),
           "ends": array("i", [len(text)])}
    calls = find_calls(rec, {number["O"]})
    if len(calls) != CALLS:
        stop("the worked example did not yield six calls")

    def read(offsets, span):
        return " ".join(name[rec["ids"][x]]
                        for x in phrase_words(calls[:span], offsets))

    if read(AFTER, 2) != "keep the open the":
        stop("the intact phrases do not reproduce")
    if read(BEFORE, 2) != "broke here lamp then":
        stop("the control phrases do not reproduce")


# ---------------------------------------------------------------- candidates

def candidates(works, particles, stats):
    out = []
    for r in works:
        calls = find_calls(r, particles[r["lang"]])
        if len(calls) == CALLS:
            stats["works_with_six_calls"] += 1
            out.append({"rec": r, "pin": r["pin"], "calls": calls})
    out.sort(key=lambda e: (digest("order", e["pin"]), e["pin"]))
    return out


def needed_forms(entry):
    """Paragraphs that must be loaded to render both arms of one work."""
    rec, keys = entry["rec"], set()
    for i in phrase_words(entry["calls"], AFTER) + phrase_words(entry["calls"], BEFORE):
        number, _, _ = locate(rec, i)
        keys.add((rec["pin"], number))
    return keys


def forms_ok(entry, forms):
    """Every needed paragraph is present with the expected word count."""
    rec = entry["rec"]
    for i in phrase_words(entry["calls"], AFTER) + phrase_words(entry["calls"], BEFORE):
        number, _, size = locate(rec, i)
        row = forms.get((rec["pin"], number))
        if row is None or len(row) != size:
            return False
    return True


# ---------------------------------------------------------------- cards

def paragraph_for_prose(entry, forms):
    """A loaded paragraph of this work with at least twelve words, if any."""
    rec = entry["rec"]
    for (pin, number), row in forms.items():
        if pin == rec["pin"] and len(row) >= CALLS * 2:
            return number
    return None


def make_cards(items, prose_pool, forms):
    cards = []
    item_no = {e["pin"]: n for n, e in enumerate(items, 1)}
    ranked = sorted(items, key=lambda e: (digest("packet", e["pin"]), e["pin"]))
    for rank, e in enumerate(ranked):
        for side, (arm, offsets) in enumerate((("intact", AFTER), ("control", BEFORE))):
            cards.append({"e": e, "arm": arm, "item": item_no[e["pin"]],
                          "packet": 1 + (rank + side) % 2,
                          "open": phrase_words(e["calls"][:OPEN], offsets),
                          "later": phrase_words(e["calls"][OPEN:], offsets)})
    taken = 0
    for e in prose_pool:
        if taken == PROSE:
            break
        number = paragraph_for_prose(e, forms)
        if number is None:
            continue
        begin = e["rec"]["ends"][number - 2] if number >= 2 else 0
        run = list(range(begin, begin + CALLS * 2))
        cards.append({"e": e, "arm": "prose", "item": 0, "packet": 1 + taken % 2,
                      "open": run[:OPEN * 2], "later": run[OPEN * 2:]})
        taken += 1
    cards.sort(key=lambda c: (digest("card", c["e"]["pin"], c["arm"]), c["e"]["pin"]))
    for n, c in enumerate(cards, 1):
        c["card"] = "V%03d" % n
    return cards, taken


def written(rec, positions, forms):
    out = []
    for i in positions:
        number, offset, _ = locate(rec, i)
        out.append(forms[(rec["pin"], number)][offset])
    return " ".join(out)


def place(rec, i):
    number, offset, _ = locate(rec, i)
    return "%d.%d" % (number, offset + 1)


def write_table(path, header, rows):
    with path.open("x", encoding="utf-8", newline="\n") as f:
        for row in [header] + rows:
            f.write("\t".join(map(str, row)) + "\n")


def write_private(folder, cards, forms):
    folder.mkdir()
    ordered = sorted(cards, key=lambda c: (c["packet"], c["card"]))
    write_table(folder / "openings.tsv",
                ["packet", "card", "words", "join_1_2", "join_2_3", "join_3_4",
                 "one_statement", "relation_between_separated_phrases",
                 "literal_reading", "recognized_as"],
                [[c["packet"], c["card"], written(c["e"]["rec"], c["open"], forms)]
                 + [""] * 7 for c in ordered])
    write_table(folder / "continuations.tsv",
                ["packet", "card", "next_words", "join_4_5", "join_5_6",
                 "continues_the_statement", "literal_reading", "recognized_as"],
                [[c["packet"], c["card"], written(c["e"]["rec"], c["later"], forms)]
                 + [""] * 5 for c in ordered])
    rows = []
    for c in ordered:
        e, rec = c["e"], c["e"]["rec"]
        paired = c["arm"] != "prose"
        calls = " ".join(place(rec, p) for p in e["calls"]) if paired else "-"
        rows.append([c["card"], c["packet"], c["item"], c["arm"], rec["lang"],
                     rec["panel"], e["pin"], calls])
    write_table(folder / "key.tsv",
                ["card", "packet", "item", "arm", "lang", "panel", "work",
                 "call_positions"], rows)


# ---------------------------------------------------------------- arithmetic

def sign_p(wins, losses):
    n = wins + losses
    tail = sum(comb(n, i) for i in range(min(wins, losses) + 1))
    return min(1.0, 2 * tail / 2 ** n)


def chance_to_detect(n, intact, control):
    """Chance of a two-sided p below 0.05 favouring intact, if arms are independent."""
    a, b, total = intact * (1 - control), control * (1 - intact), 0.0
    for w in range(n + 1):
        for k in range(min(w, n - w + 1)):
            if sign_p(w, k) < 0.05:
                total += (comb(n, w) * comb(n - w, k) * a ** w * b ** k
                          * (1 - a - b) ** (n - w - k))
    return round(total, 4)


def tally(values):
    return {str(k): v for k, v in sorted(Counter(values).items())}


def spacing(items):
    if not items:
        return None
    firsts = [e["calls"][0] for e in items]
    spans = [e["calls"][OPEN - 1] - e["calls"][0] for e in items]
    gaps = [b - a for e in items for a, b in zip(e["calls"][:OPEN], e["calls"][1:OPEN])]
    return {"median_first_call_word_position": median(firsts),
            "median_words_between_opening_calls": median(gaps),
            "median_opening_call_span": median(spans)}


# ---------------------------------------------------------------- main

def main(argv):
    if len(argv) != 3:
        stop("usage: python3 -B breath.py RAW OUT")
    raw, out = Path(argv[1]), Path(argv[2])
    for name in INPUTS:
        if not (raw / name).is_file():
            stop("missing input " + name)
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        stop("OUT must be new or empty")
    self_check()

    stats = Counter()
    particles = particle_ids(raw / "forms-index.tsv")
    stats["particle_ids_ar"] = len(particles["ar"])
    stats["particle_ids_fa"] = len(particles["fa"])
    works = load(raw, stats)
    cand = candidates(works, particles, stats)

    # Load written forms only for the first SHORTLIST candidates in digest order.
    head = cand[:SHORTLIST]
    needed = set()
    for e in head:
        needed |= needed_forms(e)
    forms = load_forms(raw / "forms.tsv", needed)

    items, prose_pool = [], []
    for e in head:
        if forms_ok(e, forms):
            stats["candidates_with_written_forms"] += 1
            if len(items) < ITEMS:
                items.append(e)
            else:
                prose_pool.append(e)
        else:
            stats["candidates_written_count_differs"] += 1

    cards, prose_cards = make_cards(items, prose_pool, forms)
    n = len(items)

    report = {
        "note": "Counts only. No reading or grammatical judgment. See breath.md.",
        "settings": {
            "salt": SALT, "panels": list(PANELS), "languages": list(LANGS),
            "reserved_split": RESERVED, "excluded_family": AQDAS,
            "calls": CALLS, "opening_phrases": OPEN, "held_back": LATER,
            "words_after_addressed_word": list(AFTER),
            "control_words_before_particle": list(BEFORE),
            "least_particle_gap": MIN_GAP, "shortlist_bound": SHORTLIST,
            "max_items": ITEMS, "min_items": MIN_ITEMS},
        "inputs_sha256": {name: file_sha256(raw / name) for name in INPUTS},
        "counts": dict(sorted(stats.items())),
        "paired_items": n,
        "enough_for_a_comparison": n >= MIN_ITEMS,
        "prose_cards": prose_cards,
        "items_by_language": tally(e["rec"]["lang"] for e in items),
        "items_by_panel": tally(e["rec"]["panel"] for e in items),
        "spacing": spacing(items),
        "wins_needed_by_losses": {
            str(k): next((w for w in range(k + 1, n - k + 1) if sign_p(w, k) < 0.05),
                         None) for k in range(4)} if n else {},
        "illustration_chance_to_detect_if_control_passes_1_in_16": {
            str(rate): chance_to_detect(n, rate, 1 / 16) for rate in (0.2, 0.3, 0.4, 0.5)}
        if n else {}}

    out.mkdir(parents=True, exist_ok=True)
    write_private(out / "private", cards, forms)
    with (out / "results.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump(report, f, indent=1, ensure_ascii=False)
        f.write("\n")

    print("eligible works %d, with six calls %d, with forms %d"
          % (stats["eligible_works"], stats["works_with_six_calls"],
             stats["candidates_with_written_forms"]))
    print("paired items %d, prose cards %d" % (n, prose_cards))
    if n < MIN_ITEMS:
        print("fewer than %d items: describe only, make no comparison" % MIN_ITEMS)
    print("CPU seconds %.0f" % time.process_time())


if __name__ == "__main__":
    main(sys.argv)
