"""Typed text to words, joined pairs, independent places, neighbours and word links.

Nothing in this file compares the order of one pair with the order of another.
Positions number the words of a text without و. The plan is in plan.md, and what
it leaves open is settled in decisions.md.
"""

from array import array
from collections import Counter, defaultdict, namedtuple
from fractions import Fraction
from hashlib import sha256
import math
import re
import unicodedata

import lists

GAP = NEAR = 10  # "within ten words", and the numbers left unused between stretches of text
REACH = 12  # "within twelve words"
SEEN = REACH + 4  # words either side that can bear on how a pair is read
FEW = 3  # families that make a word or a bare pair attested

# guarded is the primary run. plan is the plan as first written, and short takes a shared run of
# five words for a copy instead of eight. The last two are for comparison and decide nothing.
Rules = namedtuple("Rules", "name copies guarded")
GUARDED, PLAN, SHORT = Rules("guarded", 8, True), Rules("plan", 0, False), Rules("short", 5, True)
RULES = {r.name: r for r in (GUARDED, PLAN, SHORT)}

FIRST = str.maketrans("آأإٱیکىۀ", "اااايكيه")  # as in the project's normalize
LETTERS = str.maketrans("ؤئپچژگےہەھۃ", "ويبجزكيهههة")
HAMZA = str.maketrans("", "", "ءٴ")
PRONOUNS = ("كما", "هما", "كم", "هم", "هن", "ها", "نا", "ني", "ك", "ه", "ي")
HEADS = (("ال", ""), ("بال", "ب"), ("كال", "ك"), ("فال", "ف"), ("لل", "ل"))
GOD = {"الله": "", "بالله": "ب", "لله": "ل", "فالله": "ف", "تالله": "ت"}
UNSURE = 99  # a form that cannot be told, as in لليل, "for a night" or "for the night"

# Explicit gaps: two dots or more, an ellipsis sign, a row of stars or lines, brackets that hold
# no word or an editor's word for "illegible". One full stop is no gap.
SIGNS = re.compile(
    r"(?:[.۔·•]\s*){2,}|[⋯⋮]|(?:[*٭_]\s*){2,}|(?:[-–—]\s*){3,}|(?<=\s)ـ{2,}(?=\s)"
    rf"|[\[({{]\s*(?:{'|'.join(lists.LOST)})?[^\w\[\](){{}}]*[\])}}]"
)
ENDED, ETC = "انتهي", "الخ"  # "it is ended" closes a quotation, "etc." cuts it short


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


class Sign(str):
    """What divides two stretches of a paragraph."""

    @property
    def omits(self):
        """Is text missing here? انتهى only ends a quotation."""
        return self not in ("", ENDED)


def stretches(raw, read=tokens, guarded=True):
    """The words of a paragraph between its explicit gaps, with the sign before and after each.

    انتهى and الخ stay with the words before them. Both can also be ordinary words, which no
    rule here tells. So every انتهى divides the text. That can lose neighbours and never makes any.
    """
    raw = unicodedata.normalize("NFKC", raw)
    signs, whole = list(SIGNS.finditer(raw)) if guarded else [], read(raw)
    plain = whole if read is tokens else [fold for fold, _ in whole]
    if not guarded or not signs and ENDED not in plain and ETC not in plain:
        return [(whole, Sign(), Sign())]
    items, at = [], 0
    for m in (*signs, None):
        for word in read(raw[at : m.start() if m else len(raw)]):
            fold = word if read is tokens else word[0]
            items += [word, Sign(fold)] if fold in (ENDED, ETC) else [word]
        if m:
            items.append(Sign(" ".join(m[0].split())))
            at = m.end()
    out, words, before = [], [], Sign()
    for item in items:
        if not isinstance(item, Sign):
            words.append(item)
        elif words:
            out.append((words, before, item))
            words, before = [], item
        else:  # several signs in a row: an omission outweighs a mere end
            before = item if item.omits else before
            if out:
                out[-1] = (*out[-1][:2], before)
    return out + [(words, before, Sign())] if words else out


def pre(word):
    return word.translate(LETTERS)


def spell(word):
    return word.translate(LETTERS).translate(HAMZA)


def _fold(words):
    folded = [t for w in words for t in tokens(w)]
    return {pre(t) for t in folded} | {spell(t) for t in folded}


TYPED = {t for w in lists.PARTICLES for t in tokens(w)}  # چ and گ kept, so that وجه is not و چه
PART = _fold(lists.PARTICLES) | {"اللهم"}
PERSIAN = _fold(lists.PERSIAN)
WHOLE = _fold(lists.WHOLE)
WAW, AL, TAIL = (frozenset(map(spell, _fold(x))) for x in (lists.WAW, lists.AL, lists.TAIL))
ENDINGS = _fold(lists.ENDINGS) | {""}
KEEP = {"ولي", "ورا", "وهن", "وداد"}  # guardian, behind, weakness, affection: not و and a particle
OWN = frozenset("پچژگ")  # letters of Persian. LETTERS folds them for matching, as the plan says


def rooted(word, roots):
    return any(word[:n] in roots and word[n:] in ENDINGS for n in range(2, len(word) + 1))


def lifted(word):
    """The typed word as it would be written without its preposition."""
    if word == "لله":
        return "الله"
    return "ا" + word[1:] if word.startswith("لل") else word[1:]


def put(letter, word, article):
    """The typed word as it would be written with this preposition. ل and الليل give لليل."""
    if letter == "ل" and article:
        return "ل" + word[2 if word[2:3] == "ل" else 1 :]
    return letter + word


class Cutter:
    """Cut و, prepositions, the article and pronouns, from the searched part's words."""

    def __init__(self, vocab, rules=GUARDED):
        self.vocab, self.rules, self.guarded = vocab, rules, rules.guarded
        self.few = FEW if rules.guarded else 1

    def known(self, word):
        return self.vocab.get(word, 0) >= self.few

    def commoner(self, rest, whole):
        return self.vocab.get(rest, 0) > self.vocab.get(whole, 0)

    def joined(self, tok):
        """Does this typed word begin with the word و?"""
        word, rest = spell(tok), spell(tok[1:])
        if tok[:1] != "و" or len(rest) < 2 or word in KEEP:
            return False
        if tok[1:] in TYPED:
            return True
        if rooted(word, WAW) and OWN.isdisjoint(tok):
            return False
        if pre(tok[1:]) in PART:
            return True
        if not self.guarded:
            return self.commoner(rest, word)
        stems = [rest[len(h) :] for h, _ in HEADS if rest.startswith(h)]
        stems += [rest[1:]] if rest[0] in "بلكف" else []
        stems += [rest[: -len(p)] for p in PRONOUNS if rest.endswith(p)]
        return self.known(rest) or any(len(s) > 1 and self.known(s) for s in stems)

    def prefixed(self, word, letters="بلك"):
        """Would the first letter be cut as a preposition?"""
        rest = word[1:]
        return len(word) > 3 and word[0] in letters and self.known(rest) and self.commoner(rest, word)

    def lam(self, word):
        """Is this ل before a noun that itself begins with ل? The article cannot be seen then."""
        noun, other = word[1:], word[2:]
        return self.known("ال" + noun) or self.known(noun) and not (self.known(other) or self.known("ال" + other))

    def same(self, word):
        """One key for one word, whether ة is typed as ة, ه or ت."""
        if not self.guarded:
            return word.replace("ة", "ه")
        if len(word) > 2 and word[-1] in "هت" and self.known(word[:-1] + "ة"):
            return word[:-1] + "ة"
        return word

    def cut(self, tok, persian):
        """Return the preposition, the form (0 bare, 1 article, 2+ pronoun) and the key."""
        word = spell(tok)
        if word in GOD:
            return GOD[word], 1, "الله"
        if self.guarded and word.startswith("لل") and len(word) > 3 and self.lam(word):
            return "ل", UNSURE, self.same(word[1:])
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
                strict = not self.guarded or tail in ("ي", "ني")
                if self.known(stem) and stem not in PART and (not strict or self.commoner(stem, word)):
                    return letter, code, self.same(stem)
        return letter, 0, self.same(word)


Pair = namedtuple("Pair", "pos size type order para bare")
Line = namedtuple("Line", "ids at rest join typed tag key form prep part alt")
Para = namedtuple("Para", "record number start end base before after")  # base words of it stand earlier


class Text:
    """Some records laid end to end, with their pairs. Every stretch between gaps stands alone."""

    def __init__(self, cutter, toks, names, types):
        self.cutter, self.rules = cutter, cutter.rules
        self.toks, self.names, self.types = toks, names, types
        self.key, self.where = array("I", [0] * GAP), array("I", [0] * GAP)
        self.form, self.part, self.tag = bytearray(GAP), bytearray([1] * GAP), bytearray(GAP)
        self.alt = {}  # another reading of a word that keeps its و
        self.records, self.paras, self.found, self.pairs = [], [], [], []
        self.bare, self.tally, self.gaps = defaultdict(set), Counter(), []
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
        """Key, form, preposition, and whether the word can be no member of a pair."""
        tok = self.toks.words[t]
        prep, form, key = self.cutter.cut(tok, persian)
        own = self.rules.guarded and not OWN.isdisjoint(tok)  # گل, "flower", is not كل, "all"
        part = tok in TYPED if own else pre(tok) in PART or bool(prep) and key in PART or form == UNSURE
        return self.names[tok if own and key in PART else key], form, ord(prep) - 0x600 if prep else 0, part

    def line(self, ids):
        """The words of one stretch, without و."""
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
        if self.rules.guarded:
            marks = self.marks
            for i in [i for i, r in enumerate(rest) if marks[r]]:
                lo, hi = max(0, i - REACH), min(n, i + REACH + 1)
                tag[lo:hi] = b"\1" * (hi - lo)
        cuts = [(self.persian if p else self.arabic)[r] for r, p in zip(rest, tag)]
        key, form, prep, part = zip(*cuts) if cuts else ((),) * 4
        return Line(ids, at, rest, join, typed, tag, key, bytes(form), bytes(prep), bytes(part), alt)

    def add(self, pin, family, author, language, paragraphs):
        """Take one record. A paragraph is its number and its stretches, as (word numbers, signs)."""
        self.records.append((pin, family, author, language))
        for number, parts in paragraphs:
            base = 0
            for ids, before, after in parts:
                line = self.line(ids)
                self.gaps += [(pin, number, 0, before)] if before and not base else []
                if line.key:
                    self._lay(line, Para(len(self.records) - 1, number, len(self.key), len(self.key) + len(line.key), base, before, after), family)
                base += len(line.key)
                self.gaps += [(pin, number, base, after)] if after else []

    def _lay(self, line, para, family):
        n, size = len(self.paras), para.end - para.start
        self.key.extend(line.key), self.key.extend([0] * GAP)
        self.where.extend([n] * (size + GAP))
        self.form += line.form + bytes(GAP)
        self.part += line.part + b"\1" * GAP
        self.tag += line.tag + bytes(GAP)
        for i, k in enumerate(line.alt):
            if k:
                self.alt[para.start + i] = k
        self.paras.append(para)
        for a, size, bare in self.pairs_in(line, (para.before, para.after)):
            self._keep(line, para.start, n, a, size, bare, family)

    def pairs_in(self, line, signs=(Sign(), Sign()), only=None):
        """Yield start, size and whether form was silent, wherever form allows a pair.

        only names one و to look at. Then nothing is tallied and the pair is not turned round.
        """
        join, form, part, prep = line.join, line.form, line.part, line.prep
        n, guarded = len(form), self.rules.guarded
        for i in range(1, n) if only is None else (only,):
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
                if bare and size > 1 and guarded:
                    continue
                why = self._refused(line, a, i, b, signs, only is None)
                if not why:
                    why = "found"
                    yield a, size, bare
                break
            if only is None:
                self.tally[why, "Persian" if line.tag[i] else "Arabic"] += 1

    def _refused(self, line, a, i, b, signs, turn):
        """Why a pair that form allows is not taken, or nothing. No answer depends on its order."""
        key, form, join, part, n, size = line.key, line.form, line.join, line.part, len(line.key), i - a
        if key[a:i] == key[i:b]:
            return "same words"
        before = a >= size and join[a] and form[a - size : a] == form[a:i] and not any(part[a - size : a])
        after = b + size <= n and join[b] and form[b : b + size] == form[i:b] and not any(part[b : b + size])
        if before or after:
            return "longer list"
        if not self.rules.guarded:
            return ""
        # One definite word joined to a definite phrase is a list too, whatever their lengths.
        if a and join[a] and not part[a - 1] and form[a - 1] == form[a] != 0:
            return "longer list"
        if b < n and join[b] and not part[b] and form[b] == form[i] != 0:
            return "longer list"
        if a and self.whole[line.rest[a - 1]]:
            return "between"
        if signs[0].omits and a == 0 or signs[1].omits and b == n:
            return "beside a gap"
        if len(set(line.tag[a:b])) > 1:
            return "edge of a Persian passage"
        # A definite word straight before or after may belong to the member: "the clear day".
        if a and not join[a] and not part[a - 1] and form[a - 1] and form[a] in (1, form[a - 1]):
            return "beside another such word"
        if b < n and not join[b] and not part[b] and form[b - 1] and form[b] in (1, form[b - 1]):
            return "beside another such word"
        return "one way only" if turn and not self._turns(line, a, i, b, signs) else ""

    def _turns(self, line, a, i, b, signs):
        """Write the members the other way round, read the place again and expect the same pair."""
        words, rest, at, ids, size = self.toks.words, line.rest, line.at, line.ids, i - a
        left, right = [words[t] for t in rest[a:i]], [words[t] for t in rest[i:b]]
        if line.prep[a] and not line.prep[i]:  # the preposition moves to the other member
            left[0], right[0] = lifted(left[0]), put(chr(line.prep[a] + 0x600), right[0], line.form[i] == 1)
        right[0] = "و" * line.typed[a] + right[0]
        left[0] = "و" * line.typed[i] + left[0]
        turned = right + ["و"] * (1 - line.typed[i]) + left
        lo, hi = max(0, a - SEEN), min(len(rest), b + SEEN)
        start, end = at[lo] if lo else 0, at[hi - 1] + 1 if hi < len(rest) else len(ids)
        again = self.line([*ids[start : at[a]], *(self.toks[w] for w in turned), *ids[at[b - 1] + 1 : end]])
        k, m, z = a - lo, a - lo + size, a - lo + 2 * size
        if again.key[k:m] != line.key[i:b] or again.key[m:z] != line.key[a:i] or again.prep[k] != line.prep[a]:
            return False
        if again.form[k:z] != line.form[a:b] or again.tag[k:z] != line.tag[a:b]:
            return False
        signs = signs[0] if lo == 0 else Sign(), signs[1] if hi == len(rest) else Sign()
        return any((start, long) == (k, size) for start, long, _ in self.pairs_in(again, signs, only=m))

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
        """Settle bare pairs and overlaps, and lay out a second text with every pair in one order.

        Where two readings overlap, neither is certain, and guarded keeps neither. The second
        text (canon) puts the member first that comes first in the alphabet. Copies are found on
        it, and guarded counts words on it. So no written order, in any family, reaches a count.
        """
        if recurrent is None:
            recurrent = {t for t, f in self.bare.items() if len(f) >= FEW}
        self.recurrent, end, guarded = recurrent, 0, self.rules.guarded
        self.canon, self.canon_alt = array("I", self.key), dict(self.alt)
        rare = [guarded and p.bare and p.type not in recurrent for p in self.found]
        found = [p for p, r in zip(self.found, rare) if not r]
        for p in (p for p, r in zip(self.found, rare) if r):
            self.tally["bare and rare", "Persian" if self.tag[p.pos] else "Arabic"] += 1
        for n, p in enumerate(found):
            tag, stop = "Persian" if self.tag[p.pos] else "Arabic", p.pos + 2 * p.size
            clash = p.pos < end or guarded and n + 1 < len(found) and found[n + 1].pos < stop
            if clash:
                self.tally["overlap", tag] += 1
            else:
                self.pairs.append(p)
                self.tally["pair", tag] += 1
                if p.order:
                    mid = p.pos + p.size
                    self.canon[p.pos : mid], self.canon[mid:stop] = self.key[mid:stop], self.key[p.pos : mid]
                    for i in range(p.pos, mid):
                        for here, there in ((i, i + p.size), (i + p.size, i)):
                            self.canon_alt[here] = self.alt.get(there, 0)
            end = max(end, stop) if guarded or not clash else end
        self.found = []
        return self

    def runs(self, p, q):
        """Every run of eight words that holds the words p to q, or the whole of a shorter stretch."""
        para = self.paras[self.where[p]]
        c, run, lo, hi = self.canon, self.rules.copies, para.start, para.end
        if hi - lo <= run:
            return [c[lo:hi].tobytes()]
        if q - p + 1 >= run:
            return [c[p : q + 1].tobytes()]
        return [c[s : s + run].tobytes() for s in range(max(lo, q - run + 1), min(p, hi - run) + 1)]

    def record(self, pos):
        return self.records[self.paras[self.where[pos]].record]

    def address(self, pos):
        """Record, paragraph and word, counted from one without و, also after a gap."""
        para = self.paras[self.where[pos]]
        return self.records[para.record][0], para.number, para.base + pos - para.start + 1


def mark(text, *positions):
    """SHA-256 of record and position, the only rule for choosing among places."""
    pin, number, _ = text.address(positions[0])
    words = "/".join(str(text.address(p)[2]) for p in positions)
    return sha256(f"opus-fourth/{pin}/{number}/{words}".encode()).hexdigest()


Place = namedtuple("Place", "type order families home author language tag form mark pair")


class Places:
    """Join copies, so that each place is one independent use of a pair.

    A place shared by the Báb and Bahá'u'lláh is the Báb's. Author, language and form come from
    one and the same copy, the author's own with the lowest hash.
    """

    def __init__(self, text, known=None):
        self.of, self.all = [-1] * len(text.pairs), []
        kinds, old = defaultdict(list), defaultdict(list)
        for n, p in enumerate(text.pairs):
            kinds[p.type].append(n)
        for p in known.pairs if known else ():
            if p.type in kinds:
                old[p.type].append(p)
        self.copied = 0
        for kind, members in kinds.items():
            for group in self._groups(text, members, known, old[kind]):
                homes = [text.record(text.pairs[n].pos) for n in group]
                author = min(h[2] for h in homes)
                name, n = min((mark(text, text.pairs[n].pos), n) for n, h in zip(group, homes) if h[2] == author)
                best, orders = text.pairs[n], {text.pairs[n].order for n in group}
                _, home, _, language = text.record(best.pos)
                self.all.append(Place(
                    kind, orders.pop() if len(orders) == 1 else None, frozenset(h[1] for h in homes), home,
                    author, language, text.tag[best.pos], bytes(text.form[best.pos : best.pos + best.size]), name, n,
                ))
                for n in group:
                    self.of[n] = len(self.all) - 1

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

    def usual(self):
        """For every place the commoner order of its pair with that author, or None if there is none.

        A place's own order may be the odd one out, so it does not stand for custom.
        """
        seen = Counter((p.type, p.author, p.order) for p in self.all)
        lead = [seen[p.type, p.author, 1] - seen[p.type, p.author, 0] for p in self.all]
        return [int(n > 0) if n else None for n in lead]


Vote = namedtuple("Vote", "mark a b pos_a pos_b gap apart first words bars")


def neighbours(text):
    """Pairs of one stretch of which the second begins within twelve words of the first."""
    pairs, i = text.pairs, 0
    while i < len(pairs):
        j = i + 1
        while j < len(pairs) and pairs[j].para == pairs[i].para:
            if pairs[j].pos - pairs[j - 1].pos - 2 * pairs[j - 1].size >= REACH:
                break
            j += 1
        yield range(i, j)  # a chain, called a passage if it has four pairs or more
        i = j


def gap(p, q):
    return q.pos - p.pos - 2 * p.size


def four(types, a, b):
    """The members x, y, u and v of two kinds of pair, and what bars each link.

    A word that stands in two members speaks for neither. It still bars a stretch, as every
    word of the two members does that are not being linked.
    """
    sets = [frozenset(m) for m in types.words[a] + types.words[b]]
    count = Counter(k for s in sets for k in s)
    return tuple(frozenset(k for k in s if count[k] == 1) for s in sets), barred(sets)


def barred(sets):
    """For x-u, x-v, y-u and y-v the words that must be absent."""
    return tuple(sets[1 - x] | sets[5 - u] for x in (0, 1) for u in (2, 3))


def votes(text, places, free, banned=frozenset()):
    """One place for each combination of two pairs, chosen by hash before anything is scored.

    Every independent place has one chance, however often it was copied. Among its copies the
    author's own with the lowest hash gives the position.
    """
    good, disputed, why = {}, {}, Counter()
    pairs, of = text.pairs, places.of
    for chain in neighbours(text):
        for i in chain:
            dropped = 0
            for j in range(i + 1, chain.stop):
                p, q = pairs[i], pairs[j]
                dropped += pairs[j - 1].size
                if gap(p, q) >= REACH:
                    break
                if p.type == q.type or not (p.type in free or q.type in free):
                    why["same pair" if p.type == q.type else "neither free"] += 1
                    continue
                both = min(p.type, q.type), max(p.type, q.type)
                words, bars = four(text.types, p.type, q.type)
                if both in banned or min(of[i], of[j]) < 0:
                    why["scored or copied before"] += 1
                elif not all(words):
                    why["shared word"] += 1
                else:
                    a, b = places.all[of[i]], places.all[of[j]]
                    first = int(i == chain.start and j == i + 1) if len(chain) > 3 else -1
                    vote = Vote(mark(text, p.pos, q.pos), of[i], of[j], p.pos, q.pos, gap(p, q), q.pos - p.pos - dropped, first, words, bars)
                    ticket = sha256((a.mark + b.mark).encode()).hexdigest() if text.rules.copies else ""
                    chance = ticket, text.record(p.pos)[2] != a.author, vote.mark
                    book = disputed if a.order is None or b.order is None else good
                    if both not in book or chance < book[both][0]:
                        book[both] = chance, vote
    disputed = {k: v for k, (_, v) in disputed.items() if k not in good}
    return {k: v for k, (_, v) in good.items()}, disputed, why


class Index:
    """In how many families do two words stand near each other, their partners absent?"""

    def __init__(self, text, words):
        self.text, self.pos = text, {k: array("I") for k in words}
        self.key, self.alt = (text.canon, text.canon_alt) if text.rules.guarded else (text.key, text.alt)
        pos = self.pos
        for p, k in enumerate(self.key):
            if k in pos:
                pos[k].append(4 * p)
        self.family = [text.records[p.record][1] for p in text.paras]
        self.reach = {k: len({self.family[text.where[p // 4]] for p in at}) for k, at in pos.items()}

    def links(self, words, bars=None, skip=frozenset(), seeds=()):
        """Families for x-u, x-v, y-u and y-v. Families that share such a line count as one.

        Families in skip do not count, nor do copies of their lines. seeds name more lines
        whose copies do not count, as (link, text, p, q).
        """
        bars, where, found, events = bars or barred(words), self.text.where, ([], [], [], []), []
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
                if self._absent(bars[link], p, q):
                    found[link].append((self.family[where[p]], p, q))
            last = e
        return tuple(
            self._groups(lines, skip, [seed[1:] for seed in seeds if seed[0] == link]) if lines else 0
            for link, lines in enumerate(found)
        )

    def _absent(self, rival, p, q):
        """Are these words absent from p to q and for ten words beyond either end?

        The ten words run on into the next stretch of the record. If text is missing there,
        nobody can tell, and the answer is no.
        """
        text = self.text
        if not text.rules.guarded:
            return rival.isdisjoint(self.key[p + 1 : q])
        if not self._free_of(rival, p - NEAR, q + NEAR + 1):
            return False
        n = text.where[p]
        home = text.paras[n]
        for step, left in ((-1, NEAR - p + home.start), (1, NEAR - home.end + 1 + q)):
            m = n
            while left > 0:
                if (text.paras[m].before if step < 0 else text.paras[m].after).omits:
                    return False
                m += step
                if not 0 <= m < len(text.paras) or text.paras[m].record != home.record:
                    break
                lo, hi = text.paras[m].start, text.paras[m].end
                if not (self._free_of(rival, max(lo, hi - left), hi) if step < 0 else self._free_of(rival, lo, min(hi, lo + left))):
                    return False
                left -= hi - lo
        return True

    def _free_of(self, rival, lo, hi):
        alt = self.alt
        return rival.isdisjoint(self.key[lo:hi]) and not any(alt.get(i) in rival for i in range(lo, hi))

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


def lean(n):
    """Which way four counts lean, by how many standard errors, the ratio, and the level cleared.

    The way is 1 if x goes with u and y with v, -1 if they cross, and 0 only if the odds ratio is
    exactly one. It is settled in whole numbers, since a rounded logarithm can take a tie for a
    direction or a small lead for a tie. The level is 0, 1 or 2 whole standard errors, -1 for a tie.
    """
    a, b, c, d = (2 * k + 1 for k in n)  # counts plus one half, doubled
    straight, crossed = a * d, b * c
    if straight == crossed:
        return 0, 0.0, 0.0, -1
    side, most, least = 1 if straight > crossed else -1, max(straight, crossed), min(straight, crossed)
    ratio = math.log1p((most - least) / least)
    errors = ratio / math.sqrt(math.fsum(2 / k for k in (a, b, c, d)))
    return side, errors, side * ratio, min(2, int(errors))


def held(index, words, n):
    """Do both favoured links beat what the words' own frequencies give the crossed ones?"""
    size = [2 * sum(index.reach.get(k, 0) for k in w) + 1 for w in words]
    lift = [Fraction(2 * n[2 * x + u] + 1, size[x] * size[2 + u]) for x in (0, 1) for u in (0, 1)]
    good, other = (lift[0], lift[3]), (lift[1], lift[2])
    if lean(n)[0] < 0:
        good, other = other, good
    return min(good) ** 2 > other[0] * other[1]


SOUNDS = "sound", "last", "two", "cadence"
ALIKE = str.maketrans("صثذضظطحغ", "سسزززتهق")  # Persian pronounces these alike


def _pattern(word):
    return tuple(c if c in "اوي" else "" for c in word)


def _same_sound(measure, x, u):
    if measure == "last":
        return x[-1:] == u[-1:]
    if measure == "two":
        return x[-2:].replace("و", "ي") == u[-2:].replace("و", "ي")
    alike = _pattern(x) == _pattern(u)
    return alike if measure == "cadence" else alike or x[-2:] == u[-2:]


def sounds(names, words, forms, persian=False):
    """Which sorting does sound prefer? Positive if x-u and y-v. Zero is no side.

    words are the closing keys of the four members, forms the forms of the two closing words.
    "sound" is the plan's rule, on the words as spoken with their pronouns. The others part last
    letter, last two letters and cadence. "even" is 1 if those three find all four links alike.
    """
    short, full = [], []
    for n, k in enumerate(words):
        word, form = names.words[k], forms[n // 2]
        if persian:
            word = word.translate(ALIKE)
        stem = word[:-1] if word.endswith("ة") else word
        ending = "" if stem == word else "ت" if form > 1 else "ه"  # رحمة, but رحمته
        short.append(stem)
        full.append(stem + ending + (PRONOUNS[form - 2] if form > 1 else ""))
    out, even = {}, 1
    for measure in SOUNDS:
        x, y, u, v = full if measure in ("sound", "cadence") else short
        same = [_same_sound(measure, *two) for two in ((x, u), (y, v), (x, v), (y, u))]
        out[measure] = same[0] + same[1] - same[2] - same[3]
        even &= measure == "sound" or len(set(same)) == 1
    return {**out, "even": int(even)}
