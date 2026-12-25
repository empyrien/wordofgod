#!/usr/bin/env python3
"""Two Tablets, BH00085 (A) and BH00018 (B): do their edges join, and can an order be read?

    python3 -B reference.py RAW OUT

Python 3.9 standard library, offline. Writes identifiers, coordinates, counts and
scores. No source wording is written. Nothing here can establish an explicit link:
that needs the reading test in resolve.md. Shared wording is reported only as a
place to look.
"""
import csv
import hashlib
import html
import json
import math
import re
import sys
from array import array
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

A, B = "BH00085", "BH00018"
INCIPIT = {
    A: "هو الظاهر الباهر المبین العلیم الخبیر یک تجلی از تجلیات اسم کریم",
    B: "هو الظاهر الناطق المقتدر العلیم الحکیم الحمد لله الذی اظهر بسلطانه ما اراد",
}
COLLECTION = "BRL_DA"
ITEM = {A: 210, B: 221}

WINDOW = 24         # words read on each side of a join
SKIP = 6            # both supplied headings have six words
ROOM = 60           # least distance between usable breaks, and from a record's ends
RUN = 5             # words in the shortest shared run
MAX_FAMILIES = 3    # a run in more families than this locates nothing
ALPHA = 0.05 / 4    # two measures, two orders
MIN_WORKS = 20
MIN_AUC = 0.80
MIN_RIGHT = 0.60
MIN_SHARED = 20     # shared words needed for a dated comparison
MIN_YEARS = 2
LAST = 10 ** 6      # stands for an unstated last line

STATED = {"rows": 11907, "Recipient": 9210, "Manuscripts": 10318, "Date": 8788, "Title": 379}
INPUTS = ("catalog.csv", "records.csv", "records.tsv", "forms.tsv")
OUTPUTS = ("result.json", "sources.csv", "pairs.csv", "trials.csv", "runs.csv",
           "partners.csv", "dated.csv")

FOLD = {0x0623: 0x0627, 0x0625: 0x0627, 0x0622: 0x0627, 0x0671: 0x0627,
        0x0649: 0x06CC, 0x064A: 0x06CC, 0x0626: 0x06CC, 0x0643: 0x06A9,
        0x0629: 0x0647, 0x06C0: 0x0647, 0x0624: 0x0648,
        0x0621: None, 0x0640: None, 0x0670: None, 0xFEFF: None}
for _lo, _hi in ((0x0610, 0x061A), (0x064B, 0x065F), (0x06D6, 0x06DC),
                 (0x06DF, 0x06E8), (0x06EA, 0x06ED), (0x200B, 0x200F)):
    FOLD.update(dict.fromkeys(range(_lo, _hi + 1)))


# ---------------------------------------------------------------- catalogue

def clean(text):
    text = re.sub(r"</a>\s*(?=<a\b)|<br\s*/?>|[\r\n]+", ", ", text or "", flags=re.I)
    return " ".join(html.unescape(re.sub(r"<[^>]*>", "", text)).split())


ENTRY = re.compile(
    r"^(?P<code>[A-Za-z][\w\-]*?)(?P<sep>[#:.])\s*"
    r"(?P<n1>\d+)(?P<s1>[rvab]?)(?:\.(?P<l1>\d+))?"
    r"(?:\s*-\s*(?P<n2>\d+)(?P<s2>[rvab]?)(?:\.(?P<l2>\d+))?)?"
    r"(?P<flag>[A-Za-z]*)(?P<note>\s.*)?$")
SIDE = {"": 0, "r": 0, "a": 0, "v": 1, "b": 1}


def parse(text):
    """(code, kind, start, end or None, flag, sided), or None if not understood."""
    m = ENTRY.match(text)
    if not m:
        return None
    flag = m["flag"] or ("note" if m["note"] else "")
    start = (int(m["n1"]), SIDE[m["s1"]], int(m["l1"] or 0))
    if m["sep"] == "#":
        return m["code"], "#", start, None, flag, False
    end = None
    if m["n2"]:
        end = (int(m["n2"]), SIDE[m["s2"]], int(m["l2"] or LAST))
        if end < start:         # a shortened or mistaken range: do not guess
            end = None
    return m["code"], "p", start, end, flag, bool(m["s1"])


def read_catalogue(raw):
    rows = {}
    with open(raw / "catalog.csv", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            pin = clean(row.get("PIN"))
            if pin:
                rows.setdefault(pin, row)
    return rows


def source_index(rows):
    """Every readable reference, by source, in order of position."""
    index, seen = defaultdict(list), Counter()
    for pin, row in rows.items():
        for column in ("Manuscripts", "Publications"):
            for text in re.split(r"[,;|]", clean(row.get(column))):
                text = text.strip()
                if not text:
                    continue
                entry = parse(text)
                seen[column + ("_read" if entry else "_not_read")] += 1
                if entry:
                    code, kind, start, end, flag, sided = entry
                    index[column, code, kind].append((start, end, pin, flag, sided))
    for entries in index.values():
        entries.sort(key=lambda e: (e[0], e[2]))
    return index, dict(seen)


def meeting(kind, first, second, between):
    if first[0] == second[0]:
        return "same_place"
    if kind == "#":
        return "consecutive_items" if second[0][0] - first[0][0] == 1 else "separated"
    if between:
        return "separated"
    if first[1] is None or first[4] != second[4]:
        return "possible"
    page = (lambda p: 2 * p[0] + p[1]) if first[4] else (lambda p: p[0])
    gap = page(second[0]) - page(first[1])
    return "overlaps" if gap < 0 else "meets" if gap <= 1 else "apart"


def placements(index, a, b):
    """The nearest entries of the two records in each source that lists both."""
    out = []
    for (column, code, kind), entries in sorted(index.items()):
        if not {a, b} <= {e[2] for e in entries}:
            continue
        spots = [i for i, e in enumerate(entries) if e[2] in (a, b)]
        best = None
        for i, j in zip(spots, spots[1:]):
            if entries[i][2] == entries[j][2]:
                continue
            between = len({e[2] for e in entries[i + 1:j]} - {a, b})
            if best is None or between < best[0]:
                best = (between, entries[i], entries[j])
        between, first, second = best
        join = meeting(kind, first, second, between)
        order = join if join == "same_place" else first[2] + ">" + second[2]
        out.append([column, code, kind, order, between, join,
                    show(first[0]), show(first[1]), first[3],
                    show(second[0]), show(second[1]), second[3]])
    return out


def show(place):
    if place is None:
        return ""
    return ".".join(str(x) for x in place if x != LAST)


def copying(index, families):
    """How often do pairs of these records stand together, and in which orders?"""
    neighbours, order = set(), defaultdict(lambda: [0, 0])
    for (column, _, _), entries in index.items():
        first = {}
        for e in entries:
            if e[2] in families:
                first.setdefault(e[2], e[0])
        for x, y in combinations(sorted(first), 2):
            if first[x] != first[y]:
                order[x, y][first[x] > first[y]] += 1
        if column == "Manuscripts":
            for one, two in zip(entries, entries[1:]):
                if one[2] != two[2] and one[2] in families and two[2] in families:
                    neighbours.add(tuple(sorted((one[2], two[2]))))
    return neighbours, order


def years(rows, pin):
    text = clean(rows.get(pin, {}).get("Date"))
    found = [int(y) for y in re.findall(r"(?<!\d)1[89]\d\d(?!\d)", text)]
    return (min(found), max(found)) if found else None


# ---------------------------------------------------------------- texts

class Rec:
    __slots__ = ("pin", "family", "panel", "lang", "split", "ends", "ids")

    def __init__(self, *values):
        for name, value in zip(self.__slots__, values):
            setattr(self, name, value)


def read_records(raw):
    with open(raw / "records.csv", encoding="utf-8-sig", newline="") as f:
        labels = {row["pin"]: row for row in csv.DictReader(f)}
    records, faults = {}, Counter()
    with open(raw / "records.tsv", encoding="utf-8") as f:
        for line in f:
            part = line.split()
            if not part:
                continue
            try:
                pin, family, lang = part[:3]
                split, n = int(part[3]), int(part[4])
                ends = [int(x) for x in part[5:5 + n]]
                total = int(part[5 + n])
                ids = array("I", map(int, part[6 + n:]))
            except (IndexError, ValueError, OverflowError):
                faults["unreadable"] += 1
                continue
            if (len(ends) != n or len(ids) != total or (ends[-1] if ends else 0) != total
                    or any(x > y for x, y in zip(ends, ends[1:]))):
                faults["bad_counts"] += 1
                continue
            if pin in records:
                faults["duplicate"] += 1
                continue
            label = labels.get(pin)
            if label is None:
                faults["no_label"] += 1
                continue
            if (label["family"], label["lang"], label["split"]) != (family, lang, part[3]):
                faults["label_differs"] += 1
            records[pin] = Rec(pin, family, label["panel"], lang, split, ends, ids)
    faults["label_without_record"] = sum(pin not in records for pin in labels)
    return records, faults


def main_records(records):
    """One nonempty BH record per family: the main one, else the longest."""
    best = {}
    for r in records.values():
        if r.panel == "BH" and len(r.ids):
            rank = (r.pin == r.family, len(r.ids), r.pin)
            if r.family not in best or rank > best[r.family][0]:
                best[r.family] = (rank, r)
    return {family: r for family, (_, r) in best.items()}


def fold(text):
    return "".join(re.findall(r"[^\W\d_]+", (text or "").translate(FOLD)))


def agree(one, two):
    n = min(len(one), len(two))
    return n >= 20 and one[:n] == two[:n]


def read_forms(raw, pins):
    """Paragraph lengths and opening letters of the written forms of a few records."""
    sizes, opening = {p: {} for p in pins}, {p: [] for p in pins}
    starts = tuple(p + "\t" for p in pins)
    with open(raw / "forms.tsv", encoding="utf-8") as f:
        for line in f:
            if line.startswith(starts):
                part = line.rstrip("\r\n").split("\t")
                words = [w for w in part[2:] if w.strip()]
                if words:
                    sizes[part[0]][int(part[1])] = len(words)
                    if len(opening[part[0]]) < 40:
                        opening[part[0]].extend(words[:40])
    return sizes, {p: fold(" ".join(w)) for p, w in opening.items()}


def paragraph_sizes(r):
    return {i: b - a for i, (a, b) in enumerate(zip([0] + r.ends, r.ends), 1) if b > a}


def place(r, position):
    """Paragraph and word, both counted from 1."""
    i = bisect_right(r.ends, position)
    return i + 1, position - (r.ends[i - 1] if i else 0) + 1


# ---------------------------------------------------------------- edges

def breaks(r):
    """Paragraph ends at least ROOM words from each other and from both record ends."""
    out, last, total = [], 0, len(r.ids)
    for end in r.ends:
        if end - last >= ROOM and total - end >= ROOM:
            out.append(end)
            last = end
    return out


def tail(ids, end):
    return set(ids[end - WINDOW:end])


def head(ids, start, skip):
    return set(ids[start + skip:start + skip + WINDOW])


def carry(one, two, rarity):
    """Words found on both sides of a join, rarer words counting more."""
    return math.fsum(rarity.get(w, 0.0) for w in sorted(one & two))


class Edges:
    """Is a break inside a work, or at the limit of one?

    Each training family gives four windows: its own end and start, and the two
    sides of its middle paragraph break. Weights for a record come only from
    families in the other four splits.
    """

    def __init__(self, training, rarity, skip):
        self.rarity, self.skip, self.families = rarity, skip, 0
        self.every, self.part = defaultdict(Counter), defaultdict(Counter)
        for r in training:
            marks = breaks(r)
            if not marks:
                continue
            self.families += 1
            middle = marks[len(marks) // 2]
            for side, where, words in (
                    ("end", "in", tail(r.ids, middle)),
                    ("end", "limit", tail(r.ids, len(r.ids))),
                    ("start", "in", head(r.ids, middle, skip)),
                    ("start", "limit", head(r.ids, 0, skip))):
                self.every[side, where].update(words)
                self.part[side, where, r.split].update(words)

    def score(self, side, words, split):
        """Above zero: more like the inside of a work than its limit."""
        total = []
        for w in sorted(words):
            inside, limit = (self.every[side, k][w] - self.part[side, k, split][w]
                             for k in ("in", "limit"))
            total.append(math.log((inside + 0.5) / (limit + 0.5)))
        return math.fsum(total)

    def across(self, r, end, start):
        """Join the words before `end` to the words from `start`, in one record."""
        one, two = tail(r.ids, end), head(r.ids, start, self.skip)
        return {"join": self.score("end", one, r.split) + self.score("start", two, r.split),
                "carry": carry(one, two, self.rarity)}


def judge(value, pairs, cuts):
    """Ties count against a finding. `pairs` includes the value itself."""
    n, m = len(pairs), len(cuts)
    out = {"score": value, "pairs": n, "pairs_at_least_as_high": n - bisect_left(pairs, value),
           "known_cuts": m, "known_cuts_at_most_as_high": bisect_right(cuts, value)}
    if m < MIN_WORKS or n * ALPHA < 1:
        out["answer"] = "NO_DATA"
        return out
    auc = sum(bisect_left(pairs, c) + bisect_right(pairs, c) for c in cuts) / (2 * n * m)
    caught = sum((1 + n - bisect_left(pairs, c)) / (1 + n) <= ALPHA for c in cuts) / m
    out["p_among_pairs"] = out["pairs_at_least_as_high"] / n
    out["p_among_cuts"] = (1 + out["known_cuts_at_most_as_high"]) / (1 + m)
    out["cuts_told_from_pairs"], out["cuts_caught"] = auc, caught
    if auc < MIN_AUC:
        out["answer"] = "CANNOT_TELL"
    elif out["p_among_pairs"] <= ALPHA:
        out["answer"] = "LOOKS_JOINED"
    elif out["p_among_cuts"] <= 0.05:
        out["answer"] = "LOOKS_SEPARATE"
    else:
        out["answer"] = "CANNOT_TELL"
    return out


def edge_study(universe, model, items):
    """Score A>B and B>A beside every ordered pair from the same collection."""
    tails = {r.family: tail(r.ids, len(r.ids)) for r in universe}
    heads = {r.family: head(r.ids, 0, model.skip) for r in universe}
    leave = {r.family: model.score("end", tails[r.family], r.split) for r in universe}
    enter = {r.family: model.score("start", heads[r.family], r.split) for r in universe}
    size = {r.family: len(r.ids) for r in universe}
    score = {"join": {}, "carry": {}}
    for x in size:
        for y in size:
            if x != y:
                score["join"][x, y] = leave[x] + enter[y]
                score["carry"][x, y] = carry(tails[x], heads[y], model.rarity)
    cuts = {"join": [], "carry": []}
    for r in universe:
        marks = breaks(r)
        if marks and r.family not in (A, B):
            middle = marks[len(marks) // 2]
            for name, value in model.across(r, middle, middle).items():
                cuts[name].append(value)
    half, gap = min(size[A], size[B]) / 2, abs(items[A] - items[B])
    subsets = {"same_item_distance": lambda x, y: abs(items[x] - items[y]) == gap,
               "long_works": lambda x, y: min(size[x], size[y]) >= half}
    out = {}
    for name, table in score.items():
        ranked, known = sorted(table.values()), sorted(cuts[name])
        out[name] = {}
        for x, y in ((A, B), (B, A)):
            found = judge(table[x, y], ranked, known)
            for label, keep in subsets.items():
                chosen = [v for pair, v in table.items() if keep(*pair)]
                found[label] = {"pairs": len(chosen),
                                "at_least_as_high": sum(v >= table[x, y] for v in chosen)}
            out[name][x + ">" + y] = found
    rows = [[x, y, items[x], items[y], size[x], size[y], score["join"][x, y], score["carry"][x, y]]
            for x, y in score["join"] if subsets["same_item_distance"](x, y)]
    return out, sorted(rows, key=lambda r: (min(r[2:4]), r[0], r[1]))


# ---------------------------------------------------------------- known order

def upper_tail(right, n):
    """Chance of at least `right` heads in n fair tosses."""
    term, total = math.comb(n, right), 0
    for k in range(right, n + 1):
        total += term
        term = term * (n - k) // (k + 1)
    return total / 2 ** n


def order_trials(recs, model):
    """Pieces of one work, whose order is known.

    halves: a work cut once. The backward join runs from its close to its opening.
    blocks: two neighbouring inner stretches, with no opening or close in view.
    """
    rows = []
    for r in recs:
        marks = breaks(r)
        if marks:
            m = marks[len(marks) // 2]
            rows.append((r.family, "halves", model.across(r, m, m),
                         model.across(r, len(r.ids), 0)))
        if len(marks) >= 3:
            i = (len(marks) - 3) // 2
            a, b, c = marks[i:i + 3]
            rows.append((r.family, "blocks", model.across(r, b, b), model.across(r, c, a)))
    return rows


def tally(rows):
    out = {}
    for kind in ("halves", "blocks"):
        for name in ("join", "carry"):
            pairs = [(f[name], b[name]) for _, k, f, b in rows if k == kind]
            right, wrong = sum(f > b for f, b in pairs), sum(f < b for f, b in pairs)
            found = {"right": right, "wrong": wrong, "ties": len(pairs) - right - wrong}
            readable = False
            if right + wrong:
                found["share"] = (right + found["ties"] / 2) / len(pairs)
                found["p"] = upper_tail(right, right + wrong)
                readable = (right + wrong >= MIN_WORKS and found["p"] <= ALPHA
                            and found["share"] >= MIN_RIGHT)
            found["readable"] = readable
            out[kind + "_" + name] = found
    return out


def read_direction(edges, trials):
    """An order is read only from a join that passed and a measure that has earned it."""
    votes = set()
    for name, trial in (("join", "halves_join"), ("carry", "blocks_carry")):
        passed = [o for o, found in edges[name].items() if found["answer"] == "LOOKS_JOINED"]
        if len(passed) == 1 and trials[trial]["readable"]:
            votes.add(passed[0])
    return votes.pop() if len(votes) == 1 else "NOT_READ"


# ---------------------------------------------------------------- shared wording

def grams(ids, base):
    keep, key = base ** (RUN - 1), 0
    for i, w in enumerate(ids):
        key = (key % keep) * base + w
        if i >= RUN - 1:
            yield i - RUN + 1, key


def runs(one, two):
    """Maximal equal stretches from two lists of (position, rare run)."""
    places = defaultdict(list)
    for j, key in two:
        places[key].append(j)
    cells = {(i, j) for i, key in one for j in places.get(key, ())}
    out = []
    for i, j in sorted(cells):
        if (i - 1, j - 1) not in cells:
            n = 1
            while (i + n, j + n) in cells:
                n += 1
            out.append((i, j, n + RUN - 1))
    return out


def covered(chain):
    return min(len({k for run in chain for k in range(run[s], run[s] + run[2])})
               for s in (0, 1))


def in_order(chain):
    return len(chain) >= 2 and all(x[0] < y[0] and x[1] < y[1]
                                   for x, y in zip(chain, chain[1:]))


def span(chain, side):
    return max(r[side] + r[2] for r in chain) - min(r[side] for r in chain)


def shared_wording(universe, records):
    base = 1 + max(max(r.ids) for r in records.values() if len(r.ids))
    owner, shared = {}, set()
    for r in universe:
        for _, key in grams(r.ids, base):
            if owner.setdefault(key, r.family) != r.family:
                shared.add(key)
    del owner
    holders = {key: set() for key in shared}
    for r in records.values():
        for _, key in grams(r.ids, base):
            who = holders.get(key)
            if who is not None and len(who) <= MAX_FAMILIES:
                who.add(r.family)
    rare = {key: len(who) for key, who in holders.items() if len(who) <= MAX_FAMILIES}
    where = {r.family: [(i, k) for i, k in grams(r.ids, base) if k in rare] for r in universe}
    couples = {pair for key in rare
               for pair in combinations(sorted(f for f in holders[key] if f in where), 2)}
    return {(x, y): runs(where[x], where[y]) for x, y in sorted(couples)}, where, rare


def dated_trials(chains, rows):
    """Separate works with catalogue years apart: is the later one more spread out?"""
    used, out = {A, B}, []
    for x, y in sorted(chains, key=lambda pair: (-covered(chains[pair]), pair)):
        chain, one, two = chains[x, y], years(rows, x), years(rows, y)
        if x in used or y in used or not one or not two:
            continue
        if covered(chain) < MIN_SHARED or not in_order(chain):
            continue
        if two[0] - one[1] >= MIN_YEARS:
            early, late, sides = x, y, (0, 1)
        elif one[0] - two[1] >= MIN_YEARS:
            early, late, sides = y, x, (1, 0)
        else:
            continue
        used |= {x, y}
        out.append([early, late, covered(chain), len(chain),
                    span(chain, sides[0]), span(chain, sides[1])])
    wider, narrower = sum(r[5] > r[4] for r in out), sum(r[5] < r[4] for r in out)
    n = wider + narrower
    p = min(1.0, 2 * upper_tail(max(wider, narrower), n)) if n else None
    return out, {"pairs": len(out), "later_wider": wider, "later_narrower": narrower,
                 "p_two_sided": p, "readable": n >= MIN_WORKS and p <= 0.05}


# ---------------------------------------------------------------- checks and output

def self_test():
    """Invented cases worked by hand. Returns the names of any that fail."""
    toy = Rec("T", "T", "BH", "fa", 0, [5, 5, 9], array("I", range(1, 10)))
    long = Rec("L", "L", "BH", "fa", 0, [30, 70, 100, 140, 200], array("I", range(1, 201)))
    one, two = [1, 2, 3, 4, 5, 6, 9], [8, 1, 2, 3, 4, 5, 6]
    ranked = sorted(range(1, 101))
    nearby = {("Manuscripts", "S", "p"): [((1, 0, 0), (3, 0, LAST), "X", "", False),
                                          ((4, 0, 0), None, "Y", "", False)]}
    cases = {
        "item": parse("BLIB_Or11097#065") == ("BLIB_Or11097", "#", (65, 0, 0), None, "", False),
        "lines": parse("INBA98:174.06-176.13")
        == ("INBA98", "p", (174, 0, 6), (176, 0, 13), "", False),
        "leaves": parse("Berlin3655.116r-117v")
        == ("Berlin3655", "p", (116, 0, 0), (117, 1, LAST), "", True),
        "flag": parse("NLAI_BH1.171x") == ("NLAI_BH1", "p", (171, 0, 0), None, "x", False),
        "not_understood": parse("see above") is None,
        "links": clean('<a href="q">P.1</a> <a href="r">Q.2</a>') == "P.1, Q.2",
        "meets": placements(nearby, "X", "Y")[0][3:6] == ["X>Y", 0, "meets"],
        "place": (place(toy, 4), place(toy, 5)) == ((1, 5), (3, 1)),
        "sizes": paragraph_sizes(toy) == {1: 5, 3: 4},
        "breaks": breaks(long) == [70, 140],
        "windows": (tail(long.ids, 70), head(long.ids, 70, 6))
        == (set(range(47, 71)), set(range(77, 101))),
        "runs": runs(list(grams(one, 10)), list(grams(two, 10))) == [(0, 1, 6)],
        "tail": upper_tail(5, 5) == 1 / 32 and upper_tail(0, 4) == 1.0,
        "joined": judge(100, ranked, [99.5] * 20)["answer"] == "LOOKS_JOINED",
        "separate": judge(50, ranked, [99.5] * 20)["answer"] == "LOOKS_SEPARATE",
        "blunt": judge(100, ranked, [50.5] * 20)["answer"] == "CANNOT_TELL",
        "few": judge(100, ranked, [99.5] * 19)["answer"] == "NO_DATA",
        "fold": fold("الْعَلِيمُ") == fold("العلیم") and len(fold(INCIPIT[A])) > 20,
    }
    return sorted(name for name, passed in cases.items() if not passed)


def rounded(value):
    if isinstance(value, float):
        return round(value, 6)
    if isinstance(value, dict):
        return {k: rounded(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [rounded(v) for v in value]
    return value


def write_csv(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(header)
        out.writerows(rounded(list(row)) for row in rows)


def digest(path):
    total = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            total.update(block)
    return total.hexdigest()


def study(raw, out):
    failed = ["self_test:" + name for name in self_test()]
    rows = read_catalogue(raw)
    records, faults = read_records(raw)
    main = main_records(records)
    index, references = source_index(rows)
    items = {}
    for (_, code, kind), entries in index.items():
        if code == COLLECTION and kind == "#":
            for e in entries:
                items[e[2]] = min(items.get(e[2], e[0][0]), e[0][0])

    bh = [row for pin, row in rows.items() if pin.startswith("BH")]
    seen = {"rows": len(bh)}
    for name in ("Recipient", "Manuscripts", "Date", "Title"):
        seen[name] = sum(bool((row.get(name) or "").strip()) for row in bh)
    result = {
        "usable": False, "problems": failed,
        "explicit_link": "NOT_TESTED_HERE",
        "inventory": {"stated": STATED, "seen": seen},
        "references": references,
        "records": {"read": len(records), "tokens": sum(len(r.ids) for r in records.values()),
                    "faults": dict(faults)},
        "settings": {"window": WINDOW, "skip": SKIP, "room": ROOM, "run": RUN,
                     "max_families": MAX_FAMILIES, "alpha": ALPHA, "min_works": MIN_WORKS,
                     "min_auc": MIN_AUC, "min_right": MIN_RIGHT, "min_shared": MIN_SHARED,
                     "min_years": MIN_YEARS},
        "inputs_sha256": {name: digest(raw / name) for name in INPUTS},
    }
    for name in ("unreadable", "bad_counts", "duplicate", "no_label"):
        if faults[name]:
            failed.append("records:" + name)
    missing = [p for p in (A, B) if p not in main or p not in rows]
    if missing:
        failed.extend("missing:" + p for p in missing)
        return result

    # Are these the right two records, and do coordinates mean the same in both files?
    focal = {p: main[p] for p in (A, B)}
    sizes, opening = read_forms(raw, [r.pin for r in focal.values()])
    result["tablets"] = {}
    for p, r in focal.items():
        wanted, row = fold(INCIPIT[p]), rows[p]
        checks = {
            "opening_in_catalogue": agree(wanted, fold(clean(row.get("First line (original)")))),
            "opening_in_text": agree(wanted, opening[r.pin]),
            "item_as_stated": items.get(p) == ITEM[p],
            "coordinates_agree": sizes[r.pin] == paragraph_sizes(r),
        }
        if not (checks["opening_in_catalogue"] or checks["opening_in_text"]):
            failed.append("opening:" + p)
        failed.extend(name + ":" + p for name in ("item_as_stated", "coordinates_agree")
                      if not checks[name])
        if len(r.ids) < 2 * ROOM:
            failed.append("too_short:" + p)
        partner = B if p == A else A
        result["tablets"][p] = dict(
            checks, record=r.pin, language=r.lang, split=r.split, words=len(r.ids),
            paragraphs=len(r.ends), item=items.get(p), date=clean(row.get("Date"))[:40],
            years=years(rows, p), recipient_given=bool(clean(row.get("Recipient"))),
            catalogue_row_names_partner=any(partner in str(v) for v in row.values()))
    who = [clean(rows[p].get("Recipient")).casefold() for p in (A, B)]
    result["same_recipient"] = who[0] == who[1] if all(who) else None
    if any(name.startswith("too_short") for name in failed):
        return result
    for p in (A, B):
        items.setdefault(p, ITEM[p])

    # Comparable works: same collection, same language label or labels, long enough.
    languages = {r.lang for r in focal.values()}
    similar = [r for _, r in sorted(main.items())
               if r.lang in languages and len(r.ids) >= 2 * ROOM]
    universe = [r for r in similar if r.family in items]
    families = {r.family for r in universe}

    # The shared heading and the order of copying: described, not tested.
    result["heading"] = {}
    for name, spots in (("words_1_2", (0, 1)), ("words_1_2_5", (0, 1, 4))):
        key = [tuple(focal[p].ids[i] for i in spots) for p in (A, B)]
        same = {f for f, r in main.items()
                if len(r.ids) > 4 and tuple(r.ids[i] for i in spots) == key[0]}
        result["heading"][name] = {"both_tablets": key[0] == key[1], "BH_families": len(same),
                                   "in_comparison": len(same & families)}
    found = placements(index, A, B)
    write_csv(out / "sources.csv",
              ["column", "source", "kind", "order", "records_between", "join", "first_start",
               "first_end", "first_flag", "second_start", "second_end", "second_flag"], found)
    neighbours, order = copying(index, families)
    twice = [v for v in order.values() if sum(v) >= 2]
    result["copying"] = {
        "sources_with_both": len(found), "orders": dict(Counter(row[3] for row in found)),
        "manuscript_neighbours": tuple(sorted((A, B))) in neighbours,
        "comparison_pairs": math.comb(len(universe), 2),
        "comparison_pairs_that_are_manuscript_neighbours": len(neighbours),
        "comparison_pairs_in_two_or_more_sources": len(twice),
        "of_those_in_both_orders": sum(min(v) > 0 for v in twice)}

    # Edges.
    known = Counter()
    for r in similar:
        known.update(set(r.ids))
    rarity = {w: math.log((len(similar) + 1) / (n + 1)) for w, n in known.items()}
    model = Edges(similar, rarity, SKIP)
    edges, pairs = edge_study(universe, model, items)
    write_csv(out / "pairs.csv", ["first", "second", "first_item", "second_item", "first_words",
                                  "second_words", "join", "carry"], pairs)
    result["comparison_works"], result["training_families"] = len(universe), model.families
    result["edges"] = edges
    result["edges_with_headings_described_only"] = edge_study(
        universe, Edges(similar, rarity, 0), items)[0]

    # Known order.
    others = [r for r in universe if r.family not in (A, B)]
    trial_rows = order_trials(others, model)
    write_csv(out / "trials.csv", ["family", "kind", "join_forward", "join_backward",
                                   "carry_forward", "carry_backward"],
              [[f, k, x["join"], y["join"], x["carry"], y["carry"]] for f, k, x, y in trial_rows])
    result["known_order"] = {
        "same_collection": tally(trial_rows),
        "all_similar_works_described_only": tally(
            order_trials([r for r in similar if r.family not in (A, B)], model))}
    result["direction_from_edges"] = read_direction(edges, result["known_order"]["same_collection"])

    # Shared wording: where to look, and which other works are the strongest rivals.
    chains, where, rare = shared_wording(universe, records)
    first, second = sorted((A, B))
    chain = chains.get((first, second), [])
    keys = dict(where[first])
    write_csv(out / "runs.csv", ["first", "first_paragraph", "first_word", "second",
                                 "second_paragraph", "second_word", "words", "most_families"],
              [[first, *place(focal[first], i), second, *place(focal[second], j), n,
                max(rare[keys[k]] for k in range(i, i + n - RUN + 1))] for i, j, n in chain])
    size, partners, ranks = {r.family: len(r.ids) for r in universe}, [], {}
    for p in (A, B):
        table = []
        for other in sorted(families - {p}):
            both = chains.get(tuple(sorted((p, other))))
            words = covered(both) if both else 0
            table.append([p, other, items[other], size[other], words, words / size[other]])
        table.sort(key=lambda row: (-row[5], row[1]))
        partners.extend(table)
        mine = next(row for row in table if row[1] in (A, B))
        ranks[p] = {"others": len(table), "ahead_of_partner": sum(r[5] > mine[5] for r in table),
                    "level_with_partner": sum(r[5] == mine[5] for r in table) - 1}
    write_csv(out / "partners.csv", ["tablet", "other", "other_item", "other_words",
                                     "shared_words", "shared_share"], partners)
    dated_rows, dated = dated_trials(chains, rows)
    write_csv(out / "dated.csv", ["earlier", "later", "shared_words", "runs", "earlier_span",
                                  "later_span"], dated_rows)
    lean = "NOT_READ"
    if chain and covered(chain) >= MIN_SHARED and in_order(chain) and dated["readable"]:
        wide = {first: span(chain, 0), second: span(chain, 1)}
        if wide[first] != wide[second]:
            pick = max if dated["later_wider"] > dated["later_narrower"] else min
            lean = pick(wide, key=wide.get) + "_LATER"
    result["shared_wording"] = {
        "use": "places to look only", "runs": len(chain),
        "words": covered(chain) if chain else 0, "same_order": in_order(chain),
        "rank_of_partner": ranks, "dated_pairs": dated, "lean_from_dated_pairs": lean}
    result["usable"] = not failed
    return result


def run(argv):
    if len(argv) != 3:
        sys.exit("usage: python3 -B reference.py RAW OUT")
    raw, out = Path(argv[1]), Path(argv[2])
    csv.field_size_limit(10 ** 8)
    absent = [name for name in INPUTS if not (raw / name).is_file()]
    if absent:
        sys.exit("not found in RAW: " + ", ".join(absent))
    out.mkdir(parents=True, exist_ok=True)
    present = [name for name in OUTPUTS if (out / name).exists()]
    if present:
        sys.exit("already in OUT, nothing changed: " + ", ".join(present))
    result = rounded(study(raw, out))
    with open(out / "result.json", "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1, sort_keys=True)
        f.write("\n")
    print("usable:", result["usable"], "| problems:", ", ".join(result["problems"]) or "none")


if __name__ == "__main__":
    run(sys.argv)
