#!/usr/bin/env python3
"""weave.py: when one text explains another phrase by phrase, where does it resume?

    python3 -B weave.py RAW OUT

A is the text being explained. H is the text that holds A's phrases with other
words, B, between them. An opening is four phrases of A, in order, inside H.
The step after the opening is withheld from the search and then tested against
other phrases put after the same opening. See weave.md.

The program joins no texts together for reading. Every passage it writes out is
continuous published wording. Python 3.9, standard library only.
"""

import csv
import hashlib
import json
import math
import sys
import time
import unicodedata
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from pathlib import Path

SALT = "weave/1"
UNK = -1              # a word whose number is missing from forms-index.tsv
SEED = 4              # words in a shared run that suggests a pair of records
SEED_MAX = 12         # a run found more often than this is treated as common
SEED_MIN = 4          # shared runs needed, all inside the opening
OPEN = 4              # phrases of A in an opening
MIN_NOTE = 3          # fewer added words than this is a variant, not a note
MAX_NOTE = 300        # how far ahead in H the next phrase is looked for
MAX_PHRASE = 120      # a longer unbroken match is copying, not a phrase
COPY_SHARE = 0.70     # above this share of A's words, H is a version of A
SHARED = 0.50         # share of the opening's wording also found in a third family
FORMULA = 20          # three words occurring more often than this are a formula
CONTROLS = 9          # comparison phrases of each kind
MIN_CONTROLS = 3
LATER_FROM = 20       # comparison phrases of A begin at least this much later
LATER_SPAN = 1000
OTHER_SPAN = 400
RESERVED = "4"        # H families in this split are counted and left untested
MIN_UNITS = 6         # with fewer, a two-sided sign test cannot reach 5%
ALPHA = 0.05
PLANTS = 60
MIN_PLANTS = 30
PLANT_PASS = 0.80
PLANT_FALSE = 0.05
SHOW = 40             # passages written out for readers
SHOW_MORE = 4         # phrases shown after the opening
FULL = 200            # longest chain followed

BITS = 26
SHIFT = 64 - BITS
POS = 26
POS_MASK = (1 << POS) - 1
M64 = (1 << 64) - 1
M0, M1, M2, M3 = (0x9E3779B97F4A7C15, 0xC2B2AE3D27D4EB4F,
                  0x165667B19E3779F9, 0xD6E8FEB86659FD93)

# Rough word lists, compared after fold(). They are used only for the two
# questions about where A pauses.
JOINING = "و ف ثم پس بل بلکه اما که"
NEEDS_MORE = {
    "ar": "من في على إلى عن لم لن قد أن لو بين عند يا أيها كل غير مع حتى "
          "الذي التي قال قل يقول قالت قالوا تقول",
    "fa": "از در به بر با هر که اگر چون",
}


def digest(*parts):
    text = "|".join([SALT] + [str(p) for p in parts])
    return int.from_bytes(hashlib.blake2b(text.encode("utf-8"), digest_size=8).digest(), "big")


LETTERS = str.maketrans({"ی": "ي", "ى": "ي", "ک": "ك", "ة": "ه", "ٱ": "ا", "ـ": None})


def fold(word):
    """Drop marks and unite letter variants, for the word lists only."""
    word = unicodedata.normalize("NFD", word)
    word = "".join(c for c in word if unicodedata.category(c) not in ("Mn", "Cf"))
    return word.translate(LETTERS)


# --------------------------------------------------------------------------- #
# Following A through H. T is one list of word numbers holding every record.
# --------------------------------------------------------------------------- #
def first_hit(T, c, end, lo, hi):
    """Earliest place in T[lo:hi] where A's words c, c+1, c+2 stand together.

    A may also resume one word later (c+1, c+2, c+3), since a joining word is
    easily dropped or changed. Returns (place, words skipped) or None.
    The caller keeps hi at least two words short of the end of H.
    """
    best = None
    for skip in (0, 1):
        p = c + skip
        if p + 3 > end:
            continue
        a, b, d = T[p], T[p + 1], T[p + 2]
        if a == UNK or b == UNK or d == UNK:
            continue
        i = lo
        stop = best[0] if best else hi
        while True:
            try:
                i = T.index(a, i, stop)
            except ValueError:
                break
            if T[i + 1] == b and T[i + 2] == d:
                best = (i, skip)
                break
            i += 1
    return best


def phrase(T, s, h, s1, h1):
    """Read A from s and H from h while they agree, passing over small variants.

    Returns (end in A, end in H, words matched), or None if the match is too long.
    """
    n = 0
    while True:
        while s < s1 and h < h1 and T[s] == T[h] and T[s] != UNK:
            s += 1
            h += 1
            n += 1
            if n > MAX_PHRASE:
                return None
        near = first_hit(T, s, s1, h, min(h + MIN_NOTE, h1 - 2))
        if near is None:
            return s, h, n
        h = near[0]
        s += near[1]


def trace(T, s, h, s1, h1, limit):
    """Phrases of A found in H, each resuming where the last one stopped.

    Each is (start in A, start in H, end in A, end in H, words matched).
    """
    found = []
    while True:
        end = phrase(T, s, h, s1, h1)
        if end is None:
            return found
        found.append((s, h, end[0], end[1], end[2]))
        if len(found) == limit:
            return found
        step = first_hit(T, end[0], s1, end[1] + MIN_NOTE, min(end[1] + MAX_NOTE, h1 - 2))
        if step is None:
            return found
        s = end[0] + step[1]
        h = step[0]


def opening(T, s0, s1, h0, h1, seeds):
    """The first opening in the order of H. seeds is a sorted list of (h, s).

    Nothing after the fourth phrase takes part in the choice.
    """
    done = {}
    for h, s in seeds:
        line = s - h
        if h < done.get(line, -1) or T[s:s + SEED] != T[h:h + SEED]:
            continue
        x, y = s, h
        while x < s1 and y < h1 and T[x] == T[y] and T[x] != UNK:
            x += 1
            y += 1
        done[line] = y
        while s > s0 and h > h0 and T[s - 1] == T[h - 1] and T[s - 1] != UNK:
            s -= 1
            h -= 1
        parts = trace(T, s, h, s1, h1, OPEN)
        if len(parts) < OPEN:
            continue
        inside = 0
        for q, p in seeds:
            if any(a <= p and p + SEED <= c and b <= q and q + SEED <= e
                   for a, b, c, e, _ in parts):
                inside += 1
        if inside >= SEED_MIN:
            return parts
    return None


def outcome(true, other):
    """1 if A's next phrase comes first, 0 if the comparison phrase does, else 0.5."""
    if true is None and other is None:
        return 0.5
    if other is None:
        return 1.0
    if true is None:
        return 0.0
    if true[0] == other[0]:
        return 0.5
    return 1.0 if true[0] < other[0] else 0.0


def sign_test(values):
    up = sum(1 for v in values if v > 1e-9)
    down = sum(1 for v in values if v < -1e-9)
    n = up + down
    p = None
    if n:
        p = min(1.0, 2 * sum(math.comb(n, i) for i in range(max(up, down), n + 1)) / 2 ** n)
    return {"for": up, "against": down, "tied": len(values) - n, "p": p}


# --------------------------------------------------------------------------- #
# The records
# --------------------------------------------------------------------------- #
class Record:
    __slots__ = ("pin", "fam", "panel", "lang", "split", "s0", "s1", "ends")

    def place(self, position):
        """Paragraph and word, both counted from 1."""
        local = position - self.s0
        p = bisect_right(self.ends, local)
        return p + 1, local - (self.ends[p - 1] if p else 0) + 1


class Corpus:
    def __init__(self, raw):
        self.notes = Counter()
        self.words = {}
        with open(raw / "forms-index.tsv", encoding="utf-8") as f:
            for line in f:
                cells = line.rstrip("\r\n").split("\t")
                if len(cells) >= 3:
                    self.words[int(cells[0])] = cells[2]
        with open(raw / "records.csv", encoding="utf-8-sig", newline="") as f:
            meta = {row["pin"]: row for row in csv.DictReader(f)}
        self.T = []
        self.recs = []
        self._read_records(raw / "records.tsv", meta)
        if len(self.T) >= 1 << POS:
            raise SystemExit("more words than this script allows for")
        self.starts = [r.s0 for r in self.recs]
        self.freq = Counter(self.T)
        self.notes["unknown_words"] = self.freq.pop(UNK, 0)
        self.log = {i: math.log2(n) for i, n in self.freq.items()}
        self.folded = Counter()
        for i, n in self.freq.items():
            self.folded[fold(self.words[i])] += n
        self.join_list = {fold(w) for w in JOINING.split()}
        self.more_list = {k: {fold(w) for w in v.split()} for k, v in NEEDS_MORE.items()}
        self.pools = defaultdict(list)
        for i, r in enumerate(self.recs):
            self.pools[(r.panel, r.lang)].append(i)
        for pool in self.pools.values():
            pool.sort(key=lambda i: (digest("pool", self.recs[i].pin), i))
        self.count3 = self._count3()

    def _read_records(self, path, meta):
        number = {str(i): i for i in self.words}
        with open(path, encoding="utf-8") as f:
            for line in f:
                t = line.split()
                if not t:
                    continue
                try:
                    n = int(t[4])
                    ends = [int(x) for x in t[5:5 + n]]
                    total = int(t[5 + n])
                except (ValueError, IndexError):
                    self.notes["malformed_dropped"] += 1
                    continue
                ids = t[6 + n:]
                if not total or len(ids) != total or not ends or ends[-1] != total:
                    self.notes["malformed_dropped"] += 1
                    continue
                row = meta.get(t[0])
                if row is None or row["family"] != t[1]:
                    self.notes["not_matched_in_csv_dropped"] += 1
                    continue
                if row["lang"] != t[2] or row["split"] != t[3]:
                    self.notes["language_or_split_differs_kept"] += 1
                if row["words"] != str(total):
                    self.notes["word_count_differs_kept"] += 1
                r = Record()
                r.pin, r.fam, r.lang, r.split = t[:4]
                r.panel = row["panel"]
                r.ends = ends
                r.s0 = len(self.T)
                self.T.extend([number.get(x, UNK) for x in ids])
                r.s1 = len(self.T)
                self.recs.append(r)

    def keys(self, r):
        """(position, key) for each run of four known words in a record."""
        part = self.T[r.s0:r.s1]
        i = r.s0
        for a, b, c, d in zip(part, part[1:], part[2:], part[3:]):
            if a >= 0 and b >= 0 and c >= 0 and d >= 0:
                yield i, (a * M0 + b * M1 + c * M2 + d * M3) & M64
            i += 1

    def _count3(self):
        """Counts of three-word runs. Collisions can only raise a count."""
        cells = bytearray(1 << BITS)
        for r in self.recs:
            part = self.T[r.s0:r.s1]
            for a, b, c in zip(part, part[1:], part[2:]):
                if a >= 0 and b >= 0 and c >= 0:
                    j = ((a * M0 + b * M1 + c * M2) & M64) >> SHIFT
                    if cells[j] < 255:
                        cells[j] += 1
        return cells

    def usable(self, c, end):
        """Four known words from c, neither three-word run in them a formula."""
        if c + 4 > end:
            return False
        w, x, y, z = self.T[c:c + 4]
        if w == UNK or x == UNK or y == UNK or z == UNK:
            return False
        return (self.count3[((w * M0 + x * M1 + y * M2) & M64) >> SHIFT] <= FORMULA
                and self.count3[((x * M0 + y * M1 + z * M2) & M64) >> SHIFT] <= FORMULA)

    def weight(self, c):
        return sum(self.log[w] for w in self.T[c:c + 4])

    def nearest(self, lo, end, span, target, n):
        """The n usable places whose words are closest in frequency to the target."""
        found = []
        for c in range(lo, min(lo + span, end - 3)):
            if self.usable(c, end):
                found.append((round(abs(self.weight(c) - target), 2), c))
        found.sort()
        return [c for _, c in found[:n]]

    def split_join(self, word):
        """(begins with a joining word, the rest). A rough test for attached و and ف."""
        w = fold(self.words[word])
        if w in self.join_list:
            return True, w
        if len(w) >= 4 and w[0] in "وف":
            rest = self.folded.get(w[1:], 0)
            if rest >= 20 and rest >= self.folded[w]:
                return True, w[1:]
        return False, w

    def joins(self, word):
        return word != UNK and self.split_join(word)[0]

    def needs_more(self, word, lang):
        if word == UNK:
            return False
        return self.split_join(word)[1] in self.more_list["fa" if lang == "fa" else "ar"]


# --------------------------------------------------------------------------- #
# Finding pairs of records
# --------------------------------------------------------------------------- #
def shared_runs(C):
    """Sorted (key, position) for four-word runs found 2 to SEED_MAX times."""
    count4 = bytearray(1 << BITS)
    for r in C.recs:
        for _, k in C.keys(r):
            j = k >> SHIFT
            if count4[j] < 255:
                count4[j] += 1
    kept = []
    for r in C.recs:
        for i, k in C.keys(r):
            if 2 <= count4[k >> SHIFT] <= SEED_MAX:
                kept.append((k << POS) | i)
    kept.sort()
    return kept, count4


def links(C, kept):
    """(record pair, position, position) for each run shared by two families."""
    size = len(C.recs)

    def emit(group):
        where = [bisect_right(C.starts, i) - 1 for i in group]
        for x in range(len(group)):
            for y in range(x + 1, len(group)):
                if C.recs[where[x]].fam != C.recs[where[y]].fam:
                    yield where[x] * size + where[y], group[x], group[y]

    group = []
    last = None
    for item in kept:
        k = item >> POS
        if k != last:
            if len(group) > 1:
                yield from emit(group)
            group = []
            last = k
        group.append(item & POS_MASK)
    if len(group) > 1:
        yield from emit(group)


def find_chains(C, kept):
    count = {}
    for pair, _, _ in links(C, kept):
        count[pair] = count.get(pair, 0) + 1
    seeds = {pair: [] for pair, n in count.items() if n >= SEED_MIN}
    C.notes["record_pairs_sharing_a_run"] = len(count)
    C.notes["record_pairs_searched"] = len(seeds)
    count = None
    for pair, i, j in links(C, kept):
        if pair in seeds:
            seeds[pair].append((i, j))
    chains = []
    size = len(C.recs)
    for pair in sorted(seeds):
        one, two = divmod(pair, size)
        spots = seeds[pair]
        for a, h, runs in ((one, two, sorted((j, i) for i, j in spots)),
                           (two, one, sorted(spots))):
            A, H = C.recs[a], C.recs[h]
            parts = opening(C.T, A.s0, A.s1, H.s0, H.s1, runs)
            if parts:
                chains.append({"a": a, "h": h, "open": parts})
    chains.sort(key=lambda ch: (C.recs[ch["h"]].pin, C.recs[ch["a"]].pin))
    for n, ch in enumerate(chains, 1):
        ch["id"] = "W%05d" % n
    return chains


def classify(C, chains):
    """Version of A, wording shared with a third family, or neither. Openings only."""
    want = {}
    for ch in chains:
        runs = set()
        for a, _, e, _, _ in ch["open"]:
            for i in range(a, e - 2):
                run = tuple(C.T[i:i + 3])
                if UNK not in run:
                    runs.add(run)
                    want[run] = set()
        ch["runs"] = runs
    for r in C.recs:
        part = C.T[r.s0:r.s1]
        for run in zip(part, part[1:], part[2:]):
            if run in want:
                want[run].add(r.fam)
    for ch in chains:
        own = {C.recs[ch["a"]].fam, C.recs[ch["h"]].fam}
        runs = ch.pop("runs")
        ch["third"] = sum(1 for x in runs if want[x] - own) / len(runs) if runs else 1.0
        first, last = ch["open"][0], ch["open"][-1]
        ch["share"] = sum(p[4] for p in ch["open"]) / (last[3] - first[1])
        if ch["share"] > COPY_SHARE:
            ch["class"] = "version"
        elif ch["third"] >= SHARED:
            ch["class"] = "third_source"
        else:
            ch["class"] = "own"


# --------------------------------------------------------------------------- #
# The withheld step
# --------------------------------------------------------------------------- #
def judge(C, ch):
    A, H = C.recs[ch["a"]], C.recs[ch["h"]]
    first, last = ch["open"][0], ch["open"][-1]
    e, h = last[2], last[3]
    lo, hi = h + MIN_NOTE, min(h + MAX_NOTE, H.s1 - 2)
    ch["full"] = trace(C.T, first[0], first[1], A.s1, H.s1, FULL)
    if e + 4 > A.s1 or lo >= hi:
        ch["state"] = "no_room"
        return
    if not C.usable(e, A.s1):
        ch["state"] = "formula_or_unknown_word"
        return
    target = C.weight(e)
    later = C.nearest(e + LATER_FROM, A.s1, LATER_SPAN, target, CONTROLS)
    if len(later) < MIN_CONTROLS:
        ch["state"] = "too_little_left_in_A"
        return
    ch["state"] = "tested"
    true = first_hit(C.T, e, A.s1, lo, hi)
    ch["hit"] = true
    ch["later"] = [outcome(true, first_hit(C.T, c, A.s1, lo, hi)) for c in later]
    ch["other"] = []
    pool = C.pools[(A.panel, A.lang)]
    start = digest("other", A.pin, H.pin) % len(pool)
    for step in range(min(len(pool), 200)):
        r = C.recs[pool[(start + step) % len(pool)]]
        if r.fam in (A.fam, H.fam):
            continue
        for c in C.nearest(r.s0, r.s1, OTHER_SPAN, target, 1):
            ch["other"].append(outcome(true, first_hit(C.T, c, r.s1, lo, hi)))
        if len(ch["other"]) == CONTROLS:
            break


def pauses(C, ch):
    """Where A stops, from the fourth phrase on, against places inside its phrases.

    Returns two differences in rate, or None if the chain does not continue.
    """
    lang = C.recs[ch["a"]].lang
    T, full = C.T, ch["full"]
    at, inside = [], []
    for i in range(OPEN - 1, len(full) - 1):
        a, _, e, _, _ = full[i]
        at.append((C.joins(T[e]), C.needs_more(T[e - 1], lang)))
        for p in range(a + 1, e):
            inside.append((C.joins(T[p]), C.needs_more(T[p - 1], lang)))
    if not at or not inside:
        return None
    return tuple(sum(x[k] for x in at) / len(at) - sum(x[k] for x in inside) / len(inside)
                 for k in (0, 1))


def units(C, chains):
    """Group chains connected through any family, so each group counts once."""
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for ch in chains:
        parent[find(C.recs[ch["a"]].fam)] = find(C.recs[ch["h"]].fam)
    groups = defaultdict(list)
    for ch in chains:
        groups[find(C.recs[ch["a"]].fam)].append(ch)
    return sorted(groups.values(), key=lambda g: g[0]["id"])


def mean(values):
    return sum(values) / len(values)


def table(C, chains):
    tested = [ch for ch in chains if ch["state"] == "tested"]
    groups = units(C, tested)
    compared = [[ch for ch in g if ch["other"]] for g in groups]
    return {
        "openings": len(chains),
        "states": dict(Counter(ch["state"] for ch in chains)),
        "tested": len(tested),
        "next_phrase_found": sum(1 for ch in tested if ch["hit"]),
        "resumed_at_the_very_next_word": sum(1 for ch in tested if ch["hit"] and ch["hit"][1] == 0),
        "independent_groups": len(groups),
        "against_later_phrases_of_A": sign_test(
            [mean([mean(ch["later"]) for ch in g]) - 0.5 for g in groups]),
        "against_phrases_of_other_sources": sign_test(
            [mean([mean(ch["other"]) for ch in g]) - 0.5 for g in compared if g]),
    }


def pause_table(C, chains):
    rows = []
    for g in units(C, chains):
        got = [d for d in (pauses(C, ch) for ch in g) if d is not None]
        if got:
            rows.append((mean([d[0] for d in got]), mean([d[1] for d in got])))
    return {
        "independent_groups": len(rows),
        "next_phrase_begins_with_a_joining_word": sign_test([r[0] for r in rows]),
        "phrase_stops_on_a_word_that_needs_more": sign_test([r[1] for r in rows]),
    }


def two_sources(C, chains):
    """H whose added words are themselves another extant record, read in order."""
    by_h = defaultdict(list)
    for ch in chains:
        by_h[ch["h"]].append(ch)
    found = []
    for h in sorted(by_h):
        begins = {ch["id"]: [s[1] for s in ch["full"]] for ch in by_h[h]}
        for x in by_h[h]:
            for y in by_h[h]:
                if x["id"] >= y["id"] or C.recs[x["a"]].fam == C.recs[y["a"]].fam:
                    continue
                if x["full"][-1][1] < y["full"][0][1] or y["full"][-1][1] < x["full"][0][1]:
                    continue
                turns = 0
                for p, q in zip(x["full"], x["full"][1:]):
                    k = bisect_left(begins[y["id"]], p[3])
                    if k < len(y["full"]) and y["full"][k][3] <= q[1]:
                        turns += 1
                if turns >= OPEN - 1:
                    found.append({"H": C.recs[h].pin, "first": C.recs[x["a"]].pin,
                                  "second": C.recs[y["a"]].pin, "turns": turns,
                                  "chains": [x["id"], y["id"]]})
    return found


# --------------------------------------------------------------------------- #
# Can the search find a woven text? Made from known records, never shown.
# --------------------------------------------------------------------------- #
def planted(C, count4):
    firsts, seconds = [], defaultdict(list)
    for i, r in enumerate(C.recs):
        if r.lang in ("ar", "fa"):
            if r.s1 - r.s0 >= 200:
                firsts.append(i)
            if r.s1 - r.s0 >= 800:
                seconds[r.lang].append(i)
    firsts.sort(key=lambda i: (digest("plant A", C.recs[i].pin), i))
    for pool in seconds.values():
        pool.sort(key=lambda i: (digest("plant B", C.recs[i].pin), i))
    result = Counter(made=0, opening_found=0, next_step_found=0, reversed_opening_found=0)
    for n, i in enumerate(firsts[:PLANTS]):
        A = C.recs[i]
        pool = seconds[A.lang]
        B = None
        for step in range(len(pool)):
            r = C.recs[pool[(n + step) % len(pool)]]
            if r.fam != A.fam:
                B = r
                break
        if B is None:
            continue
        text = C.T[A.s0:min(A.s1, A.s0 + 2000)]
        at = digest("start", A.pin) % (len(text) - 120)
        phrases, notes, b = [], [], B.s0
        for k in range(8):
            size = 4 + digest("phrase", A.pin, k) % 9
            phrases.append(text[at:at + size])
            at += size
        for k in range(9):
            size = 5 + digest("note", A.pin, k) % 76
            notes.append(C.T[b:b + size])
            b += size
        result["made"] += 1
        for backwards in (False, True):
            woven = list(notes[0])
            for p, note in zip(phrases[::-1] if backwards else phrases, notes[1:]):
                woven += p + note
            T = text + woven
            s1, h1 = len(text), len(T)
            spots = defaultdict(list)
            for s in range(s1 - SEED + 1):
                w = T[s:s + SEED]
                if UNK in w:
                    continue
                k = (w[0] * M0 + w[1] * M1 + w[2] * M2 + w[3] * M3) & M64
                if count4[k >> SHIFT] < SEED_MAX:
                    spots[tuple(w)].append(s)
            seeds = sorted((h, s) for h in range(s1, h1 - SEED + 1)
                           for s in spots.get(tuple(T[h:h + SEED]), ()))
            parts = opening(T, 0, s1, s1, h1, seeds)
            if not parts:
                continue
            if backwards:
                result["reversed_opening_found"] += 1
                continue
            result["opening_found"] += 1
            e, h = parts[-1][2], parts[-1][3]
            if first_hit(T, e, s1, h + MIN_NOTE, min(h + MAX_NOTE, h1 - 2)):
                result["next_step_found"] += 1
    return dict(result)


# --------------------------------------------------------------------------- #
# Written passages
# --------------------------------------------------------------------------- #
def written(raw, C, wanted):
    """Original written words for the wanted records, checked by paragraph length."""
    pins = {C.recs[i].pin for i in wanted}
    paragraphs = defaultdict(dict)
    with open(raw / "forms.tsv", encoding="utf-8") as f:
        for line in f:
            pin, _, rest = line.rstrip("\r\n").partition("\t")
            if pin in pins and rest:
                number, _, words = rest.partition("\t")
                paragraphs[pin][int(number)] = [w for w in words.split("\t") if w]
    flat = {}
    for i in wanted:
        r = C.recs[i]
        words, before, good = [], 0, True
        for number, end in enumerate(r.ends, 1):
            row = paragraphs[r.pin].get(number, [])
            if len(row) != end - before:
                good = False
                break
            words += row
            before = end
        if good:
            flat[i] = words
    return flat


def passage(C, flat, i, lo, hi):
    r = C.recs[i]
    breaks = {r.s0 + e for e in r.ends}
    out = []
    for p in range(lo, min(hi, r.s1)):
        if p > lo and p in breaks:
            out.append("¶")
        out.append(flat[i][p - r.s0])
    return " ".join(out)


def reading_rows(C, flat, ch):
    """Rows for the opening and, separately, for what follows it. H is never altered."""
    a, h, full = ch["a"], ch["h"], ch["full"]
    H, A = C.recs[h], C.recs[a]

    def row(step, voice, i, lo, hi):
        r = C.recs[i]
        para, word = r.place(lo)
        return (ch["id"], step, voice, r.pin, para, word, passage(C, flat, i, lo, hi))

    first, after = [], []
    last = min(len(full), OPEN + SHOW_MORE)
    for k in range(last):
        if k:
            (first if k < OPEN else after).append(row(k, "B", h, full[k - 1][3], full[k][1]))
        (first if k < OPEN else after).append(row(k + 1, "A", h, full[k][1], full[k][3]))
    if last == OPEN and full[-1][3] < H.s1:
        after.append(row(OPEN, "not traced", h, full[-1][3], full[-1][3] + 60))
    e = ch["open"][-1][2]
    if e < A.s1:
        after.append(row(OPEN + 1, "next words of A itself", a, e, e + 12))
    return first, after


def save(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write("\t".join(header) + "\n")
        for r in rows:
            f.write("\t".join(str(x) for x in r) + "\n")


def self_check():
    """An artificial case worked out by hand, with numbers in place of words."""
    A = list(range(1, 25))
    H = ([101, 102] + A[0:5] + [103, 104, 105, 106, 107] + A[5:9] + [108, 109, 110]
         + A[9:13] + [111, 112, 113, 114, 115] + A[13:17] + [116, 117, 118, 119]
         + A[17:21] + [120, 121, 122])
    T = A + H
    want = [(0, 26, 5, 31, 5), (5, 36, 9, 40, 4), (9, 43, 13, 47, 4), (13, 52, 17, 56, 4)]
    seeds = [(26, 0), (27, 1), (36, 5), (43, 9), (52, 13)]
    assert len(T) == 67
    assert opening(T, 0, 24, 24, 67, seeds) == want
    assert opening(T, 0, 24, 24, 67, seeds[:3]) is None
    assert first_hit(T, 17, 24, 59, 65) == (60, 0)
    assert first_hit(T, 16, 24, 59, 65) == (60, 1)
    assert first_hit(T, 20, 24, 59, 65) is None
    assert outcome((60, 0), None) == 1.0 and outcome(None, (60, 0)) == 0.0
    assert sign_test([1] * 6)["p"] == 0.03125
    assert fold("أَنْ") == "ان" and fold("کی") == "كي"


def main(argv):
    if len(argv) != 3:
        raise SystemExit("usage: python3 -B weave.py RAW OUT")
    self_check()
    raw, out = Path(argv[1]), Path(argv[2])
    for name in ("records.csv", "records.tsv", "forms-index.tsv", "forms.tsv"):
        if not (raw / name).is_file():
            raise SystemExit("missing input: %s" % name)
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        raise SystemExit("OUT must be new or empty")
    out.mkdir(parents=True, exist_ok=True)

    C = Corpus(raw)
    kept, count4 = shared_runs(C)
    plants = planted(C, count4)
    del count4
    every = find_chains(C, kept)
    del kept
    chains = [ch for ch in every if C.recs[ch["h"]].split != RESERVED]
    classify(C, chains)
    for ch in chains:
        judge(C, ch)

    kinds = {k: [ch for ch in chains if ch["class"] == k]
             for k in ("own", "third_source", "version")}
    tables = {k: table(C, v) for k, v in kinds.items()}
    own = kinds["own"]
    pause = pause_table(C, own)
    by_cell = defaultdict(list)
    for ch in own:
        A, H = C.recs[ch["a"]], C.recs[ch["h"]]
        by_cell["A %s %s, H %s %s" % (A.panel, A.lang, H.panel, H.lang)].append(ch)

    made = plants["made"]
    search_works = (made >= MIN_PLANTS and plants["next_step_found"] >= PLANT_PASS * made
                    and plants["reversed_opening_found"] <= PLANT_FALSE * made)

    def passes(test, sign):
        n = test["for"] + test["against"]
        lead = (test["for"] - test["against"]) * sign
        return n >= MIN_UNITS and lead > 0 and test["p"] <= ALPHA

    main_test = tables["own"]["against_later_phrases_of_A"]
    enough = main_test["for"] + main_test["against"] >= MIN_UNITS
    resumes = passes(main_test, 1)
    joining = resumes and passes(pause["next_phrase_begins_with_a_joining_word"], 1)
    whole = joining and passes(pause["phrase_stops_on_a_word_that_needs_more"], -1)
    if not search_works:
        finding = "the search did not pass its check on known cases, so nothing can be concluded"
    elif not enough:
        finding = "too few independent pairs to test"
    elif not resumes:
        finding = "returning to the next phrase of A is not supported"
    elif not joining:
        finding = "H returns to the next phrase of A; where A pauses is not settled"
    elif not whole:
        finding = "H returns to the next phrase of A, pausing before joining words"
    else:
        finding = ("H returns to the next phrase of A, pausing before joining words and "
                   "not after words that need more")

    unit_of = {}
    for k, v in kinds.items():
        for n, g in enumerate(units(C, v), 1):
            for ch in g:
                unit_of[ch["id"]] = "%s-%d" % (k, n)
    chosen = []
    for k in ("own", "third_source"):
        for g in units(C, kinds[k]):
            # Prefer a chain that could be tested, whatever its score was.
            chosen.append(min(g, key=lambda ch: (ch["state"] != "tested",
                                                 digest("show", ch["id"]), ch["id"])))
    chosen = chosen[:SHOW]
    flat = written(raw, C, sorted({ch["a"] for ch in chosen} | {ch["h"] for ch in chosen}))
    first, after, unread = [], [], 0
    for ch in chosen:
        if ch["a"] in flat and ch["h"] in flat:
            x, y = reading_rows(C, flat, ch)
            first += x
            after += y
        else:
            unread += 1

    header = ("chain", "step", "voice", "pin", "paragraph", "word", "written")
    save(out / "openings.tsv", header, first)
    save(out / "continuations.tsv", header, after)
    rows = []
    for ch in chains:
        A, H = C.recs[ch["a"]], C.recs[ch["h"]]
        spots = " ".join("%d.%d>%d.%d+%d" % (A.place(p[0]) + H.place(p[1]) + (p[4],))
                         for p in ch["open"])
        tested = ch["state"] == "tested"
        rows.append((ch["id"], ch["class"], unit_of[ch["id"]], A.pin, A.panel, A.lang,
                     H.pin, H.panel, H.lang, "%.3f" % ch["share"], "%.3f" % ch["third"],
                     len(ch["full"]), ch["state"],
                     (ch["hit"][1] if ch["hit"] else "not found") if tested else "-",
                     "%.3f" % mean(ch["later"]) if tested else "-",
                     "%.3f" % mean(ch["other"]) if tested and ch["other"] else "-", spots))
    save(out / "chains.tsv",
         ("chain", "class", "group", "a_pin", "a_panel", "a_lang", "h_pin", "h_panel", "h_lang",
          "share_of_A", "share_in_third_family", "phrases_followed", "state", "words_skipped",
          "score_later", "score_other", "opening_A>H+words"), rows)

    report = {
        "finding": finding,
        "new_text_woven": False,
        "gates": {"search_works": search_works, "enough_independent_pairs": enough,
                  "resumes": resumes, "pauses_before_joining_words": joining,
                  "does_not_stop_on_words_that_need_more": whole},
        "planted_cases": plants,
        "tables": tables,
        "pauses_in_own_class": pause,
        "own_class_by_author_and_language": {k: table(C, v) for k, v in sorted(by_cell.items())},
        "H_made_from_two_extant_records": two_sources(C, own + kinds["third_source"]),
        "reserved_openings_not_examined": len(every) - len(chains),
        "passages_written_out": len(chosen) - unread,
        "passages_skipped_for_paragraph_mismatch": unread,
        "records": len(C.recs),
        "words": len(C.T),
        "notes": dict(C.notes),
        "settings": {k: v for k, v in sorted(globals().items())
                     if k.isupper() and isinstance(v, (int, float, str, dict))
                     and k not in ("LETTERS", "M64", "M0", "M1", "M2", "M3", "POS_MASK")},
        "input_sha256": {},
    }
    for name in ("records.csv", "records.tsv", "forms-index.tsv", "forms.tsv"):
        h = hashlib.sha256()
        with open(raw / name, "rb") as f:
            for block in iter(lambda: f.read(1 << 20), b""):
                h.update(block)
        report["input_sha256"][name] = h.hexdigest()
    with open(out / "weave.json", "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
        f.write("\n")

    t = tables["own"]
    print("finding:", finding)
    print("planted cases:", plants)
    print("own class: %d openings, %d tested, next phrase found in %d, %d independent groups"
          % (t["openings"], t["tested"], t["next_phrase_found"], t["independent_groups"]))
    print("against later phrases of A:", main_test)
    print("cpu seconds: %.0f" % time.process_time())


if __name__ == "__main__":
    main(sys.argv)
