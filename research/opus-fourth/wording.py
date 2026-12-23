"""Typed text to words, joined pairs, independent places, neighbours and word links.

Nothing in this file compares the order of one pair with the order of another.
Positions number the words of a text without و. The plan is in plan.md, and what
it leaves open is settled in decisions.md.
"""

from array import array
from collections import Counter, defaultdict, namedtuple
from hashlib import sha256
import math
import unicodedata

import lists

GAP = NEAR = 10  # "within ten words", and the numbers left unused between paragraphs
REACH = 12  # "within twelve words"
FEW = 3  # families that make a word or a bare pair attested

# The rules of decisions.md, the plan as first written, and a wider notion of a copy. A shared
# run of this many words makes two places copies. Only the first decides anything.
Rules = namedtuple("Rules", "name copies commoner around passages bare mirror whole rhyme voting")
GUARDED = Rules("guarded", 8, False, *[True] * 7)
PLAN = Rules("plan", 0, True, *[False] * 7)
SHORT = GUARDED._replace(name="short", copies=5)
RULES = {r.name: r for r in (GUARDED, PLAN, SHORT)}

FIRST = str.maketrans("آأإٱیکىۀ", "اااايكيه")  # as in the project's normalize
LETTERS = str.maketrans("ؤئپچژگےہەھۃ", "ويبجزكيهههة")
HAMZA = str.maketrans("", "", "ءٴ")
PRONOUNS = ("كما", "هما", "كم", "هم", "هن", "ها", "نا", "ني", "ك", "ه", "ي")
HEADS = (("ال", ""), ("بال", "ب"), ("كال", "ك"), ("فال", "ف"), ("لل", "ل"))
GOD = {"الله": "", "بالله": "ب", "لله": "ل", "فالله": "ف", "تالله": "ت"}


class Lazy(dict):
    """Work out each value once."""

    def __init__(self, make):
        self.make = make

    def __missing__(self, key):
        self[key] = value = self.make(key)
        return value


class Names(dict):
    """Give each new item the next number."""

    def __init__(self, *first):
        self.words = []
        for item in first:
            self[item]

    def __missing__(self, item):
        self[item] = number = len(self.words)
        self.words.append(item)
        return number


def _letter(code):
    char = chr(code).translate(FIRST)
    if unicodedata.category(char).startswith("M") or char in "ـ‌‍":
        return None
    return char if char.isalpha() and "ARABIC" in unicodedata.name(char, "") else " "


TABLE = Lazy(_letter)


def tokens(raw):
    """The words of the project's normalize, through a cached table."""
    return unicodedata.normalize("NFKC", raw).translate(TABLE).split()


def written(raw):
    """Each word of tokens() with its spelling on the page."""
    out, fold, page = [], "", ""
    for char in unicodedata.normalize("NFKC", raw) + " ":
        new = TABLE[ord(char)]
        if new == " ":
            if fold:
                out.append((fold, page))
            fold = page = ""
        elif new or fold:
            fold += new or ""
            page += char
    return out


def pre(word):
    return word.translate(LETTERS)


def spell(word):
    return word.translate(LETTERS).translate(HAMZA)


def _fold(words):
    folded = [t for w in words for t in tokens(w)]
    return {pre(t) for t in folded} | {spell(t) for t in folded}


PART = _fold(lists.PARTICLES) | {"اللهم"}
PERSIAN = _fold(lists.PERSIAN)
WHOLE = _fold(lists.WHOLE)
WAW, AL, TAIL = (frozenset(map(spell, _fold(x))) for x in (lists.WAW, lists.AL, lists.TAIL))
ENDINGS = _fold(lists.ENDINGS) | {""}
KEEP = {"ولي", "ورا", "وهن"}  # guardian, behind, weakness: not و and a particle


def rooted(word, roots):
    return any(word[:n] in roots and word[n:] in ENDINGS for n in range(2, len(word) + 1))


class Cutter:
    """Cut و, prepositions, the article and pronouns, from the searched part's words."""

    def __init__(self, vocab, rules=GUARDED):
        self.vocab, self.rules = vocab, rules
        self.few = 1 if rules.commoner else FEW

    def known(self, word):
        return self.vocab.get(word, 0) >= self.few

    def commoner(self, rest, whole):
        return self.vocab.get(rest, 0) > self.vocab.get(whole, 0)

    def joined(self, tok):
        """Does this typed word begin with the word و?"""
        word, rest = spell(tok), spell(tok[1:])
        if tok[:1] != "و" or len(rest) < 2 or word in KEEP:
            return False
        if pre(tok[1:]) in PART:
            return True
        if rooted(word, WAW):
            return False
        if self.rules.commoner:
            return self.commoner(rest, word)
        stems = [rest[len(h) :] for h, _ in HEADS if rest.startswith(h)]
        stems += [rest[1:]] if rest[0] in "بلكف" else []
        stems += [rest[: -len(p)] for p in PRONOUNS if rest.endswith(p)]
        return self.known(rest) or any(len(s) > 1 and self.known(s) for s in stems)

    def prefixed(self, word, letters="بلك"):
        """Would the first letter be cut as a preposition?"""
        rest = word[1:]
        return len(word) > 3 and word[0] in letters and self.known(rest) and self.commoner(rest, word)

    def same(self, word):
        """One key for one word, whether ة is typed as ة, ه or ت."""
        if self.rules.commoner:
            return word.replace("ة", "ه")
        if len(word) > 2 and word[-1] in "هت" and self.known(word[:-1] + "ة"):
            return word[:-1] + "ة"
        return word

    def cut(self, tok, persian):
        """Return the preposition, the form (0 bare, 1 article, 2+ pronoun) and the key."""
        word = spell(tok)
        if word in GOD:
            return GOD[word], 1, "الله"
        for head, letter in HEADS:
            stem = word[len(head) :]
            if word.startswith(head) and len(stem) > 1 and not rooted(word[len(letter) :], AL):
                if not letter or self.known(stem) or self.known("ال" + stem):
                    return letter, 1, self.same(stem)
        letter = ""
        if self.prefixed(word, "ب" if persian else "بلك"):
            letter, word = word[0], word[1:]
        feminine = word[-1:] == "ه" and self.known(word[:-1] + "ة")
        if not persian and word not in TAIL and not feminine:
            for code, tail in enumerate(PRONOUNS, 2):
                stem = word[: -len(tail)]
                if not word.endswith(tail) or len(stem) < 2:
                    continue
                if stem[-1] == "ت" and self.known(stem[:-1] + "ة"):
                    stem = stem[:-1] + "ة"
                strict = self.rules.commoner or tail in ("ي", "ني")
                if self.known(stem) and stem not in PART and (not strict or self.commoner(stem, word)):
                    return letter, code, self.same(stem)
        return letter, 0, self.same(word)


Pair = namedtuple("Pair", "pos size type order para bare")
Line = namedtuple("Line", "at rest join typed tag key form prep part alt")


class Text:
    """Some records laid end to end, with their pairs."""

    def __init__(self, cutter, toks, names, types):
        self.cutter, self.rules = cutter, cutter.rules
        self.toks, self.names, self.types = toks, names, types
        self.key, self.where = array("I", [0] * GAP), array("I", [0] * GAP)
        self.form, self.part, self.tag = bytearray(GAP), bytearray([1] * GAP), bytearray(GAP)
        self.alt = {}  # another reading of a word that keeps its و
        self.records, self.paras, self.found, self.pairs = [], [], [], []
        self.bare, self.tally = defaultdict(set), Counter()
        words = toks.words
        self.split = Lazy(self._split)
        self.arabic = Lazy(lambda t: self._cut(t, False))
        self.persian = Lazy(lambda t: self._cut(t, True))
        self.marks = Lazy(lambda t: pre(words[t]) in PERSIAN or any(c in words[t] for c in "پچژگ"))
        self.whole = Lazy(lambda t: spell(words[t]) in WHOLE)

    def _split(self, t):
        """Kind of typed word (0 plain, 1 و alone, 2 و joined, 3 empty), rest, other reading."""
        tok = self.toks.words[t]
        if not spell(tok):
            return 3, t, 0
        if tok == "و":
            return 1, t, 0
        if self.cutter.joined(tok):
            return 2, self.toks[tok[1:]], 0
        other = tok[0] == "و" and len(spell(tok)) > 2
        return 0, t, self.names[self.cutter.cut(tok[1:], False)[2]] if other else 0

    def _cut(self, t, persian):
        tok = self.toks.words[t]
        prep, form, key = self.cutter.cut(tok, persian)
        part = pre(tok) in PART or bool(prep) and key in PART
        return self.names[key], form, ord(prep) - 0x600 if prep else 0, part

    def line(self, ids):
        """The words of one paragraph, without و."""
        at, rest, alt, join, typed, wait = [], [], [], bytearray(), bytearray(), 0
        split = self.split
        for i, t in enumerate(ids):
            kind, r, other = split[t]
            if kind == 0 or kind == 2 and wait:
                at.append(i), rest.append(t), join.append(wait), typed.append(0)
                alt.append(0 if wait else other)
                wait = 0
            elif kind == 2:
                at.append(i), rest.append(r), join.append(1), typed.append(1), alt.append(0)
            elif kind == 1:
                wait = 1
        n = len(rest)
        tag = bytearray(n)
        if self.rules.passages:
            marks = self.marks
            for i in [i for i, r in enumerate(rest) if marks[r]]:
                lo, hi = max(0, i - REACH), min(n, i + REACH + 1)
                tag[lo:hi] = b"\1" * (hi - lo)
        cuts = [(self.persian if p else self.arabic)[r] for r, p in zip(rest, tag)]
        key, form, prep, part = zip(*cuts) if cuts else ((),) * 4
        return Line(at, rest, join, typed, tag, key, bytes(form), bytes(prep), bytes(part), alt)

    def add(self, pin, family, author, language, paragraphs):
        """Take one record. Each paragraph is its number and its token numbers."""
        self.records.append((pin, family, author, language))
        for number, ids in paragraphs:
            line = self.line(ids)
            if not line.key:
                continue
            start, para = len(self.key), len(self.paras)
            self.key.extend(line.key), self.key.extend([0] * GAP)
            self.where.extend([para] * (len(line.key) + GAP))
            self.form += line.form + bytes(GAP)
            self.part += line.part + b"\1" * GAP
            self.tag += line.tag + bytes(GAP)
            for i, k in enumerate(line.alt):
                if k:
                    self.alt[start + i] = k
            self.paras.append((len(self.records) - 1, number, start, start + len(line.key)))
            for a, size, bare in self.pairs_in(line):
                self._keep(line, start, para, a, size, bare, family)

    def pairs_in(self, line, tally=True):
        """Find the places where form allows a pair: start, size, and whether form was silent."""
        join, form, part, prep, key, rules = line.join, line.form, line.part, line.prep, line.key, self.rules
        n = len(key)
        for i in range(1, n):
            if not join[i]:
                continue
            why = "unlike"
            for size in (3, 2, 1):
                a, b = i - size, i + size
                if a < 0 or b > n or any(join[a + 1 : i]) or any(join[i + 1 : b]):
                    continue
                if form[a:i] != form[i:b] or any(part[a:b]):
                    continue
                if prep[a + 1 : i] != prep[i + 1 : b] or prep[i] not in (0, prep[a]):
                    continue
                bare = not any(form[a:i])
                if bare and size > 1 and rules.bare:
                    continue
                if key[a:i] == key[i:b]:
                    why = "same words"
                elif a >= size and join[a] and form[a - size : a] == form[a:i] and not any(part[a - size : a]):
                    why = "longer list"
                elif b + size <= n and join[b] and form[b : b + size] == form[i:b] and not any(part[b : b + size]):
                    why = "longer list"
                elif rules.whole and a and self.whole[line.rest[a - 1]]:
                    why = "between"
                elif rules.mirror and not self._mirror(line, a, i):
                    why = "one way only"
                else:
                    why = "found"
                    yield a, size, bare
                break
            if tally:
                self.tally[why, "Persian" if line.tag[i] else "Arabic"] += 1

    def _mirror(self, line, a, i):
        """Would the pair be found if its members changed places?"""
        left, right = (self.toks.words[line.rest[j]] for j in (a, i))
        if line.prep[a] and not line.prep[i]:  # the preposition moves to the other member
            letter = chr(line.prep[a] + 0x600)
            short = letter == "ل" and line.form[a] == 1  # للعباد from ل and العباد
            left, right = ("ا" if short else "") + left[1:], letter + right[short:]
            for word, prep, j in ((left, "", a), (right, letter, i)):
                if self.cutter.cut(word, line.tag[j]) != (prep, line.form[j], self.names.words[line.key[j]]):
                    return False
        return not line.typed[i] or self.cutter.joined("و" + left)

    def _keep(self, line, start, para, a, size, bare, family):
        i = a + size
        spelled = self.names.words
        left, right = line.key[a:i], line.key[i : i + size]
        order = " ".join(spelled[k] for k in left) > " ".join(spelled[k] for k in right)
        kind = self.types[(right, left) if order else (left, right)]
        if bare and len(self.bare[kind]) < FEW:
            self.bare[kind].add(family)
        self.found.append(Pair(start + a, size, kind, int(order), para, bare))

    def finish(self, recurrent=None):
        """Settle bare pairs and overlaps, and spell every pair one way for finding copies."""
        if recurrent is None:
            recurrent = {t for t, f in self.bare.items() if len(f) >= FEW}
        self.recurrent, end = recurrent, 0
        self.canon = array("I", self.key)
        for p in self.found:
            tag = "Persian" if self.tag[p.pos] else "Arabic"
            if p.bare and self.rules.bare and p.type not in recurrent:
                self.tally["bare and rare", tag] += 1
            elif p.pos < end:
                self.tally["overlap", tag] += 1
            else:
                self.pairs.append(p)
                self.tally["pair", tag] += 1
                end = p.pos + 2 * p.size
                if p.order:
                    mid = p.pos + p.size
                    self.canon[p.pos : mid], self.canon[mid:end] = self.key[mid:end], self.key[p.pos : mid]
        self.found = []
        return self

    def runs(self, p, q):
        """Every run of eight words that holds the words p to q, or the whole of less."""
        _, _, lo, hi = self.paras[self.where[p]]
        c, run = self.canon, self.rules.copies
        if hi - lo <= run:
            return [c[lo:hi].tobytes()]
        if q - p + 1 >= run:
            return [c[p : q + 1].tobytes()]
        return [c[s : s + run].tobytes() for s in range(max(lo, q - run + 1), min(p, hi - run) + 1)]

    def record(self, pos):
        return self.records[self.paras[self.where[pos]][0]]

    def address(self, pos):
        """Record, paragraph and word, counted from one without و."""
        r, number, start, _ = self.paras[self.where[pos]]
        return self.records[r][0], number, pos - start + 1


def mark(text, *positions):
    """SHA-256 of record and position, the only rule for choosing among places."""
    pin, number, _ = text.address(positions[0])
    words = "/".join(str(text.address(p)[2]) for p in positions)
    return sha256(f"opus-fourth/{pin}/{number}/{words}".encode()).hexdigest()


Place = namedtuple("Place", "type order families home author language tag form mark pair")


class Places:
    """Join copies, so that each place is one independent use of a pair."""

    def __init__(self, text, known=None):
        self.of, self.all = [-1] * len(text.pairs), []
        kinds = defaultdict(list)
        for n, p in enumerate(text.pairs):
            kinds[p.type].append(n)
        old = defaultdict(list)
        for p in known.pairs if known else ():
            if p.type in kinds:
                old[p.type].append(p)
        self.copied = 0
        for kind, members in kinds.items():
            for group in self._groups(text, members, known, old[kind]):
                marks = sorted((mark(text, text.pairs[n].pos), n) for n in group)
                best = text.pairs[marks[0][1]]
                orders = {text.pairs[n].order for n in group}
                homes = [text.record(text.pairs[n].pos) for n in group]
                _, home, _, language = text.record(best.pos)
                form = text.form[best.pos : best.pos + best.size]
                place = Place(
                    kind, orders.pop() if len(orders) == 1 else None, frozenset(h[1] for h in homes), home,
                    min(h[2] for h in homes), language, text.tag[best.pos], bytes(form), *marks[0],
                )
                for n in group:
                    self.of[n] = len(self.all)
                self.all.append(place)

    def _groups(self, text, members, known, old):
        if not text.rules.copies:
            return [[n] for n in members]
        if len(members) == 1 and not old:
            return [members]
        parent = {n: n for n in members}

        def top(n):
            while parent[n] != n:
                parent[n] = n = parent[parent[n]]
            return n

        taken = {w for p in old for w in known.runs(p.pos, p.pos + 2 * p.size - 1)}
        first, drop = {}, set()
        for n in members:
            p = text.pairs[n]
            for w in text.runs(p.pos, p.pos + 2 * p.size - 1):
                if w in taken:
                    drop.add(n)
                parent[top(n)] = top(first.setdefault(w, n))
        groups = defaultdict(list)
        for n in members:
            groups[top(n)].append(n)
        lost = {top(n) for n in drop}
        self.copied += len(lost)
        return [g for t, g in groups.items() if t not in lost]

    def free(self):
        """Pairs that stand in each order in three families, copies counted once."""
        seen = defaultdict(lambda: (set(), set()))
        for p in self.all:
            if p.order is not None:
                seen[p.type][p.order].add(p.home)
        return {t for t, orders in seen.items() if min(map(len, orders)) >= FEW}


Vote = namedtuple("Vote", "mark a b pos_a pos_b gap first words")


def neighbours(text):
    """Pairs of one paragraph of which the second begins within twelve words of the first."""
    pairs, i = text.pairs, 0
    while i < len(pairs):
        j = i + 1
        while j < len(pairs) and pairs[j].para == pairs[i].para:
            if pairs[j].pos - pairs[j - 1].pos - 2 * pairs[j - 1].size >= REACH:
                break
            j += 1
        yield range(i, j)  # a chain
        i = j


def gap(p, q):
    return q.pos - p.pos - 2 * p.size


def four(types, a, b):
    """The members of two kinds of pair without any word that stands in two of them."""
    sets = [frozenset(m) for m in types.words[a] + types.words[b]]
    count = Counter(k for s in sets for k in s)
    return tuple(frozenset(k for k in s if count[k] == 1) for s in sets)


def votes(text, places, free, banned=frozenset()):
    """One place for each combination of two pairs, chosen by hash before anything is scored.

    Every independent place has one chance, however often it was copied. Among its copies the
    lowest hash gives the position.
    """
    good, disputed, why = {}, {}, Counter()
    pairs, of = text.pairs, places.of
    for chain in neighbours(text):
        for i in chain:
            for j in range(i + 1, chain.stop):
                p, q = pairs[i], pairs[j]
                if gap(p, q) >= REACH:
                    break
                if p.type == q.type or not (p.type in free or q.type in free):
                    why["same pair" if p.type == q.type else "neither free"] += 1
                    continue
                both = min(p.type, q.type), max(p.type, q.type)
                words = four(text.types, p.type, q.type)
                if both in banned or min(of[i], of[j]) < 0:
                    why["scored or copied before"] += 1
                elif not all(words):
                    why["shared word"] += 1
                else:
                    a, b = places.all[of[i]], places.all[of[j]]
                    book = disputed if a.order is None or b.order is None else good
                    vote = Vote(mark(text, p.pos, q.pos), of[i], of[j], p.pos, q.pos, gap(p, q), i == chain.start and j == i + 1, words)
                    chance = sha256((a.mark + b.mark).encode()).hexdigest() if text.rules.copies else "", vote.mark
                    if both not in book or chance < book[both][0]:
                        book[both] = chance, vote
    disputed = {k: v for k, (_, v) in disputed.items() if k not in good}
    return {k: v for k, (_, v) in good.items()}, disputed, why


class Index:
    """In how many families do two words stand near each other, their partners absent?"""

    def __init__(self, text, words):
        self.text, self.pos = text, {k: array("I") for k in words}
        pos = self.pos
        for p, k in enumerate(text.key):
            if k in pos:
                pos[k].append(4 * p)
        self.family = [text.records[r][1] for r, _, _, _ in text.paras]
        self.reach = {k: len({self.family[text.where[p // 4]] for p in at}) for k, at in pos.items()}

    def links(self, words, skip=frozenset(), seeds=()):
        """Families for x-u, x-v, y-u and y-v. Families that share such a line count as one.

        Families in skip do not count, nor do copies of their lines. seeds name more lines
        whose copies do not count, as (link, text, p, q).
        """
        text, around = self.text, self.text.rules.around
        key, alt, where, family = text.key, text.alt, text.where, self.family
        found = [], [], [], []
        rivals = [words[1 - a] | words[5 - b] for a in (0, 1) for b in (2, 3)]
        events = []
        for label, group in enumerate(words):
            for k in group:
                events += [p + label for p in self.pos.get(k, ())]
        events.sort()
        # The closest two words of a valid stretch are always next to each other here:
        # another x or u between them would be closer, and y or v would spoil it.
        last = -99
        for e in events:
            if (e ^ last) & 2 and (e >> 2) - (last >> 2) <= NEAR:
                p, q, a, b = last >> 2, e >> 2, last & 3, e & 3
                link = 2 * min(a, b) + max(a, b) - 2
                rival = rivals[link]
                lo, hi = (p - NEAR, q + NEAR + 1) if around else (p + 1, q)
                if rival.isdisjoint(key[lo:hi]) and not (around and any(alt.get(i) in rival for i in range(lo, hi))):
                    found[link].append((family[where[p]], p, q))
            last = e
        return tuple(
            self._groups(lines, skip, [seed[1:] for seed in seeds if seed[0] == link]) if lines else 0
            for link, lines in enumerate(found)
        )

    def _groups(self, lines, skip, seeds):
        """Groups of families without a shared line. None stands for whatever must not count."""
        text, homes = self.text, {home for home, _, _ in lines}
        if not text.rules.copies:
            return len(homes - skip)
        parent = {home: None if home in skip else home for home in (*homes, None)}
        first = {run: None for source, p, q in seeds for run in source.runs(p, q)}

        def top(home):
            while parent[home] != home:
                home = parent[home]
            return home

        for home, p, q in lines:
            for run in text.runs(p, q):
                a, b = top(home), top(first.setdefault(run, home))
                if a != b:
                    a, b = (b, a) if a is None else (a, b)
                    parent[a] = b
        return sum(parent[home] == home for home in homes)


LOG = [round(1e6 * math.log(n + 0.5)) for n in range(15000)]
INVERSE = [round(1e12 / (n + 0.5)) for n in range(15000)]


def lean(n):
    """Log odds ratio in millionths, and how many standard errors (0, 1, 2) it clears.

    Positive if x goes with u and y with v. A ratio of exactly zero has no direction (-1).
    """
    ratio = LOG[n[0]] + LOG[n[3]] - LOG[n[1]] - LOG[n[2]]
    square = sum(INVERSE[c] for c in n)
    return ratio, -1 if not ratio else 2 if ratio**2 >= 4 * square else 1 if ratio**2 >= square else 0


def held(index, words, n):
    """Do both favoured links beat what the words' own frequencies give the crossed ones?"""
    size = [LOG[min(14999, sum(index.reach.get(k, 0) for k in w))] for w in words]
    lift = [LOG[n[2 * a + b]] - size[a] - size[2 + b] for a in (0, 1) for b in (0, 1)]
    good, other = ((lift[0], lift[3]), (lift[1], lift[2]))
    if lean(n)[0] < 0:
        good, other = other, good
    return 2 * min(good) > sum(other)


SOUNDS = "sound", "last", "two", "cadence"


def _pattern(word):
    return tuple(c if c in "اوي" else "" for c in word)


def _same_sound(measure, a, b):
    (x, tail_x), (u, tail_u) = a, b
    if measure == "last":
        return x[-1:] == u[-1:]
    if measure == "two":
        return x[-2:].replace("و", "ي") == u[-2:].replace("و", "ي")
    x, u = x + tail_x, u + tail_u
    alike = _pattern(x) == _pattern(u)
    return alike if measure == "cadence" else alike or x[-2:] == u[-2:]


def sounds(names, words, forms):
    """Which sorting does sound prefer? Positive if x-u and y-v. Zero is no side.

    words are the closing keys of the four members, forms the forms of the two closing words.
    "sound" is the plan's rule. The others part last letter, last two letters and cadence.
    "even" is 1 if those three find all four links alike.
    """
    tails = [PRONOUNS[f - 2] if f > 1 else "" for f in forms for _ in (0, 1)]
    short = [(names.words[k][:-1] if names.words[k].endswith("ة") else names.words[k], t) for k, t in zip(words, tails)]
    full = [(names.words[k].replace("ة", "ه"), t) for k, t in zip(words, tails)]
    out, even = {}, 1
    for measure in SOUNDS:
        x, y, u, v = full if measure in ("sound", "cadence") else short
        four = [_same_sound(measure, a, b) for a, b in ((x, u), (y, v), (x, v), (y, u))]
        out[measure] = four[0] + four[1] - four[2] - four[3]
        even &= measure == "sound" or len(set(four)) == 1
    return {**out, "even": int(even)}
