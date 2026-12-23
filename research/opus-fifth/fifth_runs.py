"""Runs of words that two works share, and the quotations made of them.

Runs are compared in match letters. A و that stands alone is passed over and not counted, and a و at the head
of a word is ignored, because typists space it differently. In this file
  place   is a position in the stream of compared words,
  run     is a stretch in which the words agree one by one, as long as possible on both sides,
  spread  is a run followed across small differences (plan.md, Quotations).
"""
from array import array
from bisect import bisect_left

SHORT, LONG = 7, 12        # a shared run, a quotation
LOOK, AGREE = 5, 2         # it ends where fewer than two of the next five words agree
SHIFTS = ((0, 0), (1, 0), (0, 1), (2, 0), (0, 2))   # one or two words more on either side
HEAD = 8                   # a word of saying among the first eight words of a shared run introduces the rest
CROWD = 400                # for twelve words that stand in more places than this, only one partner is followed
WINDOW = 40                # words compared to find that partner

MASK64 = (1 << 64) - 1
BASE = 0x9E3779B97F4A7C15 | 1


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
        self.said_at = bytearray(len(t.form))
        for i in s.said:
            self.said_at[i] = 1
        self._number()
        self._number_long()
        self.memo = {}
        self.touched = bytearray(len(t.form))      # words that lie in some run shared with another work
        for p, g in enumerate(self.group):
            if g:
                for x in range(p, p + SHORT):
                    self.touched[self.token[x]] = 1

    # Which runs of seven, and of twelve, stand in two works or more

    def _number(self):
        """group[p] numbers the seven words from p on, or is 0 if no other work has them."""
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
        found = [(h << 48) | (w << 32) | p for w, p, h in walk() if many[(h ^ (h >> 29)) & mask]]
        del first, many
        found.sort()
        self.group = array("I", bytes(4 * n))
        self.places, self.place_work, self.edge = array("I"), array("H"), array("I", [0, 0])
        i, low = 0, (1 << 32) - 1
        while i < len(found):
            h, j = found[i] >> 48, i
            while j < len(found) and found[j] >> 48 == h:
                j += 1
            # The hash only gathers candidates. The words themselves decide.
            same = {}
            for x in found[i:j]:
                p = x & low
                same.setdefault(keys[p:p + SHORT].tobytes(), []).append(((x >> 32 & 0xFFFF) - 1, p))
            for members in same.values():
                if members[0][0] != members[-1][0]:
                    g = len(self.edge) - 1
                    for w, p in members:
                        self.group[p] = g
                        self.places.append(p)
                        self.place_work.append(w)
                    self.edge.append(len(self.places))
            i = j

    def _number_long(self):
        """The same for twelve words. Twelve words agree when the sevens at 0 and at 5 do."""
        group, start, step, found = self.group, self.start, LONG - SHORT, []
        for r in range(len(start) - 1):
            w = self.s.t.work[r]
            for p in range(start[r], start[r + 1] - LONG + 1):
                if group[p] and group[p + step]:
                    found.append((((group[p] << 32) | group[p + step]) << 48) | (w << 32) | p)
        found.sort()
        self.long = array("I", bytes(4 * len(self.keys)))
        self.long_places, self.long_work, self.long_edge = array("I"), array("H"), array("I", [0, 0])
        i, low = 0, (1 << 32) - 1
        while i < len(found):
            h, j = found[i] >> 48, i
            while j < len(found) and found[j] >> 48 == h:
                j += 1
            if found[i] >> 32 != found[j - 1] >> 32:
                g = len(self.long_edge) - 1
                for x in found[i:j]:
                    self.long[x & low] = g
                    self.long_places.append(x & low)
                    self.long_work.append(x >> 32 & 0xFFFF)
                self.long_edge.append(len(self.long_places))
            i = j

    # Runs between two places

    def ends(self, p):
        r = self.record_of[p]
        return self.start[r], self.start[r + 1]

    def head(self, p, q):
        """Do p and q begin a run, so that the words before them differ?"""
        return p == self.ends(p)[0] or q == self.ends(q)[0] or self.keys[p - 1] != self.keys[q - 1]

    def length(self, p, q, known):
        keys, a, b, n = self.keys, self.ends(p)[1], self.ends(q)[1], known
        while p + n < a and q + n < b and keys[p + n] == keys[q + n]:
            n += 1
        return n

    def spread(self, p, q, n):
        """(p0, p1, q0, q1): first and last words after following the run on both sides."""
        (la, ha), (lb, hb) = self.ends(p), self.ends(q)
        p1, q1 = self._follow(p + n - 1, q + n - 1, ha, hb, 1)
        p0, q0 = self._follow(p, q, la - 1, lb - 1, -1)
        return p0, p1, q0, q1

    def _follow(self, a, b, enda, endb, step):
        keys = self.keys
        while True:
            for da, db in SHIFTS:
                i, j, agree = a + step * (1 + da), b + step * (1 + db), []
                for k in range(LOOK):
                    x, y = i + step * k, j + step * k
                    if (x - enda) * step >= 0 or (y - endb) * step >= 0:
                        break
                    if keys[x] == keys[y]:
                        agree.append(k)
                if len(agree) >= AGREE:
                    a, b = i + step * agree[0], j + step * agree[0]
                    while ((a + step - enda) * step < 0 and (b + step - endb) * step < 0
                           and keys[a + step] == keys[b + step]):
                        a, b = a + step, b + step
                    break
            else:
                return a, b

    # Words of saying

    def introduced(self, p):
        """Is there a word of saying among the eight words before the word at p?"""
        return bool(self.s.near_said[self.token[p]])

    def inside(self, p0, p1):
        """The last word of saying among the first eight words of a shared run, or None.

        When both texts have قوله تعالى before a verse, the run they share begins with it. The quotation is
        then taken to begin after the word of saying.
        """
        for p in range(min(p1, p0 + HEAD - 1), p0 - 1, -1):
            if self.said_at[self.token[p]]:
                return p
        return None

    # Two works as a whole

    def _shared(self, w):
        """Places of a work whose seven words stand in another work."""
        if w not in self.memo:
            out, group = array("I"), self.group
            for r in self.s.members[w]:
                out.extend([p for p in range(self.start[r], self.start[r + 1]) if group[p]])
            self.memo[w] = out
        return self.memo[w]

    def partners(self, p, w):
        """Places in work w with the same seven words as p."""
        lo, hi = self.edge[self.group[p]], self.edge[self.group[p] + 1]
        i = bisect_left(self.place_work, w, lo, hi)
        while i < hi and self.place_work[i] == w:
            yield self.places[i]
            i += 1

    def unannounced(self, w1, w2):
        """Do two works share a run of seven words that no word of saying introduces in either of them?

        The run is first followed across small differences, so that the middle of a long quotation is not
        mistaken for a run of its own.
        """
        name = (w1, w2) if w1 < w2 else (w2, w1)
        if name not in self.memo:
            self.memo[name] = self._unannounced(*name)
        return self.memo[name]

    def _unannounced(self, a, b):
        if len(self._shared(a)) > len(self._shared(b)):
            a, b = b, a
        for p in self._shared(a):
            for q in self.partners(p, b):
                if self.head(p, q):
                    p0, p1, q0, q1 = self.spread(p, q, self.length(p, q, SHORT))
                    if not (self.introduced(p0) or self.introduced(q0)
                            or self.inside(p0, p1) is not None or self.inside(q0, q1) is not None):
                        return True
        return False

    def blank_at(self, i, other):
        """Does word i of the texts lie in a run of seven words that work other shares?"""
        if not self.touched[i]:
            return False
        x = bisect_left(self.token, i)
        first = max(self.start[self.record_of[x]], x - SHORT + 1)
        return any(self.group[p] and next(self.partners(p, other), None) is not None
                   for p in range(first, x + 1))

    # Quotations

    def _stock(self, rows):
        """For a run with very many places: the place in another work that agrees longest from each on.

        In sorted order the longest partner is a neighbour, so only the nearest places of another work on
        either side need to be compared. Equal lengths go to the lower place.
        """
        keys = self.keys
        order = sorted((keys[q:min(q + WINDOW, self.ends(q)[1])].tobytes(), w, q) for w, q in rows)
        near = {}
        for line in (range(len(order)), range(len(order) - 1, -1, -1)):
            last = other = None            # last place, and last place of a work other than its own
            for i in line:
                _, w, q = order[i]
                if last is not None and last[0] != w:
                    other = last
                near.setdefault(q, []).append(other[1] if other is not None and other[0] != w else None)
                last = (w, q)
        out = {}
        for q, found in near.items():
            found = [x for x in found if x is not None]
            if found:
                out[q] = min(found, key=lambda x: (-self.length(q, x, LONG), x))
        return out

    def _starts(self):
        """Yield (p, q) for every run of twelve or more that begins at p and agrees with q in another work.

        A run with more than 400 places stands in far more than three works and cannot serve test 2. For it only
        the partner that agrees longest is given.
        """
        keys, start, record_of = self.keys, self.start, self.record_of
        for g in range(1, len(self.long_edge) - 1):
            lo, hi = self.long_edge[g], self.long_edge[g + 1]
            rows = list(zip(self.long_work[lo:hi], self.long_places[lo:hi]))
            if hi - lo <= CROWD:
                # The word before each place, or a number of its own at the head of a record. Where it differs, a run begins.
                before = [-1 - i if p == start[record_of[p]] else keys[p - 1] for i, (_, p) in enumerate(rows)]
                if len(set(before)) == 1:
                    continue
                for (w, p), x in zip(rows, before):
                    for (v, q), y in zip(rows, before):
                        if x != y and v != w:
                            yield p, q
            else:
                for p, q in self._stock(rows).items():
                    if self.head(p, q):
                        yield p, q

    def works_with(self, p0, p1):
        """Number of works that have twelve words in a row of the sentence from p0 to p1."""
        works = set()
        for p in range(p0, p1 - LONG + 2):
            g = self.long[p]
            if g:
                works.update(self.long_work[self.long_edge[g]:self.long_edge[g + 1]])
        return len(works)

    def quotations(self):
        """Every quotation of plan.md, one row for each stretch of a quoting record, in page order.

        Overlapping runs of one record are one quotation: the longest, then the lowest partner. Its source is
        the longest partner, then the lowest, that has the sentence without a word of saying.
        """
        token, by_record = self.token, {}
        for p, q in self._starts():
            p0, p1, q0, q1 = self.spread(p, q, self.length(p, q, LONG))
            # A word of saying inside the sentence does not introduce it, unless nothing else does.
            partner_said = self.introduced(q0)
            if not self.introduced(p0):
                x, y = self.inside(p0, p1), self.inside(q0, q1)
                if x is None or p1 - x < LONG:
                    continue
                partner_said = partner_said or y is not None
                q0 = y + 1 if y is not None else q0 + (x + 1 - p0)
                p0 = x + 1
            by_record.setdefault(self.record_of[p], set()).add((p0 - p1 - 1, q0, p0, p1, q1, partner_said))
        out = []
        for r in sorted(by_record):
            rows, kept = sorted(by_record[r]), []
            for row in rows:
                if all(row[3] < k[2] or row[2] > k[3] for k in kept):
                    kept.append(row)
            for size, q0, p0, p1, _, _ in sorted(kept, key=lambda k: k[2]):
                same = [x for x in rows if x[2] <= p1 and x[3] >= p0]
                source = next((x for x in same if not x[5]), None)
                item = {"record": r, "first": token[p0], "last": token[p1], "words": -size,
                        "works": self.works_with(p0, p1), "partner": self.record_of[q0],
                        "partner_first": token[q0], "source": None,
                        "partners": sorted({self.record_of[x[1]] for x in same})}
                if source:
                    _, b0, a0, a1, b1, _ = source
                    item["source"] = {"record": self.record_of[b0], "source_first": token[b0],
                                      "source_last": token[b1], "first": token[a0], "last": token[a1],
                                      "words": a1 - a0 + 1, "works": self.works_with(a0, a1)}
                out.append(item)
        return out
