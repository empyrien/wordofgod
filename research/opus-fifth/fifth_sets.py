"""Test 3 of plan.md: the words that two explanation passages share, and the same for plain passages.

Everything up to the finished list of sets ignores order. Only status() looks at it.
"""
from array import array
from bisect import bisect_left, bisect_right
from collections import Counter

import fifth_stats as S
from fifth_words import F_WAW

SIZE, STARTS = 240, (1, 81, 161)     # words in a window, words after the explanation word
QUIET, GRID = 400, 80                # no explanation word this long before a plain window, and its raster
COMMON = 100                         # listed words stand in at most this many works, counted in the windows
GAP, LEAST, MOST = 6, 5, 8           # words apart, words in a set
STOCK_WORDS, STOCK_WORKS, STOCK_BAB = 4, 24, 9
SAME = 3                             # sets that share this many words are one
LEAST_IN_STEP, LEAST_PLAIN = 40, 200
KINDS = ("explained", "plain")


# Windows

def explanation_windows(study):
    """record -> first words of its windows, and how many windows would run past the end of a record."""
    t, out, short = study.t, {}, Counter()
    for _, last in study.marks:
        r = t.record(last)
        for step in STARTS:
            start = last + step
            if start + SIZE <= t.start[r + 1]:
                out.setdefault(r, set()).add(start)
            else:
                short[t.author[r], t.language[r]] += 1
    return {r: sorted(x) for r, x in sorted(out.items())}, short


def plain_windows(study, wanted):
    """As many windows without explanation words, by hash, for each author and language.

    wanted: (author, language) -> number. Returns the windows and what is missing where a class has too few.
    """
    t, pool = study.t, {}
    for r in range(t.records):
        name = (t.author[r], t.language[r])
        if wanted.get(name):
            lo = t.start[r]
            for start in range(lo, t.start[r + 1] - SIZE + 1, GRID):
                if not study.marks_in(max(lo, start - QUIET), start + SIZE - 1):
                    pool.setdefault(name, []).append((S.digest("plain", t.pins[r], start - lo + 1), r, start))
    out, missing, offered = {}, {}, {}
    for name in sorted(wanted):
        rows = sorted(pool.get(name, ()))
        offered[name] = len(rows)
        missing[name] = max(0, wanted[name] - len(rows))
        for _, r, start in rows[:wanted[name]]:
            out.setdefault(r, []).append(start)
    return {r: sorted(x) for r, x in sorted(out.items())}, missing, offered


def by_class(study, windows):
    out = Counter()
    for r, starts in windows.items():
        out[study.t.author[r], study.t.language[r]] += len(starts)
    return out


def covered(starts):
    """The words that lie in some window of one record, as [first, end) stretches."""
    out = []
    for s in starts:
        if out and s <= out[-1][1]:
            out[-1][1] = s + SIZE
        else:
            out.append([s, s + SIZE])
    return out


class Shared:
    def __init__(self, study, runs, windows, cut=None, key=None):
        """windows: kind -> record -> first words. cut and key may be altered copies, for the planted check."""
        self.s, self.runs, self.windows = study, runs, windows
        self.cut, self.key = cut or study.cut, key or study.key
        t = study.t
        works = {}
        for kind in KINDS:
            for r, starts in windows[kind].items():
                held = works.setdefault(t.work[r], set())
                for lo, hi in covered(starts):
                    held.update(self.cut[lo:hi])
        self.in_windows = Counter()
        for held in works.values():
            self.in_windows.update(held)
        self.words_in, self.stock_memo, self.all_spots, self.starts = {}, {}, None, {}
        self.record_of = array("H")
        for r in range(t.records):
            self.record_of.extend([r] * (t.start[r + 1] - t.start[r]))

    def listed(self, r, c):
        """May this cut form be listed for a window of record r? (Two works are given by the pair itself.)"""
        return c and self.in_windows[c] <= COMMON and self.s.rate[self.s.t.author[r]][c]

    def _places(self, r, starts):
        rate, few, cut = self.s.rate[self.s.t.author[r]], self.in_windows, self.cut
        for lo, hi in covered(starts):
            for i in range(lo, hi):
                c = cut[i]
                if c and rate[c] and few[c] <= COMMON:
                    yield i, c

    # Pairs of records

    def pairs(self, kind):
        """Yield (record, record, [(word in one, word in the other, cut form)]) for records of unrelated works."""
        t, windows, record_of, post = self.s.t, self.windows[kind], self.record_of, {}
        for r, starts in windows.items():
            for i, c in self._places(r, starts):
                if c in post:
                    post[c].append(i)
                else:
                    post[c] = array("I", [i])
        for a, starts in windows.items():
            hits, end, work = {}, t.start[a + 1], t.work[a]
            for i, c in self._places(a, starts):
                places = post[c]
                for j in places[bisect_left(places, end):]:
                    b = record_of[j]
                    if b in hits:
                        hits[b].append((i, j, c))
                    else:
                        hits[b] = [(i, j, c)]
            for b in sorted(hits):
                if len(hits[b]) >= LEAST and t.work[b] != work:
                    yield a, b, hits[b]

    def matches(self, a, b):
        """The same for two records alone, for the planted check."""
        spots = {}
        for j, c in self._places(b, self.starts[b]):
            spots.setdefault(c, []).append(j)
        return [(i, j, c) for i, c in self._places(a, self.starts[a]) for j in spots.get(c, ())]

    def _different(self, start):
        memo = self.words_in
        if start not in memo:
            if len(memo) > 4000:
                memo.clear()
            memo[start] = {k for k in self.key[start:start + SIZE] if k}
        return memo[start]

    def alike(self, sa, sb):
        """Are more than a quarter of all the different words of the two windows shared?"""
        a, b = self._different(sa), self._different(sb)
        both = len(a & b)
        return 4 * both > len(a) + len(b) - both

    def choose(self, matches):
        """(listed words, chosen words) for the matches inside two windows, or None if fewer than five stay."""
        often = Counter(c for _, _, c in matches)
        few, name = self.in_windows, self.s.cuts
        once = sorted((few[c], name[c], i, j, c) for i, j, c in matches if often[c] == 1)
        kept = []
        for _, _, i, j, c in once:
            if all(abs(i - x) >= GAP and abs(j - y) >= GAP for _, x, y in kept):
                kept.append((c, i, j))
                if len(kept) == MOST:
                    break
        if len(kept) < LEAST:
            return None
        return [(c, i, j) for _, _, i, j, c in once], kept

    def is_list(self, once):
        """Do three of the listed words stand in a row joined by و in either window?

        Chosen words are at least six words apart, so three of them can never stand in a row. The check
        therefore uses all the words listed before the spacing.
        """
        flag, form, joined = self.s.flag_form, self.s.t.form, self.s.joined_form
        for side in (1, 2):
            places = {row[side] for row in once}
            for i in places:
                chain, at = 1, i
                while chain < 3:
                    if at + 1 in places and joined[form[at + 1]]:
                        at += 1
                    elif at + 2 in places and flag[form[at + 1]] & F_WAW:
                        at += 2
                    else:
                        break
                    chain += 1
                if chain == 3:
                    return True
        return False

    def is_stock(self, words, works):
        """Do four of the words stand within 240 words in more than 24 other works, or nine of the Báb's?"""
        name = tuple(sorted(words))
        if name not in self.stock_memo:
            self.stock_memo[name] = self._works_with(name)
        held = self.stock_memo[name] - set(works)
        if len(held) > STOCK_WORKS:
            return True
        t = self.s.t
        return len({w for w in held if any(t.author[r] == "BB" for r in self.s.members[w])}) > STOCK_BAB

    def _works_with(self, words):
        if self.all_spots is None:
            t, rate = self.s.t, self.s.rate
            wanted = bytearray(max(v) for v in zip(*rate.values()))
            self.all_spots = {}
            for i, c in enumerate(self.cut):
                if c and wanted[c]:
                    if c in self.all_spots:
                        self.all_spots[c].append(i)
                    else:
                        self.all_spots[c] = array("I", [i])
        return near_works(self.s.t, [self.all_spots.get(c, ()) for c in words], STOCK_WORDS, SIZE)

    def quality(self, words):
        """The largest set first, then the rarest. The last two parts only settle ties."""
        few = sorted(self.in_windows[c] for c, _, _ in words)
        return -len(words), sum(few), few, sorted(self.s.cuts[c] for c, _, _ in words), \
            min((i, j) for _, i, j in words)

    def examine(self, a, b, matches, tally):
        """The best set of two records, or None. Works that share an unannounced run are skipped."""
        t, runs = self.s.t, self.runs
        wa, wb = t.work[a], t.work[b]
        if len({c for _, _, c in matches}) < LEAST:
            return None
        tally["pairs of records with five listed words"] += 1
        if runs.unannounced(wa, wb):
            tally["pairs of records skipped, unannounced run"] += 1
            return None
        blank_a = {i for i in {m[0] for m in matches} if runs.blank_at(i, wb)}
        blank_b = {j for j in {m[1] for m in matches} if runs.blank_at(j, wa)}
        if blank_a or blank_b:
            matches = [m for m in matches if m[0] not in blank_a and m[1] not in blank_b]
        la, lb, blocks = t.start[a], t.start[b], {}
        for m in matches:
            ca, cb = (m[0] - la) // SIZE, (m[1] - lb) // SIZE
            for x in (ca - 1, ca):
                for y in (cb - 1, cb):
                    blocks.setdefault((x, y), []).append(m)
        starts_a, starts_b = self.starts[a], self.starts[b]
        best, tried = None, {}
        for x, y in sorted(blocks):
            block = blocks[x, y]
            if len({c for _, _, c in block}) < LEAST:
                continue
            ra = starts_a[bisect_left(starts_a, la + x * SIZE):bisect_left(starts_a, la + (x + 1) * SIZE)]
            rb = starts_b[bisect_left(starts_b, lb + y * SIZE):bisect_left(starts_b, lb + (y + 1) * SIZE)]
            for sa in ra:
                part = [m for m in block if sa <= m[0] < sa + SIZE]
                if len(part) < LEAST:
                    continue
                for sb in rb:
                    inside = tuple(m for m in part if sb <= m[1] < sb + SIZE)
                    if len(inside) < LEAST:
                        continue
                    if inside not in tried:
                        tried[inside] = self.choose(inside)
                    found = tried[inside]
                    if not found:
                        continue
                    once, words = found
                    quality = self.quality(words)
                    if best and quality >= best["quality"]:
                        continue
                    if self.alike(sa, sb):
                        tally["pairs of windows skipped, too many words shared"] += 1
                        continue
                    tried[inside] = None       # one pair of windows is enough for these words
                    if self.is_list(once):
                        tally["sets set aside, list"] += 1
                    elif self.is_stock([c for c, _, _ in words], (wa, wb)):
                        tally["sets set aside, stock"] += 1
                    else:
                        best = {"a": a, "b": b, "start_a": sa, "start_b": sb, "words": words, "quality": quality}
        return best

    def sets(self, kind):
        """(the sets of one kind, counts). One for each pair of works, and none that repeats three words."""
        t, tally, best = self.s.t, Counter(), {}
        self.starts = self.windows[kind]
        for a, b, matches in self.pairs(kind):
            found = self.examine(a, b, matches, tally)
            if found:
                works = tuple(sorted((t.work[a], t.work[b])))
                if works not in best or found["quality"] < best[works]["quality"]:
                    best[works] = found
        tally["pairs of works with a set"] = len(best)
        kept = different(sorted(best.values(), key=lambda s: s["quality"]))
        tally["sets"] = len(kept)
        for s in kept:
            s["kind"] = kind
        return kept, tally


def different(ordered):
    """Sets that share three words are one: go from the best down and drop every repetition."""
    kept, where = [], {}
    for s in ordered:
        words = [c for c, _, _ in s["words"]]
        common = Counter(k for c in words for k in where.get(c, ()))
        if common and max(common.values()) >= SAME:
            continue
        for c in words:
            where.setdefault(c, []).append(len(kept))
        kept.append(s)
    return kept


def near_works(texts, spots, need, width):
    """Works with a stretch of `width` words, inside one record, that holds `need` of the words."""
    events = sorted((i, k) for k, places in enumerate(spots) for i in places)
    count, lo, distinct, out = Counter(), 0, 0, set()
    for i, k in events:
        r = texts.record(i)
        count[k] += 1
        distinct += count[k] == 1
        while i - events[lo][0] >= width or events[lo][0] < texts.start[r]:
            left = events[lo][1]
            count[left] -= 1
            distinct -= count[left] == 0
            lo += 1
        if distinct >= need:
            out.add(texts.work[r])
    return out


def status(words):
    """'in step', 'mirrored' or 'neither': the only place where the order of a set is looked at."""
    second = [j for _, _, j in sorted(words, key=lambda w: w[1])]
    if second == sorted(second):
        return "in step"
    if second == sorted(second, reverse=True):
        return "mirrored"
    return "neither"


# The registered comparison

def compare(sets, draws=9999, name=()):
    """Shares in step among explanation and plain sets. sets: rows with kind, status, works (pair)."""
    out = {}
    for kind in KINDS:
        mine = [s for s in sets if s["kind"] == kind]
        out[kind] = {"sets": len(mine), **{x: sum(s["status"] == x for s in mine)
                                           for x in ("in step", "mirrored", "neither")}}
    e, q = out["explained"], out["plain"]
    out["ratio"] = S.ratio(e["in step"], e["sets"], q["in step"], q["sets"])
    out["p"] = S.fisher(e["in step"], e["sets"], q["in step"], q["sets"]) if e["sets"] and q["sets"] else None
    rows = [(s["works"][0], s["works"][1], s["kind"] == "explained", s["status"] == "in step") for s in sets]
    out["low"], out["high"] = S.ratio_limits(rows, draws, S.Draw("test 3", "limits", *name)) if out["p"] else (None, None)
    often = Counter(w for s in sets for w in s["works"])
    top = [w for w, _ in sorted(often.items(), key=lambda x: (-x[1], x[0]))[:3]]
    rest = [s for s in sets if not set(s["works"]) & set(top)]
    n = {k: (sum(s["status"] == "in step" for s in rest if s["kind"] == k), sum(s["kind"] == k for s in rest))
         for k in KINDS}
    out["busiest"], out["without busiest"] = top, {
        "explained in step": n["explained"][0], "explained sets": n["explained"][1],
        "plain in step": n["plain"][0], "plain sets": n["plain"][1],
        "same direction": bool(n["explained"][1] and n["plain"][1]
                               and n["explained"][0] * n["plain"][1] > n["plain"][0] * n["explained"][1])}
    return out


def decide_sets(result, enough=True):
    e, q = result["explained"], result["plain"]
    if e["in step"] < LEAST_IN_STEP or q["sets"] < LEAST_PLAIN:
        return "inconclusive", "fewer than 40 explanation sets in step or fewer than 200 plain sets"
    if not enough:
        return "inconclusive", "the planted check failed"
    if result["high"] < 2 * S.ONE:
        return "against", "the upper limit of the ratio is below 2"
    if (result["ratio"] >= 2 * S.ONE and result["p"] <= S.ALPHA and e["in step"] > e["mirrored"]
            and result["without busiest"]["same direction"]):
        return "support", ""
    return "inconclusive", "neither the conditions for support nor the one for against are met"


# The reading rule

def pieces(shared, found, side=1):
    """The pieces of a set in the order of one side (1 or 2), as places in both texts.

    A piece is a chosen word with the words beside it that both windows share. Runs of seven are blanked, so
    it has six compared words at most. Two chosen words in one run give one piece.
    """
    runs, key = shared.runs, shared.key
    token, out = runs.token, []
    wa, wb = shared.s.t.work[found["a"]], shared.s.t.work[found["b"]]
    limits = [(found["start_a"], found["start_a"] + SIZE), (found["start_b"], found["start_b"] + SIZE)]

    def free(x, y):
        i, j = token[x], token[y]
        return (limits[0][0] <= i < limits[0][1] and limits[1][0] <= j < limits[1][1] and key[i] == key[j]
                and not runs.blank_at(i, wb) and not runs.blank_at(j, wa))

    for c, i, j in sorted(found["words"], key=lambda w: w[side]):
        x, y = bisect_left(token, i), bisect_left(token, j)
        left = right = 0
        while left + right < 5 and x - left > 0 and y - left > 0 and free(x - left - 1, y - left - 1):
            left += 1
        while (left + right < 5 and x + right + 1 < len(token) and y + right + 1 < len(token)
               and free(x + right + 1, y + right + 1)):
            right += 1
        piece = {"a": [token[x - left], token[x + right]], "b": [token[y - left], token[y + right]], "words": [c]}
        if out and piece["a"][0] <= out[-1]["a"][1] and piece["a"][1] >= out[-1]["a"][0]:
            out[-1] = {"a": [min(out[-1]["a"][0], piece["a"][0]), max(out[-1]["a"][1], piece["a"][1])],
                       "b": [min(out[-1]["b"][0], piece["b"][0]), max(out[-1]["b"][1], piece["b"][1])],
                       "words": out[-1]["words"] + [c]}
        else:
            out.append(piece)
    return out


# Known or unknown

def best_stretch(texts, spots, order, need=4, width=40):
    """The stretch of at most `width` words of one record that holds most of the words, then the shortest.

    spots: cut form -> places. order: the words in the order of the sequence. Returns None below `need`.
    """
    events = sorted((i, c) for c in order for i in spots.get(c, ()))
    rank = {c: k for k, c in enumerate(order)}
    best, works, lo = None, set(), 0
    for hi, (i, _) in enumerate(events):
        first = texts.start[texts.record(i)]
        while i - events[lo][0] >= width or events[lo][0] < first:
            lo += 1
        if len({c for _, c in events[lo:hi + 1]}) < need:
            continue
        works.add(texts.work[texts.record(i)])
        for x in range(lo, hi + 1):
            part = events[x:hi + 1]
            words = {c for _, c in part}
            if len(words) < need:
                break
            name = (-len(words), i - part[0][0], part[0][0])
            if best is None or name < best[0]:
                # Does the stretch hold its words in the order of the sequence? A word may stand twice in it.
                line = iter([rank[c] for _, c in part])
                best = (name, {"first": part[0][0], "last": i, "words": len(words),
                               "places": sorted({c: x for x, c in reversed(part)}.values()),
                               "agrees": all(any(x == k for x in line) for k in sorted(rank[c] for c in words))})
    return best and dict(best[1], works=len(works))
