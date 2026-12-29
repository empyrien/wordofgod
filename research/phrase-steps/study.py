#!/usr/bin/env python3
"""Words of one work locate phrases in another. Prepares paired cards for readers.

    python3 -B study.py RAW OUT

The first six words of a work by the Bab are cues. Each cue is looked up at its next
occurrence in a work by Baha'u'llah, and the two words after it are read. The control
walks the same cues through the same work with the first four in another order, and
must have equally familiar joins. The plan and its limits are in proposal.md.

results.json holds counts and no source words. OUT/private holds the key and cards.
The script judges no reading. Python 3.9 standard library only.
"""
import csv
import hashlib
import json
import sys
import time
from array import array
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from itertools import permutations
from math import comb
from pathlib import Path
from statistics import median

# Fixed before any run. Change SALT if any setting is changed.
SALT = "nextphrase/cue-walk/v1"
SOURCE, DESTINATION = "BB", "BH"
LANGS = ("ar", "fa")
RESERVED = "4"        # split kept out of the cards, for a repetition
OPEN = 4              # phrases judged first
LATER = 2             # phrases held back
CUES = OPEN + LATER
AFTER = (1, 2)        # the phrase is the two words after the cue
MIN_FAMILIES = 2      # other families needed to call a crossing phrase familiar
SHORTLIST = 1000      # computing bound on destinations whose joins are looked up
ITEMS = 24
MIN_ITEMS = 12        # fewer items are described without a comparison
PROSE = 8             # unbroken excerpts that check the readers
ORDERS = list(permutations(range(OPEN)))   # ORDERS[0] is the source's own order
INPUTS = ("records.csv", "records.tsv", "forms-index.tsv", "forms.tsv")


def stop(message):
    raise SystemExit("study.py: " + message)


def digest(*parts):
    data = "|".join((SALT,) + parts).encode("utf-8")
    return int.from_bytes(hashlib.sha256(data).digest(), "big")


def file_sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for part in iter(lambda: f.read(1 << 20), b""):
            h.update(part)
    return h.hexdigest()


# ---------------------------------------------------------------- input

def load(raw, stats):
    with (raw / "records.csv").open(encoding="utf-8-sig", newline="") as f:
        meta = {r["pin"]: (r["family"], r["lang"], r["split"], r["panel"])
                for r in csv.DictReader(f)}
    with (raw / "forms-index.tsv").open(encoding="utf-8-sig") as f:
        known = {int(line.split("\t", 1)[0]) for line in f if line.strip()}
    records, split_of = [], {}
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
            records.append({"pin": pin, "family": family, "lang": lang,
                            "split": split, "panel": m[3], "ends": ends, "ids": ids})
    stats["records_used_for_familiarity"] = len(records)
    stats["words_used_for_familiarity"] = sum(len(r["ids"]) for r in records)
    return records, known


def locate(rec, i):
    """Paragraph number from 1, offset from 0 and paragraph length for a word."""
    p = bisect_right(rec["ends"], i)
    begin = rec["ends"][p - 1] if p else 0
    return p + 1, i - begin, rec["ends"][p] - begin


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

def cue_places(rec, vocabulary, known):
    """Positions of each cue that has two indexed words after it in its paragraph."""
    places, ids, begin = defaultdict(list), rec["ids"], 0
    for end in rec["ends"]:
        for i in range(begin, end - 2):
            if ids[i] in vocabulary and ids[i + 1] in known and ids[i + 2] in known:
                places[ids[i]].append(i)
        begin = end
    return places


def walk(cues, places):
    """Take the next occurrence of each cue, always moving forward."""
    at, path = 0, []
    for cue in cues:
        spots = places.get(cue)
        if not spots:
            return None
        k = bisect_left(spots, at)
        if k == len(spots):
            return None
        path.append(spots[k])
        at = spots[k] + 3
    return tuple(path)


def words_at(path):
    return [i + j for i in path for j in AFTER]


def phrases(path, ids):
    return [(ids[i + 1], ids[i + 2]) for i in path]


def other_orders(cues, intact, places, ids):
    """Reordered walks that share no word position and no phrase with the intact one."""
    used, texts = set(words_at(intact)), set(phrases(intact, ids))
    out = []
    for order in ORDERS[1:]:
        path = walk([cues[k] for k in order] + list(cues[OPEN:]), places)
        if (path and used.isdisjoint(words_at(path))
                and texts.isdisjoint(phrases(path, ids))):
            out.append((order, path))
    return out


def self_check():
    """The invented English example in proposal.md."""
    text = ("open the old gate to every guest and leave the lamp lit "
            "to show the way and wait here").split()
    number = {w: i for i, w in enumerate(sorted(set(text)), 1)}
    name = {i: w for w, i in number.items()}
    rec = {"ids": array("i", [number[w] for w in text]),
           "ends": array("i", [len(text)])}
    places = cue_places(rec, {number[w] for w in ("the", "to", "and")}, set(name))

    def read(line):
        path = walk([number[w] for w in line.split()], places)
        return " ".join(name[x] for p in phrases(path, rec["ids"]) for x in p)

    if (read("the to and") != "old gate every guest leave the"
            or read("to the and") != "every guest lamp lit wait here"):
        stop("the worked example does not reproduce")


# ---------------------------------------------------------------- selection

def make_sources(works, known, stats):
    """First six words of each source. An opening of four cues is used only once."""
    pool, seen = {lang: [] for lang in LANGS}, set()
    for r in sorted(works, key=lambda r: (digest("source", r["pin"]), r["pin"])):
        cues = tuple(r["ids"][:CUES])
        if len(cues) < CUES or any(c not in known for c in cues):
            stats["sources_without_six_indexed_words"] += 1
        elif cues[:OPEN] in seen:
            stats["sources_repeating_an_opening"] += 1
        else:
            seen.add(cues[:OPEN])
            pool[r["lang"]].append((r["pin"], cues))
            stats["sources_available_" + r["lang"]] += 1
    return pool


def make_shortlist(works, pool, known, stats):
    """For each destination, the first source in a digest order that can be compared."""
    vocabulary = {lang: {c for _, cues in pool[lang] for c in cues} for lang in LANGS}
    shortlist = []
    for r in sorted(works, key=lambda r: (digest("destination", r["pin"]), r["pin"])):
        sources = pool[r["lang"]]
        if not sources:
            continue
        places = cue_places(r, vocabulary[r["lang"]], known)
        first = digest("turn", r["pin"]) % len(sources)
        reached = False
        for step in range(len(sources)):
            source, cues = sources[(first + step) % len(sources)]
            stats["pairs_tried"] += 1
            intact = walk(cues, places)
            if intact is None:
                continue
            reached = True
            stats["pairs_reaching_six_phrases"] += 1
            options = other_orders(cues, intact, places, r["ids"])
            if options:
                stats["destinations_with_a_separate_reordering"] += 1
                if len(shortlist) < SHORTLIST:
                    shortlist.append({"rec": r, "pin": r["pin"], "source": source,
                                      "intact": intact, "options": options})
                break
        stats["destinations_reaching_six_phrases"] += reached
    stats["shortlisted"] = len(shortlist)
    return shortlist


# ---------------------------------------------------------------- familiar joins

def crossing(a, b):
    """Word sequences across the join of two phrases, by length."""
    return {2: [(a[1], b[0])], 3: [a + b[:1], a[1:] + b], 4: [a + b]}


def join_sequences(path, ids, joins):
    x = phrases(path, ids)
    return {g for k in joins for part in crossing(x[k], x[k + 1]).values() for g in part}


def families_with(records, wanted):
    """Up to three families holding each wanted sequence inside one paragraph."""
    sizes = sorted({len(g) for g in wanted})
    found = {}
    for r in records:
        ids, family, begin = r["ids"], r["family"], 0
        for end in r["ends"]:
            part = ids[begin:end]
            begin = end
            for n in sizes:
                for g in zip(*(part[j:] for j in range(n))):
                    if g in wanted:
                        families = found.setdefault(g, set())
                        if len(families) <= MIN_FAMILIES:
                            families.add(family)
    return found


def strengths(path, rec, joins, found):
    """4: both phrases already stand together. 3 or 2: familiar elsewhere. 0: neither."""
    x, out = phrases(path, rec["ids"]), []
    for k in joins:
        across = crossing(x[k], x[k + 1])
        value = 4 if found.get(across[4][0]) else 0
        for n in (3, 2):
            if not value and any(len(found.get(g, set()) - {rec["family"]})
                                 >= MIN_FAMILIES for g in across[n]):
                value = n
        out.append(value)
    return tuple(out)


OPEN_JOINS = range(OPEN - 1)
LATER_JOINS = range(OPEN - 1, CUES - 1)


def match(shortlist, records):
    """Attach the nearest reordering with the same three opening strengths."""
    wanted = set()
    for e in shortlist:
        for path in [e["intact"]] + [p for _, p in e["options"]]:
            wanted |= join_sequences(path, e["rec"]["ids"], OPEN_JOINS)
    found = families_with(records, wanted)
    for e in shortlist:
        e["profile"] = strengths(e["intact"], e["rec"], OPEN_JOINS, found)
        if 4 in e["profile"]:
            e["status"] = "opening_join_already_attested"
            continue
        same = [(sum(abs(p - q) for p, q in zip(e["intact"][:OPEN], path)), order, path)
                for order, path in e["options"]
                if strengths(path, e["rec"], OPEN_JOINS, found) == e["profile"]]
        if same:
            e["distance"], e["order"], e["altered"] = min(same)
            e["status"] = "matched"
        else:
            e["status"] = "no_reordering_with_equal_joins"


def check_forms(shortlist, path):
    """Load the written paragraphs. Set aside works whose word counts differ."""
    needed = {}
    for e in shortlist:
        e["keys"] = set()
        for i in words_at(e["intact"]) + words_at(e.get("altered", ())):
            number, _, size = locate(e["rec"], i)
            needed[(e["pin"], number)] = size
            e["keys"].add((e["pin"], number))
    forms = load_forms(path, needed)
    for e in shortlist:
        if any(len(forms.get(k, ())) != needed[k] for k in e["keys"]):
            e["status"] = "written_word_count_differs"
    return forms


def choose(shortlist, stats):
    chosen, used = [], set()
    for e in shortlist:
        if e["status"] != "matched":
            continue
        if e["source"] in used:
            stats["matched_but_source_already_used"] += 1
        elif len(chosen) < ITEMS:
            used.add(e["source"])
            chosen.append(e)
        else:
            stats["matched_beyond_the_packet"] += 1
    return chosen


# ---------------------------------------------------------------- cards

def make_cards(chosen, shortlist):
    cards = []
    item = {e["pin"]: n for n, e in enumerate(chosen, 1)}
    ranked = sorted(chosen, key=lambda e: (digest("packet", e["pin"]), e["pin"]))
    for rank, e in enumerate(ranked):
        for side, (arm, path) in enumerate((("intact", e["intact"]),
                                            ("altered", e["altered"]))):
            cards.append({"e": e, "arm": arm, "item": item[e["pin"]],
                          "packet": 1 + (rank + side) % 2, "path": path,
                          "open": words_at(path[:OPEN]), "later": words_at(path[OPEN:]),
                          "order": ORDERS[0] if arm == "intact" else e["order"]})
    prose, size = 0, CUES * 2
    for e in shortlist:
        if prose == PROSE:
            break
        if e["pin"] in item or e["status"] == "written_word_count_differs":
            continue
        start = e["intact"][0] + 1
        _, offset, length = locate(e["rec"], start)
        if offset + size <= length:
            run = list(range(start, start + size))
            cards.append({"e": e, "arm": "prose", "item": 0, "packet": 1 + prose % 2,
                          "path": None, "open": run[:OPEN * 2], "later": run[OPEN * 2:],
                          "order": ()})
            prose += 1
    cards.sort(key=lambda c: (digest("card", c["e"]["pin"], c["arm"]), c["e"]["pin"]))
    for n, c in enumerate(cards, 1):
        c["card"] = "N%03d" % n
    return cards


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
    cards = sorted(cards, key=lambda c: (c["packet"], c["card"]))
    write_table(folder / "openings.tsv",
                ["packet", "card", "words", "join_1_2", "join_2_3", "join_3_4",
                 "one_statement", "relation_between_separated_phrases", "literal_reading",
                 "recognized_as"],
                [[c["packet"], c["card"], written(c["e"]["rec"], c["open"], forms)]
                 + [""] * 7 for c in cards])
    write_table(folder / "continuations.tsv",
                ["packet", "card", "next_words", "join_4_5", "join_5_6",
                 "continues_the_statement", "literal_reading", "recognized_as"],
                [[c["packet"], c["card"], written(c["e"]["rec"], c["later"], forms)]
                 + [""] * 5 for c in cards])
    rows = []
    for c in cards:
        e, paired = c["e"], c["arm"] != "prose"
        starts = [i + 1 for i in c["path"]] if paired else [c["open"][0]]
        rows.append([c["card"], c["packet"], c["item"], c["arm"], e["rec"]["lang"],
                     e["pin"], e["source"] if paired else "-",
                     "".join(str(k + 1) for k in c["order"]) or "-",
                     "-".join(map(str, e["profile"])) if paired else "-",
                     "-".join(map(str, c["later_strength"])) if paired else "-",
                     " ".join(place(e["rec"], i) for i in starts)])
    write_table(folder / "key.tsv",
                ["card", "packet", "item", "arm", "lang", "destination", "source",
                 "cue_order", "opening_joins", "later_joins", "paragraph.word"], rows)


# ---------------------------------------------------------------- arithmetic

def sign_p(wins, losses):
    n = wins + losses
    tail = sum(comb(n, i) for i in range(min(wins, losses) + 1))
    return min(1.0, 2 * tail / 2 ** n)


def chance_to_detect(n, intact, altered):
    """Chance of a two-sided p below 0.05 favoring intact, if arms are independent."""
    a, b, total = intact * (1 - altered), altered * (1 - intact), 0.0
    for w in range(n + 1):
        for k in range(min(w, n - w + 1)):
            if sign_p(w, k) < 0.05:
                total += (comb(n, w) * comb(n - w, k) * a ** w * b ** k
                          * (1 - a - b) ** (n - w - k))
    return round(total, 4)


def spacing(chosen, arm):
    paths = [e[arm] for e in chosen]
    # Words between the end of one phrase and the start of the next, cue included.
    gaps = [b - a - 2 for p in paths for a, b in zip(p[:OPEN], p[1:OPEN])]
    if not paths:
        return None
    return {"median_first_word_position": median(p[0] + 2 for p in paths),
            "median_words_skipped_between_phrases": median(gaps),
            "median_opening_span": median(p[OPEN - 1] - p[0] + 2 for p in paths)}


def tally(values):
    return {str(k): v for k, v in sorted(Counter(values).items())}


# ---------------------------------------------------------------- main

def main(argv):
    if len(argv) != 3:
        stop("usage: python3 -B study.py RAW OUT")
    raw, out = Path(argv[1]), Path(argv[2])
    for name in INPUTS:
        if not (raw / name).is_file():
            stop("missing input " + name)
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        stop("OUT must be new or empty")
    self_check()

    stats = Counter()
    records, known = load(raw, stats)
    works = {SOURCE: [], DESTINATION: []}
    for r in records:
        if r["pin"] == r["family"] and r["lang"] in LANGS and r["panel"] in works:
            if r["split"] == RESERVED:
                stats["reserved_works_" + r["panel"]] += 1
            else:
                works[r["panel"]].append(r)
    stats["source_works"] = len(works[SOURCE])
    stats["destination_works"] = len(works[DESTINATION])

    pool = make_sources(works[SOURCE], known, stats)
    shortlist = make_shortlist(works[DESTINATION], pool, known, stats)
    match(shortlist, records)
    forms = check_forms(shortlist, raw / "forms.tsv")
    chosen = choose(shortlist, stats)
    cards = make_cards(chosen, shortlist)

    # The cards are now fixed. Only here are the held-back joins looked up.
    paired = [c for c in cards if c["arm"] != "prose"]
    wanted = set()
    for c in paired:
        wanted |= join_sequences(c["path"], c["e"]["rec"]["ids"], LATER_JOINS)
    found = families_with(records, wanted) if wanted else {}
    for c in paired:
        c["later_strength"] = strengths(c["path"], c["e"]["rec"], LATER_JOINS, found)

    n = len(chosen)
    report = {
        "note": "Counts only. No reading or grammatical judgment. See proposal.md.",
        "settings": {
            "salt": SALT, "source_panel": SOURCE, "destination_panel": DESTINATION,
            "reserved_split": RESERVED, "opening_phrases": OPEN, "held_back": LATER,
            "words_per_phrase": len(AFTER), "min_other_families": MIN_FAMILIES,
            "shortlist_bound": SHORTLIST, "max_items": ITEMS, "min_items": MIN_ITEMS},
        "inputs_sha256": {name: file_sha256(raw / name) for name in INPUTS},
        "counts": dict(sorted(stats.items())),
        "shortlist_outcomes": tally(e["status"] for e in shortlist),
        "opening_joins_in_shortlist": tally(
            "-".join(map(str, e["profile"])) for e in shortlist),
        "paired_items": n,
        "enough_for_a_comparison": n >= MIN_ITEMS,
        "prose_cards": len(cards) - len(paired),
        "items_by_language": tally(e["rec"]["lang"] for e in chosen),
        "opening_joins_in_items": tally(
            "-".join(map(str, e["profile"])) for e in chosen),
        "spacing": {arm: spacing(chosen, arm) for arm in ("intact", "altered")},
        "median_total_displacement_of_four_phrases":
            median(e["distance"] for e in chosen) if chosen else None,
        "held_back_joins": {
            arm: tally(s for c in paired if c["arm"] == arm for s in c["later_strength"])
            for arm in ("intact", "altered")},
        "wins_needed_by_losses": {
            str(k): next((w for w in range(k + 1, n - k + 1) if sign_p(w, k) < 0.05),
                         None) for k in range(4)},
        "illustration_chance_to_detect_if_altered_passes_1_in_32": {
            str(rate): chance_to_detect(n, rate, 1 / 32) for rate in (0.2, 0.3, 0.4, 0.5)}}

    out.mkdir(parents=True, exist_ok=True)
    write_private(out / "private", cards, forms)
    with (out / "results.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump(report, f, indent=1)
        f.write("\n")

    print("destinations %d, reaching six phrases %d, with a separate reordering %d"
          % (stats["destination_works"], stats["destinations_reaching_six_phrases"],
             stats["destinations_with_a_separate_reordering"]))
    print("shortlist", report["shortlist_outcomes"])
    print("paired items %d, prose cards %d" % (n, report["prose_cards"]))
    if n < MIN_ITEMS:
        print("fewer than %d items: describe only, make no comparison" % MIN_ITEMS)
    print("CPU seconds %.0f" % time.process_time())


if __name__ == "__main__":
    main(sys.argv)
