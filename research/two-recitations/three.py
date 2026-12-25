#!/usr/bin/env python3
"""Do two later recitations tell us how to read an earlier text?

Usage: python3 -B three.py RAW OUT

Method and reading guide: third.md. Python 3.9, standard library, offline.
Reads five files in RAW. Writes third.json, triples.csv, pieces.csv and
known.tsv to OUT and never overwrites them.

Terms used below
  source   the fuller text, called S
  piece    a stretch of S found in a later passage: a tuple
           (S start, S end, later start, later end, matched words, runs)
           with positions from 0 and ends exclusive
  cut      the start or the end of a piece, as a position in S
  held     the later passage with more matched words. It stays in place
  slid     the other later passage. Its pieces are moved for comparison
"""
import csv
import hashlib
import json
import math
import sys
import unicodedata
from array import array
from bisect import bisect_right
from itertools import combinations
from pathlib import Path

KNOWN = ("BH00223", "BH00653", "BH00475")   # source, then the two later texts
REPORTED = {"BH00653": (11, 14), "BH00475": (11, 10 ** 9)}   # paragraphs, as told
SEED = 6             # consecutive equal words that can locate a passage
MAX_FAMILIES = 12    # a seed in more families than this locates nothing
MAX_PLACES = 60      # nor does a seed at more places than this
MIN_SHARED = 15      # shared seeds needed before two records are compared
JOIN = 5             # words that may differ inside one piece
MIN_PIECE = 15       # matched words in a piece
RATIO = 2.0          # largest allowed ratio of the two quoted amounts
MAX_QUOTERS = 40     # later texts considered for one source
SAME_TEXT = 10       # shared seeds that make two sources the same passage
NEAR = 1             # two cuts this close count as one place
BIN = 600            # words of S within which a piece may be moved
TOP = 0.8            # cuts above this share of S count as likely breaks
MIN_TRIALS = 8
MIN_REVERSED = 3
ALPHA = 0.025        # .05 divided between two tests

INPUTS = ("records.csv", "records.tsv", "forms-index.tsv", "forms.tsv")
OUTPUTS = ("third.json", "triples.csv", "pieces.csv", "known.tsv")

LETTERS = str.maketrans({
    "ٱ": "ا", "ى": "ي", "ی": "ي",
    "ک": "ك", "ة": "ه", "ہ": "ه",
    "ھ": "ه", "ە": "ه", "ء": None, "ـ": None})


def stop(message):
    raise SystemExit("three.py: " + message)


def fold(word):
    """Remove marks and joiners and unify letter variants, for matching only."""
    plain = unicodedata.normalize("NFKD", word).translate(LETTERS)
    return "".join(c for c in plain if unicodedata.category(c) not in ("Mn", "Cf"))


# ---------------------------------------------------------------- input

def load_words(path):
    """Map each supplied id to one number per folded word."""
    number, canon = {}, {}
    with open(path, encoding="utf-8") as handle:
        for row, line in enumerate(handle, 1):
            line = line.rstrip("\r\n")
            if not line:
                continue
            parts = line.split("\t")
            if len(parts) != 3:
                stop("forms-index.tsv line %d does not have three fields" % row)
            word = fold(parts[2]) or parts[2] or "#" + parts[0]
            canon[int(parts[0])] = number.setdefault(word, len(number))
    return canon, len(number)


def load_panels(path):
    with open(path, encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        missing = {"pin", "family", "panel", "words"} - set(reader.fieldnames or ())
        if missing:
            stop("records.csv lacks columns: " + ", ".join(sorted(missing)))
        return {row["pin"]: (row["family"], row["panel"], row["words"].strip())
                for row in reader}


class Corpus:
    """All records as one array of word numbers."""

    def __init__(self, raw):
        canon, size = load_words(raw / "forms-index.tsv")
        panels = load_panels(raw / "records.csv")
        self.pins, self.fams, self.panel, self.split = [], [], [], []
        self.start, self.ends, self.ids = [0], [], array("I")
        self.count_differs = self.family_differs = 0
        with open(raw / "records.tsv", encoding="utf-8") as handle:
            for row, line in enumerate(handle, 1):
                parts = line.split()
                if not parts:
                    continue
                where = "records.tsv line %d" % row
                try:
                    n = int(parts[4])
                    ends = array("I", [int(x) for x in parts[5:5 + n]])
                    total = int(parts[5 + n])
                    words = [canon[int(x)] for x in parts[6 + n:]]
                except (IndexError, ValueError):
                    stop(where + " does not follow the described layout")
                except KeyError as error:
                    stop(where + " uses an id missing from forms-index.tsv: %s" % error)
                if len(words) != total or (n and ends[-1] != total) \
                        or list(ends) != sorted(ends):
                    stop(where + " has word counts that do not agree")
                pin = parts[0]
                if pin not in panels:
                    stop(where + " has a pin missing from records.csv: " + pin)
                family, panel, count = panels[pin]
                self.family_differs += family != parts[1]
                self.count_differs += count != str(total)
                self.pins.append(pin)
                self.fams.append(family)
                self.panel.append(panel)
                self.split.append(parts[3])
                self.ends.append(ends)
                self.ids.extend(words)
                self.start.append(len(self.ids))
        self.index = {pin: r for r, pin in enumerate(self.pins)}
        if len(self.index) != len(self.pins):
            stop("records.tsv repeats a pin")
        if len(self.ids) >= 1 << 24 or len(self.pins) >= 1 << 20:
            stop("the collection is larger than this script was written for")
        self._count_breaks(size)

    def _count_breaks(self, size):
        """How often each word opens or closes a paragraph anywhere."""
        ids = self.ids
        self.total = array("I", [0]) * size
        self.opens = array("I", [0]) * size
        self.closes = array("I", [0]) * size
        total = self.total
        for w in ids:
            total[w] += 1
        paragraphs = 0
        for r, ends in enumerate(self.ends):
            base, before = self.start[r], 0
            for end in ends:
                if end > before:
                    self.opens[ids[base + before]] += 1
                    self.closes[ids[base + end - 1]] += 1
                    paragraphs += 1
                before = end
        self.prior = len(ids) / max(1, paragraphs)

    def length(self, r):
        return self.start[r + 1] - self.start[r]

    def words(self, r):
        return self.ids[self.start[r]:self.start[r + 1]].tolist()

    def flags(self, rare, r):
        return rare[self.start[r]:self.start[r + 1]]

    def known(self, r):
        return self.pins[r] in KNOWN or self.fams[r] in KNOWN

    def place(self, r, p):
        """Paragraph and word, both from 1, for position p from 0."""
        ends = self.ends[r]
        k = bisect_right(ends, p)
        return k + 1, p - (ends[k - 1] if k else 0) + 1

    def label(self, r, p):
        return "%d:%d" % self.place(r, p)

    def cut_classes(self, r):
        """3 edge of the text, 2 paragraph break, 1 likely break, 0 other."""
        w = self.words(r)
        n = len(w)
        classes = bytearray(n + 1)
        for end in self.ends[r]:
            classes[end] = 2
        classes[0] = classes[n] = 3
        scores = []
        for p in range(1, n):
            if classes[p] == 0:
                a, b = w[p - 1], w[p]
                scores.append((
                    math.log((self.closes[a] + 1) / (self.total[a] + self.prior))
                    + math.log((self.opens[b] + 1) / (self.total[b] + self.prior)), p))
        if scores:
            limit = sorted(s for s, _ in scores)[int(TOP * len(scores))]
            for score, p in scores:
                if score > limit:
                    classes[p] = 1
        return classes


# ---------------------------------------------------------------- shared wording

def rare_seeds(corpus):
    """Flag seeds found in 2 to 12 families and list the records of each.

    Hashes of whole numbers do not depend on Python's hash seed. A chance
    collision can only propose a pair. Pieces are matched word by word later.
    """
    ids, start, fams = corpus.ids, corpus.start, corpus.fams
    buckets = [array("Q") for _ in range(16)]
    low40, low24 = (1 << 40) - 1, (1 << 24) - 1
    for r in range(len(fams)):
        w = ids[start[r]:start[r + 1]]
        if len(w) < SEED:
            continue
        grams = zip(*(w[k:] for k in range(SEED)))
        for position, gram in enumerate(grams, start[r]):
            h = hash(gram)
            buckets[h & 15].append((((h >> 4) & low40) << 24) | position)
    rare, groups = bytearray(len(ids)), array("I")

    def keep(group):
        if not 2 <= len(group) <= MAX_PLACES:
            return
        records = {bisect_right(start, p) - 1 for p in group}
        if 2 <= len({fams[r] for r in records}) <= MAX_FAMILIES:
            groups.append(len(records))
            groups.extend(sorted(records))
            for p in group:
                rare[p] = 1

    for b in range(16):
        ordered = sorted(buckets[b])
        buckets[b] = None
        key, group = -1, []
        for packed in ordered:
            if packed >> 24 == key:
                group.append(packed & low24)
            else:
                keep(group)
                key, group = packed >> 24, [packed & low24]
        keep(group)
    return rare, groups


def shared_pairs(corpus, groups):
    """Count shared seeds for pairs of records by the two authors.

    A small counting table comes first. It can only overcount, so no pair
    with enough shared seeds is lost.
    """
    fams = corpus.fams
    writer = [panel in ("BH", "BB") for panel in corpus.panel]
    mask = (1 << 24) - 1
    table = bytearray(mask + 1)

    def pairs():
        i = 0
        while i < len(groups):
            size = groups[i]
            rows = [r for r in groups[i + 1:i + 1 + size] if writer[r]]
            i += size + 1
            for a, b in combinations(rows, 2):
                if fams[a] != fams[b]:
                    yield a, b, (a * 0x9E3779B1 ^ b * 0x85EBCA6B) & mask

    for a, b, slot in pairs():
        if table[slot] < 255:
            table[slot] += 1
    counts = {}
    for a, b, slot in pairs():
        if table[slot] >= MIN_SHARED:
            key = (a << 20) | b
            counts[key] = counts.get(key, 0) + 1
    return {key: c for key, c in counts.items() if c >= MIN_SHARED}


def choose_triples(corpus, counts):
    """At most one source record per family, with two later texts.

    Uses amounts of shared wording only. Cuts and order are not consulted.
    """
    links = {}
    for key, c in counts.items():
        a, b = key >> 20, key & ((1 << 20) - 1)
        if corpus.known(a) or corpus.known(b):
            continue
        links.setdefault(a, []).append((c, b))
        links.setdefault(b, []).append((c, a))
    best = {}
    for s, others in links.items():
        by_family = {}
        for c, a in others:
            if 2 * c > corpus.length(a):
                continue            # mostly the same text: a version
            rank = (-c, corpus.pins[a], a)
            family = corpus.fams[a]
            if family not in by_family or rank < by_family[family]:
                by_family[family] = rank
        ranked = [(-c, a) for c, _, a in sorted(by_family.values())][:MAX_QUOTERS]
        found = None
        for j in range(1, len(ranked)):
            low, b = ranked[j]
            for i in range(j - 1, -1, -1):
                high, a = ranked[i]
                if high > RATIO * low:
                    break
                if counts.get((min(a, b) << 20) | max(a, b), 0) < low:
                    found = (-low, corpus.pins[s], s, a, b)
                    break
            if found:
                break
        if found:
            family = corpus.fams[s]
            if family not in best or found < best[family]:
                best[family] = found
    return [(s, a, b) for _, _, s, a, b in sorted(best.values())]


def align(source, later, rare_source, rare_later):
    """Pieces of source found in later, listed in the order of later."""
    where = {}
    for i in range(len(source) - SEED + 1):
        if rare_source[i]:
            where.setdefault(tuple(source[i:i + SEED]), []).append(i)
    runs, done = [], {}
    for j in range(len(later) - SEED + 1):
        if not rare_later[j]:
            continue
        hits = where.get(tuple(later[j:j + SEED]), ())
        if len(hits) != 1:          # wording the source repeats has no one place
            continue
        i = hits[0]
        if j < done.get(j - i, 0):
            continue                # inside a run already found
        x, y = i, j
        while x and y and source[x - 1] == later[y - 1]:
            x, y = x - 1, y - 1
        end = SEED
        while (i + end < len(source) and j + end < len(later)
               and source[i + end] == later[j + end]):
            end += 1
        done[j - i] = j + end
        runs.append((x, y, i + end - x))
    taken, kept = bytearray(len(later)), []
    for x, y, size in sorted(runs, key=lambda run: (-run[2], run[1], run[0])):
        lo, hi = y, y + size
        while lo < hi and taken[lo]:
            lo += 1
        while hi > lo and taken[hi - 1]:
            hi -= 1
        if hi - lo < SEED or taken.find(1, lo, hi) >= 0:
            continue
        taken[lo:hi] = b"\x01" * (hi - lo)
        kept.append((x + lo - y, lo, hi - lo))
    pieces = []
    for x, y, size in sorted(kept, key=lambda run: run[1]):
        last = pieces[-1] if pieces else None
        if last and abs(x - last[1]) <= JOIN and 0 <= y - last[3] <= JOIN:
            last[1] = max(last[1], x + size)
            last[3] = y + size
            last[4] += size
            last[5].append((x, y, size))
        else:
            pieces.append([x, x + size, y, y + size, size, [(x, y, size)]])
    return [tuple(p) for p in pieces if p[4] >= MIN_PIECE]


# ---------------------------------------------------------------- test 1: which side

def edge_sets(held, near):
    steps = range(-near, near + 1)
    return ({p[0] + d for p in held for d in steps},
            {p[1] + d for p in held for d in steps})


def meeting(x, is_start, begins, finishes):
    """How a cut at x meets the held passage, or None."""
    shared = x in (begins if is_start else finishes)
    handoff = x in (finishes if is_start else begins)
    if shared == handoff:
        return None
    return "shared" if shared else "handoff"


def cuts(pieces):
    """Every cut in source order. A start precedes an end at the same place."""
    rows = [(p[0], 0, k) for k, p in enumerate(pieces)]
    rows += [(p[1], 1, k) for k, p in enumerate(pieces)]
    return [(x, side == 0, k) for x, side, k in sorted(rows)]


def placements(n, classes, begin, end):
    """Starts of equally long stretches in the same part of S with like cuts."""
    size = end - begin
    bins = max(1, n // BIN)
    b = begin * bins // n
    lo, hi = -(-b * n // bins), -(-(b + 1) * n // bins)
    return [p for p in range(lo, min(hi, n - size + 1))
            if classes[p] == classes[begin] and classes[p + size] == classes[end]]


def side_trial(n, classes, held, slid, near):
    """First cut that meets the held passage and could have met either side."""
    begins, finishes = edge_sets(held, near)
    for x, is_start, k in cuts(slid):
        verdict = meeting(x, is_start, begins, finishes)
        if verdict is None:
            continue
        begin, end = slid[k][0], slid[k][1]
        tally = {"shared": 0, "handoff": 0, None: 0}
        for p in placements(n, classes, begin, end):
            edge = p if is_start else p + end - begin
            tally[meeting(edge, is_start, begins, finishes)] += 1
        if tally["shared"] and tally["handoff"]:
            chance = tally["handoff"] / (tally["handoff"] + tally["shared"])
            return x, is_start, chance, verdict == "handoff"
    return None


def distribution(chances):
    """Exact distribution of the number of successes in unequal trials."""
    row = [1.0]
    for q in chances:
        following = [0.0] * (len(row) + 1)
        for k, value in enumerate(row):
            following[k] += value * (1 - q)
            following[k + 1] += value * q
        row = following
    return row


def side_result(trials):
    chances = [t[2] for t in trials]
    hits = sum(t[3] for t in trials)
    row = distribution(chances)
    needed, tail = None, 0.0
    for k in range(len(row) - 1, 0, -1):
        tail += row[k]
        if tail >= ALPHA:
            break
        needed = k
    upper, lower = min(1.0, sum(row[hits:])), min(1.0, sum(row[:hits + 1]))
    if len(trials) < MIN_TRIALS or needed is None:
        result = "NO_DATA"
    elif hits >= needed:
        result = "HAND_OFF"
    elif lower < ALPHA:
        result = "SHARED_CUT"
    else:
        result = "NOT_SHOWN"
    power = {}
    if needed is not None:
        for odds in (2, 4, 8):
            raised = [odds * q / (1 + (odds - 1) * q) for q in chances]
            power["odds_x%d" % odds] = round(sum(distribution(raised)[needed:]), 4)
    return {"result": result, "trials": len(trials), "hand_offs": hits,
            "expected": round(sum(chances), 3), "needed": needed,
            "p_more": round(upper, 6), "p_fewer": round(lower, 6),
            "chance_of_passing_if": power}


# ---------------------------------------------------------------- test 2: which order

def order_steps(held, slid):
    """Steps in S where both passages begin a new piece.

    Each row is (end of one shared stretch, start of the next, held reversed,
    slid reversed). Stretches recited twice have no single order and are left out.
    """
    common = []
    for i, p in enumerate(held):
        for j, q in enumerate(slid):
            lo, hi = max(p[0], q[0]), min(p[1], q[1])
            if hi - lo >= SEED:
                common.append((lo, hi, i, j))
    once = [c for c in common
            if sum(min(c[1], d[1]) - max(c[0], d[0]) > JOIN for d in common) == 1]
    once.sort()
    return [(u[1], v[0], u[2] > v[2], u[3] > v[3])
            for u, v in zip(once, once[1:]) if u[2] != v[2] and u[3] != v[3]]


def fisher_upper(both, first, second, neither):
    n, a, b = both + first + second + neither, both + first, both + second
    return sum(math.comb(a, k) * math.comb(n - a, b - k)
               for k in range(both, min(a, b) + 1)) / math.comb(n, b)


def order_result(steps):
    """One step per triple: does reversal in one go with reversal in the other?"""
    both = sum(h and s for _, _, h, s in steps)
    first = sum(h and not s for _, _, h, s in steps)
    second = sum(s and not h for _, _, h, s in steps)
    neither = len(steps) - both - first - second
    p = fisher_upper(both, first, second, neither) if steps else 1.0
    if len(steps) < MIN_TRIALS:
        result = "NO_DATA"
    elif both + first + second == 0:
        result = "SOURCE_ORDER"
    elif min(both + first, both + second) < MIN_REVERSED:
        result = "TOO_FEW_REVERSALS"
    else:
        result = "AGREE" if p < ALPHA else "NOT_SHOWN"
    return {"result": result, "trials": len(steps), "both_reversed": both,
            "only_held_reversed": first, "only_slid_reversed": second,
            "both_in_source_order": neither, "p": round(p, 6)}


def overall(usable, side, order):
    if not usable:
        return "COULD_NOT_TEST"
    if side == "HAND_OFF":
        return "PLACE_AND_ORDER" if order == "AGREE" else "PLACE_ONLY"
    if order == "AGREE":
        return "ORDER_ONLY"
    return "NO_DATA" if side == "NO_DATA" else "NOT_SHOWN"


# ---------------------------------------------------------------- triples

def compare(corpus, rare, s, a, b):
    """Locate both later passages on S and decide which one is held."""
    source, flags = corpus.words(s), corpus.flags(rare, s)
    rows = []
    for r in (a, b):
        pieces = align(source, corpus.words(r), flags, corpus.flags(rare, r))
        rows.append((-sum(p[4] for p in pieces), corpus.pins[r], r, pieces))
    rows.sort(key=lambda row: row[:2])
    held, slid = rows
    return {"s": s, "n": len(source), "source": source,
            "held": held[2], "held_pieces": held[3], "held_words": -held[0],
            "slid": slid[2], "slid_pieces": slid[3], "slid_words": -slid[0]}


def examine(corpus, item):
    """Apply both rules to one triple."""
    held, slid = item["held_pieces"], item["slid_pieces"]
    classes = corpus.cut_classes(item["s"])
    item["trials"] = {near: side_trial(item["n"], classes, held, slid, near)
                      for near in (0, 1, 2)}
    trial = item["trials"][NEAR]
    item["cut_class"] = classes[trial[0]] if trial else ""
    begins, finishes = edge_sets(held, NEAR)
    met = [(meeting(x, is_start, begins, finishes), is_start)
           for x, is_start, _ in cuts(slid)]
    item["held_then_slid"] = met.count(("handoff", True))
    item["slid_then_held"] = met.count(("handoff", False))
    item["shared_cuts"] = met.count(("shared", True)) + met.count(("shared", False))
    item["steps"] = order_steps(held, slid)
    del item["source"]
    return item


def seeds_of(source, pieces):
    return {hash(tuple(source[i:i + SEED]))
            for p in pieces for i in range(p[0], p[1] - SEED + 1)}


def collect(corpus, rare, chosen, used):
    """Keep each passage once. `used` starts with the exposed source."""
    kept, dropped = [], {"no_piece": 0, "unequal_amounts": 0, "same_passage": 0}
    for s, a, b in chosen:
        item = compare(corpus, rare, s, a, b)
        if not item["slid_pieces"]:
            dropped["no_piece"] += 1
            continue
        if item["held_words"] > RATIO * item["slid_words"]:
            dropped["unequal_amounts"] += 1
            continue
        seeds = seeds_of(item["source"], item["held_pieces"] + item["slid_pieces"])
        if len(seeds & used) >= SAME_TEXT:
            dropped["same_passage"] += 1
            continue
        used |= seeds
        kept.append(examine(corpus, item))
    return kept, dropped


def find_known(corpus):
    chosen = []
    for name in KNOWN:
        if name in corpus.index:
            chosen.append(corpus.index[name])
            continue
        rows = [r for r, family in enumerate(corpus.fams) if family == name]
        if not rows:
            return None
        chosen.append(max(rows, key=lambda r: (corpus.length(r), corpus.pins[r])))
    return chosen


# ---------------------------------------------------------------- output

def read_forms(path, corpus, needed, keep):
    """Compare paragraph lengths and keep written forms of the known records."""
    seen, bad, kept = dict.fromkeys(needed, 0), set(), {pin: {} for pin in keep}
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            pin, _, rest = line.partition("\t")
            if pin not in seen:
                continue
            parts = rest.rstrip("\r\n").split("\t")
            tokens = [t for t in parts[1:] if t]
            if not tokens:
                continue
            ends = corpus.ends[corpus.index[pin]]
            k = int(parts[0]) if parts[0].isdigit() else 0
            if not 1 <= k <= len(ends):
                bad.add(pin)
                continue
            if ends[k - 1] - (ends[k - 2] if k > 1 else 0) != len(tokens):
                bad.add(pin)
            seen[pin] += len(tokens)
            if pin in kept:
                kept[pin][k] = tokens
    bad.update(pin for pin, count in seen.items()
               if count != corpus.length(corpus.index[pin]))
    return kept, bad


def write_rows(path, header, rows, delimiter=","):
    with open(path, "x", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter=delimiter, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def piece_rows(corpus, number, item):
    s = item["s"]
    for role in ("held", "slid"):
        r, before = item[role], None
        for rank, p in enumerate(item[role + "_pieces"], 1):
            yield [number, corpus.pins[s], corpus.pins[r], role, rank,
                   corpus.label(s, p[0]), corpus.label(s, p[1] - 1),
                   corpus.label(r, p[2]), corpus.label(r, p[3] - 1),
                   p[1] - p[0], p[4],
                   "" if before is None else p[0] - before[1],
                   "" if before is None else p[2] - before[3]]
            before = p


def triple_row(corpus, number, item):
    s, held, slid = item["s"], item["held"], item["slid"]
    trial, steps = item["trials"][NEAR], item["steps"]
    row = [number, corpus.pins[s], corpus.pins[held], corpus.pins[slid],
           corpus.split[s], corpus.panel[s], corpus.panel[held], corpus.panel[slid],
           item["n"], item["held_words"], item["slid_words"],
           item["held_then_slid"], item["slid_then_held"], item["shared_cuts"]]
    if trial:
        row += [corpus.label(s, trial[0]), item["cut_class"],
                "start" if trial[1] else "end", round(trial[2], 6), int(trial[3])]
    else:
        row += [""] * 5
    row.append(len(steps))
    if steps:
        row += [corpus.label(s, steps[0][0] - 1), corpus.label(s, steps[0][1]),
                int(steps[0][2]), int(steps[0][3])]
    else:
        row += [""] * 4
    return row


def known_rows(corpus, item, forms, bad):
    """Every word of the known source, with its place in each later text."""
    s = item["s"]

    def form(r, p):
        pin = corpus.pins[r]
        if pin in bad:
            return ""
        paragraph, word = corpus.place(r, p)
        return forms[pin][paragraph][word - 1]

    maps = []
    for name in KNOWN[1:]:
        role = "held" if name in (corpus.pins[item["held"]],
                                  corpus.fams[item["held"]]) else "slid"
        places = {}
        for piece in item[role + "_pieces"]:
            for x, y, size in piece[5]:
                for k in range(size):
                    places.setdefault(x + k, []).append(y + k)
        maps.append((item[role], places))
    for p in range(item["n"]):
        paragraph, word = corpus.place(s, p)
        row = [p + 1, paragraph, word, form(s, p)]
        for r, places in maps:
            found = places.get(p, [])
            row.append("; ".join(corpus.label(r, q) for q in found))
            row.append("; ".join(form(r, q) for q in found))
        yield row


def known_summary(corpus, item):
    s, out = item["s"], {}
    for role in ("held", "slid"):
        r, pieces = item[role], item[role + "_pieces"]
        name = corpus.pins[r] if corpus.pins[r] in REPORTED else corpus.fams[r]
        low, high = REPORTED[name]
        spots = [corpus.place(r, y + k)[0]
                 for p in pieces for _, y, size in p[5] for k in range(size)]
        inside = sum(low <= k <= high for k in spots)
        out[name] = {
            "role": role, "pieces": len(pieces), "matched_words": len(spots),
            "share_in_reported_paragraphs":
                round(inside / len(spots), 4) if spots else None}
    trial = item["trials"][NEAR]
    out["held_then_slid"] = item["held_then_slid"]
    out["slid_then_held"] = item["slid_then_held"]
    out["shared_cuts"] = item["shared_cuts"]
    out["first_cut"] = trial and {
        "source_place": corpus.label(s, trial[0]), "hand_off": trial[3],
        "chance_of_hand_off": round(trial[2], 4)}
    out["order_steps"] = [
        {"after": corpus.label(s, u - 1), "resumes": corpus.label(s, v),
         "held_reversed": h, "slid_reversed": q} for u, v, h, q in item["steps"]]
    out["note"] = "Exposed. Described only and counted in neither test."
    return out


def digest(path):
    total = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            total.update(block)
    return total.hexdigest()


# ---------------------------------------------------------------- worked example

def self_check():
    """Invented sequences with answers worked out by hand."""
    def check(name, got, want):
        if got != want:
            stop("self-check failed (%s): %r, expected %r" % (name, got, want))

    source, other = list(range(100, 200)), list(range(900, 905))

    def find(later):
        return align(source, later, b"\x01" * len(source), b"\x01" * len(later))

    held = find(other + source[10:40] + source[60:80] + other)
    check("two pieces", [p[:5] for p in held],
          [(10, 40, 5, 35, 30), (60, 80, 35, 55, 20)])
    slid = find(other + source[40:60] + other)
    check("one piece", [p[:5] for p in slid], [(40, 60, 5, 25, 20)])
    turned = find(source[60:80] + source[10:40])
    check("reversed pieces", [p[:4] for p in turned],
          [(60, 80, 0, 20), (10, 40, 20, 50)])
    changed = find(source[10:25] + [999] + source[26:45])
    check("one changed word", [p[:5] for p in changed], [(10, 45, 0, 35, 34)])
    classes = bytearray(101)
    classes[0] = classes[100] = 3
    check("hand-off", side_trial(100, classes, held, slid, 1), (40, True, 0.4, True))
    check("shared cut", side_trial(100, classes, held, held[:1], 1)[3], False)
    check("source order", order_steps(held, held), [(40, 60, False, False)])
    check("reversal", order_steps(held, turned), [(40, 60, False, True)])
    check("unequal trials", distribution([0.5, 0.5]), [0.25, 0.5, 0.25])
    check("exact table", fisher_upper(3, 0, 0, 5), 1 / 56)
    check("spelling", fold("أَهْل"), "اهل")


# ---------------------------------------------------------------- main

def main():
    if len(sys.argv) != 3:
        stop("usage: python3 -B three.py RAW OUT")
    raw, out = Path(sys.argv[1]), Path(sys.argv[2])
    self_check()
    for name in INPUTS:
        if not (raw / name).is_file():
            stop("missing input: " + name)
    for name in OUTPUTS:
        if (out / name).exists():
            stop("output already exists: " + name)
    out.mkdir(parents=True, exist_ok=True)

    corpus = Corpus(raw)
    rare, groups = rare_seeds(corpus)
    counts = shared_pairs(corpus, groups)
    del groups

    used, known, rows = set(), None, find_known(corpus)
    if rows:
        known = compare(corpus, rare, *rows)
        used = seeds_of(known["source"], [(0, known["n"])])
        known = examine(corpus, known)
    usable = bool(known and known["held_pieces"] and known["slid_pieces"])

    chosen = choose_triples(corpus, counts)
    triples, dropped = collect(corpus, rare, chosen, used)

    tests = {near: side_result([t["trials"][near] for t in triples if t["trials"][near]])
             for near in (0, 1, 2)}
    order = order_result([t["steps"][0] for t in triples if t["steps"]])
    side = tests[NEAR]

    every = ([known] if known else []) + triples
    needed = {corpus.pins[t[role]] for t in every for role in ("s", "held", "slid")}
    keep = {corpus.pins[known[role]] for role in ("s", "held", "slid")} if known else set()
    forms, bad = read_forms(raw / "forms.tsv", corpus, needed, keep)

    report = {
        "answer": overall(usable, side["result"], order["result"]),
        "usable": usable,
        "which_side": side,
        "which_order": order,
        "known_triple": known_summary(corpus, known) if known else None,
        "counts": {
            "records": len(corpus.pins), "words": len(corpus.ids),
            "pairs_with_shared_wording": len(counts),
            "sources_with_two_later_texts": len(chosen),
            "dropped": dropped, "triples_kept": len(triples),
            "triples_with_a_side_trial": side["trials"],
            "triples_with_an_order_trial": order["trials"]},
        "described_only": {
            "cuts_within_0_words": tests[0], "cuts_within_2_words": tests[2]},
        "input_checks": {
            "word_counts_unlike_records_csv": corpus.count_differs,
            "families_unlike_records_csv": corpus.family_differs,
            "reported_records": len(needed),
            "reported_records_unlike_forms_tsv": sorted(bad)},
        "settings": {
            "seed_words": SEED, "max_families": MAX_FAMILIES, "max_places": MAX_PLACES,
            "min_shared_seeds": MIN_SHARED, "join_words": JOIN, "min_piece": MIN_PIECE,
            "max_ratio": RATIO, "max_later_texts": MAX_QUOTERS,
            "same_passage_seeds": SAME_TEXT, "near_words": NEAR, "part_words": BIN,
            "likely_break_share": TOP, "min_trials": MIN_TRIALS,
            "min_reversed": MIN_REVERSED, "alpha_each": ALPHA},
        "inputs_sha256": {name: digest(raw / name) for name in INPUTS},
        "python": sys.version.split()[0]}

    write_rows(out / "triples.csv", [
        "triple", "source", "held", "slid", "split", "source_panel", "held_panel",
        "slid_panel", "source_words", "held_matched", "slid_matched",
        "held_then_slid", "slid_then_held", "shared_cuts", "trial_cut_before",
        "trial_cut_class", "trial_edge", "chance_of_hand_off", "hand_off",
        "order_steps", "step_after", "step_resumes", "held_reversed",
        "slid_reversed"],
        (triple_row(corpus, k, t) for k, t in enumerate(triples, 1)))
    numbered = ([(0, known)] if known else []) + list(enumerate(triples, 1))
    write_rows(out / "pieces.csv", [
        "triple", "source", "later", "role", "rank_in_later", "source_first",
        "source_last", "later_first", "later_last", "source_words",
        "matched_words", "source_gap_before", "later_gap_before"],
        (row for k, t in numbered for row in piece_rows(corpus, k, t)))
    write_rows(out / "known.tsv", [
        "source_word", "paragraph", "word", "written_form",
        KNOWN[1] + "_place", KNOWN[1] + "_form",
        KNOWN[2] + "_place", KNOWN[2] + "_form"],
        known_rows(corpus, known, forms, bad) if known else (), delimiter="\t")
    with open(out / "third.json", "x", encoding="utf-8") as handle:
        json.dump(report, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    print("%s: %d triples, %d side trials, %d order trials" % (
        report["answer"], len(triples), side["trials"], order["trials"]))


if __name__ == "__main__":
    main()
