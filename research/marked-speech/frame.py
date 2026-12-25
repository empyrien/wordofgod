#!/usr/bin/env python3
"""Does a word beside a passage show where set-apart text begins or ends?

Usage: python3 -B frame.py RAW OUT

A passage in one work (the host) is also kept in a record of another family
(the witness). Where the witness itself begins or ends gives the edge in the
host without looking at any cue. The word on one side of the edge is then held
fixed and the word on the other side is tested, on works not used for fitting.

Offline, Python 3.9 standard library only. See quote.md for the rules.
"""
import csv
import hashlib
import json
import math
import random
import sys
import time
import unicodedata
from array import array
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from itertools import accumulate
from pathlib import Path

# ---- rules fixed before any data were seen ---------------------------------
PANELS = ("BB", "BH")      # hosts and witnesses; every panel counts for rarity
SEED = 5                   # consecutive equal words that start a comparison
STEPS = (0, 3, 6)          # distance of each seed from the witness's edge
MAX_FAMILIES = 12          # a seed in more families is treated as a formula
MAX_HITS = 60              # so is a seed found at more places than this
MIN_WORDS = 15             # matched words needed for a passage
WALK_CAP = 20000           # longest comparison
HEADING = 12               # a first or last paragraph this short may be a heading
VERSION = 0.5              # a passage filling more of the host is a version of it
SURROUND = 60              # words outside the edge that must not also be shared
CLEAR = 3                  # comparison places keep this far from shared text
CONTROLS = 3               # comparison places per edge: a choice of four, 2 bits
WINDOW, PERSIAN_MIN = 10, 2  # Persian if 2 of the 10 nearest words are Persian
RARE = 5                   # words seen fewer times in fitting are pooled
MIN_TRAIN = 20             # edges needed to fit
MIN_FAMILIES = 8           # fewer host families gives NO_DATA
SHUFFLES = 399
ALPHA = 0.05 / 4           # four deciding tests
BOOT = 4000
MARGIN = 0.2               # bits; "equal" means the whole interval is within this
STRICT_WORDS, STRICT_FAMILIES = 40, 4
PACKET = 20                # host families per direction in the reading packet
RNG = 20261224

CUE = ("قل", "فقل")
OTHER_SPEECH = ("قال", "فقال", "وقال", "يقول", "ويقول", "قوله", "وقوله", "قولوا")
TRANSITIONS = ("ثم", "لما", "فلما", "ولما", "اذا", "فاذا", "واذا", "اما", "فاما",
               "واما", "كذلك", "وكذلك", "لكن", "ولكن", "بل", "بعد", "وبعد",
               "حين", "حينئذ")
PERSIAN = ("که", "از", "را", "است", "این", "در", "شد", "بود", "شود", "باشد",
           "نمود", "خود", "هر", "اگر", "همه", "اند", "نیست", "شده", "بوده",
           "ایشان", "چون", "می")
KNOWN = ("BB00554", "BH00011")   # the example that suggested the question

INPUTS = ("records.csv", "records.tsv", "forms-index.tsv", "forms.tsv")
OUTPUTS = ("frame.json", "measures.csv", "edges.csv", "cues.csv",
           "reading.tsv", "reading-key.csv")
SWAP = str.maketrans({"ٱ": "ا", "ى": "ي", "ی": "ي", "ک": "ك", "ة": "ه",
                      "ە": "ه", "ہ": "ه", "ء": None, "ـ": None})
SKIPS = ((1, 1), (1, 0), (0, 1), (2, 2), (2, 1), (1, 2), (2, 0), (0, 2))


def fold(text):
    """One spelling for comparison. Never used for display to readers."""
    plain = "".join(c for c in unicodedata.normalize("NFKD", text)
                    if unicodedata.category(c) not in ("Mn", "Cf"))
    return plain.translate(SWAP).strip()


# ---- the texts -------------------------------------------------------------
class Rec:
    __slots__ = ("pin", "fam", "panel", "lang", "split", "lo", "hi", "paras",
                 "starts", "open_at", "close_at", "first", "last")


class Corpus:
    """All words in one array. 0 is an unknown word and never matches."""

    def __init__(self):
        self.T = array("i")
        self.words = [""]
        self.key = {}
        self.recs = []

    def word(self, text):
        w = fold(text)
        if not any(c.isalnum() for c in w):
            return 0
        k = self.key.get(w)
        if k is None:
            k = self.key[w] = len(self.words)
            self.words.append(w)
        return k

    def keys(self, texts):
        return {self.key[fold(t)] for t in texts if fold(t) in self.key}

    def add(self, pin, fam, panel, lang, split, keys, ends):
        r = Rec()
        r.pin, r.fam, r.panel, r.lang, r.split = pin, fam, panel, lang, split
        r.lo = len(self.T)
        self.T.extend(keys)
        r.hi = len(self.T)
        r.paras, prev = [], 0
        for num, end in enumerate(ends, 1):
            if end > prev:
                r.paras.append((r.lo + prev, r.lo + end, num))
            prev = end
        r.starts = [p[0] for p in r.paras]
        r.open_at = set(r.starts)
        r.close_at = {p[1] - 1 for p in r.paras}
        self.recs.append(r)

    def finish(self):
        persian = bytearray(len(self.words))
        for k in self.keys(PERSIAN):
            persian[k] = 1
        self.F = array("i", accumulate((persian[t] for t in self.T), initial=0))
        self.base = [r.lo for r in self.recs]
        self.bism = self.key.get(fold("بسم"), -1)
        self.allah = self.key.get(fold("الله"), -1)
        for r in self.recs:
            edges = self.edges(r)
            r.first = {p for d, p, top in edges if d > 0 and top}
            r.last = {p for d, p, top in edges if d < 0 and top}

    def edges(self, r):
        """(direction, first word inside, is it the edge of the whole record)"""
        out, n = [], len(r.paras)
        size = [hi - lo for lo, hi, _ in r.paras]
        for k, (lo, hi, _) in enumerate(r.paras):
            top = k == 0 or (k == 1 and size[0] <= HEADING)
            bottom = k == n - 1 or (k == n - 2 and size[-1] <= HEADING)
            out.append((1, lo, top))
            if hi - lo > 4 and self.T[lo] == self.bism and self.T[lo + 1] == self.allah:
                out.append((1, lo + 4, top))
            out.append((-1, hi - 1, bottom))
        return out

    def rec_at(self, i):
        return bisect_right(self.base, i) - 1

    def para(self, r, i):
        return r.paras[bisect_right(r.starts, i) - 1]

    def place(self, r, i):
        lo, _, num = self.para(r, i)
        return num, i - lo + 1

    def state(self, r, j, d):
        """At a paragraph break? Persian outside? Persian inside?"""
        cut = j if d > 0 else j + 1
        left = self.F[cut] - self.F[max(r.lo, cut - WINDOW)] >= PERSIAN_MIN
        right = self.F[min(r.hi, cut + WINDOW)] - self.F[cut] >= PERSIAN_MIN
        if d > 0:
            return j in r.open_at, left, right
        return j in r.close_at, right, left


def load(raw):
    C, report, meta, split_of = Corpus(), Counter(), {}, {}
    with (raw / "records.csv").open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            fam, split = row["family"], int(row["split"])
            if split_of.setdefault(fam, split) != split:
                report["records_whose_split_differs_within_family"] += 1
            meta[row["pin"]] = (fam, row["panel"], row["lang"], split_of[fam])
    by_id = {}
    with (raw / "forms-index.tsv").open(encoding="utf-8-sig") as f:
        for line in f:
            p = line.rstrip("\r\n").split("\t")
            if len(p) >= 3 and p[0].strip().lstrip("-").isdigit():
                by_id[int(p[0])] = C.word(p[2])
    with (raw / "records.tsv").open(encoding="utf-8-sig") as f:
        for line in f:
            p = line.split()
            if not p:
                continue
            try:
                n = int(p[4])
                ends = [int(x) for x in p[5:5 + n]]
                ids = [int(x) for x in p[5 + n:]]
            except (IndexError, ValueError):
                report["records_unusable"] += 1
                continue
            total = ends[-1] if ends else 0
            if len(ids) == total + 1 and ids[0] == total:
                del ids[0]
            if not total and not ids:
                report["records_empty"] += 1
                continue
            if (p[0] not in meta or not total or len(ids) != total
                    or len(ends) != n or ends != sorted(ends) or ends[0] < 0):
                report["records_unusable"] += 1
                continue
            keys = [by_id.get(x, 0) for x in ids]
            report["records"] += 1
            report["words"] += total
            report["words_unknown"] += keys.count(0)
            C.add(p[0], *meta[p[0]], keys, ends)
    C.finish()
    return C, report


# ---- finding edges ---------------------------------------------------------
def follow(T, a, b, step, alo, ahi, blo, bhi, cap):
    """Walk two texts together, allowing small differences.

    Returns matched words, differences passed over, last matched a and b.
    After a difference of up to two words, three words must agree again
    (two if the first text has only two left).
    """
    got = skips = 0
    la = lb = None
    while got < cap and alo <= a < ahi and blo <= b < bhi:
        if T[a] and T[a] == T[b]:
            got += 1
            la, lb = a, b
            a += step
            b += step
            continue
        if skips * 6 > got + 6:
            break
        for x, y in SKIPS:
            a2, b2 = a + step * x, b + step * y
            need = min(3, ahi - a2 if step > 0 else a2 - alo + 1)
            if need < 2:
                continue
            if all(blo <= b2 + step * k < bhi and T[a2 + step * k]
                   and T[a2 + step * k] == T[b2 + step * k] for k in range(need)):
                a, b = a2, b2
                skips += 1
                break
        else:
            break
    return got, skips, la, lb


def runs(T, lo, hi):
    return {g for g in (tuple(T[i:i + SEED]) for i in range(lo, hi - SEED + 1))
            if 0 not in g}


def same_surroundings(T, S, H, pos, hb, d):
    """True if the shared text carries on, or resumes, outside the edge."""
    a, b = pos - d, hb - d
    if not S.lo <= a < S.hi:
        return False
    if follow(T, a, b, -d, S.lo, S.hi, H.lo, H.hi, 3)[0] >= 3:
        return True
    if d > 0:
        one = runs(T, max(S.lo, pos - SURROUND), pos)
        two = runs(T, max(H.lo, hb - SURROUND), hb)
    else:
        one = runs(T, pos + 1, min(S.hi, pos + 1 + SURROUND))
        two = runs(T, hb + 1, min(H.hi, hb + 1 + SURROUND))
    return not one.isdisjoint(two)


def find_edges(C):
    T, tally = C.T, Counter()
    K = len(C.words) + 1
    M = K ** (SEED - 1)
    E, number, owners = [], {}, []
    for ri, r in enumerate(C.recs):
        if r.panel not in PANELS:
            continue
        for d, pos, top in C.edges(r):
            e = len(E)
            E.append((ri, d, pos, top))
            for o in STEPS:
                p = pos + o if d > 0 else pos - o - SEED + 1
                if p < r.lo or p + SEED > r.hi:
                    continue
                key = 0
                for t in T[p:p + SEED]:
                    if not t:
                        key = 0
                        break
                    key = key * K + t
                if not key:
                    continue
                s = number.get(key)
                if s is None:
                    s = number[key] = len(owners)
                    owners.append([])
                owners[s].append(e * 8 + o)
    tally["witness_edges_examined"] = len(E)

    hits = [None] * len(owners)
    for r in C.recs:
        key = run = 0
        for i in range(r.lo, r.hi):
            t = T[i]
            if not t:
                key = run = 0
                continue
            key = (key % M) * K + t
            run += 1
            if run >= SEED:
                s = number.get(key)
                if s is not None:
                    if hits[s] is None:
                        hits[s] = [i - SEED + 1]
                    elif len(hits[s]) <= MAX_HITS:
                        hits[s].append(i - SEED + 1)

    events, seen = [], {}
    for s, places_ in enumerate(hits):
        if not places_ or len(places_) < 2:
            continue
        if len(places_) > MAX_HITS:
            tally["seeds_too_common"] += 1
            continue
        hosts = [C.rec_at(p) for p in places_]
        nfam = len({C.recs[h].fam for h in hosts})
        if nfam > MAX_FAMILIES:
            tally["seeds_too_common"] += 1
            continue
        if nfam < 2:
            continue
        for code in owners[s]:
            e, o = divmod(code, 8)
            si, d, pos, top = E[e]
            S = C.recs[si]
            for p, h in zip(places_, hosts):
                H = C.recs[h]
                if H.fam == S.fam or H.panel not in PANELS:
                    continue
                a = pos + o * d
                b = p if d > 0 else p + SEED - 1
                out_got = out_skips = 0
                hb = b
                if o:
                    lo, hi = (pos, a) if d > 0 else (a + 1, pos + 1)
                    out_got, out_skips, la, hb = follow(
                        T, a - d, b - d, -d, lo, hi, H.lo, H.hi, WALK_CAP)
                    if la != pos:
                        tally["seed_found_but_edge_wording_differs"] += 1
                        continue
                if (e, hb) in seen:
                    old = seen[(e, hb)]
                    if old is not None:
                        events[old]["seeds"].append(s)
                        events[old]["fams"] = min(events[old]["fams"], nfam)
                    continue
                seen[(e, hb)] = None
                if (not H.lo <= hb - d < H.hi
                        or hb in (H.first if d > 0 else H.last)):
                    tally["host_begins_or_ends_there_too"] += 1
                    continue
                if same_surroundings(T, S, H, pos, hb, d):
                    tally["inside_a_longer_shared_text"] += 1
                    continue
                got, skips, la, lb = follow(
                    T, a, b, d, S.lo, S.hi, H.lo, H.hi, WALK_CAP)
                if got + out_got < MIN_WORDS:
                    tally["shared_text_too_short"] += 1
                    continue
                if (abs(lb - hb) + 1) / (H.hi - H.lo) > VERSION:
                    tally["host_is_mostly_this_text"] += 1
                    continue
                seen[(e, hb)] = len(events)
                events.append({"d": d, "e": e, "s": si, "h": h, "pos": pos,
                               "hb": hb, "la": la, "lb": lb, "top": top,
                               "words": got + out_got, "skips": skips + out_skips,
                               "fams": nfam, "seeds": [s]})
    tally["edges_accepted_before_grouping"] = len(events)
    return events, tally


class Union:
    def __init__(self):
        self.up = {}

    def root(self, x):
        self.up.setdefault(x, x)
        while self.up[x] != x:
            self.up[x] = self.up[self.up[x]]
            x = self.up[x]
        return x

    def join(self, a, b):
        self.up[self.root(a)] = self.root(b)


def passages(C, events):
    """Group copies of one passage edge. One neutral representative each."""
    U, first = Union(), {}
    for i, ev in enumerate(events):
        U.root(i)
        for tag in [("e", ev["e"])] + [("s", ev["d"], s) for s in ev["seeds"]]:
            U.join(i, first.setdefault(tag, i))
    order = sorted(range(len(events)), key=lambda i: (events[i]["d"], events[i]["hb"]))
    for i, j in zip(order, order[1:]):
        x, y = events[i], events[j]
        if x["d"] == y["d"] and x["h"] == y["h"] and y["hb"] - x["hb"] <= CLEAR:
            U.join(i, j)
    groups = defaultdict(list)
    for i in range(len(events)):
        groups[U.root(i)].append(i)

    def rank(i):
        ev = events[i]
        return (not ev["top"], ev["skips"] > 0, C.recs[ev["h"]].pin,
                C.recs[ev["s"]].pin, ev["hb"], ev["pos"])
    out = [{"rep": min(g, key=rank), "all": sorted(g)} for g in groups.values()]
    return sorted(out, key=lambda g: rank(g["rep"]))


def known_pair(C, cue):
    """Longest text shared by the two exposed records, edges not required."""
    T, best = C.T, None
    left = [r for r in C.recs if KNOWN[0] in (r.pin, r.fam)]
    right = [r for r in C.recs if KNOWN[1] in (r.pin, r.fam)]
    for x in left:
        index = defaultdict(list)
        for p in range(x.lo, x.hi - SEED + 1):
            index[tuple(T[p:p + SEED])].append(p)
        for y in right:
            done = {}
            for q in range(y.lo, y.hi - SEED + 1):
                g = tuple(T[q:q + SEED])
                if 0 in g:
                    continue
                for p in index.get(g, ()):
                    if q <= done.get(q - p, -1):
                        continue
                    f = follow(T, p, q, 1, x.lo, x.hi, y.lo, y.hi, WALK_CAP)
                    b = follow(T, p - 1, q - 1, -1, x.lo, x.hi, y.lo, y.hi, WALK_CAP)
                    done[q - p] = q + SEED
                    done[f[3] - f[2]] = max(f[3], done.get(f[3] - f[2], -1))
                    if best is None or f[0] + b[0] > best["words"]:
                        best = {"words": f[0] + b[0], "skips": f[1] + b[1],
                                "x": (x, p if b[2] is None else b[2], f[2]),
                                "y": (y, q if b[3] is None else b[3], f[3])}
    if best is None:
        return {"found": False}, []
    zones, sides = [], {}
    for r, lo, hi in (best["x"], best["y"]):
        zones.append((lo - CLEAR, hi + CLEAR))
        sides[r.pin] = {
            "start_paragraph_word": C.place(r, lo), "end_paragraph_word": C.place(r, hi),
            "cue_just_before": lo > r.lo and T[lo - 1] in cue,
            "cue_is_first_word": T[lo] in cue,
            "starts_at_paragraph": lo in r.open_at, "ends_at_paragraph": hi in r.close_at,
            "starts_at_record_edge": lo in r.first, "ends_at_record_edge": hi in r.last}
    return {"found": best["words"] >= 60, "words": best["words"],
            "differences": best["skips"], "records": sides}, sorted(zones)


# ---- comparison places -----------------------------------------------------
def inside(zones, j):
    i = bisect_right(zones, (j, math.inf)) - 1
    return i >= 0 and zones[i][0] <= j <= zones[i][1]


def merge(zones):
    out = []
    for lo, hi in sorted(zones):
        if out and lo <= out[-1][1]:
            out[-1] = (out[-1][0], max(hi, out[-1][1]))
        else:
            out.append((lo, hi))
    return out


def places(C, ri, hb, d, side, where, zones):
    """Nearest places in the same work with the same word on the held side."""
    T, r = C.T, C.recs[ri]
    held = T[hb] if side == "out" else T[hb - d]
    tested = T[hb - d] if side == "out" else T[hb]
    if not held or not tested:
        return None
    shift = 0 if side == "out" else d
    want, out = C.state(r, hb, d), []
    for q in sorted(where.get(held, ()), key=lambda q: (abs(q + shift - hb), q)):
        j = q + shift
        if j == hb or not (r.lo <= j < r.hi and r.lo <= j - d < r.hi):
            continue
        if not T[j] or not T[j - d] or inside(zones, j) or C.state(r, j, d) != want:
            continue
        out.append(j)
        if len(out) == CONTROLS:
            return out
    return None


def build_items(C, events, groups, zones, d, side):
    """One item per passage: the edge first, then its comparison places."""
    T, by_host, items = C.T, defaultdict(list), []
    for g, group in enumerate(groups):
        ev = events[group["rep"]]
        if ev["d"] == d and not group["exposed"]:
            by_host[ev["h"]].append((g, ev))
    for h in sorted(by_host):
        r, rows = C.recs[h], by_host[h]
        where = {T[ev["hb"]] if side == "out" else T[ev["hb"] - d]: [] for _, ev in rows}
        for q in range(r.lo, r.hi):
            if T[q] in where:
                where[T[q]].append(q)
        for g, ev in rows:
            others = places(C, h, ev["hb"], d, side, where, zones.get(h, []))
            if others is None:
                continue
            spots = [ev["hb"]] + others
            items.append({"g": g, "h": h, "spots": spots, "split": r.split,
                          "panel": r.panel, "hfam": r.fam,
                          "wfam": C.recs[ev["s"]].fam,
                          "words": tuple(T[j - d] if side == "out" else T[j]
                                         for j in spots)})
    return items


# ---- held-out information --------------------------------------------------
def prepare(items, feats, label, strict=False):
    """Fit on other host families, never on a test host in either role."""
    folds = []
    for k in sorted({x[label] for x in items}):
        test = [i for i, x in enumerate(items) if x[label] == k]
        hf = {items[i]["hfam"] for i in test}
        wf = {items[i]["wfam"] for i in test}
        train = [i for i, x in enumerate(items)
                 if x[label] != k and x["hfam"] not in hf and x["hfam"] not in wf
                 and x["wfam"] not in hf and not (strict and x["wfam"] in wf)]
        if len(train) < MIN_TRAIN:
            continue
        total = Counter(w for i in train for w in feats[i])
        common = {w: c for w, c in total.items() if c >= RARE}
        folds.append((train, test, common,
                      sum(total.values()) - sum(common.values())))
    return folds


def score(feats, folds, truth):
    """Bits gained in choosing the edge from four places. Guessing gives 0."""
    bits = {}
    for train, test, common, rest in folds:
        e = Counter(feats[i][truth[i]] for i in train)
        pooled = sum(c for w, c in e.items() if w not in common)
        other = (pooled + 1) / (rest - pooled + CONTROLS)
        for i in test:
            s = [(e[w] + 1) / (common[w] - e[w] + CONTROLS) if w in common else other
                 for w in feats[i]]
            bits[i] = math.log2(s[truth[i]] * len(s) / sum(s))
    return bits


def by_unit(bits, items, unit="hfam"):
    g = defaultdict(list)
    for i, b in bits.items():
        g[items[i][unit]].append(b)
    return {k: sum(v) / len(v) for k, v in g.items()}


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else None


def shuffle_p(items, feats, folds, observed):
    """Exchange the edge with its comparison places and refit every time."""
    rng, hits = random.Random(RNG), 0
    for _ in range(SHUFFLES):
        truth = [rng.randrange(CONTROLS + 1) for _ in items]
        value = mean(by_unit(score(feats, folds, truth), items).values())
        hits += value >= observed - 1e-12
    return (1 + hits) / (1 + SHUFFLES)


def compare(opening, closing):
    """Interval for closing minus opening, over host families having both."""
    fams = sorted(set(opening) & set(closing))
    if len(fams) < MIN_FAMILIES:
        return {"status": "NO_DATA", "host_families": len(fams)}
    diff = [closing[f] - opening[f] for f in fams]
    rng = random.Random(RNG)
    means = sorted(mean(rng.choices(diff, k=len(diff))) for _ in range(BOOT))
    lo, hi = means[int(0.0125 * BOOT)], means[int(0.9875 * BOOT) - 1]
    if -MARGIN <= lo and hi <= MARGIN:
        status = "EQUAL_WITHIN_MARGIN"
    elif lo > 0:
        status = "CLOSING_STRONGER"
    elif hi < 0:
        status = "CLOSING_WEAKER"
    else:
        status = "UNSETTLED"
    return {"status": status, "host_families": len(fams),
            "difference_bits": round(mean(diff), 4),
            "interval_97_5": [round(lo, 4), round(hi, 4)]}


# ---- from the cue to the edge ----------------------------------------------
def nearest(spots, used, q):
    i = bisect_left(spots, q)
    a, b = i - 1, i
    while a >= 0 or b < len(spots):
        if b >= len(spots) or (a >= 0 and q - spots[a] <= spots[b] - q):
            c, a = a, a - 1
        else:
            c, b = b, b + 1
        if not used[c]:
            used[c] = True
            return spots[c]
    return None


def cue_pairs(C, cue, other, starts, repeats, exposed):
    """Pair each cue with a non-speech transition in the same work.

    A start counts at the word itself or right after it, for both kinds.
    """
    T, tally, change = C.T, Counter(), Counter()

    def usable(q):
        if inside(exposed, q) or inside(exposed, q + 1):
            return False
        return q in starts or q + 1 in starts or (
            q not in repeats and q + 1 not in repeats)
    for r in C.recs:
        if r.panel not in PANELS:
            continue
        mine, theirs = [], defaultdict(list)
        for q in range(r.lo, r.hi - 1):
            w = T[q]
            if w in cue:
                if usable(q):
                    mine.append(q)
            elif w in other and usable(q):
                theirs[C.state(r, q, 1)].append(q)
        used = {k: [False] * len(v) for k, v in theirs.items()}
        left = {k: len(v) for k, v in theirs.items()}
        for q in mine:
            k = C.state(r, q, 1)
            if not left.get(k):
                tally["cues_without_a_pair"] += 1
                continue
            z = nearest(theirs[k], used[k], q)
            left[k] -= 1
            tally["pairs"] += 1
            tally["starts_right_after_cue"] += q + 1 in starts
            tally["starts_at_cue"] += q in starts
            a = q in starts or q + 1 in starts
            b = z in starts or z + 1 in starts
            tally["pairs_with_start_by_cue"] += a
            tally["pairs_with_start_by_other_word"] += b
            change[r.fam] += a - b
    up = sum(v > 0 for v in change.values())
    down = sum(v < 0 for v in change.values())
    out = dict(tally, host_families_favouring_cue=up,
               host_families_favouring_other_word=down)
    if up + down < MIN_FAMILIES:
        return dict(out, status="NO_DATA")
    n, k = up + down, max(up, down)
    p = min(1.0, 2 * sum(math.comb(n, i) for i in range(k, n + 1)) / 2 ** n)
    good = p <= ALPHA and up > down
    return dict(out, p=round(p, 5), status="INFORMATIVE" if good else "NOT_SHOWN")


# ---- check on an invented case ---------------------------------------------
def self_check():
    """Edges, near copies and scoring on a case worked out by hand."""
    def seq(c, n):
        return [c + str(i) for i in range(1, n + 1)]
    p, a = seq("p", 20), seq("a", 30)
    near = p[:7] + ["x1"] + p[8:]
    texts = (("S", "BB", [["h1", "h2"], p]),
             ("H", "BH", [seq("f", 40) + ["قل"] + p + seq("g", 40)]),
             ("N", "BH", [seq("j", 40) + ["قل"] + near + seq("l", 40)]),
             ("A", "BB", [a[:15], a[15:]]),
             ("L", "BH", [seq("k", 5) + a + seq("m", 40)]))
    C = Corpus()
    for n, (pin, panel, paras) in enumerate(texts):
        C.add(pin, pin, panel, "ar", n % 5, [C.word(w) for q in paras for w in q],
              list(accumulate(len(q) for q in paras)))
    C.finish()
    events, _ = find_edges(C)
    got = sorted((ev["d"], C.recs[ev["h"]].pin, ev["hb"] - C.recs[ev["h"]].lo + 1,
                  ev["skips"]) for ev in events)
    want = [(-1, "H", 61, 0), (-1, "L", 35, 0), (-1, "N", 61, 1),
            (1, "H", 42, 0), (1, "L", 6, 0), (1, "N", 42, 1)]
    checks = {"edges": got == want, "groups": len(passages(C, events)) == 4}

    D = Corpus()
    line = "c1 w d1 d2 w d3 d4 w d5 d6 w d7 d8 w d9".split()
    D.add("Z", "Z", "BH", "ar", 0, [D.word(w) for w in line], [len(line)])
    D.finish()
    spots = [i for i, w in enumerate(line) if w == "w"]
    checks["comparison_places"] = places(
        D, 0, 4, 1, "out", {D.key["w"]: spots}, []) == [1, 7, 10]

    items = [{"hfam": "f%d" % i, "wfam": "w%d" % i, "split": i % 5} for i in range(40)]
    feats = [(1, 0, 0, 0)] * 40
    bits = score(feats, prepare(items, feats, "split"), [0] * 40)
    checks["scoring"] = len(bits) == 40 and mean(bits.values()) > 1.9
    return checks


# ---- output ----------------------------------------------------------------
def write_csv(path, rows, fields, delimiter=","):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fields, delimiter=delimiter, lineterminator="\n",
                           extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def written_forms(raw, need):
    out = {}
    with (raw / "forms.tsv").open(encoding="utf-8-sig") as f:
        for line in f:
            pin = line[:max(line.find("\t"), 0)]
            if pin not in need:
                continue
            p = line.rstrip("\r\n").split("\t")
            if p[1].isdigit() and int(p[1]) in need[pin]:
                out[(pin, int(p[1]))] = [w for w in p[2:] if w]
    return out


def packet(C, raw, sets):
    """Edges and comparison places mixed, unlabelled, in the written forms."""
    rng, chosen = random.Random(RNG), []
    for d, items in sets:
        fams = defaultdict(list)
        for it in items:
            fams[it["hfam"]].append(it)
        names = sorted(fams)
        rng.shuffle(names)
        for name in names[:PACKET]:
            it = rng.choice(fams[name])
            chosen.append((d, it["h"], it["spots"][0], 1))
            chosen.append((d, it["h"], it["spots"][1], 0))
    rng.shuffle(chosen)
    need = defaultdict(set)
    spans = []
    for d, h, j, _ in chosen:
        r = C.recs[h]
        cut = j if d > 0 else j + 1
        span = range(max(r.lo, cut - WINDOW), min(r.hi, cut + WINDOW))
        spans.append((r, cut, span))
        for i in span:
            need[r.pin].add(C.para(r, i)[2])
    forms = written_forms(raw, need) if need else {}
    rows, key = [], []
    for n, ((d, h, j, truth), (r, cut, span)) in enumerate(zip(chosen, spans), 1):
        parts = []
        for i in span:
            lo, hi, num = C.para(r, i)
            if i == lo and i != span[0]:
                parts.append("¶")
            if i == cut:
                parts.append("‖")
            row = forms.get((r.pin, num))
            parts.append(row[i - lo] if row and len(row) == hi - lo
                         else "[" + C.words[C.T[i]] + "]")
        rows.append({"item": n, "question": "begins" if d > 0 else "ends",
                     "text": " ".join(parts)})
        num, word = C.place(r, j)
        key.append({"item": n, "pin": r.pin, "paragraph": num, "word": word,
                    "is_witnessed_edge": truth})
    return rows, key


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def rounded(x):
    return None if x is None else round(x, 4)


MEASURES = (  # name, direction, side tested, fixed cue or learned words
    ("opening_cue", 1, "out", True),
    ("opening_word_before", 1, "out", False),
    ("opening_first_word", 1, "in", False),
    ("closing_word_after", -1, "out", False),
    ("closing_last_word", -1, "in", False))


def main(argv):
    if len(argv) != 3:
        print("usage: python3 -B frame.py RAW OUT", file=sys.stderr)
        return 2
    raw, out = Path(argv[1]), Path(argv[2])
    missing = [n for n in INPUTS if not (raw / n).is_file()]
    if missing:
        print("missing from RAW: " + ", ".join(missing), file=sys.stderr)
        return 2
    out.mkdir(parents=True, exist_ok=True)
    taken = [n for n in OUTPUTS if (out / n).exists()]
    if taken:
        print("OUT already holds: " + ", ".join(taken), file=sys.stderr)
        return 2

    checks = self_check()
    C, report = load(raw)
    T, cue = C.T, C.keys(CUE)
    known, exposed = known_pair(C, cue)
    events, tally = find_edges(C)
    groups = passages(C, events)

    # Set aside the example that suggested the question, with all its copies.
    fams = {frozenset((x.fam, y.fam)) for x in C.recs if x.pin == KNOWN[0]
            for y in C.recs if y.pin == KNOWN[1]}
    for g in groups:
        g["exposed"] = any(
            inside(exposed, events[i]["hb"]) or inside(exposed, events[i]["pos"])
            or frozenset((C.recs[events[i]["s"]].fam, C.recs[events[i]["h"]].fam)) in fams
            for i in g["all"])

    shared = defaultdict(list)
    for ev in events:
        for r, x, y in ((ev["h"], ev["hb"], ev["lb"]), (ev["s"], ev["pos"], ev["la"])):
            shared[r].append((min(x, y) - CLEAR, max(x, y) + CLEAR))
    zones = {r: merge(z) for r, z in shared.items()}

    # One row per passage edge.
    edge_rows = []
    for g in groups:
        ev = events[g["rep"]]
        d, H, S = ev["d"], C.recs[ev["h"]], C.recs[ev["s"]]
        brk, fa_out, fa_in = C.state(H, ev["hb"], d)
        hp, hw = C.place(H, ev["hb"])
        wp, ww = C.place(S, ev["pos"])
        side = ("outside" if T[ev["hb"] - d] in cue else
                "inside" if T[ev["hb"]] in cue else "none")
        g["row"] = {
            "direction": "opening" if d > 0 else "closing",
            "host_pin": H.pin, "host_family": H.fam, "host_panel": H.panel,
            "host_lang": H.lang, "host_split": H.split,
            "host_paragraph": hp, "host_word": hw,
            "witness_pin": S.pin, "witness_family": S.fam,
            "witness_edge": "record" if ev["top"] else "paragraph",
            "witness_paragraph": wp, "witness_word": ww,
            "matched_words": ev["words"], "differences": ev["skips"],
            "seed_families": ev["fams"], "at_host_paragraph_break": int(brk),
            "persian_outside": int(fa_out), "persian_inside": int(fa_in),
            "cue": side, "exposed": int(g["exposed"]),
            "host_families_in_group": len({C.recs[events[i]["h"]].fam for i in g["all"]}),
            "witness_families_in_group": len({C.recs[events[i]["s"]].fam for i in g["all"]})}
        edge_rows.append(g["row"])

    samples = (
        ("exact", lambda x: not x["differences"]),
        ("near", lambda x: x["differences"] > 0),
        ("strict", lambda x: x["witness_edge"] == "record"
         and x["matched_words"] >= STRICT_WORDS and x["seed_families"] <= STRICT_FAMILIES),
        ("within_host_paragraph", lambda x: not x["at_host_paragraph_break"]),
        ("at_host_paragraph_break", lambda x: x["at_host_paragraph_break"]),
        ("language_changes", lambda x: x["persian_outside"] != x["persian_inside"]),
        ("arabic_or_unmarked_both_sides",
         lambda x: not x["persian_outside"] and not x["persian_inside"]),
        ("persian_both_sides", lambda x: x["persian_outside"] and x["persian_inside"]))

    cache, rows, cue_rows, family_bits, status = {}, [], [], {}, {}
    for name, d, side, fixed in MEASURES:
        if (d, side) not in cache:
            cache[(d, side)] = build_items(C, events, groups, zones, d, side)
        items = cache[(d, side)]
        feats = [tuple(int(w in cue) for w in x["words"]) if fixed else x["words"]
                 for x in items]
        truth = [0] * len(items)
        folds = prepare(items, feats, "split")
        bits = score(feats, folds, truth)
        units = by_unit(bits, items)
        family_bits[name] = units

        def row(sample, chosen, group_by="hfam"):
            u = by_unit(chosen, items, group_by)
            enough = len(u) >= MIN_FAMILIES
            return {"measure": name, "sample": sample, "edges": len(chosen),
                    "units": len(u), "unit": "host family" if group_by == "hfam"
                    else "linked families", "bits": rounded(mean(u.values())) if enough
                    else None, "status": "described" if enough else "NO_DATA"}

        main_row = row("all", bits)
        if len(units) >= MIN_FAMILIES:
            observed = mean(units.values())
            p = shuffle_p(items, feats, folds, observed)
            main_row["p"] = round(p, 5)
            main_row["status"] = ("INFORMATIVE" if observed > 0 and p <= ALPHA
                                  else "NOT_SHOWN")
        if fixed:
            main_row["cue_at_edges"] = sum(feats[i][0] for i in bits)
            main_row["cue_at_other_places"] = sum(sum(feats[i][1:]) for i in bits)
        main_row["edges_without_matched_places"] = sum(
            events[g["rep"]]["d"] == d and not g["exposed"] for g in groups) - len(items)
        status[name] = main_row["status"]
        rows.append(main_row)
        for sample, keep in samples:
            rows.append(row(sample, {i: b for i, b in bits.items()
                                     if keep(groups[items[i]["g"]]["row"])}))
        links = Union()
        for x in items:
            links.join(x["hfam"], x["wfam"])
        for x in items:
            x["linked"] = links.root(x["hfam"])
        rows.append(row("grouped_by_linked_families", bits, "linked"))
        rows.append(row("no_shared_witness_family_in_fitting",
                        score(feats, prepare(items, feats, "split", True), truth)))
        across = score(feats, prepare(items, feats, "panel"), truth)
        for fit, test in (("BH", "BB"), ("BB", "BH")):
            rows.append(row("fitted_on_%s_tested_on_%s" % (fit, test),
                            {i: b for i, b in across.items()
                             if items[i]["panel"] == test}))
        for i, b in bits.items():
            groups[items[i]["g"]]["row"][name + "_bits"] = round(b, 4)
        if not fixed:
            at, total = Counter(f[0] for f in feats), Counter(w for f in feats for w in f)
            hosts = defaultdict(set)
            for x, f in zip(items, feats):
                hosts[f[0]].add(x["hfam"])
            for w, c in at.items():
                weight = CONTROLS * (c + 1) / (total[w] - c + CONTROLS)
                if c >= 3 and weight >= 1.5:
                    cue_rows.append({"measure": name, "word": C.words[w], "at_edges": c,
                                     "at_other_places": total[w] - c,
                                     "host_families": len(hosts[w]),
                                     "weight": round(weight, 3)})

    # From the cue to the edge.
    opening = [g for g in groups if events[g["rep"]]["d"] > 0]
    starts = {events[g["rep"]]["hb"] for g in opening if not g["exposed"]}
    repeats = {events[i]["hb"] for g in opening for i in g["all"]} - starts
    transitions = C.keys(TRANSITIONS)
    pairs = cue_pairs(C, cue, transitions, starts, repeats, exposed)
    speech = cue_pairs(C, C.keys(OTHER_SPEECH), transitions, starts, repeats, exposed)

    # Does the cue stay in the host or travel with the passage?
    kept = Counter()
    for g in opening:
        if g["exposed"]:
            continue
        stays = {C.recs[events[i]["h"]].fam for i in g["all"]
                 if T[events[i]["hb"] - 1] in cue}
        travels = any(T[events[i]["hb"]] in cue for i in g["all"])
        kept["passage_openings"] += 1
        kept["cue_stays_outside_only"] += bool(stays) and not travels
        kept["cue_travels_inside_only"] += travels and not stays
        kept["cue_does_both"] += bool(stays) and travels
        everyone = {C.recs[events[i]["h"]].fam for i in g["all"]}
        kept["same_passage_with_and_without_cue"] += bool(stays) and stays != everyone

    if status["opening_cue"] == "INFORMATIVE":
        equality = {n: compare(family_bits["opening_cue"], family_bits[n])
                    for n in ("closing_word_after", "closing_last_word")}
    else:
        equality = {"status": "NOT_APPLICABLE",
                    "reason": "the opening cue was not shown to be informative"}

    layout = {}
    for word in ("opening", "closing"):
        rs = [x for x in edge_rows if x["direction"] == word and not x["exposed"]]
        layout[word] = {"edges": len(rs), "at_host_paragraph_break":
                        sum(x["at_host_paragraph_break"] for x in rs)}

    reading, key = packet(C, raw, ((1, cache[(1, "out")]), (-1, cache[(-1, "out")])))
    usable = all(checks.values()) and not report["records_unusable"]
    result = {
        "usable": usable,
        "self_check": checks,
        "input": dict(report, cue_words_in_index=len(cue)),
        "answers": {
            "opening_cue": status["opening_cue"],
            "cue_against_non_speech_transitions": pairs["status"],
            "closing_word_after": status["closing_word_after"],
            "closing_last_word": status["closing_last_word"],
            "closing_compared_with_opening": equality},
        "cue_pairs": pairs,
        "other_speech_words_same_test_described_only": speech,
        "cue_stays_or_travels": dict(kept),
        "edges_at_host_paragraph_breaks": layout,
        "known_example_excluded_from_all_tests": known,
        "search": dict(tally),
        "settings": {k: globals()[k] for k in (
            "PANELS", "SEED", "STEPS", "MAX_FAMILIES", "MAX_HITS", "MIN_WORDS",
            "WALK_CAP", "HEADING", "VERSION", "SURROUND", "CLEAR", "CONTROLS",
            "WINDOW", "PERSIAN_MIN", "RARE", "MIN_TRAIN", "MIN_FAMILIES", "SHUFFLES",
            "ALPHA", "BOOT", "MARGIN", "STRICT_WORDS", "STRICT_FAMILIES", "RNG",
            "CUE", "OTHER_SPEECH", "TRANSITIONS", "PERSIAN")},
        "sha256": {n: digest(raw / n) for n in INPUTS}}

    with (out / "frame.json").open("w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
        f.write("\n")
    write_csv(out / "measures.csv", rows, (
        "measure", "sample", "edges", "unit", "units", "bits", "p", "status",
        "cue_at_edges", "cue_at_other_places", "edges_without_matched_places"))
    fields = ["direction", "host_pin", "host_family", "host_panel", "host_lang",
              "host_split", "host_paragraph", "host_word", "witness_pin",
              "witness_family", "witness_edge", "witness_paragraph", "witness_word",
              "matched_words", "differences", "seed_families",
              "at_host_paragraph_break", "persian_outside", "persian_inside", "cue",
              "exposed", "host_families_in_group", "witness_families_in_group"]
    write_csv(out / "edges.csv", edge_rows, fields + [m[0] + "_bits" for m in MEASURES])
    cue_rows.sort(key=lambda x: (x["measure"], -x["weight"], x["word"]))
    write_csv(out / "cues.csv", cue_rows, (
        "measure", "word", "at_edges", "at_other_places", "host_families", "weight"))
    write_csv(out / "reading.tsv", reading, ("item", "question", "text"), "\t")
    write_csv(out / "reading-key.csv", key, (
        "item", "pin", "paragraph", "word", "is_witnessed_edge"))

    print(json.dumps({"usable": usable, "answers": result["answers"]},
                     ensure_ascii=False, indent=1))
    print("CPU seconds: %.1f" % time.process_time())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
