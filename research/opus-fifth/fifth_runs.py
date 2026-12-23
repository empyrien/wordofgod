"""Runs of words that two works share, and the quotations made of them.

Runs are compared in match letters. A و that stands alone is passed over and not counted, and a و at the head
of a word is ignored, because typists space it differently. In this file
  place     is a position in the stream of compared words,
  run       is a stretch in which the words agree one by one, as long as possible on both sides:
            (place, partner's place, length),
  followed  run: a list of such blocks, the run itself and what it goes on with across small differences
            (plan.md, Quotations).

What counts as introduced
  A run is introduced from its beginning if a word of saying stands among the eight words before it, in either
  text. A lone و counts as a word here, as it does for every distance in the plan. If a word of saying stands
  inside the run, in either text, it introduces what follows it and nothing before it.

Quotation
  The sentence begins after the last word of saying among the first eight words of the followed run in the
  quoting text, provided that twelve words in a row still agree after it. Otherwise it begins with the run, if
  the run is introduced there. It ends with the followed run. The partner says the sentence himself if a word of saying
  stands among the eight words before it, inside the run before it, or among its own first eight words.
  Every partner is compared, however many there are.

Sources come from unrelated works only. Another family is not enough: two works that share a further run of
seven words with no word of saying may be two versions of one text (plan.md, test 2).

Litanies
  Two books in which only a name changes from verse to verse can share millions of runs, each of which goes on over
  many verses. So runs are looked for only where they begin, every step of a followed run is taken once
  (_reach), and no list of runs is kept.
"""
from array import array
from bisect import bisect_left, bisect_right
from operator import eq

SHORT, LONG = 7, 12       # a shared run, a quotation
LOOK, AGREE = 5, 2         # it ends where fewer than two of the next five words agree
SHIFTS = ((0, 0), (1, 0), (0, 1), (2, 0), (0, 2))   # one or two words more on either side
AHEAD = LOOK + 2           # so many words are looked at in all
HEAD = 8                  # a word of saying this near to the beginning of a run opens the sentence after it
# How many answers are remembered at a time: three kinds about two works, two about two words (_reach)
KEEP = {"open": 300000, "further": 300000, "loose": 20000, "before": 300000, "after": 300000}

LOW = (1 << 32) - 1
MASK64 = (1 << 64) - 1
BASE = 0x9E3779B97F4A7C15 | 1


def common(a, b):
    """Words that two sentences (first, last, ...) of one text have in common."""
    return min(a[1], b[1]) - max(a[0], b[0]) + 1


def size(row):
    return row[1] - row[0] + 1


class Runs:
    def __init__(self, study):
        self.s = s = study
        t = s.t
        self.keys, self.token, self.start = array("I"), array("I"), array("I", [0])
        key = s.key
        for r in range(t.records):
            for i in range(t.start[r], t.start[r + 1]):
                if key[i]:
                    self.keys.append(key[i])
                    self.token.append(i)
            self.start.append(len(self.keys))
        self.record_of = array("H")
        for r in range(t.records):
            self.record_of.extend([r] * (self.start[r + 1] - self.start[r]))
        said = bytearray(len(t.form))
        for i in s.said:
            said[i] = 1
        # next_said[p]: the first word of saying at p or later, over all records
        self.next_said, last = array("I", bytes(4 * len(self.keys))), len(self.keys)
        for p in range(len(self.keys) - 1, -1, -1):
            if said[self.token[p]]:
                last = p
            self.next_said[p] = last
        self._number()
        self._number_long()
        self.counts, self.versions = {}, []
        self.places_of = {}                        # work -> its shared places: one short list for each work, always kept
        self.memo = {kind: {} for kind in KEEP}    # answers about pairs, of which there are many: bounded and thrown away
        self.touched = bytearray(len(t.form))      # words that lie in some run shared with another work
        for p, g in enumerate(self.group):
            if g:
                for x in range(p, p + SHORT):
                    self.touched[self.token[x]] = 1

    # Which runs of seven, and of twelve, stand in two works or more

    def before(self, p):
        """The word before p, or 0 at the head of a record. A run begins where two such words differ or one is missing."""
        return self.keys[p - 1] if p > self.start[self.record_of[p]] else 0

    def _number(self):
        """group[p] numbers the seven words from p on, or is 0 if no other work has them. The places of a group
        are sorted by work, then by the word before them."""
        keys, start, work = self.keys, self.start, self.s.t.work
        n = len(keys)
        bits = max(10, min(25, n.bit_length() + 2))
        mask = (1 << bits) - 1
        first, many = array("H", bytes(2 << bits)), bytearray(1 << bits)
        head = pow(BASE, SHORT - 1, 1 << 64)

        def walk():
            for r in range(len(start) - 1):
                lo, hi = start[r], start[r + 1]
                if hi - lo < SHORT:
                    continue
                w, h = work[r] + 1, 0
                for k in keys[lo:lo + SHORT - 1]:
                    h = (h * BASE + k) & MASK64
                for p in range(lo, hi - SHORT + 1):
                    h = (h * BASE + keys[p + SHORT - 1]) & MASK64
                    yield w, p, h
                    h = (h - keys[p] * head) & MASK64

        for w, p, h in walk():
            slot = (h ^ (h >> 29)) & mask
            if not first[slot]:
                first[slot] = w
            elif first[slot] != w:
                many[slot] = 1
        found = [(h << 80) | (w << 64) | (self.before(p) << 32) | p for w, p, h in walk() if many[(h ^ (h >> 29)) & mask]]
        del first, many
        found.sort()
        self.group = array("I", bytes(4 * n))
        self.places, self.place_work, self.place_before = array("I"), array("H"), array("I")
        self.edge = array("I", [0, 0])
        i = 0
        while i < len(found):
            h, j = found[i] >> 80, i
            while j < len(found) and found[j] >> 80 == h:
                j += 1
            # The hash only gathers candidates. The words themselves decide.
            same = {}
            for x in found[i:j]:
                p = x & LOW
                same.setdefault(keys[p:p + SHORT].tobytes(), []).append(((x >> 64 & 0xFFFF) - 1, x >> 32 & LOW, p))
            for members in same.values():
                if members[0][0] != members[-1][0]:
                    g = len(self.edge) - 1
                    for w, before, p in members:
                        self.group[p] = g
                        self.places.append(p)
                        self.place_work.append(w)
                        self.place_before.append(before)
                    self.edge.append(len(self.places))
            i = j

    def _number_long(self):
        """The same for twelve words, sorted by the word before them and then by work. Twelve words agree when the
        sevens at 0 and at 5 do."""
        group, start, step, found = self.group, self.start, LONG - SHORT, []
        for r in range(len(start) - 1):
            w = self.s.t.work[r]
            for p in range(start[r], start[r + 1] - LONG + 1):
                if group[p] and group[p + step]:
                    found.append((((group[p] << 32) | group[p + step]) << 80) | (self.before(p) << 48) | (w << 32) | p)
        found.sort()
        self.long = array("I", bytes(4 * len(self.keys)))
        self.long_places, self.long_work, self.long_before = array("I"), array("H"), array("I")
        self.long_edge = array("I", [0, 0])
        i = 0
        while i < len(found):
            h, j = found[i] >> 80, i
            while j < len(found) and found[j] >> 80 == h:
                j += 1
            if len({x >> 32 & 0xFFFF for x in found[i:j]}) > 1:
                g = len(self.long_edge) - 1
                for x in found[i:j]:
                    self.long[x & LOW] = g
                    self.long_places.append(x & LOW)
                    self.long_work.append(x >> 32 & 0xFFFF)
                    self.long_before.append(x >> 48 & LOW)
                self.long_edge.append(len(self.long_places))
            i = j

    def of_work(self, p, w):
        """The range in self.places of the places where work w has the same seven words as p."""
        lo, hi = self.edge[self.group[p]], self.edge[self.group[p] + 1]
        return bisect_left(self.place_work, w, lo, hi), bisect_right(self.place_work, w, lo, hi)

    def beginnings(self, p, lo, hi, before, places):
        """Those of the places lo to hi with which a run begins at p, because the word before them is another one."""
        own = self.before(p)
        if not own:
            return places[lo:hi]
        return places[lo:bisect_left(before, own, lo, hi)] + places[bisect_right(before, own, lo, hi):hi]

    # Runs between two places

    def ends(self, p):
        r = self.record_of[p]
        return self.start[r], self.start[r + 1]

    def length(self, p, q, known):
        keys, a, b, n = self.keys, self.ends(p)[1], self.ends(q)[1], known
        while p + n < a and q + n < b and keys[p + n] == keys[q + n]:
            n += 1
        return n

    def _next(self, a, b, step):
        """The block with which a run goes on after the words a and b, forwards (1) or backwards (-1), or None."""
        keys = self.keys
        (la, ha), (lb, hb) = self.ends(a), self.ends(b)
        if step > 0:
            one, two = keys[a + 1:min(a + 1 + AHEAD, ha)], keys[b + 1:min(b + 1 + AHEAD, hb)]
        else:
            one, two = keys[max(a - AHEAD, la):a][::-1], keys[max(b - AHEAD, lb):b][::-1]
        for da, db in SHIFTS:
            same = list(map(eq, one[da:da + LOOK], two[db:db + LOOK]))
            if sum(same) >= AGREE:
                first = 1 + same.index(True)
                a, b, n = a + step * (da + first), b + step * (db + first), 1
                if step > 0:
                    return a, b, self.length(a, b, n)
                while a > la and b > lb and keys[a - 1] == keys[b - 1]:
                    a, b, n = a - 1, b - 1, n + 1
                return a, b, n
        return None

    @staticmethod
    def _far_end(block, step):
        """The words of a block from which a run is followed further in this direction."""
        p, q, n = block
        return (p + n - 1, q + n - 1) if step > 0 else (p, q)

    def _on(self, a, b, step):
        """All the blocks with which a run goes on after the words a and b, one after the other."""
        out = []
        while True:
            block = self._next(a, b, step)
            if block is None:
                return out
            out.append(block)
            a, b = self._far_end(block, step)

    @staticmethod
    def _behind(block, x, y):
        """The first pair of words of a block that stands behind the word of saying at x in one text or y in the
        other, or None."""
        p, q, n = block
        skip = max(0, min(x - p, y - q) + 1)
        return (p + skip, q + skip) if skip < n else None

    def _reach(self, a, b, step):
        """(last word, the partner's last word, start) of what a run goes on with after the words a and b.

        start is the first pair of words on this way, as the run is read, that stands behind a word of saying, or
        None. Forwards it is meant for a run in which nothing has been said up to a and b.
        Where a run goes from two words does not depend on where it came from. So the answer is remembered for every
        pair on the way, and the next run that comes along here need not take the same steps again.
        """
        kind = "after" if step > 0 else "before"
        known, way, said = self.memo[kind], [], self.next_said
        if len(known) >= KEEP[kind]:
            known.clear()
        name = a << 32 | b
        while name not in known:
            block = self._next(a, b, step)
            if block is None:
                known[name] = a, b, None
            else:
                way.append((name, block))
                a, b = self._far_end(block, step)
                name = a << 32 | b
        answer = known[name]
        for name, block in reversed(way):
            c, d, start = answer
            if step > 0:                                   # the block is read before all that is known
                start = self._behind(block, said[name >> 32], said[name & LOW])
            else:                                          # it is read after it, in a run that begins with c and d
                start = None if start else self._behind(block, said[c], said[d])
            if start:
                answer = c, d, start
            known[name] = answer
        return answer

    # Words of saying

    def introduced(self, p):
        """Is there a word of saying among the eight words before the word at p?"""
        return bool(self.s.near_said[self.token[p]])

    def free(self, p, q, n):
        """How many words of a run, from its first on, does no word of saying introduce in either text?"""
        a, b, _ = self._reach(p, q, -1)
        if self.introduced(a) or self.introduced(b):
            return 0
        return max(0, min(n, self.next_said[a] - p, self.next_said[b] - q))

    def said_part(self, p, q, n):
        """((first, last) in one text, (first, last) in the other) of what a word of saying introduces in the followed
        run, or None."""
        a, b, start = self._reach(p, q, -1)
        c, d, later = self._reach(p + n - 1, q + n - 1, 1)
        if not (self.introduced(a) or self.introduced(b)):
            start = start or self._behind((p, q, n), self.next_said[a], self.next_said[b]) or later
            if start is None:
                return None
            a, b = start
        return (a, c), (b, d)

    # Two works as a whole

    def _shared(self, w):
        """Places of a work whose seven words stand in another work."""
        if w not in self.places_of:
            out, group = array("I"), self.group
            for r in self.s.members[w]:
                out.extend([p for p in range(self.start[r], self.start[r + 1]) if group[p]])
            self.places_of[w] = out
        return self.places_of[w]

    def _once(self, kind, name, make):
        """Remember an answer about two works. When a kind is full, all its answers are thrown away and made again
        when they are asked for, which changes the time and nothing else."""
        memo = self.memo[kind]
        if name not in memo:
            value = make()
            if len(memo) >= KEEP[kind]:
                memo.clear()
            memo[name] = value
        return memo[name]

    def pair(self, w1, w2):
        """Two works in a fixed order, the one with fewer shared places first. Where a word more could be skipped in
        either text, following depends on which comes first. So both directions are answered from the same side."""
        return tuple(sorted((w1, w2), key=lambda w: (len(self._shared(w)), w)))

    def between(self, first, second):
        """Every run of seven words or more that two works share: (place in one, place in the other, length)."""
        for p in self._shared(first):
            for q in self.beginnings(p, *self.of_work(p, second), self.place_before, self.places):
                yield p, q, self.length(p, q, SHORT)

    def unannounced(self, w1, w2):
        """Do two works share a run of seven words that no word of saying introduces in either of them? (test 3)"""
        return self._once("open", (min(w1, w2), max(w1, w2)), lambda: any(
            self.free(*run) >= SHORT for run in self.between(*self.pair(w1, w2))))

    def further(self, w1, w2):
        """The same for a further run (test 2, versions of one text).

        A run is no further run as far as its words, in either work, belong to something that a word of saying
        introduces between the same two works. So a writer may quote a sentence and then repeat part of it.
        """
        def make():
            pair, said, open_ = self.pair(w1, w2), (set(), set()), False
            for run in self.between(*pair):
                open_ = open_ or self.free(*run) >= SHORT
                part = self.said_part(*run)
                if part:
                    for held, (first, last) in zip(said, part):
                        held.update(range(first, last + 1))
            return open_ and any(self._uncovered(p, q, self.free(p, q, n), said) >= SHORT for p, q, n in self.between(*pair))

        return self._once("further", (min(w1, w2), max(w1, w2)), make)

    @staticmethod
    def _uncovered(p, q, n, said):
        """The longest row among n words of a run that belong to no introduced part in either text."""
        best = row = 0
        for i in range(n):
            row = 0 if p + i in said[0] or q + i in said[1] else row + 1
            best = max(best, row)
        return best

    def blank_at(self, i, other):
        """Does word i of the texts lie in a run of seven words that work other shares?"""
        if not self.touched[i]:
            return False
        x = bisect_left(self.token, i)
        for p in range(max(self.start[self.record_of[x]], x - SHORT + 1), x + 1):
            if self.group[p]:
                lo, hi = self.of_work(p, other)
                if lo < hi:
                    return True
        return False

    def loosely(self, w1, w2):
        """The words of w1 that lie in a followed run shared with w2, as sorted stretches of places in the texts.

        The two directions are two answers: (w1, w2) has the places of w1, (w2, w1) those of w2."""
        def make():
            pair, spans, merged = self.pair(w1, w2), set(), []
            side = pair.index(w1)
            for p, q, n in self.between(*pair):
                spans.add((self._reach(p, q, -1)[side], self._reach(p + n - 1, q + n - 1, 1)[side]))
            for first, last in sorted((self.token[a], self.token[b]) for a, b in spans):
                if merged and first <= merged[-1][1]:
                    merged[-1][1] = max(merged[-1][1], last)
                else:
                    merged.append([first, last])
            return merged

        return self._once("loose", (w1, w2), make)

    # Quotations

    def sentence(self, p, q, n):
        """(first, last, partner's first, partner's last, does the partner say it himself?) or None.

        The run of n words, twelve at least, begins at p in the quoting text and at q in the partner.
        """
        blocks = self._on(p, q, -1)[::-1] + [(p, q, n)]
        p0, q0, _ = blocks[0]
        opening, x = [], self.next_said[p0]
        while x < p0 + HEAD:
            opening.append(x)
            x = self.next_said[x + 1] if x + 1 < len(self.keys) else len(self.keys)
        if not opening and not self.introduced(p0):
            return None
        blocks += self._on(p + n - 1, q + n - 1, 1)
        last = blocks[-1]
        for said in reversed(opening):
            rest = [(x + cut, y + cut, m - cut) for x, y, m in blocks for cut in (max(0, said + 1 - x),) if cut < m]
            if any(m >= LONG for _, _, m in rest):
                blocks = rest
                break
        else:
            if not self.introduced(p0):
                return None
        a, b, _ = blocks[0]
        b1 = last[1] + last[2] - 1
        return a, last[0] + last[2] - 1, b, b1, self.introduced(b) or self.next_said[q0] <= min(b1, b + HEAD - 1)

    def works_with(self, p0, p1):
        """Number of works that have twelve words in a row of the sentence from p0 to p1, the quoting one included."""
        works = set()
        for p in range(p0, p1 - LONG + 2):
            g = self.long[p]
            if g:
                works.update(self.long_work[self.long_edge[g]:self.long_edge[g + 1]])
        return len(works)

    def stands_in(self, r, quote):
        """Does record r have twelve words in a row of a quotation?"""
        lo, hi = self.start[r], self.start[r + 1]
        for p in range(quote["p0"], quote["p1"] - LONG + 2):
            g = self.long[p]
            if g and any(lo <= q < hi for q in self.long_places[self.long_edge[g]:self.long_edge[g + 1]]):
                return True
        return False

    def _merge(self, rows, related=lambda row: False):
        """([[leading row, row of the source or None] of each quotation], rows left over because of `related`).

        The longest row comes first, then the one with the lowest place in the partner. Two rows are the same
        sentence if they share at least half of the shorter one. A row that belongs to no quotation yet opens a
        new one. The source is the first row of a quotation that has at least half of the sentence and whose
        text does not say it himself. A related work can neither lead nor be a source. It is asked for only
        where it matters, which gives the same as leaving out its rows beforehand.
        """
        kept, over = [], []
        for row in sorted(rows, key=lambda x: (-size(x), x[2], x)):
            home = next((q for q in kept if 2 * common(q[0], row) >= min(size(q[0]), size(row))), None)
            if home is None:
                if related(row):
                    over.append(row)
                else:
                    kept.append([row, None if row[4] else row])
            elif home[1] is None and not row[4] and 2 * common(home[0], row) >= size(home[0]) and not related(row):
                home[1] = row
        return kept, over

    def _quote(self, r, lead, source):
        """One quotation. It ends where the longest partner ends, or later if the source goes on. Everything that
        is counted after a quotation starts from there."""
        token = self.token
        end = max(lead[1], source[1]) if source else lead[1]
        return {"record": r, "first": token[lead[0]], "last": token[lead[1]], "end": token[end], "words": size(lead),
                "works": self.works_with(lead[0], lead[1]), "partner": self.record_of[lead[2]],
                "partner_first": token[lead[2]], "p0": lead[0], "p1": end,
                "source": source and {"record": self.record_of[source[2]], "source_first": token[source[2]],
                                      "source_last": token[source[3]], "words": size(source)}}

    def _rows(self, r):
        """(every sentence of record r that a partner has, number of runs compared).

        Of the places where one partner has the same words of the sentence, and either says them himself in all or in
        none, only the lowest is kept. _merge would never use the others."""
        lo, w, rows, compared = self.start[r], self.s.t.work[r], {}, 0
        for p in range(lo, self.start[r + 1] - LONG + 1):
            g = self.long[p]
            if not g or self.next_said[lo] >= p + HEAD:          # nothing has been said so far
                continue
            for q in self.beginnings(p, self.long_edge[g], self.long_edge[g + 1], self.long_before, self.long_places):
                v = self.s.t.work[self.record_of[q]]
                if v == w:
                    continue
                compared += 1
                first = self._reach(p, q, -1)[0]
                if not self.introduced(first) and self.next_said[first] >= first + HEAD:
                    continue                                     # sentence() would find no word of saying either
                row = self.sentence(p, q, self.length(p, q, LONG))
                if row:
                    name = row[0], row[1], row[4], v
                    if name not in rows or row < rows[name]:
                        rows[name] = row
        return list(rows.values()), compared

    def quotations(self):
        """Every quotation of an unrelated work, in page order.

        self.versions gets the ones that stand only in works which may be versions of the quoting text, so that
        they can be listed as left out. self.counts tells how much was compared.
        """
        t, out, self.versions = self.s.t, [], []
        compared = largest = 0
        for r in range(t.records):
            rows, number = self._rows(r)
            compared, largest = compared + number, max(largest, len(rows))
            quotes, over = self._merge(rows, lambda row: self.further(t.work[r], t.work[self.record_of[row[2]]]))
            out += sorted((self._quote(r, *x) for x in quotes), key=lambda x: (x["first"], x["last"]))
            for x in self._merge(over)[0]:
                if all(2 * common(x[0], y[0]) < min(size(x[0]), size(y[0])) for y in quotes):
                    self.versions.append(self._quote(r, *x))
        for kind in ("before", "after"):
            self.memo[kind].clear()
        self.counts = {"runs compared for quotations": compared, "most sentences of one record": largest,
                       "places of the commonest run of twelve": max(
                           (self.long_edge[g + 1] - self.long_edge[g] for g in range(1, len(self.long_edge) - 1)), default=0)}
        return out
