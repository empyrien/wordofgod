#!/usr/bin/env python3
"""Do catalogue families and their panel labels keep repeated wording apart?

    python3 -B membership.py RAW OUT

Reads records.csv, records.tsv, forms.tsv and forms-index.tsv from RAW. Writes
coordinates and counts, never words, to OUT/public. Reasons are in review.md.

  summary.csv     input checks, labels, totals, known links, rating sets
  families.csv    families with several records, or with an unusual main record
  passages.csv    repeated passages of 20 words or more, with both locations
  coverage.csv    words standing in such passages, by split and panel
  splits.csv      distinct 20-word runs found in two splits
  textgroups.csv  families connected by passages
  joins.csv       phrase support in the rebuilt audit sets, counted four ways
  rating.csv      words shown in the rebuilt rating pairs, and their overlaps

An exact passage is 20 or more identical normalized words in a row. A near
passage is made of identical runs of five or more words, separated by at most
three unmatched words in either copy, and lasts 20 words or more in both.
Passages may cross paragraph breaks. Python 3.9 standard library only.
"""
import csv
import hashlib
import sys
import time
from array import array
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

PANELS = ("AB", "BB", "BH")
SPLITS = 5
TEST, REFERENCE = (1, 3), (0, 2, 4)      # as in audit.py
LONG = 20                                # least length of a passage
SEED = 5                                 # identical run that a near passage needs
SEED_FAMILIES = 8                        # seeds in more families are not used
GAP = 3                                  # unmatched words allowed between seeds
REACH = SEED + GAP
OCCURRENCES = (24, 16, 12, 8, 6, 4, 3, 2)   # first cap within PAIR_LIMIT is used
PAIR_LIMIT = 15000000
BITS = 26                                # size of the repeat filter

METHODS = ("exact", "either")
KINDS = ("any", "other_split", "same_panel", "cross_panel", "reference")
RULES = ("catalogue_family", "family_and_panel", "text_group", "outside_repeats")
MANY = -1

PANEL_CELLS = sum(1 << 3 * s for s in range(SPLITS))      # panel 0 in every split
REFERENCE_CELLS = sum(7 << 3 * s for s in REFERENCE)

# Copied from audit.py and five.py so that their selections can be rebuilt.
AUDIT_SALT = "joincontrol/orders/v1|"
RATING_SALT = "five/2026/"
SPLIT_SALT = "unread-ends-v1/"
RUN = 24
SHAPES = {2: ((1, 1),), 3: ((1, 2), (2, 1)), 4: ((1, 3), (2, 2), (3, 1))}

# The 23 rows of seams.csv: class, short record, host record.
KNOWN = """
TERMINAL BB00652 BB00195
TERMINAL BB00674 BB00461
INITIAL BH04458 BB00381
INTERIOR BB00525 BB00080
INTERIOR BB00554 BH00011
INTERIOR BB00569 BB00651
INTERIOR BB00575 BB00506
INTERIOR BH06088 BH00703
INTERIOR BH09205 BH00254
INTERIOR BH10130 BH00004
INTERIOR BH10879 BH01913
INTERIOR BH11123 BB00659
INTERIOR BH11395 BH00528
CITED BH03905 BH01110
CITED BH06826 BH00816
CITED BH08455 BH00263
COMMON BB00603 BB00003
COMMON BB00603 BB00243
COMMON BB00603 BB00361
COMMON BB00603 BB00499
COMMON BB00603 BB00506
COMMON BB00603 BB00551
COMMON BB00620 BB00107
"""


def stop(message):
    raise SystemExit("membership.py: " + message)


def sha(text):
    return hashlib.sha256(text.encode("utf-8"))


def digest(text):
    return int.from_bytes(sha(AUDIT_SALT + text).digest(), "big")


# ------------------------------------------------------------------ input

class Rec:
    __slots__ = ("pin", "family", "panel", "lang", "split", "ends", "ids",
                 "k", "fam", "cell", "start", "end", "home")


def load(raw, note):
    """Records in family order, with all word IDs in one array."""
    with open(raw / "records.csv", encoding="utf-8-sig", newline="") as f:
        meta = {row["pin"]: row for row in csv.DictReader(f)}
    recs, differ = [], 0
    with open(raw / "records.tsv", encoding="utf-8-sig") as f:
        for line in f:
            t = line.split()
            if not t:
                continue
            r = Rec()
            r.pin, r.family, r.lang, r.split = t[0], t[1], t[2], int(t[3])
            n = int(t[4])
            r.ends = array("i", map(int, t[5:5 + n]))
            total = int(t[5 + n])
            r.ids = array("i", map(int, t[6 + n:]))
            if len(r.ids) != total or (r.ends[-1] if n else 0) != total:
                stop("a records.tsv row does not add up: " + r.pin)
            row = meta.get(r.pin)
            if row is None or row["panel"] not in PANELS or not 0 <= r.split < SPLITS:
                stop("no usable records.csv row for " + r.pin)
            r.panel = row["panel"]
            differ += ([row[c] for c in ("family", "lang", "split", "words", "paragraphs")]
                       != [t[1], t[2], t[3], str(total), str(n)])
            recs.append(r)
    if len({r.pin for r in recs}) != len(recs):
        stop("a record is listed twice")
    recs.sort(key=lambda r: (r.family, r.pin))
    words, number, home, split_of = array("i"), {}, {}, {}
    for k, r in enumerate(recs):
        r.k = k
        r.fam = number.setdefault(r.family, len(number) + 1)
        r.cell = r.split * 3 + PANELS.index(r.panel)
        r.start = len(words)
        words.extend(r.ids)
        r.end, r.ids = len(words), None
        r.home = home.setdefault(r.fam, r.start)
        if split_of.setdefault(r.family, r.split) != r.split:
            stop("family in two splits: " + r.family)
    if len(number) >= 1 << 16:
        stop("too many families for the repeat filter")
    with open(raw / "forms-index.tsv", encoding="utf-8-sig", newline="\n") as f:
        known = {int(line.split("\t", 1)[0]) for line in f if line.strip()}
    note("check", "records_csv_rows", len(meta))
    note("check", "records_tsv_rows", len(recs))
    note("check", "records_where_the_two_files_differ", differ)
    note("check", "words", len(words))
    note("check", "word_ids_missing_from_index", len(set(words) - known))
    note("check", "families_whose_split_is_not_the_expected_hash", sum(
        int(sha(SPLIT_SALT + name).hexdigest(), 16) % SPLITS != s
        for name, s in split_of.items()))
    note("check", "records_whose_panel_is_not_their_prefix",
         sum(r.pin[:2] != r.panel for r in recs))
    return words, recs


def compare_forms(raw, recs, note):
    """Check paragraph lengths, so that coordinates also fit forms.tsv."""
    by_pin = {r.pin: r for r in recs}
    order, counted, differ = {}, 0, 0
    with open(raw / "forms.tsv", encoding="utf-8-sig", newline="\n") as f:
        for line in f:
            cells = line.rstrip("\r\n").split("\t")
            if len(cells) < 2 or not cells[0].strip():
                continue
            order.setdefault(cells[0], len(order))
            n = len(cells) - 2 - cells.count("")
            if not n:
                continue
            counted += n
            r, p = by_pin.get(cells[0]), int(cells[1])
            differ += (r is None or not 1 <= p <= len(r.ends)
                       or n != r.ends[p - 1] - (r.ends[p - 2] if p > 1 else 0))
    note("check", "written_words_in_forms", counted)
    note("check", "paragraphs_of_different_length_in_forms", differ)
    return order


def place(r, position):
    """Paragraph and word, both from 1."""
    x = position - r.start
    k = bisect_right(r.ends, x)
    return k + 1, x - (r.ends[k - 1] if k else 0) + 1


def grams(words, r, n):
    """Hashes of the n-word runs of a record. Integer hashing is not randomised."""
    t = words[r.start:r.end].tolist()
    return map(hash, zip(*(t[i:] for i in range(n))))


# ------------------------------------------------------- families and labels

def between_panels(words, members):
    """Words in 20-word runs that one family holds under two panels."""
    held, out = defaultdict(set), Counter()
    for r in members:
        held[r.panel].update(grams(words, r, LONG))
    for r in members:
        others = [held[p] for p in held if p != r.panel]
        marks = bytearray(r.end - r.start)
        for p, h in enumerate(grams(words, r, LONG)):
            if any(h in runs for runs in others):
                marks[p:p + LONG] = b"\1" * LONG
        out[r.panel] += marks.count(1)
    return out


def family_report(words, recs, order, note):
    families = defaultdict(list)
    for r in recs:
        families[r.family].append(r)
    count, body, panels = Counter(), [], {}
    for name, members in families.items():
        main = next((r for r in members if r.pin == name), None)
        main_words = main.end - main.start if main else 0
        size = Counter()
        for r in members:
            size[r.panel] += r.end - r.start
        label = main.panel if main else name[:2]
        listed = [r for r in members if r.pin in order]
        first = min(listed, key=lambda r: order[r.pin]).panel if listed else ""
        largest = min(size, key=lambda p: (-size[p], p))
        mixed = len(size) > 1
        panels[members[0].fam] = "+".join(sorted(size))
        count["families"] += 1
        count["families_with_several_records"] += len(members) > 1
        count["mixed_panel_families"] += mixed
        count["mixed_panel_families_with_text_in_both"] += (
            sum(v > 0 for v in size.values()) > 1)
        count["words_in_mixed_panel_families"] += mixed * sum(size.values())
        count["main_id_is_not_a_record"] += main is None
        count["main_record_has_no_text"] += main is not None and not main_words
        count["first_record_label_differs_from_main"] += first not in ("", label)
        count["largest_panel_differs_from_main"] += largest != label
        for r in members:
            n = r.end - r.start
            if r is not main:
                count["non_main_records"] += 1
                count["words_in_non_main_records"] += n
                if r.split in TEST:
                    count["non_main_records_in_test_splits"] += 1
                    count["words_in_non_main_records_in_test_splits"] += n
            if r.panel != label:
                count["records_labelled_unlike_main"] += 1
                count["words_in_records_labelled_unlike_main"] += n
        if mixed:
            count["mixed_panel_families_in_split_%d" % members[0].split] += 1
        if len(members) > 1 or not main_words or first not in ("", label):
            shared = between_panels(words, members) if mixed else Counter()
            body.append((name, members[0].split, len(members), int(main is not None),
                         label, first, largest, int(mixed), main_words)
                        + tuple(size[p] for p in PANELS)
                        + tuple(shared[p] for p in PANELS))
        if name == "BB00060":
            note("example", "BB00060 main, first and largest panel",
                 " ".join((label, first, largest)))
            note("example", "BB00060 records by panel", " ".join(
                "%s:%d" % x for x in sorted(Counter(r.panel for r in members).items())))
    for item, value in count.items():
        note("labels", item, value)
    for p in PANELS:
        here = [r for r in recs if r.panel == p]
        note("labels", p + "_records", len(here))
        note("labels", p + "_families", len({r.fam for r in here}))
    return sorted(body), panels


# ------------------------------------------------------------- repeated text

def repeated(words, recs, n, most):
    """Every place of an n-word run found in at least two families.

    Runs in more than `most` families are left out unless `most` is None.
    Returns places, run numbers, the first entry for each record and the number
    of families for each run.
    """
    mask = (1 << BITS) - 1
    seen, many = array("H", [0]) * (1 << BITS), bytearray(1 << BITS)
    for r in recs:
        f = r.fam
        for h in grams(words, r, n):
            slot = h & mask
            was = seen[slot]
            if was != f:
                if was:
                    many[slot] = 1       # may keep a unique run, never loses a shared one
                else:
                    seen[slot] = f
    del seen
    code, families, last = {}, array("i"), array("i")
    for r in recs:
        f = r.fam
        for h in grams(words, r, n):
            if many[h & mask]:
                g = code.get(h)
                if g is None:
                    code[h] = len(families)
                    families.append(1)
                    last.append(f)
                elif last[g] != f:
                    last[g] = f
                    families[g] += 1
    del many, last
    kept, sizes = {}, array("i")
    for h, g in code.items():
        if families[g] > 1 and (most is None or families[g] <= most):
            kept[h] = len(sizes)
            sizes.append(families[g])
    del code, families
    places, numbers, first = array("i"), array("i"), array("i", [0])
    for r in recs:
        for p, h in enumerate(grams(words, r, n), r.start):
            g = kept.get(h)
            if g is not None:
                places.append(p)
                numbers.append(g)
        first.append(len(places))
    return places, numbers, first, sizes


class Cover:
    """One byte per word for each method and kind of overlap."""

    def __init__(self, size):
        self.maps = {(m, k): bytearray(size) for m in METHODS for k in KINDS}
        self.memo = {}

    def choose(self, method, cell, cells):
        split, panel = divmod(cell, 3)
        others = cells & ~(7 << 3 * split)      # another split is another family
        same = PANEL_CELLS << panel
        kinds = ["any"]
        if others:
            kinds.append("other_split")
        if others & same:
            kinds.append("same_panel")
        if others & ~same:
            kinds.append("cross_panel")
        if split in TEST and others & REFERENCE_CELLS:
            kinds.append("reference")
        methods = METHODS if method == "exact" else ("either",)
        return [self.maps[m, k] for m in methods for k in kinds]

    def mark(self, lo, hi, r, cells, method):
        key = (method, r.cell, cells)
        maps = self.memo.get(key)
        if maps is None:
            maps = self.memo[key] = self.choose(*key)
        ones = b"\1" * (hi - lo)
        for m in maps:
            m[lo:hi] = ones

    def count(self, method, kind, lo, hi):
        return self.maps[method, kind].count(1, lo, hi)


def exact_passages(recs, hits, cover):
    """Mark every copy. Link each later copy to the first one only.

    The links connect the same families as all pairs would, but their number
    grows with the copies and not with the pairs of copies.
    """
    places, numbers, first, families = hits
    cells = array("i", [0]) * len(families)
    origin = array("i", [-1]) * len(families)
    for r in recs:
        for i in range(first[r.k], first[r.k + 1]):
            g = numbers[i]
            cells[g] |= 1 << r.cell
            if origin[g] < 0:
                origin[g] = places[i]
    starts = [r.start for r in recs]
    runs = []
    for r in recs:
        run = None
        for i in range(first[r.k], first[r.k + 1]):
            p, g = places[i], numbers[i]
            cover.mark(p, p + LONG, r, cells[g], "exact")
            q = origin[g]
            if run and p == run[1] + 1 and q == run[3] + 1:
                run[1], run[3] = p, q
                run[5] = max(run[5], families[g])
            elif q < r.home:                     # the first copy is in another family
                run = [p, p, q, q, bisect_right(starts, q) - 1, families[g]]
                runs.append((r.k, run))
            else:
                run = None
    links = [("exact", k, a, b + LONG, o, c, d + LONG, b + LONG - a, n)
             for k, (a, b, c, d, o, n) in runs]
    return links, cells


def lasting(c):
    return min(c[2] - c[0], c[3] - c[1]) + SEED >= LONG


def extend(chains, p, q, k, o, found):
    """Add one shared seed to the best open chain between two records."""
    best, rank, stale = None, 0, False
    for c in chains:
        a, b = p - c[2], q - c[3]
        if a > REACH:
            stale = True
            continue
        if a == b:
            score = a
        elif a >= SEED and SEED <= b <= REACH:
            score = REACH + max(a, b)
        else:
            continue
        if best is None or score < rank:
            best, rank = c, score
    if best is None:
        chains.append([p, q, p, q, SEED])
    else:
        best[2], best[3] = p, q
        best[4] += min(rank, SEED)
    if stale:
        found.extend((k, o, c) for c in chains if p - c[2] > REACH and lasting(c))
        chains[:] = [c for c in chains if p - c[2] <= REACH]


def near_chains(recs, hits):
    """Chains of uncommon seeds. The occurrence cap bounds the pairs compared."""
    places, numbers, first, families = hits
    total = array("i", [0]) * len(families)
    for g in numbers:
        total[g] += 1
    for cap in OCCURRENCES:
        pairs = sum(n * (n - 1) // 2 for n in total if n <= cap)
        if pairs <= PAIR_LIMIT:
            break
    fam = [r.fam for r in recs]
    owner = array("i")
    for r in recs:
        owner.extend([r.k] * (first[r.k + 1] - first[r.k]))
    tail = array("i", [-1]) * len(families)
    back = array("i", [-1]) * len(places)
    found = []
    for r in recs:
        live = {}
        for i in range(first[r.k], first[r.k + 1]):
            g = numbers[i]
            if total[g] > cap:
                continue
            p = places[i]
            j = back[i] = tail[g]
            tail[g] = i
            while j >= 0:
                o = owner[j]
                if fam[o] != r.fam:
                    q = places[j]
                    chains = live.get(o)
                    if chains is None:
                        live[o] = [[p, q, p, q, SEED]]
                    else:
                        extend(chains, p, q, r.k, o, found)
                j = back[j]
        for o, chains in live.items():
            found.extend((r.k, o, c) for c in chains if lasting(c))
    skipped = sum(n > cap for n in total)
    return found, cap, pairs, skipped


def near_passages(recs, found, cover):
    """Mark chains that are not already one exact run. Return links and pairs."""
    links, pairs = [], set()
    for k, o, (p0, q0, p1, q1, matched) in found:
        lo, hi, qlo, qhi = p0, p1 + SEED, q0, q1 + SEED
        pairs.add((min(k, o), max(k, o)))
        if matched == hi - lo == qhi - qlo:
            continue
        cover.mark(lo, hi, recs[k], 1 << recs[o].cell, "near")
        cover.mark(qlo, qhi, recs[o], 1 << recs[k].cell, "near")
        links.append(("near", k, lo, hi, o, qlo, qhi, matched, ""))
    return links, pairs


def join_families(pairs, size):
    parent = list(range(size + 1))

    def root(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b in pairs:
        a, b = root(a), root(b)
        if a != b:
            parent[max(a, b)] = min(a, b)
    return [root(x) for x in range(size + 1)]


# --------------------------------------------------------- repeated-text tables

def passage_rows(recs, links, note):
    body = []
    for method, k, lo, hi, o, qlo, qhi, matched, families in links:
        r, s = recs[k], recs[o]
        body.append((method, hi - lo, qhi - qlo, matched, families,
                     r.pin, r.family, r.panel, r.split) + place(r, lo) + place(r, hi - 1)
                    + (s.pin, s.family, s.panel, s.split) + place(s, qlo)
                    + place(s, qhi - 1)
                    + (int(r.split != s.split), int(r.panel != s.panel)))
    for method in ("exact", "near"):
        here = [(recs[x[1]], recs[x[4]], x[3] - x[2]) for x in links if x[0] == method]
        pairs = {(s.fam, r.fam) for r, s, _ in here}
        section = method + "_passages"
        note(section, "rows", len(here))
        note(section, "longest_in_words", max((n for _, _, n in here), default=0))
        note(section, "family_pairs_listed", len(pairs))
        note(section, "family_pairs_listed_across_splits",
             len({(s.fam, r.fam) for r, s, _ in here if r.split != s.split}))
        note(section, "family_pairs_listed_across_panels",
             len({(s.fam, r.fam) for r, s, _ in here if r.panel != s.panel}))
        note(section, "family_pairs_listed_test_with_reference",
             len({(s.fam, r.fam) for r, s, _ in here
                  if (r.split in TEST) != (s.split in TEST)}))
        note(section, "family_pairs_listed_both_in_reference",
             len({(s.fam, r.fam) for r, s, _ in here
                  if r.split in REFERENCE and s.split in REFERENCE}))
    return body


def coverage_rows(recs, cover, note):
    size, families = Counter(), defaultdict(set)
    covered, holders = Counter(), defaultdict(set)
    for r in recs:
        size[r.cell] += r.end - r.start
        families[r.cell].add(r.fam)
        for key in cover.maps:
            n = cover.count(key[0], key[1], r.start, r.end)
            if n:
                covered[r.cell, key] += n
                holders[r.cell, key].add(r.fam)
    body = []
    for cell in range(3 * SPLITS):
        split, panel = divmod(cell, 3)
        for key in cover.maps:
            if key[1] == "reference" and split not in TEST:
                continue
            body.append((split, PANELS[panel], len(families[cell]), size[cell])
                        + key + (len(holders[cell, key]), covered[cell, key]))
    for name, group in (("BB+BH", ("BB", "BH")), ("AB", ("AB",))):
        cells = [3 * s + PANELS.index(p) for s in TEST for p in group]
        note("test_splits " + name, "words", sum(size[c] for c in cells))
        for key in cover.maps:
            note("test_splits " + name, "words_%s_%s" % key,
                 sum(covered[c, key] for c in cells))
            note("test_splits " + name, "families_%s_%s" % key,
                 len(set().union(*(holders[c, key] for c in cells))))
    return body


def split_rows(cells):
    table = Counter()
    for value, n in Counter(cells).items():
        held = [c for c in range(3 * SPLITS) if value >> c & 1]
        for a, b in combinations(held, 2):
            if a // 3 != b // 3:
                table[a, b] += n
    return [(a // 3, PANELS[a % 3], b // 3, PANELS[b % 3], n)
            for (a, b), n in sorted(table.items())]


def group_rows(recs, roots, panels, name, note):
    size, split, title = Counter(), {}, {}
    for r in recs:
        size[r.fam] += r.end - r.start
        split[r.fam], title[r.fam] = r.split, r.family
    groups = defaultdict(list)
    for f in sorted(title):
        groups[roots[f]].append(f)
    groups = {g: fams for g, fams in groups.items() if len(fams) > 1}
    weights = [sum(size[f] for f in fams) for fams in groups.values()]
    note(name, "groups", len(groups))
    note(name, "groups_across_splits",
         sum(len({split[f] for f in fams}) > 1 for fams in groups.values()))
    note(name, "families_in_groups", sum(map(len, groups.values())))
    note(name, "largest_group_families", max(map(len, groups.values()), default=0))
    note(name, "largest_group_words", max(weights, default=0))
    return [(title[g], title[f], panels[f], split[f], size[f])
            for g, fams in sorted(groups.items()) for f in fams]


def known_links(recs, exact, pairs, note):
    _, numbers, first, _ = exact
    by_pin = {r.pin: r.k for r in recs}
    for line in KNOWN.split("\n"):
        if not line:
            continue
        kind, a, b = line.split()
        if a not in by_pin or b not in by_pin:
            value = "record absent"
        else:
            a, b = sorted((by_pin[a], by_pin[b]))
            same = (set(numbers[first[a]:first[a + 1]])
                    & set(numbers[first[b]:first[b + 1]]))
            value = "+".join(n for n, ok in (("exact", same), ("chain", (a, b) in pairs))
                             if ok) or "not found"
        note("known_link", line, value)


# ----------------------------------------- the audit's sets, built again

class Draw:
    __slots__ = ("rec", "at", "pieces")

    def __init__(self, rec, at, pieces):
        self.rec, self.at, self.pieces = rec, at, pieces


def draw(words, r):
    """The audit's one 24-word window for a work, or None."""
    rooms, total, begin = [], 0, 0
    for end in r.ends:
        room = end - begin - RUN + 1
        if room > 0:
            rooms.append((total, begin))
            total += room
        begin = end
    if not total:
        return None
    pick = digest("passage|" + r.pin) % total
    before, begin = rooms[bisect_right(rooms, (pick, float("inf"))) - 1]
    at = r.start + begin + pick - before
    return Draw(r, at, [tuple(words[x:x + 4]) for x in range(at, at + RUN, 4)])


def scan(words, recs, wanted):
    """Places of wanted phrases, within paragraphs as in the audit."""
    sizes = sorted({len(g) for g in wanted})
    for r in recs:
        begin = r.start
        for e in r.ends:
            edge = r.start + e
            part = words[begin:edge].tolist()
            for n in sizes:
                for x, g in enumerate(zip(*(part[i:] for i in range(n))), begin):
                    if g in wanted:
                        yield g, x, r
            begin = edge


def windows(pieces):
    return [a[-3:] + b[:3] for a, b in zip(pieces, pieces[1:])]


def exclusions(words, reference, draws):
    """Repeat the audit's exclusions, in its order."""
    wanted = {g for d in draws for g in d.pieces + windows(d.pieces)}
    holders = defaultdict(set)
    for g, _, r in scan(words, reference, wanted):
        if len(holders[g]) < 4:
            holders[g].add(r.fam)
    status, used = {}, set()
    for d in sorted(draws, key=lambda d: (digest("keep|" + d.rec.pin), d.rec.pin)):
        if len(set(d.pieces)) < 6:
            why = "repeated_piece"
        elif any(len(holders.get(g, ())) > 3 for g in d.pieces):
            why = "common_piece"
        elif any(g in holders for g in windows(d.pieces)):
            why = "copied_join"
        elif any(g in used for g in d.pieces):
            why = "shared_piece"
        else:
            why = "left_over"            # changed below if it enters a block
            used.update(d.pieces)
        status[d.rec.pin] = why
    return status


def build_sets(draws, status):
    strata, rows = defaultdict(list), []
    for d in draws:
        if status[d.rec.pin] == "left_over":
            strata[d.rec.split, d.rec.lang, d.rec.panel].append(d)
    for stratum, group in sorted(strata.items()):
        group.sort(key=lambda d: (digest("block|" + d.rec.pin), d.rec.pin))
        for b in range(len(group) // 6):
            block = group[6 * b:6 * b + 6]
            for d in block:
                status[d.rec.pin] = "in_sets"
            if stratum[2] == "AB":
                continue                 # not used in the main result or the ratings
            name = "%d-%s-%s-%03d" % (stratum + (b + 1,))
            for arm, step in (("written", 0), ("exchanged", 1)):
                for j in range(6):
                    source = [block[(j + step * s) % 6] for s in range(6)]
                    rows.append({
                        "key": "%s/%s/%d" % (name, arm, j + 1), "block": name,
                        "arm": arm, "stratum": stratum, "source": source,
                        "pieces": [d.pieces[s] for s, d in enumerate(source)]})
    return rows


def crossing(left, right, level):
    return [left[-i:] + right[:j] for i, j in SHAPES[level]]


def add_support(words, reference, rows, roots, repeat):
    """Strength of the five joins of every set, under four ways of counting."""
    wanted = {g for row in rows for a, b in zip(row["pieces"], row["pieces"][1:])
              for level in SHAPES for g in crossing(a, b, level)}
    tables = {rule: {} for rule in RULES}

    def add(rule, g, unit):
        old = tables[rule].setdefault(g, unit)
        if old != unit:
            tables[rule][g] = MANY

    for g, x, r in scan(words, reference, wanted):
        add("catalogue_family", g, r.fam)
        add("family_and_panel", g, 4 * r.fam + r.cell % 3)
        add("text_group", g, roots[r.fam])
        if repeat.count(1, x, x + len(g)) < len(g):
            add("outside_repeats", g, r.fam)
    for row in rows:
        row["strength"] = {rule: tuple(
            max([level for level in SHAPES
                 if any(table.get(g) == MANY for g in crossing(a, b, level))] or [0])
            for a, b in zip(row["pieces"], row["pieces"][1:]))
            for rule, table in tables.items()}


def join_rows(rows):
    body = []
    for split in TEST:
        for arm in ("written", "exchanged"):
            here = [r["strength"] for r in rows
                    if r["stratum"][0] == split and r["arm"] == arm]
            for rule in RULES:
                opening = [[v >= 3 for v in s[rule][:3]] for s in here]
                body.append((split, arm, rule, len(here), 3 * len(here),
                             sum(map(sum, opening)), sum(map(all, opening))))
    return body


def rating_pairs(rows):
    """The choice made by five.py."""
    def signature(row):
        return row["stratum"] + row["strength"]["catalogue_family"]

    rows = sorted(rows, key=lambda row: sha(RATING_SALT + row["key"]).hexdigest())
    intact, used, pairs = defaultdict(list), set(), []
    for row in rows:
        if row["arm"] == "written":
            intact[signature(row)].append(row)
    for row in rows:
        if row["arm"] != "exchanged" or row["block"] in used or len(pairs) == 24:
            continue
        for other in intact.get(signature(row), ()):
            if other["block"] != row["block"] and other["block"] not in used:
                used.update((row["block"], other["block"]))
                pairs.append((row, other))
                break
    return pairs


def with_partner(chosen, exact, pairs):
    """Records in the list that share a passage with another one in it."""
    _, numbers, first, _ = exact
    holder = {}
    for k in chosen:
        for i in range(first[k], first[k + 1]):
            if holder.setdefault(numbers[i], k) != k:
                holder[numbers[i]] = MANY
    out = {k for k in chosen
           if any(holder[numbers[i]] == MANY for i in range(first[k], first[k + 1]))}
    for a, b in pairs:
        if a in chosen and b in chosen:
            out.update((a, b))
    return out


def rating_rows(pairs, cover, panels, roots, partners, note):
    works = {d.rec.k: d.rec for pair in pairs for row in pair for d in row["source"]}
    group = Counter(roots[r.fam] for r in works.values())
    body = []
    for n, pair in enumerate(pairs, 1):
        for row in pair:
            if row["arm"] == "written":
                shown = [(row["source"][0], "all", 0, RUN)]
            else:
                shown = [(d, str(s + 1), 4 * s, 4) for s, d in enumerate(row["source"])]
            for d, slot, skip, size in shown:
                r, at = d.rec, d.at + skip
                body.append((n, row["key"], slot, r.pin) + place(r, at)
                            + (size, r.split, r.panel, panels[r.fam])
                            + tuple(cover.count(m, k, at, at + size) for m, k in (
                                ("exact", "any"), ("either", "any"),
                                ("either", "reference")))
                            + (group[roots[r.fam]] - 1, int(r.k in partners)))
    note("rating", "pairs", len(pairs))
    note("rating", "works", len(works))
    note("rating", "works_from_mixed_panel_families",
         sum("+" in panels[r.fam] for r in works.values()))
    note("rating", "excerpts_shown", len(body))
    note("rating", "excerpts_touching_a_repeated_passage", sum(b[11] > 0 for b in body))
    note("rating", "excerpts_touching_a_reference_copy", sum(b[12] > 0 for b in body))
    note("rating", "works_sharing_a_passage_with_another_rated_work", len(partners))
    note("rating", "works_in_a_text_group_with_another_rated_work",
         sum(group[roots[r.fam]] > 1 for r in works.values()))
    for rule in RULES[1:]:
        note("rating", "pairs_no_longer_matched_by_" + rule, sum(
            x["strength"][rule] != y["strength"][rule] for x, y in pairs))
    return body


def drawn_report(draws, status, cover, note):
    table = defaultdict(Counter)
    for d in draws:
        if d.rec.panel == "AB":
            continue
        cell = table[status[d.rec.pin]]
        cell["windows"] += 1
        cell["touching_any_repeated_passage"] += (
            cover.count("either", "any", d.at, d.at + RUN) > 0)
        near = cover.count("either", "reference", d.at, d.at + RUN)
        cell["touching_a_reference_copy"] += near > 0
        cell["with_over_12_words_in_a_reference_copy"] += near > 12
    for why in sorted(table):
        for item, value in table[why].items():
            note("drawn_BB+BH " + why, item, value)


# ------------------------------------------------------------------- main

def write(path, header, body):
    with open(path, "x", encoding="utf-8", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(header)
        out.writerows(body)


def main(raw, out):
    began = time.process_time()
    public, table = out / "public", []
    if public.exists() and any(public.iterdir()):
        stop("OUT/public already has files")
    public.mkdir(parents=True, exist_ok=True)

    def note(section, item, value):
        table.append((section, item, value))

    words, recs = load(raw, note)
    order = compare_forms(raw, recs, note)
    family_body, panels = family_report(words, recs, order, note)

    cover = Cover(len(words))
    exact = repeated(words, recs, LONG, None)
    links, cells = exact_passages(recs, exact, cover)
    note("check", "exact_passages_that_differ_on_rereading",
         sum(words[x[2]:x[3]] != words[x[5]:x[6]] for x in links))
    seeds = repeated(words, recs, SEED, SEED_FAMILIES)
    found, cap, compared, skipped = near_chains(recs, seeds)
    del seeds
    note("check", "near_occurrence_cap_used", cap)
    note("check", "near_pairs_of_places_at_most", compared)
    note("check", "near_seeds_left_out_by_cap", skipped)
    near, near_pairs = near_passages(recs, found, cover)
    del found

    total = len(panels)
    exact_roots = join_families(
        {(recs[x[1]].fam, recs[x[4]].fam) for x in links}, total)
    links += near
    roots = join_families({(recs[x[1]].fam, recs[x[4]].fam) for x in links}, total)
    passages = passage_rows(recs, links, note)
    group_rows(recs, exact_roots, panels, "groups_by_exact", note)
    groups = group_rows(recs, roots, panels, "groups_by_exact_or_near", note)
    coverage = coverage_rows(recs, cover, note)
    known_links(recs, exact, near_pairs, note)

    reference = [r for r in recs if r.split in REFERENCE]
    works = [r for r in recs if r.split in TEST and r.pin == r.family
             and r.lang in ("ar", "fa")]
    draws = [d for d in (draw(words, r) for r in works) if d]
    status = exclusions(words, reference, draws)
    rows = build_sets(draws, status)
    drawn_report(draws, status, cover, note)
    add_support(words, reference, rows, roots, cover.maps["either", "any"])
    in_sets = {d.rec.k for row in rows for d in row["source"]}
    note("sets", "BB+BH_works_in_sets", len(in_sets))
    note("sets", "works_sharing_a_passage_with_another_work_in_sets",
         len(with_partner(in_sets, exact, near_pairs)))
    pairs = rating_pairs(rows)
    rated = {d.rec.k for pair in pairs for row in pair for d in row["source"]}
    rating = rating_rows(pairs, cover, panels, roots,
                         with_partner(rated, exact, near_pairs), note)

    write(public / "families.csv", (
        "family", "split", "records", "main_is_a_record", "main_panel",
        "first_record_panel", "largest_panel", "mixed", "main_words",
        "words_AB", "words_BB", "words_BH", "also_in_other_panel_AB",
        "also_in_other_panel_BB", "also_in_other_panel_BH"), family_body)
    write(public / "passages.csv", (
        "method", "a_words", "b_words", "matched", "families",
        "a_pin", "a_family", "a_panel", "a_split", "a_par", "a_word",
        "a_end_par", "a_end_word", "b_pin", "b_family", "b_panel", "b_split",
        "b_par", "b_word", "b_end_par", "b_end_word", "across_splits",
        "across_panels"), passages)
    write(public / "coverage.csv", (
        "split", "panel", "families", "words", "method", "partner",
        "families_touched", "words_repeated"), coverage)
    write(public / "splits.csv", (
        "split_a", "panel_a", "split_b", "panel_b", "distinct_20_word_runs"),
        split_rows(cells))
    write(public / "textgroups.csv", (
        "group", "family", "panels", "split", "words"), groups)
    write(public / "joins.csv", (
        "split", "arm", "counted_by", "sets", "opening_joins", "supported",
        "sets_with_all_three"), join_rows(rows))
    write(public / "rating.csv", (
        "pair", "card", "slot", "pin", "par", "word", "words", "split", "panel",
        "family_panels", "repeated_exact", "repeated_either",
        "repeated_in_reference", "rated_works_in_same_group",
        "shares_passage_with_rated_work"), rating)
    write(public / "summary.csv", ("section", "item", "value"), table)

    print("passages %d, rating pairs %d" % (len(passages), len(pairs)))
    print("cpu seconds: %.1f" % (time.process_time() - began))
    try:
        import resource
        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        print("peak memory MB: %.0f" % (
            peak / (1 << 20 if sys.platform == "darwin" else 1 << 10)))
    except ImportError:
        pass


if __name__ == "__main__":
    if len(sys.argv) != 3:
        stop("usage: python3 -B membership.py RAW OUT")
    main(Path(sys.argv[1]), Path(sys.argv[2]))
