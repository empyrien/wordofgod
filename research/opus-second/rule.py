"""The rule of plan.md: shapes, twins, scores, second texts. This module reads and writes no files.

Words are whole numbers, their places in a vocabulary list. Scores are whole millionths held in
floats, so sums, ties and limits are exact. Choices the plan leaves open are marked FROZEN here and
listed in implementation.md.
"""
from bisect import bisect_left, bisect_right
from collections import Counter
from itertools import combinations
from math import log
import random

SEED = 20261222
UNIT = 1_000_000          # one point of score
CAP = 3.0 * UNIT
NONE = -1e15              # "no such text": far below any real sum, and exact in a float
NEED = 4                  # different lexical twins in a second text
KNOWN = 5                 # families, besides the one being read, that make a word established
MASK = (1 << 20) - 1      # a pair of words is one number: first << 20 | second

ALPHABET = "ابتثجحخدذرزسشصضطظعغفقكلمنهوي" + "پچژگ"
ANYWHERE = ("جچحخ", "دذ", "رزژ", "سش", "صض", "طظ", "عغ")
INNER = ANYWHERE + ("بپتثني", "فق")      # before the last letter
LAST = ANYWHERE + ("بپتث",)              # as the last letter
REAL = {frozenset(p) for g in INNER for p in combinations(g, 2)}
LONG = {frozenset(p) for p in combinations("اوي", 2)}

FRONTS = ("ال", "بال", "كال", "لل")
ENDS = tuple("هما كما تما هم هن كم كن تم نا ها ني وا ون ين ان ات".split())


# ---------------------------------------------------------------- shapes and invented pairings

def heads(groups):
    return {x: g[0] for g in groups for x in g}


class Shapes:
    """The real shape groups, or an invented pairing in which each letter borrows another's group."""

    def __init__(self, image=None):
        self.image = {x: x for x in ALPHABET}
        self.image.update(image or {})
        if sorted(self.image.values()) != sorted(ALPHABET):
            raise ValueError("A pairing must be a permutation of the 32 letters")
        inner, last = heads(INNER), heads(LAST)
        self.inner = {x: inner.get(y, y) for x, y in self.image.items()}
        self.last = {x: last.get(y, y) for x, y in self.image.items()}

    def key(self, word):
        return "".join(self.inner.get(c, c) for c in word[:-1]) + self.last.get(word[-1], word[-1])

    def groups(self):
        """The letters joined in each position, in a fixed order. It identifies the pairing."""
        out = []
        for table in (self.inner, self.last):
            joined = {}
            for x in ALPHABET:
                joined.setdefault(table[x], []).append(x)
            out.append(sorted("".join(sorted(g)) for g in joined.values() if len(g) > 1))
        return out

    def allowed(self):
        """No two letters with one real shape in any position, and no two of ا و ي."""
        return not any(
            frozenset(p) in REAL or frozenset(p) in LONG
            for side in self.groups() for g in side for p in combinations(g, 2)
        )


def shuffles(order, count, rng, seen, bands=True, limit=20_000_000):
    """`count` different allowed pairings. `order` ranks the 32 letters by frequency.

    FROZEN: two shuffles that join the same letters are one pairing and count once.
    """
    cuts = [order[i:i + 8] for i in range(0, 32, 8)] if bands else [order]
    found, draws = [], 0
    while len(found) < count:
        draws += 1
        if draws > limit:
            raise RuntimeError(f"Only {len(found)} different pairings in {limit} shuffles")
        image = {}
        for cut in cuts:
            new = list(cut)
            rng.shuffle(new)
            image.update(zip(cut, new))
        shapes = Shapes(image)
        if shapes.allowed():
            name = repr(shapes.groups())
            if name not in seen:
                seen.add(name)
                found.append(shapes)
    return found, draws


class Coder:
    """Shape keys for a whole vocabulary at once. One byte per letter, with its own code when last."""

    def __init__(self, *vocabularies):
        letters = sorted(set(ALPHABET).union(*(set("".join(v)) for v in vocabularies)))
        if len(letters) > 126:
            raise ValueError("Too many different letters for one-byte codes")
        self.code = {c: i + 1 for i, c in enumerate(letters)}
        self.blob = b"\0".join(
            bytes([self.code[c] for c in w[:-1]] + [self.code[w[-1]] + 128])
            for v in vocabularies for w in v
        )

    def keys(self, shapes):
        table = bytearray(range(256))
        for c, i in self.code.items():
            table[i] = self.code[shapes.inner.get(c, c)]
            table[i + 128] = self.code[shapes.last.get(c, c)] + 128
        return self.blob.translate(bytes(table)).split(b"\0")


# ---------------------------------------------------------------- twins

def stem(word):
    """Remove affixes in the plan's order, each only if three letters remain."""
    if word[0] in "وف" and len(word) > 3:
        word = word[1:]
    for front in FRONTS:
        if word.startswith(front) and len(word) - len(front) >= 3:
            word = word[len(front):]
            break
    if word[0] in "بسكل" and len(word) > 3:
        word = word[1:]
    if word[0] in "اتني" and len(word) > 3:
        word = word[1:]
    for end in ENDS:
        if word.endswith(end) and len(word) - len(end) >= 3:
            word = word[:-len(end)]
            break
    if word[-1] in "اتكنهي" and len(word) > 3:
        word = word[:-1]
    return word


def forms(words):
    """Two numbers per word. Twins are grammatical if either number agrees, otherwise lexical.

    Also returns the number of every stem.
    """
    names, stems, tails = {}, [], []
    for i, w in enumerate(words):
        stems.append(names.setdefault(stem(w), len(names)))
        # Only the first letter differs and both are from ي ت ن. Other words get a number of their own.
        tails.append(names.setdefault("+" + w[1:], len(names)) if w[0] in "يتن" else -i - 1)
    return stems, tails, names


def twin_table(keys, known, stems, tails, wanted):
    """(lexical, grammatical) twins among the `known` words for every wanted word that has any."""
    groups, table = {}, {}
    for v in known:
        groups.setdefault(keys[v], []).append(v)
    for w in wanted:
        group = groups.get(keys[w])
        if group and (len(group) > 1 or group[0] != w):
            s, t = stems[w], tails[w]
            lexical, grammatical = [], []
            for v in group:
                if v != w:
                    (grammatical if stems[v] == s or tails[v] == t else lexical).append(v)
            table[w] = tuple(lexical), tuple(grammatical)
    return table


def figures(keys, known, stems, tails, weights):
    """Weight of the words with a lexical twin, and the average number of twins of those words."""
    groups, having, total = {}, 0, 0
    for v in known:
        groups.setdefault(keys[v], []).append(v)
    for w, weight in weights:
        group = groups.get(keys[w])
        if group and (len(group) > 1 or group[0] != w):
            s, t = stems[w], tails[w]
            n = 0
            for v in group:
                if v != w and stems[v] != s and tails[v] != t:
                    n += 1
            if n:
                having += weight
                total += n * weight
    return having, total / having if having else 0.0


# ---------------------------------------------------------------- scores

class Reference:
    """How many searched families have one word directly after another.

    `enter(f)` takes a family out of every count, so that no text helps to score itself.
    `leave()` puts it back. s(x, y) is the score of step 6 of the plan.
    """

    def __init__(self, size, pairs, family_pairs, family_words):
        """`pairs` counts families by pair. `family_*(f)` return the different pairs and words of f."""
        self.pairs, self.family_pairs, self.family_words = pairs, family_pairs, family_words
        self.out, self.inn, self.total = [0] * size, [0] * size, 0
        for k, n in pairs.items():
            self.out[k >> 20] += n
            self.inn[k & MASK] += n
            self.total += n
        self.families = [0] * size
        self.inside = None

    def count_words(self, families):
        """Families per word. FROZEN: V in the add-½ share is the number of different words that
        occur in the counted families, the family being read left out."""
        for f in families:
            for w in self.family_words(f):
                self.families[w] += 1
        self.kinds = sum(1 for n in self.families if n)
        self.lo = [log(n + 5.0) for n in self.out]
        self.iv = [1.0 / (n + 0.5) for n in self.inn]
        self.un = [self.blank(x) for x in range(len(self.out))]
        self.scale = self.total + 0.5 * self.kinds
        return self

    def widen(self, size):
        """Room for words that occur only in texts outside the searched part."""
        more = size - len(self.out)
        for column, value in ((self.out, 0), (self.inn, 0), (self.families, 0), (self.lo, log(5.0)),
                              (self.iv, 2.0), (self.un, 0.0)):
            column.extend([value] * more)

    def blank(self, x):
        """The score of any pair that no counted family has. It depends on the first word only."""
        value = log(5.0) - self.lo[x]
        return -CAP if value <= -3.0 else (value * UNIT + 0.5) // 1.0

    def s(self, x, y):
        n = self.pairs.get(x << 20 | y)
        if not n:
            return self.un[x]
        value = log(n * (self.iv[y] * self.scale) + 5.0) - self.lo[x]
        return CAP if value >= 3.0 else -CAP if value <= -3.0 else (value * UNIT + 0.5) // 1.0

    def _move(self, f, by):
        pairs, out, inn = self.pairs, self.out, self.inn
        keys = self.family_pairs(f)
        for k in keys:
            pairs[k] += by
            out[k >> 20] += by
            inn[k & MASK] += by
        self.total += by * len(keys)
        words = self.family_words(f)
        for w in words:
            before = self.families[w]
            self.families[w] = before + by
            self.kinds += (before + by > 0) - (before > 0)
            self.lo[w] = log(out[w] + 5.0)
            self.iv[w] = 1.0 / (inn[w] + 0.5)
            self.un[w] = self.blank(w)
        self.scale = self.total + 0.5 * self.kinds

    def enter(self, f):
        if self.inside is not None:
            raise RuntimeError("Another family is already out of the counts")
        self._move(f, -1)
        self.inside = f

    def leave(self):
        self._move(self.inside, 1)
        self.inside = None


# ---------------------------------------------------------------- second texts, quickly

NIL = (NONE,) * 4


def top(x, y):
    if x is NIL:
        return y
    if y is NIL:
        return x
    return (x[0] if x[0] > y[0] else y[0], x[1] if x[1] > y[1] else y[1],
            x[2] if x[2] > y[2] else y[2], x[3] if x[3] > y[3] else y[3])


def bounds(paragraphs, twins, small, ref):
    """An upper limit on the best second text of each paragraph.

    It asks for four lexical replacements but not for four different ones, so it can only be too
    high, never too low. `profile` settles every paragraph whose limit reaches a level that counts.
    A state holds the best sums with one, two, three and four or more lexical replacements so far.
    """
    get, lo, iv, un, scale = ref.pairs.get, ref.lo, ref.iv, ref.un, ref.scale
    found = []
    for words in paragraphs:
        best = NONE
        replaced = ()                      # the previous word gave way to a twin
        k0 = k1 = k2 = m = NIL             # it stayed, after 0, 1 or 2 longer words that stayed
        p = 0
        for w in words:
            t = twins[w]
            new = ()
            if t is not None:
                new = []
                live = m is not NIL
                if live:
                    ma, mb, mc, md = m
                    kp, np, lp = p << 20, un[p], lo[p]
                for lexical in (1, 0):
                    for v in t[1 - lexical]:
                        a = b = c = d = NONE
                        near = iv[v] * scale
                        for ku, nu, lu, ea, eb, ec, ed in replaced:
                            n = get(ku | v)
                            if n:
                                s = log(n * near + 5.0) - lu
                                s = CAP if s >= 3.0 else -CAP if s <= -3.0 else (s * UNIT + 0.5) // 1.0
                            else:
                                s = nu
                            ea += s
                            if ea > a:
                                a = ea
                            eb += s
                            if eb > b:
                                b = eb
                            ec += s
                            if ec > c:
                                c = ec
                            ed += s
                            if ed > d:
                                d = ed
                        if live:
                            n = get(kp | v)
                            if n:
                                s = log(n * near + 5.0) - lp
                                s = CAP if s >= 3.0 else -CAP if s <= -3.0 else (s * UNIT + 0.5) // 1.0
                            else:
                                s = np
                            if ma + s > a:
                                a = ma + s
                            if mb + s > b:
                                b = mb + s
                            if mc + s > c:
                                c = mc + s
                            if md + s > d:
                                d = md + s
                        if lexical:
                            if c > d:
                                d = c
                            if d > best:
                                best = d
                            new.append((v << 20, un[v], lo[v], 0.0, a, b, d))
                        elif replaced or live:
                            new.append((v << 20, un[v], lo[v], a, b, c, d))
            if replaced:
                a = b = c = d = NONE
                near = iv[w] * scale
                for ku, nu, lu, ea, eb, ec, ed in replaced:
                    n = get(ku | w)
                    if n:
                        s = log(n * near + 5.0) - lu
                        s = CAP if s >= 3.0 else -CAP if s <= -3.0 else (s * UNIT + 0.5) // 1.0
                    else:
                        s = nu
                    ea += s
                    if ea > a:
                        a = ea
                    eb += s
                    if eb > b:
                        b = eb
                    ec += s
                    if ec > c:
                        c = ec
                    ed += s
                    if ed > d:
                        d = ed
                came = (a, b, c, d)
            else:
                came = NIL
            if small[w]:
                if came is not NIL:
                    k0 = top(k0, came)
                    m = top(m, came)
            elif came is not NIL or m is not NIL:
                k2 = k1
                k1 = top(k0, came)
                k0 = NIL
                m = top(k1, k2)
            replaced = new
            p = w
        found.append(best)
    return found


# ---------------------------------------------------------------- second texts, exactly

ALL = None        # four different lexical twins have been used


def spell(entry):
    """The words of a text as (word, 1 if it replaced the written one)."""
    out, node = [], entry[4]
    while node is not None:
        out.append(node[:2])
        node = node[2]
    return out[::-1]


def ranked(entries, names):
    """Best first: higher score, more replacements, earlier start, then alphabetical order.

    FROZEN: alphabetical order compares the normalized words in turn by code point, and a text that
    is the beginning of another comes first.
    """
    def key(e):
        return -e[0], -e[1], e[2]
    entries = sorted(entries, key=key)
    if any(key(a) == key(b) for a, b in zip(entries, entries[1:])):
        entries.sort(key=lambda e: (key(e), [names[w] for w, _ in spell(e)]))
    return entries


def front(entries, names):
    """Drop a text if a better one has used at least the same different twins."""
    kept = []
    for e in ranked(entries, names) if len(entries) > 1 else entries:
        for k in kept:
            if k[3] is ALL or (e[3] is not ALL and e[3] <= k[3]):
                break
        else:
            kept.append(e)
    return kept


def step(entry, gain, word, changed, lexical, need):
    score, count, start, used, node = entry
    if lexical and used is not ALL and word not in used:
        used = ALL if len(used) + 1 >= need else used | {word}
    return score + gain, count + changed, start, used, (word, changed, node)


def advance(replaced, kept, before, option, score, need, reduce, start=None):
    """Read one more word. `kept` holds texts whose last word stayed, by longer words kept in a row.

    An option is (word, small, may stay, lexical twins, grammatical twins). A small word has one or
    two letters: it always stays and does not count towards three in a row.
    """
    word, small, stays, lexical, grammatical = option
    new = {}
    for twins, different in ((lexical, True), (grammatical, False)):
        for v in twins:
            got = []
            if start is not None and different:
                used = ALL if need < 2 else frozenset((v,))
                got.append((0.0, 1, start, used, (v, 1, None)))
            for u, entries in replaced.items():
                gain = score(u, v)
                got += [step(e, gain, v, 1, different, need) for e in entries]
            if kept[0] or kept[1] or kept[2]:
                gain = score(before, v)
                for part in kept:
                    got += [step(e, gain, v, 1, different, need) for e in part]
            if got:
                new[v] = reduce(got)
    if not stays:
        return new, ([], [], [])
    came = []
    for u, entries in replaced.items():
        gain = score(u, word)
        came += [step(e, gain, word, 0, False, need) for e in entries]
    old = [[step(e, 0.0, word, 0, False, need) for e in part] for part in kept]
    parts = (old[0] + came, old[1], old[2]) if small else ([], old[0] + came, old[1])
    return new, tuple(reduce(part) for part in parts)


def options(words, twins, small):
    empty = (), ()
    return [(w, small[w], True) + (twins[w] or empty) for w in words]


def as_run(end, entry):
    text = spell(entry)
    return dict(score=int(entry[0]), start=entry[2], end=end,
                words=[w for w, _ in text], changed=[c for _, c in text])


def profile(choices, score, names, need=NEED):
    """Every record set by a second text as the words are read, and the best second text.

    Each step is the best eligible text that ends at the word just read, listed when it beats every
    text that ended earlier. The first step at or above a level is therefore the first word at which
    an eligible second text reaches that level. Later words cannot change an earlier step.

    FROZEN: all of step 5, the four different lexical twins included, decides what may win. A text
    that fails is no second text and cannot hide one that qualifies. A score must be above zero.
    """
    def reduce(entries):
        return front(entries, names)
    steps, best, last, highest = [], None, None, 0.0
    replaced, kept, before = {}, ([], [], []), None
    for i, option in enumerate(choices):
        replaced, kept = advance(replaced, kept, before, option, score, need, reduce, i)
        before = option[0]
        ends = [e for v in option[3] for e in replaced.get(v, ()) if e[3] is ALL]
        if not ends:
            continue
        e = ranked(ends, names)[0]
        if e[0] > highest:
            highest = e[0]
            steps.append((i, e))
        if e[0] > 0 and (best is None or e[0] > best[0]
                         or e[0] == best[0] and ranked([best, e], names)[0] is e):
            best, last = e, i
    return [as_run(i, e) for i, e in steps], as_run(last, best) if best else None


def spans(choices, score, names, need=NEED, keep=2):
    """The best texts that begin at the first word and end at the last one."""
    def reduce(entries):
        seen, out = Counter(), []
        for e in ranked(entries, names):
            if seen[e[3]] < keep:
                seen[e[3]] += 1
                out.append(e)
        return out
    replaced, kept, before = {}, ([], [], []), None
    for i, option in enumerate(choices):
        replaced, kept = advance(replaced, kept, before, option, score, need, reduce, None if i else 0)
        before = option[0]
    ends = [e for v in choices[-1][3] for e in replaced.get(v, ()) if e[3] is ALL]
    return [as_run(len(choices) - 1, e) for e in ranked(ends, names)[:keep]]


def extend(choices, last, score, names):
    """What the rule gives after a passage whose last word is the twin `last`.

    FROZEN: the best-scoring way through exactly these words, no three longer words in a row
    staying. The last of them may stay. If three longer words in a row have no twin the text stops:
    no word is skipped, and the place where it stops is returned instead.
    """
    def reduce(entries):
        return front(entries, names)
    replaced, kept, before = {last: [(0.0, 0, 0, ALL, None)]}, ([], [], []), None
    for i, option in enumerate(choices):
        replaced, kept = advance(replaced, kept, before, option, score, NEED, reduce)
        before = option[0]
        if not replaced and not any(kept):
            return None, i
    ends = [e for part in list(replaced.values()) + list(kept) for e in part]
    return as_run(len(choices) - 1, ranked(ends, names)[0]), None


# ---------------------------------------------------------------- look-alike words near each other

def side_by_side(words, spans_, shape, open_, related, near=12, far=(100, 300)):
    """Near and far pairs of lexical twins in one record.

    `spans_` are the paragraphs as (start, end) within `words`. `related(u, w)` is true for two
    lexical twins that may be counted. FROZEN: distances count the words left after step 1, and a
    pair may be both near and far, counted once in each.
    """
    ids = [shape[w] for w in words]
    before, after = [None] * len(words), [None] * len(words)
    for a, b in spans_:
        for i in range(a, b):
            if i > a:
                before[i] = ids[i - 1]
            if i + 1 < b:
                after[i] = ids[i + 1]

    def alone(i, j):
        """False if the word before, or after, has the same shapes in both places."""
        return ((before[i] is None or before[i] != before[j])
                and (after[i] is None or after[i] != after[j]))

    close, places = set(), {}
    for a, b in spans_:
        recent = {}
        for i in range(a, b):
            w = words[i]
            if not open_[w]:
                continue
            c = ids[i]
            places.setdefault(c, {}).setdefault(w, []).append(i)
            earlier = recent.get(c)
            if earlier is None:
                recent[c] = [i]
                continue
            for j in reversed(earlier):
                if i - j > near:
                    break
                u = words[j]
                if u != w:
                    pair = (u, w) if u < w else (w, u)
                    if pair not in close and related(u, w) and alone(j, i):
                        close.add(pair)
            earlier.append(i)
    apart = set()
    low, high = far
    for group in places.values():
        if len(group) < 2:
            continue
        for u, w in combinations(sorted(group), 2):
            if not related(u, w):
                continue
            here, there = group[u], group[w]
            if len(there) < len(here):
                here, there = there, here
            for i in here:
                if any(alone(i, there[k])
                       for lo, hi in ((i - high, i - low), (i + low, i + high))
                       for k in range(bisect_left(there, lo), bisect_right(there, hi))):
                    apart.add((u, w))
                    break
    return close, apart


# ---------------------------------------------------------------- small statistics

def holm(p):
    """Adjusted values in the given order."""
    out, running = {}, 0.0
    for i, name in enumerate(sorted(p, key=lambda n: (p[n], n))):
        running = max(running, min(1.0, (len(p) - i) * p[name]))
        out[name] = running
    return out


def rng(*names):
    """A generator that depends only on the seed and on what it is for."""
    return random.Random("/".join(map(str, (SEED,) + names)))
