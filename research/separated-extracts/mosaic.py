#!/usr/bin/env python3
"""Find short works mostly made of separated extracts from one longer work.

Usage: python3 -B mosaic.py RAW OUT

Offline, Python 3.9 standard library only. The rules are explained in mosaic.md.
Every rule is a constant below and none is changed by the data.
OUT/public holds catalogue numbers, coordinates and counts, never source words.
"""
import csv
import hashlib
import sys
import time
from array import array
from bisect import bisect_right
from collections import Counter, defaultdict, namedtuple
from math import comb
from pathlib import Path

PANELS = ("BB", "BH")          # short works and hosts; rarity uses every panel
MIN_S, MAX_S = 16, 300         # length of a short work, in written words
HOST_RATIO = 150               # host length, at least this percent of the short
K = 5                          # consecutive exact words in a seed
SEED_DF = 12                   # seeds found in more families are ignored
RARE_OTHER = 3                 # a rare seed is in at most this many other families
MAX_PLACES = 20                # a seed used more often in one record is a refrain
MIN_EXTRACT = 8                # exact words in an extract
MIN_RARE = 3                   # rare seeds in an extract, not used by an earlier one
APART = 20                     # extra host words that make two extracts separate
COVER = 60                     # percent of the short work found in the extracts
GAIN = 20                      # percent added to the best single passage
SLACK = 10                     # a single passage elsewhere this close is preferred
PLACE_SHARE = 80               # percent of an extract that makes another placement
GRID = (50, 60, 70, 80, 90)    # sensitivity only
MAX_RUNS = 600                 # exact runs compared for one pair of records
UNIT = 1000                    # one matched word outweighs any number of joins
PLANT_HOSTS, PLANT_WORDS, PLANT_MIN = 60, 15, 600
CLASSES = ("MOSAIC", "REPEATED", "ELSEWHERE", "SINGLE", "ABRIDGED", "WEAK")
RANK = {name: k for k, name in enumerate(CLASSES)}
RULES = ("MIN_S", "MAX_S", "HOST_RATIO", "K", "SEED_DF", "RARE_OTHER",
         "MAX_PLACES", "MIN_EXTRACT", "MIN_RARE", "APART", "COVER", "GAIN",
         "SLACK", "PLACE_SHARE", "MAX_RUNS", "PLANT_HOSTS", "PLANT_WORDS",
         "PLANT_MIN")

# These records suggested the question, so they are listed but never counted.
EXPOSED = ("BB00461", "BB00674", "BB00675")

# Planted items that should pass, with the order that should be reported.
# Every other planted item should fail.
EXPECT = {"two_same": "SAME", "two_reversed": "REVERSED", "three_same": "SAME",
          "three_rotated": "MIXED", "one_word_changed": "SAME"}

# Single shared passages already listed in seams.csv (all classes but COMMON):
# short work, host, and first and last paragraph and word in the host.
KNOWN = (
    ("BB00652", "BB00195", 14, 4, 17, 41), ("BB00674", "BB00461", 8, 33, 8, 70),
    ("BH04458", "BB00381", 1, 1, 4, 24), ("BB00525", "BB00080", 14, 59, 15, 65),
    ("BB00554", "BH00011", 60, 2, 62, 52), ("BB00569", "BB00651", 32, 42, 33, 73),
    ("BB00575", "BB00506", 104, 62, 105, 71), ("BH06088", "BH00703", 16, 1, 20, 22),
    ("BH09205", "BH00254", 47, 1, 48, 31), ("BH10130", "BH00004", 784, 39, 784, 74),
    ("BH10879", "BH01913", 2, 48, 2, 106), ("BH11123", "BB00659", 9, 1, 9, 41),
    ("BH11395", "BH00528", 11, 23, 11, 46), ("BH03905", "BH01110", 8, 29, 12, 31),
    ("BH06826", "BH00816", 8, 2, 14, 5), ("BH08455", "BH00263", 18, 41, 18, 140),
)

# A text to be tested, given as stretches of real records: (record, start, end).
Unit = namedtuple("Unit", "kind pieces ban source changed")


# ---------------------------------------------------------------- input

class Record:
    __slots__ = ("pin", "family", "panel", "lang", "split", "fam",
                 "toks", "pars", "ends")


def lines(path):
    with open(path, encoding="utf-8-sig", newline="\n") as handle:
        for line in handle:
            yield line.rstrip("\r\n")


def load(raw):
    """Read normalized words by number. Word 0 is unknown and matches nothing."""
    # Listed here so that a count of zero is still reported.
    note = Counter(dict.fromkeys((
        "records_unusable", "records_empty", "paragraph_ends_differ",
        "coordinates_from_records_tsv_only"), 0))
    canon, index = {}, {}
    for line in lines(raw / "forms-index.tsv"):
        cells = line.split("\t")
        if len(cells) >= 3 and cells[2].strip():
            canon[int(cells[0])] = index.setdefault(cells[2].strip(),
                                                    len(index) + 1)
    with open(raw / "records.csv", encoding="utf-8-sig", newline="") as handle:
        meta = {row["pin"]: row for row in csv.DictReader(handle)}
    recs, place, fams = [], {}, {}
    for line in lines(raw / "records.tsv"):
        cells = line.split()
        if not cells:
            continue
        note["records_tsv_rows"] += 1
        row = meta.get(cells[0])
        if row is None or cells[0] in place or len(cells) < 5:
            note["records_unusable"] += 1
            continue
        n = int(cells[4])
        ends = array("i", map(int, cells[5:5 + n]))
        ids = cells[5 + n:]
        total = ends[-1] if n else 0
        # The description allows for a separate total after the last ending.
        if len(ids) == total + 1 and int(ids[0]) == total:
            del ids[0]
        if len(ids) != total:
            note["records_unusable"] += 1
            continue
        if not total:
            note["records_empty"] += 1
            continue
        rec = Record()
        rec.pin, rec.family, rec.panel = cells[0], row["family"], row["panel"]
        rec.lang, rec.split = row["lang"], row["split"]
        rec.fam = fams.setdefault(rec.family, len(fams) + 1)
        rec.toks = array("i", [canon.get(int(c), 0) for c in ids])
        rec.ends, rec.pars = ends, array("i", range(1, n + 1))
        note["family_differs_between_files"] += rec.family != cells[1]
        note["word_count_differs_from_csv"] += row["words"] != str(total)
        note["words"] += total
        note["unknown_words"] += rec.toks.count(0)
        place[rec.pin] = len(recs)
        recs.append(rec)
    if not recs:
        raise SystemExit("no usable rows in records.tsv")
    note["records_used"], note["families"] = len(recs), len(fams)
    return recs, place, note


def paragraphs(raw, recs, place, note):
    """Take paragraph numbers from forms.tsv and check that words line up."""
    pars, ends, seen = {}, {}, {}
    steady = clash = 0
    for line in lines(raw / "forms.tsv"):
        cells = line.split("\t")
        pin = cells[0]
        if pin not in place:
            continue
        words = [w for w in cells[2:] if w.strip()]
        if not words:
            continue
        if pin not in ends:
            pars[pin], ends[pin] = array("i"), array("i")
        start = ends[pin][-1] if ends[pin] else 0
        pars[pin].append(int(cells[1]))
        ends[pin].append(start + len(words))
        # One written form should always carry the same normalized word.
        for word, t in zip(words, recs[place[pin]].toks[start:start + len(words)]):
            if seen.setdefault(word, t) == t:
                steady += 1
            else:
                clash += 1
    note["written_words_with_steady_number"] = steady
    note["written_words_with_other_number"] = clash
    for rec in recs:
        mine = ends.get(rec.pin)
        if mine and mine[-1] == len(rec.toks):
            note["paragraph_ends_differ"] += set(mine) != set(rec.ends) - {0}
            rec.pars, rec.ends = pars[rec.pin], mine
        else:
            note["coordinates_from_records_tsv_only"] += 1


def locate(rec, k):
    """Paragraph and word, both from 1, of the word at offset k."""
    at = bisect_right(rec.ends, k)
    return rec.pars[at], k - (rec.ends[at - 1] if at else 0) + 1


def span(rec, a, b):
    return locate(rec, a) + locate(rec, b - 1)


# ---------------------------------------------------------------- texts tested

def words_of(recs, unit):
    out = array("i")
    for i, a, b in unit.pieces:
        out.extend(recs[i].toks[a:b])
    if unit.changed:
        for q in range(PLANT_WORDS // 2, len(out), PLANT_WORDS):
            out[q] = 0
    return out


def make_units(recs, exposed):
    """Real short works, two kinds of re-paired halves, and planted items."""
    short = [i for i, r in enumerate(recs)
             if r.panel in PANELS and MIN_S <= len(r.toks) <= MAX_S]
    units, pools = [], defaultdict(list)
    for i in short:
        rec, n = recs[i], len(recs[i].toks)
        ban = frozenset((rec.fam,))
        units.append(Unit("work", ((i, 0, n),), ban, i, False))
        if rec.family not in exposed:
            units.append(Unit("swapped", ((i, n // 2, n), (i, 0, n // 2)),
                              ban, i, False))
            pools[rec.panel, rec.lang].append(i)

    # First half of one work, second half of another of about the same length.
    for key in sorted(pools):
        pool = sorted(pools[key], key=lambda i: (len(recs[i].toks), recs[i].pin))
        for at, i in enumerate(pool):
            for step in range(1, len(pool)):
                j = pool[(at + step) % len(pool)]
                if recs[j].fam != recs[i].fam:
                    n, m = len(recs[i].toks), len(recs[j].toks)
                    units.append(Unit("chimera", ((i, 0, n // 2), (j, m // 2, m)),
                                      frozenset((recs[i].fam, recs[j].fam)),
                                      i, False))
                    break

    size = PLANT_WORDS
    for panel in PANELS:
        order = sorted((i for i, r in enumerate(recs)
                        if r.panel == panel and len(r.toks) >= PLANT_MIN
                        and r.family not in exposed),
                       key=lambda i: hashlib.sha256(
                           ("mosaic|" + recs[i].pin).encode()).hexdigest())
        hosts, used = [], set()
        for i in order:
            if recs[i].fam not in used and len(hosts) < PLANT_HOSTS:
                used.add(recs[i].fam)
                hosts.append(i)
        if len(hosts) < 2:
            continue
        for at, i in enumerate(hosts):
            n, mate = len(recs[i].toks), hosts[(at + 1) % len(hosts)]
            a, m = n // 5, 3 * len(recs[mate].toks) // 5
            x, y, z = ((i, k * n // 5, k * n // 5 + size) for k in (1, 2, 3))
            plans = (
                ("two_same", (x, z)), ("two_reversed", (z, x)),
                ("three_same", (x, y, z)), ("three_rotated", (y, z, x)),
                ("one_word_changed", (x, z)),
                ("adjacent", ((i, a, a + 2 * size),)),
                ("adjacent_swapped", ((i, a + size, a + 2 * size), x)),
                ("ten_apart", (x, (i, a + size + 10, a + 2 * size + 10))),
                ("two_hosts", (x, (mate, m, m + size))))
            for name, pieces in plans:
                units.append(Unit("plant_" + name, pieces, frozenset(), i,
                                  name == "one_word_changed"))
    return units


# ---------------------------------------------------------------- index

def grams(t):
    """One hash per run of K words; None where a word is unknown."""
    rows = zip(*(t[k:] for k in range(K)))
    if 0 in t:
        return (None if 0 in row else hash(row) for row in rows)
    return map(hash, rows)


def index_grams(recs, units):
    number, planted = {}, set()
    for unit in units:
        plant = unit.kind.startswith("plant_")
        for h in grams(words_of(recs, unit)):
            if h is not None:
                g = number.setdefault(h, len(number))
                if plant:
                    planted.add(g)
    return number, planted


def scan(recs, number, planted):
    """Every place of every seed, with its family count over all panels."""
    df = array("i", [0]) * len(number)
    last = array("i", [0]) * len(number)
    hit_gram, hit_rec, hit_pos = array("i"), array("i"), array("i")
    get = number.get
    for i in sorted(range(len(recs)), key=lambda i: recs[i].fam):
        fam, local = recs[i].fam, defaultdict(list)
        for p, h in enumerate(grams(recs[i].toks)):
            g = get(h)
            if g is not None:
                local[g].append(p)
        for g, spots in local.items():
            if last[g] != fam:
                last[g] = fam
                df[g] += 1
            # A refrain counts towards family frequency but gives no location.
            for p in (spots if len(spots) <= MAX_PLACES else (-1,)):
                hit_gram.append(g)
                hit_rec.append(i)
                hit_pos.append(p)
    posts = defaultdict(list)
    for k, g in enumerate(hit_gram):
        if 2 <= df[g] <= SEED_DF or (df[g] == 1 and g in planted):
            posts[g].append(k)
    return dict(posts), hit_rec, hit_pos


# ---------------------------------------------------------------- comparison
# A run is (start, end) in the short work and (start, end) in the host.

def exact_runs(s, h, spots):
    """Longest exact runs through the shared seeds, checked word by word."""
    out, reach = [], {}
    for q, p in sorted(spots):
        d = p - q
        if reach.get(d, 0) > q or s[q:q + K] != h[p:p + K]:
            continue
        a, b = q, q + K
        while a and a + d and s[a - 1] and s[a - 1] == h[a - 1 + d]:
            a -= 1
        while b < len(s) and b + d < len(h) and s[b] and s[b] == h[b + d]:
            b += 1
        reach[d] = b
        out.append((a, b, a + d, b + d))
    return sorted(out)


def skipped(x, y):
    """Host words between two spans, in either order, beyond those between them
    in the short work. x must not start after y in the short work."""
    return max(y[2] - x[3], x[2] - y[3]) - max(0, y[0] - x[1])


def chain(runs, near_only):
    """Most matched words, then fewest separations, then earliest placement.

    Also returns how many different choices of runs do equally well."""
    score, back, ways = [], [], []
    for j, y in enumerate(runs):
        best, prev, count = (y[1] - y[0]) * UNIT, -1, 1
        for i in range(j):
            x = runs[i]
            fresh = y[1] - max(x[1], y[0])
            if x[0] >= y[0] or fresh < K:
                continue
            near = skipped(x, y) < APART
            if near_only and not near:
                continue
            value = score[i] + fresh * UNIT - (not near)
            if value > best:
                best, prev, count = value, i, ways[i]
            elif value == best:
                count += ways[i]
        score.append(best)
        back.append(prev)
        ways.append(count)
    top = max(score)
    at, path = score.index(top), []
    while at >= 0:
        path.append(runs[at])
        at = back[at]
    return path[::-1], sum(w for s, w in zip(score, ways) if s == top)


def regions(path):
    """Join neighbouring runs unless the host skips APART words or more."""
    out = []
    for run in path:
        if out and skipped(out[-1][-1], run) < APART:
            out[-1].append(run)
        else:
            out.append([run])
    return out


def bounds(group):
    return (min(r[0] for r in group), max(r[1] for r in group),
            min(r[2] for r in group), max(r[3] for r in group))


def covered(group):
    return {q for r in group for q in range(r[0], r[1])}


def sites(spans):
    """Number the separate host neighbourhoods, also for non-neighbours."""
    out = []
    for k, y in enumerate(spans):
        joined = {out[m] for m in range(k) if skipped(spans[m], y) < APART}
        new = min(joined) if joined else k
        out = [new if s in joined else s for s in out] + [new]
    return out


def placements(words, box, runs):
    """Host starts of every place that holds most of one extract."""
    hits = sorted((r[2] - r[0], r[0], r[1]) for r in runs
                  if words.intersection(range(r[0], r[1])))
    out, held, first, last = [], set(), None, None
    for shift, s, t in hits + [(None, 0, 0)]:
        if first is not None and (shift is None or shift - last >= APART):
            if 100 * len(held) >= PLACE_SHARE * len(words):
                out.append(first + box[0])
            held, first = set(), None
        if shift is not None:
            first = shift if first is None else first
            last = shift
            held |= words.intersection(range(s, t))
    return out or [box[2]]


def order_of(places):
    """Order in the host, allowing every placement of every extract."""
    def rising(options):
        last = -1
        for spots in options:
            later = [p for p in spots if p > last]
            if not later:
                return False
            last = min(later)
        return True

    same, back = rising(places), rising(places[::-1])
    if same and back:
        return "EITHER"
    return "SAME" if same else "REVERSED" if back else "MIXED"


class Search:
    def __init__(self, recs, number, posts, hit_rec, hit_pos):
        self.recs, self.number, self.posts = recs, number, posts
        self.hit_rec, self.hit_pos = hit_rec, hit_pos
        self.cache, self.capped = {}, 0

    def holders(self, g):
        found = self.cache.get(g)
        if found is None:
            found = self.cache[g] = frozenset(
                self.recs[self.hit_rec[k]].fam for k in self.posts.get(g, ()))
        return found

    def measure(self, group, ids, ban, seen):
        """Words, shared seeds, rare seeds, new rare seeds, and the verdict."""
        words, shared = covered(group), set()
        for a, b, _, _ in group:
            shared.update(ids[a:b - K + 1])
        shared.discard(None)
        rare = {g for g in shared
                if 0 < len(self.holders(g) - ban) <= RARE_OTHER}
        fresh = rare - seen
        good = (len(words) >= MIN_EXTRACT and len(fresh) >= MIN_RARE
                and 2 * len(rare) >= len(shared))
        return words, shared, rare, fresh, good

    def reconstruct(self, unit, i, role, n, ids, found):
        whole, ways = chain(found, False)
        alone, _ = chain(found, True)
        parts, seen = [], set()
        for group in regions(whole):
            words, shared, rare, fresh, good = self.measure(
                group, ids, unit.ban, seen)
            if good:
                seen |= rare
                box = bounds(group)
                parts.append({
                    "box": box, "words": words, "shared": len(shared),
                    "rare": len(rare), "fresh": len(fresh),
                    "holders": set().union(*map(self.holders, rare)) - unit.ban,
                    "places": placements(words, box, found)})
        site = sites([x["box"] for x in parts])
        gaps = [skipped(parts[a]["box"], parts[b]["box"])
                for b in range(len(parts)) for a in range(b) if site[a] != site[b]]
        box = bounds(alone)
        return {
            "source": unit.source, "host": i, "role": role, "n": n,
            "matched": len(set().union(*(x["words"] for x in parts))),
            "raw": len(covered(whole)), "alone": len(covered(alone)),
            "alone_box": box,
            "specific": self.measure(alone, ids, unit.ban, set())[4],
            "thinned": (box[3] - box[2]) - (box[1] - box[0]) >= APART,
            "parts": parts, "sites": len(set(site)),
            "fixed": len({s for s, x in zip(site, parts) if len(x["places"]) == 1}),
            "gap": min(gaps, default=0), "ways": ways,
            "order": order_of([x["places"] for x in parts]) if len(parts) > 1 else "",
            "joint": len(set.intersection(*(x["holders"] for x in parts)))
            if parts else 0}

    def examine(self, unit):
        """Compare one text with every record that shares enough seeds."""
        recs, t = self.recs, words_of(self.recs, unit)
        n = len(t)
        ids = [self.number.get(h) for h in grams(t)]
        spots = defaultdict(list)
        for q, g in enumerate(ids):
            for k in self.posts.get(g, ()):
                i, p = self.hit_rec[k], self.hit_pos[k]
                if p >= 0 and recs[i].fam not in unit.ban:
                    spots[i].append((q, p))
        links, sources = [], {}
        for i in sorted(spots):
            if len({q for q, _ in spots[i]}) < MIN_RARE:
                continue
            host = recs[i]
            found = exact_runs(t, host.toks, spots[i])
            if len(found) > MAX_RUNS:
                self.capped += 1
                found = sorted(sorted(found, key=lambda r: (r[0] - r[1], r))[:MAX_RUNS])
            role = ("TWIN" if 100 * len(host.toks) < HOST_RATIO * n
                    else "HOST" if host.panel in PANELS else "OTHER")
            if role == "HOST":
                for run in found:
                    if self.measure([run], ids, unit.ban, set())[4]:
                        sources.setdefault(host.family, set()).update(
                            range(run[0], run[1]))
            if 100 * len(covered(found)) >= GRID[0] * n:
                links.append(self.reconstruct(unit, i, role, n, ids, found))
        for x in links:
            x["elsewhere"] = max((y["alone"] for y in links
                                  if y is not x and y["role"] != "TWIN"), default=0)
        return links, sources


def grade(x, level):
    """Class of one link when at least `level` percent must be covered."""
    n = x["n"]
    if x["role"] != "HOST":
        return ""
    if (x["sites"] >= 2 and 100 * x["matched"] >= level * n
            and 100 * (x["matched"] - x["alone"]) >= GAIN * n):
        if x["fixed"] < 2:
            return "REPEATED"
        if 100 * x["elsewhere"] >= 100 * x["matched"] - SLACK * n:
            return "ELSEWHERE"
        return "MOSAIC"
    if 100 * x["alone"] >= level * n and x["specific"]:
        return "ABRIDGED" if x["thinned"] else "SINGLE"
    return "WEAK" if 100 * max(x["raw"], x["alone"]) >= level * n else ""


def mixture(sources):
    """Greedy cover of a short work by extracts from different families."""
    left, got, used = dict(sources), set(), []
    while left:
        name = min(left, key=lambda f: (-len(left[f] - got), f))
        if len(left[name] - got) < MIN_EXTRACT:
            break
        got |= left.pop(name)
        used.append(name)
    return used, got


# ---------------------------------------------------------------- counting

def groups(pairs):
    parent = {}

    def root(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b in sorted(pairs):
        ra, rb = root(a), root(b)
        if ra != rb:
            parent[max(ra, rb)] = min(ra, rb)
    out = defaultdict(list)
    for x in sorted(parent):
        out[root(x)].append(x)
    return list(out.values())


def votes(recs, found):
    """One link per linked family group: the one with most matched words."""
    member, best = {}, {}
    pairs = {(recs[x["source"]].family, recs[x["host"]].family) for x in found}
    for k, fams in enumerate(groups(pairs)):
        for f in fams:
            member[f] = k
    for x in sorted(found, key=lambda x: (-x["matched"], recs[x["source"]].pin,
                                          recs[x["host"]].pin)):
        best.setdefault(member[recs[x["source"]].family], x)
    return list(best.values())


def tail(w, c):
    """Chance of w or more out of w + c when both sides are equally likely."""
    return sum(comb(w + c, k) for k in range(w, w + c + 1)) / 2 ** (w + c)


# ---------------------------------------------------------------- output

def write_csv(path, header, body):
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(body)


def percent(part, n):
    return "%.1f" % (100 * part / n)


def file_hash(path):
    found = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            found.update(block)
    return found.hexdigest()


def check_known(recs, place, by_pair, tested):
    """Are the single passages in seams.csv still seen as single passages?"""
    body = []
    for s, h, p0, w0, p1, w1 in KNOWN:
        x = by_pair.get((s, h))
        if s not in place or h not in place:
            body.append((s, h, "absent", "", ""))
        elif place[s] not in tested:
            body.append((s, h, "length outside range", "", ""))
        elif x is None:
            body.append((s, h, "under %d percent" % GRID[0], "", ""))
        else:
            a = span(recs[x["host"]], x["alone_box"][2], x["alone_box"][3])
            body.append((s, h, grade(x, COVER) or "UNCLASSED",
                         percent(x["alone"], x["n"]),
                         int(a[:2] <= (p1, w1) and a[2:] >= (p0, w0))))
    return body


def main(raw, out):
    began = time.process_time()
    raw, public = Path(raw), Path(out) / "public"
    recs, place, note = load(raw)
    paragraphs(raw, recs, place, note)
    exposed = {recs[place[p]].family for p in EXPOSED if p in place}
    units = make_units(recs, exposed)
    number, planted = index_grams(recs, units)
    search = Search(recs, number, *scan(recs, number, planted))

    tested, reached, right = Counter(), Counter(), Counter()
    class_of, passes = defaultdict(dict), defaultdict(list)
    at_level, by_pair = defaultdict(set), {}
    link_rows, extract_rows, control_rows, mixed_rows = [], [], [], []
    for unit in units:
        links, sources = search.examine(unit)
        src, kind = recs[unit.source], unit.kind
        if kind == "work":
            for x in links:
                by_pair[src.pin, recs[x["host"]].pin] = x
            rows = describe(recs, exposed, links)
            link_rows += rows[0]
            extract_rows += rows[1]
            used, got = mixture(sources)
            n = len(src.toks)
            if (len(used) > 1 and 100 * len(got) >= COVER * n
                    and 100 * max(map(len, sources.values())) < COVER * n):
                mixed_rows.append((src.pin, src.family, src.panel, src.lang, n,
                                   percent(len(got), n),
                                   percent(max(map(len, sources.values())), n),
                                   len(used), " ".join(used)))
            if src.family in exposed:
                kind = "work_exposed"
        if kind != "work_exposed":
            links = [x for x in links if recs[x["host"]].family not in exposed]
        good = [x for x in links if grade(x, COVER) == "MOSAIC"]
        best = min(links, default=None, key=lambda x: (
            RANK.get(grade(x, COVER), 99), -x["matched"], x["host"]))
        name = (grade(best, COVER) if best else "") or "NONE"
        tested[kind] += 1
        reached[kind, name] += 1
        class_of[kind][unit.source] = name
        passes[kind] += good
        for level in GRID:
            if any(grade(x, level) == "MOSAIC" for x in links):
                at_level[kind, level].add(src.family)
        plant = kind[6:] if kind.startswith("plant_") else ""
        if plant:
            ok = not good
            if plant in EXPECT:
                ok = any(x["host"] == unit.source and x["order"] == EXPECT[plant]
                         for x in good)
            right[kind] += ok
        if plant or (good and kind in ("swapped", "chimera")):
            control_rows.append((
                kind, " + ".join("%s:%d.%d-%d.%d" % ((recs[i].pin,)
                                                     + span(recs[i], a, b))
                                 for i, a, b in unit.pieces),
                name, recs[best["host"]].pin if best else "",
                best["order"] if best else "", int(ok) if plant else ""))

    # ---- summary
    table = [("rule", r, globals()[r]) for r in RULES]
    for f in ("records.csv", "forms.tsv", "forms-index.tsv", "records.tsv"):
        table.append(("input_sha256", f, file_hash(raw / f)))
    table += [("input", k, v) for k, v in sorted(note.items())]
    table.append(("input", "pairs_with_runs_capped", search.capped))
    for kind in sorted(tested):
        if kind.startswith("plant_"):
            want = "should_pass" if kind[6:] in EXPECT else "should_fail"
            table.append(("planted_" + want, kind[6:] + " tested", tested[kind]))
            table.append(("planted_" + want, kind[6:] + " correct", right[kind]))
    known = check_known(recs, place, by_pair,
                        set(class_of["work"]) | set(class_of["work_exposed"]))
    table += [("known_single_passages", "listed", len(known))]
    table += [("known_single_passages", k, v)
              for k, v in sorted(Counter(row[2] for row in known).items())]
    table.append(("known_single_passages", "location agrees",
                  sum(row[4] == 1 for row in known)))
    for kind in ("work", "chimera", "swapped", "work_exposed"):
        table.append(("texts", kind + " tested", tested[kind]))
        for name in CLASSES + ("NONE",):
            table.append(("texts", kind + " " + name, reached[kind, name]))
    pairs = Counter((class_of["work"][i], name)
                    for i, name in class_of["swapped"].items())
    table += [("work_class>swapped_class", a + ">" + b, v)
              for (a, b), v in sorted(pairs.items())]
    count = {}
    for kind in ("work", "chimera"):
        chosen = votes(recs, passes[kind])
        count[kind] = len(chosen)
        table.append(("result", kind + " MOSAIC short families",
                      len(at_level[kind, COVER])))
        table.append(("result", kind + " MOSAIC family groups", len(chosen)))
        orders = Counter(x["order"] for x in chosen)
        for name in ("SAME", "REVERSED", "MIXED", "EITHER"):
            table.append(("result", kind + " groups " + name, orders[name]))
    table.append(("result", "p_one_sided_work_over_chimera",
                  "%.4g" % tail(count["work"], count["chimera"])))
    ways = Counter(recs[x["source"]].panel + "<" + recs[x["host"]].panel
                   for x in votes(recs, passes["work"]))
    table += [("result", "work groups short<host " + k, v)
              for k, v in sorted(ways.items())]
    for level in GRID:
        for kind in ("work", "chimera"):
            table.append(("sensitivity", "%s families at %d percent" % (kind, level),
                          len(at_level[kind, level])))
    for least in (APART, 50, 200):
        table.append(("sensitivity", "work groups at least %d words apart" % least,
                      len(votes(recs, [x for x in passes["work"]
                                       if x["gap"] >= least]))))
    table.append(("no_control", "works covered only by several host families",
                  len(mixed_rows)))

    public.mkdir(parents=True, exist_ok=True)
    write_csv(public / "summary.csv", ("section", "item", "value"), table)
    write_csv(public / "links.csv", LINK_HEADER, sorted(
        link_rows, key=lambda r: (RANK[r[0]],) + r[2:3] + r[8:9]))
    write_csv(public / "extracts.csv", EXTRACT_HEADER, sorted(
        extract_rows, key=lambda r: (RANK[r[0]],) + r[2:5]))
    write_csv(public / "controls.csv", (
        "kind", "pieces", "class", "host_pin", "order", "correct"), control_rows)
    write_csv(public / "known.csv", (
        "s_pin", "h_pin", "class", "single_pct", "location_agrees"), known)
    write_csv(public / "mixed.csv", (
        "s_pin", "s_family", "s_panel", "s_lang", "s_words", "covered_pct",
        "best_family_pct", "families_used", "families"), mixed_rows)
    print("works tested:", tested["work"], "MOSAIC groups:", count["work"],
          "re-paired groups:", count["chimera"])
    print("cpu seconds: %.1f" % (time.process_time() - began))


LINK_HEADER = (
    "class", "exposed", "s_pin", "s_family", "s_panel", "s_lang", "s_split",
    "s_words", "h_pin", "h_family", "h_panel", "h_lang", "h_split", "h_words",
    "covered_pct", "single_pct", "elsewhere_single_pct", "extracts",
    "host_sites", "sites_placed_once", "order", "least_words_apart",
    "equal_choices", "families_with_all_extracts", "rival_mosaic_families",
    "same_length_copies", "single_par", "single_word", "single_end_par",
    "single_end_word")
EXTRACT_HEADER = (
    "class", "exposed", "s_pin", "h_pin", "extract", "order_in_host",
    "s_par", "s_word", "s_end_par", "s_end_word",
    "h_par", "h_word", "h_end_par", "h_end_word",
    "exact_words", "shared_seeds", "rare_seeds", "new_rare_seeds",
    "places_in_host", "families_with_extract")


def describe(recs, exposed, links):
    """Rows for one real short work: every classed link, and its extracts."""
    link_rows, extract_rows = [], []
    copies = len({recs[y["host"]].family for y in links if y["role"] == "TWIN"
                  and 100 * y["alone"] >= COVER * y["n"]})
    good = [y for y in links if grade(y, COVER) == "MOSAIC"]
    for x in links:
        name = grade(x, COVER)
        if not name:
            continue
        s, h, n = recs[x["source"]], recs[x["host"]], x["n"]
        seen = int(s.family in exposed or h.family in exposed)
        rivals = {recs[y["host"]].family for y in good} - {h.family}
        link_rows.append((
            name, seen, s.pin, s.family, s.panel, s.lang, s.split, n,
            h.pin, h.family, h.panel, h.lang, h.split, len(h.toks),
            percent(x["matched"], n), percent(x["alone"], n),
            percent(x["elsewhere"], n), len(x["parts"]), x["sites"], x["fixed"],
            x["order"], x["gap"] if x["sites"] > 1 else "", min(x["ways"], 9999),
            x["joint"], len(rivals), copies)
            + span(h, x["alone_box"][2], x["alone_box"][3]))
        if name not in ("MOSAIC", "REPEATED", "ELSEWHERE"):
            continue
        by_host = sorted(range(len(x["parts"])),
                         key=lambda k: x["parts"][k]["box"][2:])
        for k, part in enumerate(x["parts"]):
            a, b, p, e = part["box"]
            extract_rows.append(
                (name, seen, s.pin, h.pin, k + 1, by_host.index(k) + 1)
                + span(s, a, b) + span(h, p, e)
                + (len(part["words"]), part["shared"], part["rare"],
                   part["fresh"], len(part["places"]), len(part["holders"])))
    return link_rows, extract_rows


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: python3 -B mosaic.py RAW OUT")
    main(sys.argv[1], sys.argv[2])
