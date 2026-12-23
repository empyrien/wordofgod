"""Test 3 of plan.md: the words that two explanation passages share, and the same for plain passages.

Everything up to the finished list of sets ignores order, ties included. Only status() looks at it.

The registered comparison is taken as the plan has it. Its Fisher test treats sets as independent, which they are
not, so its p is nominal. It can only lead to support if every cross-check agrees. No cross-check can create support.
"""
from array import array
from bisect import bisect_left, bisect_right
from collections import Counter
from itertools import groupby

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
BATCH = 300000                       # matches of one record held at a time
NEED, WITHIN = 4, 40                 # a sequence is known if four of its words stand within 40 words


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


def _plain(study, r, start):
    """Is there a plain window here: 240 words with no explanation word in them or in the 400 before?"""
    lo, hi = study.t.start[r], study.t.start[r + 1]
    return start + SIZE <= hi and not study.marks_in(max(lo, start - QUIET), start + SIZE - 1)


def plain_windows(study, wanted, triplets=False):
    """As many windows without explanation words, by hash, for each author and language.

    wanted: (author, language) -> number. Returns the windows and what is missing where a class has too few.
    With `triplets`, the control that overlaps like the explanation windows: from each place drawn, the
    windows that begin 0, 80 and 160 words further on are taken together, as far as they are plain.
    """
    t, pool = study.t, {}
    for r in range(t.records):
        name = (t.author[r], t.language[r])
        if wanted.get(name):
            lo = t.start[r]
            for start in range(lo, t.start[r + 1] - SIZE + 1, GRID):
                if _plain(study, r, start):
                    pool.setdefault(name, []).append((S.digest("plain", t.pins[r], start - lo + 1), r, start))
    out, missing, offered = {}, {}, {}
    for name in sorted(wanted):
        rows, taken = sorted(pool.get(name, ())), []
        offered[name] = len(rows)
        if triplets:
            seen = set()
            for _, r, start in rows:
                if len(taken) >= wanted[name]:
                    break
                for step in STARTS:
                    window = (r, start + step - 1)
                    if window not in seen and len(taken) < wanted[name] and _plain(study, *window):
                        seen.add(window)
                        taken.append(window)
        else:
            taken = [(r, start) for _, r, start in rows[:wanted[name]]]
        missing[name] = wanted[name] - len(taken)
        for r, start in taken:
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


def inside(stretches, i):
    """Does place i lie in one of these sorted stretches [first, last]?"""
    k = bisect_right(stretches, [i, float("inf")]) - 1
    return k >= 0 and stretches[k][0] <= i <= stretches[k][1]


class Shared:
    def __init__(self, study, runs, windows, cut=None, key=None, form=None, wide=False):
        """windows: kind -> record -> first words. cut, key and form may be altered copies, for the planted check.

        wide: erase every shared run together with all it goes on with across small differences (a cross-check).
        """
        self.s, self.runs, self.windows, self.wide = study, runs, windows, wide
        self.cut, self.key, self.form = cut or study.cut, key or study.key, form or study.t.form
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
        self.words_in, self.stock_memo, self.all_spots, self.starts, self.largest = {}, {}, None, {}, 0
        self.record_of = array("H")
        for r in range(t.records):
            self.record_of.extend([r] * (t.start[r + 1] - t.start[r]))

    def _places(self, r, starts):
        rate, few, cut = self.s.rate[self.s.t.author[r]], self.in_windows, self.cut
        for lo, hi in covered(starts):
            for i in range(lo, hi):
                c = cut[i]
                if c and rate[c] and few[c] <= COMMON:
                    yield i, c

    # Pairs of records

    def pairs(self, kind):
        """Yield (record, record, [(word in one, word in the other, cut form)]) for records of unrelated works.

        The matches of a record are first counted and then built for some partners at a time, so that a long
        record cannot fill the memory.
        """
        t, windows, record_of, post = self.s.t, self.windows[kind], self.record_of, {}
        for r, starts in windows.items():
            for i, c in self._places(r, starts):
                if c in post:
                    post[c].append(i)
                else:
                    post[c] = array("I", [i])
        for a, starts in windows.items():
            end, work, hits, rows = t.start[a + 1], t.work[a], Counter(), []
            for i, c in self._places(a, starts):
                later = post[c][bisect_left(post[c], end):]
                if later:
                    rows.append((i, c, later))
                    hits.update([record_of[j] for j in later])
            self.largest = max(self.largest, sum(hits.values()))
            good = [b for b in sorted(hits) if hits[b] >= LEAST and t.work[b] != work]
            while good:
                batch, total = {}, 0
                while good and (not batch or total + hits[good[0]] <= BATCH):
                    b = good.pop(0)
                    batch[b] = []
                    total += hits[b]
                for i, c, later in rows:
                    for j in later:
                        b = record_of[j]
                        if b in batch:
                            batch[b].append((i, j, c))
                for b, matches in batch.items():
                    yield a, b, matches

    def matches(self, a, b):
        """The same for two records alone, for the planted check."""
        spots = {}
        for j, c in self._places(b, self.starts[b]):
            spots.setdefault(c, []).append(j)
        return [(i, j, c) for i, c in self._places(a, self.starts[a]) for j in spots.get(c, ())]

    def erased(self, i, own, other):
        """Is word i of work `own` erased because work `other` shares the run it stands in?"""
        return self.runs.blank_at(i, other) or self.wide and inside(self.runs.loosely(own, other), i)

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
        flag, form, joined = self.s.flag_form, self.form, self.s.joined_form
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
            rate = self.s.rate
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
        """The largest set first, then the rarest, then by spelling. Nothing about places."""
        few = sorted(self.in_windows[c] for c, _, _ in words)
        return -len(words), sum(few), few, sorted(self.s.cuts[c] for c, _, _ in words)

    def lot(self, a, sa, b, sb):
        """Settles ties between pairs of windows by hash. A tie settled by page position would match early words
        with early words and so favour sets in step."""
        t = self.s.t
        return S.digest("windows", *(x for pair in sorted(((t.pins[a], sa - t.start[a] + 1), (t.pins[b], sb - t.start[b] + 1)))
                                     for x in pair))

    def examine(self, a, b, matches, tally, aside):
        """The best set of two records, or None. Works that share an unannounced run are skipped.

        Sets that are set aside as a list or as stock go to `aside`. A smaller set of the same records that
        shares three words with one of them is the same set by the plan's rule and is set aside with it.
        """
        t, runs = self.s.t, self.runs
        wa, wb = t.work[a], t.work[b]
        if len({c for _, _, c in matches}) < LEAST:
            return None
        tally["pairs of records with five listed words"] += 1
        if runs.unannounced(wa, wb):
            tally["pairs of records skipped, unannounced run"] += 1
            return None
        blank_a = {i for i in {m[0] for m in matches} if self.erased(i, wa, wb)}
        blank_b = {j for j in {m[1] for m in matches} if self.erased(j, wb, wa)}
        if blank_a or blank_b:
            matches = [m for m in matches if m[0] not in blank_a and m[1] not in blank_b]
        la, lb, blocks = t.start[a], t.start[b], {}
        for m in matches:
            ca, cb = (m[0] - la) // SIZE, (m[1] - lb) // SIZE
            for x in (ca - 1, ca):
                for y in (cb - 1, cb):
                    blocks.setdefault((x, y), []).append(m)
        starts_a, starts_b = self.starts[a], self.starts[b]
        found, tried = [], {}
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
                    within = tuple(m for m in part if sb <= m[1] < sb + SIZE)
                    if len(within) < LEAST:
                        continue
                    if within not in tried:
                        chosen = self.choose(within)
                        tried[within] = chosen and chosen + (self.quality(chosen[1]),)
                    if tried[within]:
                        found.append((tried[within][2], sa, sb, within))
        found.sort(key=lambda x: x[0])
        out = []
        for quality, tied in groupby(found, key=lambda x: x[0]):
            tied = list(tied)
            if len(tied) > 1:
                tied.sort(key=lambda x: self.lot(a, x[1], b, x[2]))
            for _, sa, sb, within in tied:
                once, words, _ = tried[within]
                names = {c for c, _, _ in words}
                if any(len(names & other) >= SAME for other in out):
                    tally["pairs of windows that repeat a set set aside"] += 1
                elif self.alike(sa, sb):
                    tally["pairs of windows skipped, too many words shared"] += 1
                else:
                    kind = "list" if self.is_list(once) else "stock" if self.is_stock(sorted(names), (wa, wb)) else None
                    if not kind:
                        return {"a": a, "b": b, "start_a": sa, "start_b": sb, "words": words,
                                "quality": quality + (self.lot(a, sa, b, sb),)}
                    tally["sets set aside, " + kind] += 1
                    out.append(names)
                    aside.append({"words": [(c,) for c in sorted(names)], "quality": quality + ("",), "aside": kind,
                                  "works": tuple(sorted((wa, wb)))})
        return None

    def sets(self, kind):
        """(the sets of one kind, everything before sets that repeat three words were dropped, counts)."""
        t, tally, best, aside = self.s.t, Counter(), {}, []
        self.starts = self.windows[kind]
        for a, b, matches in self.pairs(kind):
            found = self.examine(a, b, matches, tally, aside)
            if found:
                found.update(works=tuple(sorted((t.work[a], t.work[b]))), kind=kind)
                works = found["works"]
                if works not in best or found["quality"] < best[works]["quality"]:
                    best[works] = found
        tally["pairs of works with a set"] = len(best)
        before = sorted(list(best.values()) + aside, key=lambda s: s["quality"])
        kept = different(before)
        tally["sets"] = len(kept)
        return kept, before, tally

    def beside_skipped(self, s):
        """Does a pair of windows that overlaps the windows of a set share more than a quarter of its words?

        Such a pair is skipped itself, but a copy with changed words can come back through a shifted pair.
        """
        near_ = []
        for r, start in ((s["a"], s["start_a"]), (s["b"], s["start_b"])):
            starts = self.windows[s["kind"]][r]
            near_.append(starts[bisect_right(starts, start - SIZE):bisect_left(starts, start + SIZE)])
        return any(self.alike(x, y) for x in near_[0] for y in near_[1])

    def common_order(self, s):
        """How far the other words agree in their order: the longest common row of words, as a share of the shorter side.

        Taken between the first and the last word of the set in each window, without the words of the set and
        without runs already erased. A reworded copy has a large share. An explanation of the same sentence need not.
        """
        t, sides, mine = self.s.t, [], {c for c, _, _ in s["words"]}
        for r, k, other in ((s["a"], 1, s["b"]), (s["b"], 2, s["a"])):
            places = [w[k] for w in s["words"]]
            sides.append([c for i, c in enumerate(self.cut[min(places):max(places) + 1], min(places))
                          if c and self.key[i] and c not in mine and not self.erased(i, t.work[r], t.work[other])])
        few = min(map(len, sides))
        return S.share(longest_common(*sides), few) if few else 0


def longest_common(a, b):
    """Length of the longest row of words that both lists have in this order, not necessarily side by side."""
    where, row, full = {}, 0, (1 << len(a)) - 1
    for i, x in enumerate(a):
        where[x] = where.get(x, 0) | 1 << i
    free = full
    for x in b:
        hit = where.get(x, 0) & free
        free = ((free + hit) | (free - hit)) & full
    return len(a) - bin(free).count("1")


def different(ordered):
    """Sets that share three words are one: go from the best down and drop every repetition.

    Sets that were set aside take part, so that their material cannot come back in a set of other works.
    """
    kept, where, number = [], {}, 0
    for s in ordered:
        words = [w[0] for w in s["words"]]
        common = Counter(k for c in words for k in where.get(c, ()))
        if common and max(common.values()) >= SAME:
            continue
        for c in words:
            where.setdefault(c, []).append(number)
        number += 1
        if not s.get("aside"):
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


# The registered comparison and its cross-checks

def count(sets):
    """kind -> number of sets and of each status. sets: rows with kind, status, words, works."""
    out = {}
    for kind in KINDS:
        mine = [s for s in sets if s["kind"] == kind]
        out[kind] = {"sets": len(mine), **{x: sum(s["status"] == x for s in mine) for x in ("in step", "mirrored", "neither")}}
    return out


def sizes(sets):
    """size -> kind -> (in step, mirrored, sets)"""
    out = {}
    for size in sorted({len(s["words"]) for s in sets}):
        mine = count([s for s in sets if len(s["words"]) == size])
        out[size] = {kind: (mine[kind]["in step"], mine[kind]["mirrored"], mine[kind]["sets"]) for kind in KINDS}
    return out


def plain_verdict(sets):
    """The plan's conditions for support except its minimum numbers and the busiest works: used for every cross-check."""
    c = count(sets)
    e, q = c["explained"], c["plain"]
    ratio = S.ratio(e["in step"], e["sets"], q["in step"], q["sets"])
    p = S.fisher(e["in step"], e["sets"], q["in step"], q["sets"]) if e["sets"] and q["sets"] else None
    return {"explained in step": e["in step"], "explained mirrored": e["mirrored"], "explained sets": e["sets"],
            "plain in step": q["in step"], "plain sets": q["sets"], "ratio": ratio, "p": p,
            "agrees": ratio is not None and ratio >= 2 * S.ONE and p <= S.ALPHA and e["in step"] > e["mirrored"]}


def without_busiest(sets, before):
    """The direction of the result without three works, in four ways. The first is the registered one.

    The three works with most sets are counted over both kinds, or over explanation sets alone. After they are
    taken out, the sets stay as they are, or repetitions are dropped anew among those that are left.
    """
    out = {}
    for name, kinds in (("most sets", KINDS), ("most explanation sets", ("explained",))):
        often = Counter(w for s in sets if s["kind"] in kinds for w in s["works"])
        top = {w for w, _ in sorted(often.items(), key=lambda x: (-x[1], x[0]))[:3]}
        for again in (False, True):
            rest = [s for s in sets if not set(s["works"]) & top]
            if again:
                rest = [s for kind in KINDS for s in different([x for x in before[kind] if not set(x["works"]) & top])]
            c = count(rest)
            e, q = c["explained"], c["plain"]
            out[name + (", repetitions dropped anew" if again else "")] = {
                "works": sorted(top), "explained in step": e["in step"], "explained sets": e["sets"],
                "plain in step": q["in step"], "plain sets": q["sets"],
                "same direction": bool(e["sets"] and q["sets"] and e["in step"] * q["sets"] > q["in step"] * e["sets"])}
    return out


def compare(sets, before, draws=9999, name=()):
    """Shares in step among explanation and plain sets, with everything the decision needs."""
    out = count(sets)
    e, q = out["explained"], out["plain"]
    out["ratio"] = S.ratio(e["in step"], e["sets"], q["in step"], q["sets"])
    out["p"] = S.fisher(e["in step"], e["sets"], q["in step"], q["sets"]) if e["sets"] and q["sets"] else None
    out["low"] = out["high"] = out["high_one_sided"] = None
    if e["sets"] and q["sets"]:
        rows = [(s["works"][0], s["works"][1], s["kind"] == "explained", s["status"] == "in step") for s in sets]
        out["low"], out["high"], out["high_one_sided"] = S.ratio_limits(rows, draws, S.Draw("test 3", "limits", *name))
    table = sizes(sets)
    out["by size"] = {str(size): {kind: {"in step": x[0], "mirrored": x[1], "sets": x[2]} for kind, x in row.items()}
                      for size, row in table.items()}
    out["ratio among sets of one size"] = {"ratio": S.size_ratio(
        {size: (row["explained"][::2], row["plain"][::2]) for size, row in table.items()})}
    out["in step if order were random"] = {"expected " + kind: S.by_chance({size: row[kind][2] for size, row in table.items()})
                                           for kind in KINDS}
    linked = {kind: S.groups([s["works"] + (s["status"] == "in step",) for s in sets if s["kind"] == kind]) for kind in KINDS}
    n = {kind: (sum(2 * step >= size for size, step in x), len(x)) for kind, x in linked.items()}
    out["groups linked by a common work"] = {
        **{kind: {"groups": n[kind][1], "half or more in step": n[kind][0],
                  "largest": max([size for size, _ in linked[kind]], default=0)} for kind in KINDS},
        "p": S.fisher(*n["explained"], *n["plain"]) if n["explained"][1] and n["plain"][1] else None}
    out["without busiest"] = without_busiest(sets, before)
    return out


def checks(result, others):
    """name -> does it agree with support? others: name -> plain_verdict() of a repeated comparison."""
    size = result["ratio among sets of one size"]["ratio"]
    out = {"works drawn again, lower limit above 1": result["low"] is not None and result["low"] > S.ONE,
           "sets compared with sets of the same size": size is not None and size >= 2 * S.ONE,
           "without the three busiest works, in four ways": all(x["same direction"] for x in result["without busiest"].values())}
    out.update((name, x["agrees"]) for name, x in others.items())
    return out


def decide_sets(result, enough, agreed):
    """The registered decision. agreed: checks(). Support needs all of them."""
    e, q = result["explained"], result["plain"]
    if e["in step"] < LEAST_IN_STEP or q["sets"] < LEAST_PLAIN:
        return "inconclusive", "fewer than 40 explanation sets in step or fewer than 200 plain sets"
    if result["ratio"] is None or result["high"] is None or result["p"] is None:
        return "inconclusive", "the ratio cannot be formed"
    if not enough:
        return "inconclusive", "the planted check failed"
    if result["high"] < 2 * S.ONE:
        return "against", "the upper limit of the ratio is below 2"
    if (result["ratio"] >= 2 * S.ONE and result["p"] <= S.ALPHA and e["in step"] > e["mirrored"]
            and result["without busiest"]["most sets"]["same direction"]):
        missing = [name for name, good in agreed.items() if not good]
        if not missing:
            return "support", ""
        return "inconclusive", "the plan's conditions are met, but these checks disagree: " + "; ".join(missing)
    return "inconclusive", "neither the conditions for support nor the one for against are met"


# The reading rule

def pieces(shared, found, side=1):
    """The pieces of a set in the order of one side (1 or 2), as places in both texts.

    A piece is a chosen word with the words beside it that both windows share, first those to its left, six
    compared words at most. No word of either text belongs to two pieces. Two chosen words that stand in
    one shared run, with only a و more between them, make one piece.
    """
    s, runs, key = shared.s, shared.runs, shared.key
    token, out = runs.token, []
    wa, wb = s.t.work[found["a"]], s.t.work[found["b"]]
    limits = [(found["start_a"], found["start_a"] + SIZE), (found["start_b"], found["start_b"] + SIZE)]

    def free(x, y):
        i, j = token[x], token[y]
        return (limits[0][0] <= i < limits[0][1] and limits[1][0] <= j < limits[1][1] and key[i] == key[j]
                and not shared.erased(i, wa, wb) and not shared.erased(j, wb, wa)
                and not any(p["x"][0] <= x <= p["x"][1] or p["y"][0] <= y <= p["y"][1] for p in out))

    for c, i, j in sorted(found["words"], key=lambda w: w[side]):
        x, y = bisect_left(token, i), bisect_left(token, j)
        home = next((p for p in out if p["x"][0] <= x <= p["x"][1] and x - p["x"][0] == y - p["y"][0]), None)
        if home:
            home["words"].append(c)
            continue
        left = right = 0
        while left + right < 5 and x - left > 0 and y - left > 0 and free(x - left - 1, y - left - 1):
            left += 1
        while (left + right < 5 and x + right + 1 < len(token) and y + right + 1 < len(token)
               and free(x + right + 1, y + right + 1)):
            right += 1
        out.append({"x": (x - left, x + right), "y": (y - left, y + right), "words": [c]})
    return [{"a": [token[p["x"][0]], token[p["x"][1]]], "b": [token[p["y"][0]], token[p["y"][1]]], "words": p["words"]}
            for p in out]


def telling_words(shared, found, made, side=1):
    """All telling words of the pieces in their order, the neighbours included. These are looked up."""
    t, rate, out = shared.s.t, shared.s.rate, []
    one, two = rate[t.author[found["a"]]], rate[t.author[found["b"]]]
    for p in made:
        first, last = p["a" if side == 1 else "b"]
        for c in shared.cut[first:last + 1]:
            if c and one[c] and two[c] and c not in out:
                out.append(c)
    return out


# Known or unknown

def stretches(texts, spots, order, need=NEED, width=WITHIN):
    """Yield the best stretch that ends at each word: `need` of the words or more within `width` words of a record.

    spots: word -> places. order: the words in the order of the sequence. Best means most words, then shortest.
    """
    events = sorted((i, c) for c in order for i in spots.get(c, ()))
    rank, lo = {c: k for k, c in enumerate(order)}, 0
    for hi, (i, _) in enumerate(events):
        first = texts.start[texts.record(i)]
        while i - events[lo][0] >= width or events[lo][0] < first:
            lo += 1
        if hi - lo + 1 < need:
            continue
        seen, x = {}, lo
        for k in range(hi, lo - 1, -1):          # from the end back: the last word that is new begins the stretch
            if events[k][1] not in seen:
                x = k
            seen[events[k][1]] = events[k][0]
        if len(seen) < need:
            continue
        part = events[x:hi + 1]
        # Does the stretch hold its words in the order of the sequence? A word may stand twice in it.
        line = iter([rank[c] for _, c in part])
        yield {"first": part[0][0], "last": i, "words": len(seen),
               "places": sorted({c: at for at, c in reversed(part)}.values()),
               "agrees": all(any(k == want for k in line) for want in sorted(rank[c] for c in seen))}


def better(a, b):
    """The stretch with most words, then the shortest, then the first. Either may be None."""
    if a is None or b is None:
        return a or b
    return min(a, b, key=lambda s: (-s["words"], s["last"] - s["first"], s["first"]))
