#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Blinded continuation cards for the first changing word after a litany opening.

Implements read.md. Python 3.9 standard library, offline, deterministic.

    python3 -B cards.py RAW OUT            splits 0-3; split 4 stays masked
    python3 -B cards.py RAW OUT holdout    split 4, once, as read.md allows

Source wording goes only to OUT/packets. OUT/keep holds counts and positions.
"""

import csv
import hashlib
import json
import os
import sys
import unicodedata
from collections import Counter, defaultdict
from math import comb

# The selection rule of source.py, unchanged.
MIN_PARAS = 6
MIN_SPINE = 6
COVERAGE = 0.70

# Fixed in read.md.
HALF = 6                # words in the opening, and again in the continuation
NEED = 2 * HALF
MIN_DISTINCT = 4        # different words required in each half
N_TEXTS = 24            # columns, shared equally between the two authors
MIN_TEXTS = 12
MAX_CARDS = 96
PANELS = ("BB", "BH")
BOUNDED = 8             # the earlier method's minimum number of occurrences
PROSE_POOL = 200        # prose texts kept per author and language, in hash order
SALT = "columns-cards-v1"

INSTRUCTIONS = """\
Each card gives six Arabic or Persian words in a fixed order. Part 2 gives six
more words for the same card number. Some cards may read as sentences, some as
lists and some as neither. Nothing is expected of any card. A card may begin or
end in the middle of a sentence.

Work alone. Do not search for the words. Return part 1 before opening part 2,
and do not change part 1 afterwards.

PART 1, for each card
  0  no connected reading
  1  a list or stock expression
  2  a connected fragment
  3  a coherent passage

PART 2, for each card, reading it after the six words of part 1
  0  does not follow
  1  only the same list or the same kind of word
  2  joined to part 1 by grammar
  3  carries on the same thought

For every 2 or 3, give a literal rendering and name two words that are joined
and how. For every card, note words you could not resolve and any quotation you
recognize.

Return: card, code, rendering, join, unresolved words, quotation.
"""


def require(ok, message):
    if not ok:
        sys.exit("stopped: " + message)


def rank(*parts):
    """A reproducible ordering key. Python's own hash() varies between runs."""
    name = "/".join([SALT] + [str(p) for p in parts])
    return hashlib.sha256(name.encode("utf-8")).hexdigest()


def pick(n, *parts):
    return int(rank(*parts), 16) % n


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


# ---------------------------------------------------------------- input

def parse(line):
    """(pin, family, lang, split, paragraphs), or None if the counts disagree."""
    t = line.split()
    try:
        n = int(t[4])
        ends = [int(x) for x in t[5:5 + n]]
        total = int(t[5 + n])
        ids = [int(x) for x in t[6 + n:]]
    except (IndexError, ValueError):
        return None
    if n < 1 or len(ids) != total or ends[-1] != total:
        return None
    if ends[0] < 0 or ends != sorted(ends):
        return None
    starts = [0] + ends[:-1]
    return t[0], t[1], t[2], t[3], [ids[a:b] for a, b in zip(starts, ends)]


def records(path, usable):
    """Parsed records. Masked ones are skipped before their words are parsed."""
    with open(path, encoding="utf-8") as f:
        for line in f:
            head = line.split(None, 4)
            if len(head) == 5 and usable(head[1], head[3]):
                yield parse(line)


def load_forms(path, wanted):
    """(pin, paragraph) -> written words, for the wanted paragraphs only."""
    got = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            part = line.rstrip("\r\n").split("\t")
            if len(part) > 2 and part[1].isdigit():
                spot = (part[0], int(part[1]))
                if spot in wanted:
                    got[spot] = part[2:]
    return got


# ---------------------------------------------------------------- selection

def grow_refrain(paras):
    """Same result as grow_refrain in source.py at COVERAGE."""
    refrain, matching = [], paras
    while True:
        pos = len(refrain)
        counts = Counter(p[pos] for p in matching if len(p) > pos)
        if not counts:
            return refrain
        token, count = counts.most_common(1)[0]
        if count < COVERAGE * len(paras):
            return refrain
        refrain.append(token)
        matching = [p for p in matching if len(p) > pos and p[pos] == token]


def find_column(paras):
    """(refrain, paragraph indices) for a source.py candidate, else None."""
    if len(paras) < MIN_PARAS:
        return None
    refrain = grow_refrain(paras)
    r = len(refrain)
    if not r:
        return None
    rows = [i for i, p in enumerate(paras) if len(p) > r and p[:r] == refrain]
    return (refrain, rows) if len(rows) >= MIN_SPINE else None


def make_text(who, paras, spots, splice=()):
    """A text and its 1-based (paragraph, word) positions."""
    spots, splice = list(spots), list(splice)
    text = dict(who)
    text["true"] = spots
    text["splice"] = splice
    text["ids"] = [paras[p - 1][w - 1] for p, w in spots]
    text["splice_ids"] = [paras[p - 1][w - 1] for p, w in splice]
    text["lengths"] = {p: len(paras[p - 1]) for p, _ in spots + splice}
    return text


def varied(ids):
    return min(len(set(ids[:HALF])), len(set(ids[HALF:]))) >= MIN_DISTINCT


def column_notes(paras, refrain, rows):
    """Text-free measures for the later checks in read.md."""
    r = len(refrain)
    after = Counter(paras[i][r + 1] for i in rows if len(paras[i]) > r + 1)
    inner = 0
    for p in paras[rows[0]:rows[-1] + 1]:
        inner += sum(p[o:o + r] == refrain for o in range(1, len(p) - r + 1))
    return {
        "bounded": max(after.values()) if after else 0,
        "skipped": rows[-1] - rows[0] + 1 - len(rows),
        "inner": inner,
    }


def prose_text(who, paras):
    """Twelve running words, and six from another paragraph of the same work."""
    pin = who["pin"]
    long_ones = [i for i, p in enumerate(paras) if len(p) >= NEED + 2]
    if len(long_ones) < 2:
        return None
    long_ones.sort(key=lambda i: rank("paragraph", pin, i))
    a, b = long_ones[:2]
    # Leave at least one word of the paragraph on either side.
    start = 2 + pick(len(paras[a]) - NEED - 1, "start", pin)
    other = 2 + pick(len(paras[b]) - HALF - 1, "splice", pin)
    return make_text(who, paras,
                     [(a + 1, start + k) for k in range(NEED)],
                     [(b + 1, other + k) for k in range(HALF)])


def one_per_family(texts):
    """The main record of each family if present, else the first by hash."""
    first = {}
    for t in sorted(texts, key=lambda t: (t["pin"] != t["family"],
                                          rank("text", t["pin"]))):
        first.setdefault(t["family"], t)
    return sorted(first.values(), key=lambda t: rank("text", t["pin"]))


def rearrange(ids, *salt):
    """A new order within each half that keeps no neighbouring pair, or None."""
    joins = set(zip(ids, ids[1:]))
    for trial in range(500):
        order = sorted(range(NEED),
                       key=lambda i: (i >= HALF, rank("order", *salt, trial, i)))
        new = [ids[i] for i in order]
        if not joins.intersection(zip(new, new[1:])):
            return order
    return None


def trim(word):
    """Remove punctuation at the edges; letters and vowel marks stay."""
    def edge(ch):
        return unicodedata.category(ch)[0] in "PSZ"
    a, b = 0, len(word)
    while a < b and edge(word[a]):
        a += 1
    while b > a and edge(word[b - 1]):
        b -= 1
    return word[a:b]


def finish(text, forms):
    """Add written words and the rearranged order. False if either fails."""
    words = {}
    for para, word in text["true"] + text["splice"]:
        line = forms.get((text["pin"], para), [])
        if len(line) != text["lengths"][para]:
            return False
        words[para, word] = trim(line[word - 1])
    order = rearrange(text["ids"], text["pin"])
    if order is None or not all(words.values()):
        return False
    text["words"] = words
    text["mixed"] = [text["true"][i] for i in order]
    return True


def share_out(ready):
    """Equal numbers per author, topped up from the other, even for balance."""
    a, b = (len(ready[p]) for p in PANELS)
    half = N_TEXTS // 2
    take = (min(a, max(half, N_TEXTS - b)), min(b, max(half, N_TEXTS - a)))
    chosen = []
    for panel, n in zip(PANELS, take):
        chosen += ready[panel][:n - n % 2]
    return chosen


def match_prose(columns, plain, forms, used):
    """One prose text per column: same author and, if possible, language."""
    out = []
    for c in columns:
        exact = (c["panel"], c["lang"])
        others = sorted(k for k in plain if k[0] == c["panel"] and k != exact)
        found = None
        for key in [exact] + others:
            queue = plain.get(key, [])
            while queue and found is None:
                t = queue.pop(0)
                if t["family"] not in used and finish(t, forms):
                    found = t
            if found:
                break
        require(found, "not enough prose to match the columns")
        used.add(found["family"])
        out.append(found)
    return out


# ---------------------------------------------------------------- checks

def known_runs(path, usable, columns):
    """Longest stretch of each column found as running text in another family."""
    pairs = defaultdict(list)
    for n, t in enumerate(columns):
        for k in range(NEED - 1):
            pairs[t["ids"][k], t["ids"][k + 1]].append((n, k))
    best = [1] * len(columns)
    for rec in records(path, usable):
        if rec is None:
            continue
        family = rec[1]
        for p in rec[4]:
            for i, pair in enumerate(zip(p, p[1:])):
                if pair not in pairs:
                    continue
                for n, k in pairs[pair]:
                    if columns[n]["family"] == family:
                        continue
                    ids, size = columns[n]["ids"], 2
                    while (k + size < NEED and i + size < len(p)
                           and p[i + size] == ids[k + size]):
                        size += 1
                    best[n] = max(best[n], size)
    return best


def agree_with_source(path, columns):
    """Compare positions with the frozen script's key.tsv, if supplied."""
    if not os.path.exists(path):
        return "not supplied"
    want = {t["pin"]: t["true"] for t in columns}
    got = defaultdict(dict)
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            if (row["pin"] in want and row["slot"] == "after_refrain"
                    and row["half"] == "full"):
                got[row["pin"]][int(row["position"])] = (
                    int(row["paragraph"]), int(row["offset"]) + 1)
    for pin, spots in want.items():
        same = [got[pin].get(n) for n in range(1, NEED + 1)] == spots
        require(same, "a column differs from key.tsv: " + pin)
    return "all %d columns agree" % len(want)


def sign_limits(n):
    """c -> least b with a one-sided sign test at or below 0.05, b + c <= n."""
    limits = {}
    for c in range(n):
        for b in range(c + 1, n - c + 1):
            m = b + c
            if 20 * sum(comb(m, j) for j in range(b, m + 1)) <= 2 ** m:
                limits[c] = b
                break
    return limits


def self_test():
    """Small invented cases with known answers."""
    paras = [[9, 9, 100 + i, 7] for i in range(6)] + [[5, 5, 5]]
    require(find_column(paras) == ([9, 9], [0, 1, 2, 3, 4, 5]), "column rule")
    notes = column_notes(paras, [9, 9], [0, 1, 2, 3, 4, 5])
    require(notes == {"bounded": 6, "skipped": 0, "inner": 0}, "column notes")
    ids = list(range(NEED))
    order = rearrange(ids, "self-test")
    require(order is not None and sorted(order[:HALF]) == ids[:HALF]
            and sorted(order[HALF:]) == ids[HALF:]
            and all(b != a + 1 for a, b in zip(order, order[1:])), "rearranging")
    limits = sign_limits(N_TEXTS)
    require([limits[c] for c in range(5)] == [5, 7, 9, 10, 12], "sign test")
    require(parse("p f ar 0 2 1 3 3 7 8 9")
            == ("p", "f", "ar", "0", [[7], [8, 9]]), "record layout")


def check_cards(cards, active):
    require(len(cards) <= MAX_CARDS, "too many cards")
    pins = {}
    for g in "AB":
        listed = [c["text"]["pin"] for c in cards if c["group"] == g]
        pins[g] = set(listed)
        require(len(listed) == len(pins[g]), "a packet repeats a text")
    require(pins["A"] == pins["B"], "the packets cover different texts")
    for c in cards:
        t, spots = c["text"], c["spots"]
        require(t["split"] in active, "a masked record reached the cards")
        require(len(spots) == NEED, "a card has the wrong length")
        if c["version"] == "rearranged":
            require(spots != t["true"]
                    and sorted(spots[:HALF]) == sorted(t["true"][:HALF])
                    and sorted(spots[HALF:]) == sorted(t["true"][HALF:]),
                    "a rearranged card does not hold the same words")


# ---------------------------------------------------------------- output

def deal(columns, prose):
    """Two cards per text, one in each packet, alternating which gets the source."""
    jobs = [("column", "rearranged", j, t) for j, t in enumerate(columns)]
    for j, t in enumerate(prose):
        jobs.append(("prose", "rearranged" if j % 4 < 2 else "spliced", j, t))
    cards = []
    for arm, other, j, t in jobs:
        changed = (t["mixed"] if other == "rearranged"
                   else t["true"][:HALF] + t["splice"])
        pair = [("source", t["true"]), (other, changed)]
        if j % 2:
            pair.reverse()
        for group, (version, spots) in zip("AB", pair):
            cards.append({"group": group, "arm": arm, "version": version,
                          "spots": spots, "text": t})
    cards.sort(key=lambda c: (c["group"],
                              rank("card", c["group"], c["text"]["pin"])))
    seen = Counter()
    for c in cards:
        seen[c["group"]] += 1
        c["card"] = "%s%02d" % (c["group"], seen[c["group"]])
    return cards


def write_table(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for row in [header] + rows:
            f.write("\t".join(str(x) for x in row) + "\n")


def write_packets(out, cards):
    """Write the reader folders and return their checksums."""
    sums = {}
    for g in "AB":
        folder = os.path.join(out, "packets", g)
        os.makedirs(folder)
        with open(os.path.join(folder, "instructions.txt"), "w",
                  encoding="utf-8", newline="\n") as f:
            f.write(INSTRUCTIONS)
        for name, a, b in (("part-1.tsv", 0, HALF), ("part-2.tsv", HALF, NEED)):
            rows = [[c["card"], " ".join(c["text"]["words"][s]
                                         for s in c["spots"][a:b])]
                    for c in cards if c["group"] == g]
            path = os.path.join(folder, name)
            write_table(path, ["card", "words"], rows)
            sums[g + "/" + name] = sha256_file(path)
    return sums


def write_keys(keep, cards):
    fields = ("pin", "family", "panel", "lang", "split")
    notes = ("bounded", "skipped", "inner", "known_run")
    write_table(
        os.path.join(keep, "key.tsv"),
        ["card", "group", "arm", "version"] + list(fields) + list(notes),
        [[c["card"], c["group"], c["arm"], c["version"]]
         + [c["text"][k] for k in fields]
         + [c["text"].get("notes", {}).get(k, "") for k in notes]
         for c in cards])
    write_table(
        os.path.join(keep, "coordinates.tsv"),
        ["card", "part", "position", "pin", "paragraph", "word"],
        [[c["card"], 1 if n < HALF else 2, n + 1, c["text"]["pin"], p, w]
         for c in cards for n, (p, w) in enumerate(c["spots"])])


def main():
    require(len(sys.argv) in (3, 4) and sys.argv[3:] in ([], ["holdout"]),
            "usage: python3 -B cards.py RAW OUT [holdout]")
    raw, out = sys.argv[1:3]
    active = {"4"} if sys.argv[3:] else {"0", "1", "2", "3"}
    require(not os.path.exists(out)
            or (os.path.isdir(out) and not os.listdir(out)),
            "OUT must be new or empty")
    self_test()

    names = ("records.csv", "records.tsv", "forms.tsv", "forms-index.tsv")
    path = {n: os.path.join(raw, n) for n in names}
    for n in names:
        require(os.path.isfile(path[n]), "missing input: " + n)

    panel, splits = {}, defaultdict(set)
    with open(path["records.csv"], encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            panel[row["pin"]] = row["panel"]
            splits[row["family"]].add(row["split"])

    def usable(family, split):
        return split in active and splits.get(family, {split}) <= active

    known = set()
    with open(path["forms-index.tsv"], encoding="utf-8") as f:
        for line in f:
            part = line.rstrip("\r\n").split("\t")
            if len(part) > 2 and part[0].isdigit() and part[2].strip():
                known.add(int(part[0]))

    def readable(t):
        return known.issuperset(t["ids"] + t["splice_ids"]) and varied(t["ids"])

    # Candidates under the frozen rule, and prose from works without a refrain.
    funnel = Counter()
    pool, plain = [], defaultdict(list)
    for rec in records(path["records.tsv"], usable):
        if rec is None:
            funnel["records_malformed"] += 1
            continue
        pin, family, lang, split, paras = rec
        who = {"pin": pin, "family": family, "panel": panel.get(pin, ""),
               "lang": lang, "split": split}
        if who["panel"] not in PANELS:
            continue
        funnel["records_considered"] += 1
        found = find_column(paras)
        if found is None:
            t = prose_text(who, paras)
            if t and readable(t):
                plain[who["panel"], lang].append(t)
            continue
        funnel["source_rule_candidates"] += 1
        refrain, rows = found
        if len(rows) < NEED:
            continue
        funnel["with_twelve_words"] += 1
        rows = rows[:NEED]
        t = make_text(who, paras, [(i + 1, len(refrain) + 1) for i in rows])
        if readable(t):
            t["notes"] = column_notes(paras, refrain, rows)
            pool.append(t)
    funnel["readable_and_varied"] = len(pool)

    pool = one_per_family(pool)
    funnel["one_per_family"] = len(pool)
    plain = {k: one_per_family(v)[:PROSE_POOL] for k, v in plain.items()}
    everything = pool + [t for v in plain.values() for t in v]
    forms = load_forms(path["forms.tsv"], {(t["pin"], p) for t in everything
                                           for p in t["lengths"]})

    ready, accepted = {p: [] for p in PANELS}, []
    for t in pool:
        words = set(t["ids"])
        if any(len(words & other) > HALF for other in accepted):
            funnel["dropped_similar"] += 1
        elif not finish(t, forms):
            funnel["dropped_unaligned"] += 1
        else:
            accepted.append(words)
            ready[t["panel"]].append(t)
    for p in PANELS:
        funnel["eligible_" + p] = len(ready[p])
    columns = share_out(ready)

    summary = {
        "study": SALT,
        "splits": sorted(active),
        "status": "PACKETS" if len(columns) >= MIN_TEXTS else "TOO_FEW",
        "funnel": dict(funnel),
        "columns": len(columns),
        "input_sha256": {n: sha256_file(path[n]) for n in names},
    }
    if summary["status"] == "PACKETS":
        summary["source_agreement"] = agree_with_source(
            os.path.join(raw, "key.tsv"), columns)
        # Families of every eligible column are kept out of the prose.
        used = {t["family"] for v in ready.values() for t in v}
        prose = match_prose(columns, plain, forms, used)
        # After the holdout is opened, all records may count as known wording.
        scope = usable if "0" in active else (lambda family, split: True)
        for t, run in zip(columns, known_runs(path["records.tsv"], scope, columns)):
            t["notes"]["known_run"] = run
        cards = deal(columns, prose)
        check_cards(cards, active)

        kinds = Counter((c["arm"], c["version"]) for c in cards)
        intact = kinds["prose", "source"]
        summary.update({
            "cards": len(cards),
            "columns_by_author": dict(Counter(t["panel"] for t in columns)),
            "columns_by_language": dict(Counter(t["lang"] for t in columns)),
            "columns_bounded_both_sides": sum(
                t["notes"]["bounded"] >= BOUNDED for t in columns),
            "sensitivity": {
                "intact": {"cards": intact, "at_least": (3 * intact + 3) // 4},
                "rearranged": {"cards": kinds["prose", "rearranged"],
                               "at_most": kinds["prose", "rearranged"] // 6},
                "spliced": {"cards": kinds["prose", "spliced"],
                            "at_most": kinds["prose", "spliced"] // 6},
            },
            "b_needed_for_each_c": sign_limits(len(columns)),
        })

    keep = os.path.join(out, "keep")
    os.makedirs(keep)
    if summary["status"] == "PACKETS":
        summary["packet_sha256"] = write_packets(out, cards)
        write_keys(keep, cards)
    with open(os.path.join(keep, "summary.json"), "w",
              encoding="utf-8", newline="\n") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
        f.write("\n")


if __name__ == "__main__":
    main()
