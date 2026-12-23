"""Where one text stops, does another go on? The passages, joins and first test of plan.md.

Every choice the plan leaves open is listed in specification.md, with the proofs used here.

Run from the repository root. COLLECTION is the pinned folder of 17 archives, OUT an empty folder
outside the archives. Each stage is a separate process, so that its memory is returned.

  python3 -B research/opus-third/study.py freeze OUT                 hashes of the programs, before any text
  python3 -B research/opus-third/study.py census COLLECTION OUT      denominators
  python3 -B research/opus-third/study.py plant COLLECTION OUT       planted passages, must pass before the rest
  python3 -B research/opus-third/study.py fold COLLECTION OUT --part 0   (then 1 and 2) build without one part
  python3 -B research/opus-third/study.py assign OUT                 one round for each distinct join, no texts read
  ---- scoring starts here ----
  python3 -B research/opus-third/study.py open COLLECTION OUT        look for the assigned joins in the parts left out
  python3 -B research/opus-third/study.py test1 OUT                  the counts and the first test
  python3 -B research/opus-third/study.py full COLLECTION OUT        build from all families, for the packets
  ---- packet.py, readers ----
  python3 -B research/opus-third/study.py outside COLLECTION OUT --ratings FILE [--quran FILE]

Stages fold, assign, full, open and test1 take --k 6 or --k 9 for the two comparison runs.
Python 3.9 or later, standard library only.
"""
import argparse
import csv
import gzip
import io
import json
import math
import platform
import random
import re
import sys
import time
import unicodedata
from array import array
from collections import Counter, defaultdict, namedtuple
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "blind"))
from predict import FOLD, normalize  # noqa: E402

# The numbers of plan.md. Only K has comparison values.
K = 7              # words that must be shared before a next word is read
OTHER_K = (6, 9)   # comparison runs, which decide nothing
FAMILIES = 2       # unrelated families that must agree on a step
LOOK = 10          # words compared each way where several words follow
VARIANT = 3        # words in a row that make two ways variants of one passage
STOCK = 24         # a string of K words in more families than this is a stock phrase
NEAR = 4           # words on each side that belong to a join
KEEP = 3           # of those, how many a text must have
READ_SIDE = 8      # words on each side of a join that is shown to readers
SHOW = 10          # words shown on each side
PARTS = 3
SEED = 20261222
RECORDS, BAB, BAHA, GROUPS, WORDS = 12312, 651, 11661, 12034, 6155977
PLANTED, PLANT_LENGTH, PLANT_PIECES, PLANT_SIZE, PLANT_SHARE = 60, 60, 6, (20, 35), (4, 5)
KNOWN_NEEDED, NEW_NEEDED, FOUND_KNOWN, FOUND_NEW, LEVEL = 30, 12, 10, 5, 0.01

# Letters folded for matching only, on top of the project's normalize.
EXTRA = str.maketrans({"ة": "ه", "ؤ": "و", "ئ": "ي", "پ": "ب", "چ": "ج", "ژ": "ز", "گ": "ك", "ء": None})
OMISSION = re.compile(r"\.{3,}|…")
END = "انتهي"      # intaha, "it is ended", as normalize writes it
WAW = "و"
JOINERS = "ـ" + chr(0x200C) + chr(0x200D)    # tatweel, the invisible non-joiner and the invisible joiner
PERSIAN = {"از", "است", "را", "كه", "در", "به", "اكر", "نيست", "شود", "بر", "هر"}
BIH = "به"
PERSIAN_LETTERS = set("پچژگ")
DROP = {"W": -1, "fW": -2, "fh": -3}    # words left out for matching, by their flags in match_key
STOP = -4


def digest(text):
    return sha256(text.encode("utf-8")).hexdigest()


def part_of(label):
    """The third to which a family belongs. It depends on the label alone."""
    return int(digest("opus-third/" + label), 16) % PARTS


# ---- words ----

Word = namedtuple("Word", "written normal key flags")


def match_key(word):
    """The form used for matching and its flags, from a word as normalize writes it.

    w  an opening waw was left out          W  the word is a lone waw, left out
    f  letters were folded for matching      h  nothing was left after folding (a lone hamza)

    An opening waw must be written as one. A folded ؤ at the start of a word stays (ؤمن is
    ومن). But where folding leaves nothing except a waw (ؤ, ؤء, وء), the word is a lone waw and
    is left out like one. The flags f and W together tell it from a waw written as such.
    """
    flags, body = "", word
    if word[0] == WAW and len(word[1:].translate(EXTRA)) >= 2:
        flags, body = "w", word[1:]
    key = body.translate(EXTRA)
    if key != body:
        flags += "f"
    if key == WAW:
        return "", flags + "W"
    if not key:
        return "", flags + "h"
    return key, flags


def pieces_of(chunk):
    """The written words inside one unspaced chunk, divided where normalize divides them."""
    out, current, letters = [], [], False
    for char in unicodedata.normalize("NFKC", chunk):
        folded = char.translate(FOLD)
        if unicodedata.category(folded).startswith("M") or folded in JOINERS:
            current.append(char)
        elif folded.isalpha() and "ARABIC" in unicodedata.name(folded, ""):
            current.append(char)
            letters = True
        else:
            if letters:
                out.append("".join(current))
            current, letters = [], False
    if letters:
        out.append("".join(current))
    return out


def spell(chunk):
    """The words of one unspaced chunk, with all flags.

    n  normalize changed a letter or a compatibility form
    m  marks, tatweel or joiners were removed
    c  the chunk holds something besides this word (punctuation, a numeral, another word)
    E  the word closes a quotation and ends a run
    """
    normal = normalize(chunk).split()
    written = pieces_of(chunk)
    if len(normal) != len(written):
        raise ValueError(f"cannot align {chunk!r}")
    plain = unicodedata.normalize("NFKC", chunk)
    out = []
    for form, word in zip(written, normal):
        key, flags = match_key(word)
        bare = "".join(c for c in form if not unicodedata.category(c).startswith("M") and c not in JOINERS)
        flags += "n" * (bare != word or plain != chunk) + "m" * (bare != form) + "c" * (form != plain)
        out.append(Word(form, word, "" if word == END else key, flags + "E" * (word == END)))
    return out


def hosts(gap, before, after):
    """Where each word goes that was left out between two tokens, as a string of b, a and u.

    gap has the flags of these words in order. before and after say if a matching word stands
    on that side, and not a break or an end of the text. Hamzas right after a matching word
    belong to it (b). All others belong to the matching word that follows (a). If a break or
    the end of the text comes first, they belong to no word (u).
    """
    cut = 0
    while before and cut < len(gap) and "h" in gap[cut]:
        cut += 1
    return "b" * cut + ("a" if after else "u") * (len(gap) - cut)


def words_of(paragraph):
    """Every written word of a paragraph in order. A None stands for a printed omission."""
    for j, piece in enumerate(OMISSION.split(paragraph)):
        if j:
            yield None
        for chunk in piece.split():
            for word in spell(chunk):
                yield word


def language_detail(words):
    """Persian, Arabic, or `only bih`: the one word of the list that is also common Arabic (bihi) and nothing else."""
    found = {w.normal.translate(EXTRA) for w in words} & PERSIAN
    if found - {BIH} or any(PERSIAN_LETTERS & set(w.normal) for w in words):
        return "Persian"
    return "only bih" if found else "Arabic"


def language(words):
    """The label of the plan: the rule of the lost-words addendum without 'ān', on Word tuples."""
    return "Arabic" if language_detail(words) == "Arabic" else "Persian"


# ---- texts ----

class Corpus:
    """Texts as one array of word numbers, called tokens. A zero is a break. It ends a run and never matches.

    readings yields (catalogue number, family label, [(paragraph number, paragraph), ...]).
    expected maps a catalogue number to its published number of normalized words.
    marks says what a break is, an omission or a closing word. The end of a text is not in it.
    dropped counts the words left out, by their flags and by `hosts`.
    """

    def __init__(self, readings, expected=None):
        records = sorted(((pin, label, list(paragraphs)) for pin, label, paragraphs in readings), key=lambda r: r[0])
        self.pins = [r[0] for r in records]
        if len(set(self.pins)) != len(self.pins):
            raise ValueError("a catalogue number occurs twice")
        self.labels = [r[1] for r in records]
        self.texts = [r[2] for r in records]
        self.family_names = sorted(set(self.labels))
        number = {name: i for i, name in enumerate(self.family_names)}
        self.family = [number[label] for label in self.labels]
        if len(records) > 65535:
            raise ValueError("too many texts for the position arrays")
        self.vocab, self.names = {}, [None]
        self.ids, self.para, self.num = array("I"), array("I"), array("I")
        self.rec_at, self.fam_at = array("H"), array("H")
        self.words, self.dropped, self.breaks, self.marks = [], Counter(), Counter(), {}
        self._spelled = {}
        self.starts = [0]    # first token of every text, and the end
        cache, flags_of = {}, {code: flags for flags, code in DROP.items()}
        ids, para, num = self.ids, self.para, self.num
        for r, paragraphs in enumerate(self.texts):
            start, count = len(ids), 0
            run, gap = False, []    # is there a matching word since the last break, and what was left out since the last token
            for n, text in paragraphs:
                w = 0
                for j, piece in enumerate(OMISSION.split(text)):
                    if j:
                        gap = self._settle(gap, run, False)
                        run = False
                        self._break("omission", n, w)
                    for chunk in piece.split():
                        codes = cache.get(chunk)
                        if codes is None:
                            codes = cache[chunk] = self._codes(chunk)
                        for code in codes:
                            w += 1
                            if code > 0:
                                if gap:
                                    gap = self._settle(gap, run, True)
                                run = True
                                ids.append(code), para.append(n), num.append(w)
                            elif code == STOP:
                                gap = self._settle(gap, run, False)
                                run = False
                                self._break("closing word", n, w)
                            else:
                                gap.append(flags_of[code])
                count += w
            self._settle(gap, run, False)
            ids.append(0), para.append(0), num.append(0)
            size = len(ids) - start
            self.starts.append(len(ids))
            self.rec_at.extend(array("H", [r]) * size)
            self.fam_at.extend(array("H", [self.family[r]]) * size)
            self.words.append(count)
            if expected is not None and expected[self.pins[r]] != count:
                raise ValueError(f"{self.pins[r]} has {count} words, not the published {expected[self.pins[r]]}")
        matching = len(ids) - len(records) - sum(self.breaks.values())
        if sum(self.words) != matching + sum(self.dropped.values()) + self.breaks["closing word"]:
            raise ValueError("a written word is neither matched nor left out")

    def _settle(self, gap, before, after):
        """Counts the words left out before a token by their flags and where they go. Returns the next gap, empty."""
        self.dropped.update(flags + where for flags, where in zip(gap, hosts(gap, before, after)))
        return []

    def _break(self, kind, n, w):
        """An omission after word w of paragraph n, or the closing word that is word w."""
        self.marks[len(self.ids)] = kind
        self.breaks[kind] += 1
        self.ids.append(0), self.para.append(n), self.num.append(w)

    def _codes(self, chunk):
        out = []
        for word in normalize(chunk).split():
            if word == END:
                out.append(STOP)
                continue
            key, flags = match_key(word)
            if not key:
                out.append(DROP[flags])
                continue
            if key not in self.vocab:
                self.vocab[key] = len(self.names)
                self.names.append(key)
            out.append(self.vocab[key])
        return tuple(out)

    @classmethod
    def of_numbers(cls, other, texts):
        """A corpus of changed texts with the words of another. Its places count tokens, not written words."""
        new = cls(())
        new.vocab, new.names = other.vocab, other.names
        new.pins, new.labels = [t[0] for t in texts], [t[1] for t in texts]
        new.family_names = sorted(set(new.labels))
        number = {name: i for i, name in enumerate(new.family_names)}
        new.family = [number[label] for label in new.labels]
        for r, (_, _, numbers) in enumerate(texts):
            numbers = array("I", numbers)
            if not numbers or numbers[-1]:
                numbers.append(0)
            new.ids.extend(numbers)
            new.para.extend(array("I", [1]) * len(numbers))
            new.num.extend(array("I", range(1, len(numbers) + 1)))
            new.rec_at.extend(array("H", [r]) * len(numbers))
            new.fam_at.extend(array("H", [new.family[r]]) * len(numbers))
            new.starts.append(len(new.ids))
        return new

    def author(self, r):
        return self.pins[r][:2]

    def key(self, i):
        return self.names[self.ids[i]]

    def place(self, i):
        """Catalogue number, paragraph and written word, all counted from one."""
        return [self.pins[self.rec_at[i]], self.para[i], self.num[i]]

    def paragraph(self, r, n):
        """The written words of paragraph n of text r. Omission marks are left out, as they have no number.

        This list alone does not show where a run ends. Only `gap` and `written` know that.
        """
        if (r, n) not in self._spelled:
            if len(self._spelled) > 2000:
                self._spelled.clear()
            number, text = self.texts[r][n - 1]
            if number != n:
                raise ValueError(f"paragraphs of {self.pins[r]} are not numbered from one")
            self._spelled[r, n] = [w for w in words_of(text) if w is not None]
        return self._spelled[r, n]

    def _row(self, i):
        """The written word of token i as (paragraph, word number, Word)."""
        n, w = self.para[i], self.num[i]
        return n, w, self.paragraph(self.rec_at[i], n)[w - 1]

    def gap(self, i):
        """The words left out between token i and token i + 1, across paragraphs, with a last flag b, a or u.

        Either token may be a break. For i just before the first token of a text, the words
        from its beginning are meant. Rows are (paragraph, word number, Word).
        """
        r, inside = self.rec_at[i + 1], i >= self.starts[self.rec_at[i + 1]]
        n, w = (self.para[i], self.num[i]) if inside else (1, 0)
        last, stop = self.para[i + 1], self.num[i + 1]
        if last == n and stop - w == 1 and self.marks.get(i + 1) != "omission":
            return []
        rows = []
        # An omission stands after the word whose number it has. Any other token is that word.
        # The end of the text has paragraph 0.
        high = stop if self.marks.get(i + 1) == "omission" else stop - 1
        for m in range(n, (last or len(self.texts[r])) + 1):
            words = self.paragraph(r, m)
            rows += [(m, x + 1, words[x]) for x in range(w if m == n else 0, high if m == last else len(words))]
        own = hosts([word.flags for _, _, word in rows], inside and self.ids[i] > 0, self.ids[i + 1] > 0)
        return [(m, x, word._replace(flags=word.flags + where)) for (m, x, word), where in zip(rows, own)]

    def written(self, i, j):
        """Every written word that belongs to matching words i to j, which must stand in one run.

        Two stretches that follow one another in a run share no word and leave none out. Rows
        are (paragraph, word number, Word). A word with an empty key took no part in matching.
        Its last flag says to which neighbor it belongs, see `hosts`.
        """
        if not (0 <= i <= j < len(self.ids)) or 0 in self.ids[i:j + 1]:
            raise ValueError("a stretch must stand between two breaks of one text")
        rows = [row for row in self.gap(i - 1) if row[2].flags.endswith("a")]
        for t in range(i, j + 1):
            rows.append(self._row(t))
            rows += [row for row in self.gap(t) if t < j or row[2].flags.endswith("b")]
        return rows

    def beside(self, i, forward):
        """What stands next to matching word i beyond its own words: (rows, break).

        The rows end (or begin) with the next matching word, and break is None. If a break
        comes first, rows has the words before it that belong to no word, and break says what it is.
        """
        t = i + 1 if forward else i - 1
        gap = self.gap(i if forward else t)
        if forward:
            rest = [row for row in gap if not row[2].flags.endswith("b")]
            return (rest + [self._row(t)], None) if self.ids[t] else (rest, self.marks.get(t, "end of text"))
        if t < self.starts[self.rec_at[i]]:
            return [], "start of text"
        if not self.ids[t]:
            return [], self.marks[t]
        return [self._row(t)] + [row for row in gap if row[2].flags.endswith("b")], None


# ---- shared strings, reading on and reading back ----

MODULUS, BASES = (1 << 61) - 1, (1_000_003_000_017, 999_999_937_111, 1_234_567_891_011)


class Collision(Exception):
    """Two different runs of words have one hash. The graph starts again with another base."""


def hashes(ids, n, base=BASES[0]):
    """A 61-bit hash, never zero, for every run of n words. Zero marks a place without one."""
    out = array("Q", bytes(8 * len(ids)))
    gone = pow(base, n, MODULUS)
    h = run = 0
    for i, x in enumerate(ids):
        if not x:
            h = run = 0
            continue
        h = h * base + x
        run += 1
        if run > n:
            h -= ids[i - n] * gone
        h %= MODULUS
        if run >= n:
            out[i - n + 1] = h + 1
    return out


def repeated(found, owner, slices=8):
    """Hashes that occur with at least two owners. Works through one slice of them at a time."""
    many = set()
    for part in range(slices):
        first = {}
        for h, who in zip(found, owner):
            if h and h % slices == part and first.setdefault(h, who) != who:
                many.add(h)
    return many


class Lists:
    """Many short lists of whole numbers in two arrays. values[i] belongs to list owners[i], in the order given."""

    def __init__(self, owners, values, size):
        self.start = array("I", bytes(4 * (size + 1)))
        for x in owners:
            self.start[x + 1] += 1
        for x in range(size):
            self.start[x + 1] += self.start[x]
        at, self.values = self.start[:], array("I", bytes(4 * len(values)))
        for x, value in zip(owners, values):
            self.values[at[x]] = value
            at[x] += 1

    def __getitem__(self, x):
        return self.values[self.start[x]:self.start[x + 1]]

    def __len__(self):
        return len(self.start) - 1


Way = namedtuple("Way", "edge families lowest words grams")


class Left:
    """What it means to leave out one family: its contexts, and the steps read again without it."""

    def __init__(self, graph, family):
        self.family = family
        self.contexts = set(graph.family_contexts[family])
        self.steps = {}


class Graph:
    """Strings of k+1 words shared by two families (edges) between strings of k words (contexts).

    Nothing here knows of texts outside the corpus it is given. Leaving out one more family is
    exact and local: see `step`.
    """

    def __init__(self, corpus, k=K, bases=BASES):
        self.corpus, self.k, self._ways = corpus, k, {}
        for n, base in enumerate(bases):
            try:
                self._build(base)
                break
            except Collision:
                if n == len(bases) - 1:
                    raise
        self.on, self.back = self._steps(True), self._steps(False)

    def _build(self, base):
        """A hash only nominates. Every two runs taken for the same are compared word by word."""
        ids, k = self.corpus.ids, self.k
        found = hashes(ids, k + 1, base)
        shared = repeated(found, self.corpus.fam_at)
        where = [p for p, h in enumerate(found) if h in shared]
        del shared
        where.sort(key=found.__getitem__)   # equal hashes side by side, places in order
        groups, i = [], 0
        while i < len(where):
            j, h, words = i + 1, found[where[i]], ids[where[i]:where[i] + k + 1]
            while j < len(where) and found[where[j]] == h:
                if ids[where[j]:where[j] + k + 1] != words:
                    raise Collision
                j += 1
            groups.append((where[i], i, j))
            i = j
        del found
        groups.sort()                       # edges are numbered by their first place
        owners, values = array("I"), array("I")
        self.edge_at = array("i", [-1]) * len(ids)
        for e, (_, i, j) in enumerate(groups):
            owners.extend([e] * (j - i))
            values.extend(where[i:j])
            for p in where[i:j]:
                self.edge_at[p] = e
        size = len(groups)
        del where, groups
        self.places = Lists(owners, values, size)
        self.fams = self._families(self.places)
        # Contexts, numbered as they are met.
        found = hashes(ids, k, base)
        number, first = {}, array("I")
        self.pre, self.suf = array("I"), array("I")
        for e in range(size):
            p = self.places.values[self.places.start[e]]
            for ends, q in ((self.pre, p), (self.suf, p + 1)):
                c = number.setdefault(found[q], len(first))
                if c == len(first):
                    first.append(q)
                elif ids[q:q + k] != ids[first[c]:first[c] + k]:
                    raise Collision
                ends.append(c)
        self.nexts, self.prevs = Lists(self.pre, range(size), len(first)), Lists(self.suf, range(size), len(first))
        # Every place of every context, also where the word after it is not shared.
        owners, values = array("I"), array("I")
        for p, h in enumerate(found):
            c = number.get(h)
            if c is not None:
                if ids[p:p + k] != ids[first[c]:first[c] + k]:
                    raise Collision
                owners.append(c)
                values.append(p)
        del found, number
        self.context_places = Lists(owners, values, len(first))
        self.context_fams = self._families(self.context_places)
        owners = array("I")
        for c in range(len(first)):
            owners.extend([c] * len(self.context_fams[c]))
        self.family_contexts = Lists(self.context_fams.values, owners, len(self.corpus.family_names))

    def _families(self, places):
        """The families of every list of places, each once, in order."""
        owners, values, fam_at = array("I"), array("I"), self.corpus.fam_at
        for x in range(len(places)):
            fams = sorted({fam_at[p] for p in places[x]})
            owners.extend([x] * len(fams))
            values.extend(fams)
        return Lists(owners, values, len(places))

    def _steps(self, forward):
        """The step from every context with all families, as (edges with -1 for none, reasons)."""
        edges, reasons = array("i"), bytearray()
        for c in range(len(self.nexts)):
            e, why = self.read(c, forward)
            edges.append(-1 if e is None else e)
            reasons.append(ord(why))
        return edges, reasons

    # -- reading --

    def ways(self, e, forward):
        """The runs of LOOK words that begin with edge e's new word, each with its families.

        Each run follows (or precedes) the context without a break. Rows are (words, {family:
        lowest text}). Only runs shared by two families are kept, and that can only shrink when
        a family is left out.
        """
        if (e, forward) not in self._ways:
            ids, fam_at, rec_at = self.corpus.ids, self.corpus.fam_at, self.corpus.rec_at
            runs = {}
            for p in self.places[e]:
                low = p + self.k if forward else p - LOOK + 1
                if low < 0:
                    continue
                words = tuple(ids[low:low + LOOK])
                if len(words) == LOOK and 0 not in words:
                    who = runs.setdefault(words, {})
                    who[fam_at[p]] = min(rec_at[p], who.get(fam_at[p], 65535))
            self._ways[e, forward] = [(w, who) for w, who in sorted(runs.items()) if len(who) >= FAMILIES]
        return self._ways[e, forward]

    def branches(self, c, forward, without=None):
        """What follows (or precedes) context c, grouped as the plan says. Used where several words do."""
        found = []
        for e in self.nexts[c] if forward else self.prevs[c]:
            if len(self.fams[e]) - (without in self.fams[e]) < FAMILIES:
                continue
            lowest, grams, kept = {}, set(), []
            for words, who in self.ways(e, forward):
                if len(who) - (without in who) < FAMILIES:
                    continue
                kept.append(words)
                grams.update(words[i:i + VARIANT] for i in range(LOOK - VARIANT + 1))
                for f, r in who.items():
                    if f != without:
                        lowest[f] = min(r, lowest.get(f, 65535))
            if kept:
                found.append(Way(e, frozenset(lowest), min(lowest.values()), kept, grams))
        # Variants of one passage form one group, also through a third variant.
        groups = []
        for way in found:
            touching = [g for g in groups if any(way.grams & other.grams for other in g)]
            groups = [g for g in groups if g not in touching] + [[way] + [w for g in touching for w in g]]
        strongest = [min(g, key=lambda w: (-len(w.families), w.lowest, self.new_word(w.edge, forward))) for g in groups]
        return sorted(strongest, key=lambda w: (-len(w.families), w.lowest, self.new_word(w.edge, forward))), found

    def new_word(self, e, forward):
        p = self.places[e][0]
        return self.corpus.names[self.corpus.ids[p + self.k if forward else p]]

    def read(self, c, forward, without=None):
        """One step from a context: (edge or None, reason).

        1 one word follows    t the other ways ended early    v variants, the stronger was taken
        0 no shared word      e every way ended early         f fork           s stock phrase
        """
        holders = self.context_fams[c]
        if len(holders) - (without in holders) > STOCK:
            return None, "s"
        live = [e for e in (self.nexts[c] if forward else self.prevs[c])
                if len(self.fams[e]) - (without in self.fams[e]) >= FAMILIES]
        if not live:
            return None, "0"
        if len(live) == 1:
            return live[0], "1"
        strongest, found = self.branches(c, forward, without)
        if not strongest:
            return None, "e"
        if len(strongest) > 1:
            return None, "f"
        return strongest[0].edge, "v" if len(found) > 1 else "t"

    def step(self, c, forward, left=None):
        """The step from c, with all families or, given a Left, without one.

        Every count that `read` consults is a count of texts that have the k words of c. A family
        without them changes none of the counts, so the step of the whole graph stands.
        """
        if left is None or c not in left.contexts:
            edges, reasons = self.on if forward else self.back
            return (None if edges[c] < 0 else edges[c]), chr(reasons[c])
        if (c, forward) not in left.steps:
            left.steps[c, forward] = self.read(c, forward, left.family)
        return left.steps[c, forward]

    def agreed(self, c, forward, left=None):
        """The edge that leaves c if reading on and reading back agree on it, else None."""
        e = self.step(c, forward, left)[0]
        if e is None:
            return None
        other = self.suf[e] if forward else self.pre[e]
        return e if self.step(other, not forward, left)[0] == e else None

    def passage(self, c, left=None):
        """The edges of the passage through context c, in order. None if it runs in a circle."""
        before, at = [], c
        while True:
            e = self.agreed(at, False, left)
            if e is None:
                break
            before.append(e)
            at = self.pre[e]
            if at == c:
                return None
        after, at = [], c
        while True:
            e = self.agreed(at, True, left)
            if e is None:
                break
            after.append(e)
            at = self.suf[e]
        return before[::-1] + after

    def contexts_of(self, edges):
        return [self.pre[edges[0]]] + [self.suf[e] for e in edges]

    def words(self, edges):
        ids, k = self.corpus.ids, self.k
        first = self.places[edges[0]][0]
        return list(ids[first:first + k + 1]) + [ids[self.places[e][0] + k] for e in edges[1:]]

    def reasons(self, edges, left=None):
        """How each edge was read on, and how it was read back."""
        on = "".join(self.step(self.pre[e], True, left)[1] for e in edges)
        back = "".join(self.step(self.suf[e], False, left)[1] for e in edges)
        return on, back


# ---- changing texts along a passage ----

# Passage words a to b, counted from zero, stand unbroken in text rec from token place.
Stretch = namedtuple("Stretch", "a b rec place")

# words: the four nearest words, the overlap, the four nearest words (word numbers).
# left:  tokens in the first text, (first word of its side, first and last word of the overlap).
# right: tokens in the second text, (first and last word of the overlap, last word of its side).
# span:  the same limits as passage words (a1, b1, a2, b2), or None for a false join.
Join = namedtuple("Join", "words overlap left right span")


def stretches(graph, edges, without=None):
    """The longest unbroken stretches of a passage in every text of at least k+1 words."""
    fam_at, rec_at = graph.corpus.fam_at, graph.corpus.rec_at
    open_runs, out = {}, []

    def close(line, run):
        place = line + run[0]
        out.append(Stretch(run[0], run[1] + graph.k, rec_at[place], place))

    for j, e in enumerate(edges):
        for p in graph.places[e]:
            if fam_at[p] == without:
                continue
            run = open_runs.get(p - j)
            if run and run[1] == j - 1:
                run[1] = j
            else:
                if run:
                    close(p - j, run)
                open_runs[p - j] = [j, j]
    for line, run in open_runs.items():
        close(line, run)
    return sorted(out)


def cover(found, length, k):
    """The texts used from left to right. Ties go to the lower catalogue number, then the earlier place."""
    now = min((s for s in found if s.a == 0), key=lambda s: (-s.b, s.rec, s.place))
    path = [now]
    while now.b < length - 1:
        reach = [s for s in found if s.b > now.b and s.a <= now.b - k + 1]
        now = min(reach, key=lambda s: (-s.b, s.rec, s.place))
        path.append(now)
    return path


def changes(graph, words, path):
    """Every change of text as (kind, join). Kinds are join, related (one family) and short (a side under NEAR)."""
    family = graph.corpus.family
    out = []
    for one, two in zip(path, path[1:]):
        left, overlap, right = two.a - one.a, one.b - two.a + 1, two.b - one.b
        kind = "related" if family[one.rec] == family[two.rec] else "short" if min(left, right) < NEAR else "join"
        across = tuple(words[max(0, two.a - NEAR):one.b + 1 + NEAR])
        out.append((kind, Join(across, overlap, (one.place, one.place + left, one.place + one.b - one.a),
                               (two.place, two.place + overlap - 1, two.place + two.b - two.a),
                               (one.a, one.b, two.a, two.b))))
    return out


# ---- does a text have a join? ----

def limits(overlap):
    """Overlap words that must be found, and the greatest space, for an overlap of this many words."""
    return overlap - overlap // 5, 5 * (overlap + 2 * NEAR) // 4


def reach(text, start, stop, pattern, need):
    """The end (exclusive) of the shortest run from start with `need` words of the pattern in order."""
    row = [0] * (len(pattern) + 1)
    for i in range(start, stop):
        t, before = text[i], 0
        for j, w in enumerate(pattern):
            old = row[j + 1]
            if w == t:
                row[j + 1] = before + 1
            elif row[j] > old:
                row[j + 1] = row[j]
            before = old
        if row[-1] >= need:
            return i + 1
    return None


def has(text, left, over, right):
    """The place (start, end) at which a run of words has a join, or None.

    Exact. The space is counted from the first matching word to the last. From a given first
    word it is best to finish the left words as early as possible, then the overlap, then the
    right words, because an earlier start never makes the next part end later.
    """
    need, room = limits(len(over))
    firsts = set(left[:NEAR - KEEP + 1])

    def run(start, stop):
        for pattern, count in ((left, KEEP), (over, need), (right, KEEP)):
            start = reach(text, start, stop, pattern, count)
            if start is None:
                return None
        return start

    for s, t in enumerate(text):
        if t in firsts:
            end = run(s, min(len(text), s + room))
            if end is not None:
                # The shortest place with this end.
                return next(b for b in range(end - 1, s - 1, -1) if text[b] in firsts and run(b, end) is not None), end
    return None


def in_order(text, pattern):
    """How many words of the pattern stand in the text in order (longest common subsequence)."""
    row = [0] * (len(pattern) + 1)
    for t in text:
        before = 0
        for j, w in enumerate(pattern):
            old = row[j + 1]
            if w == t:
                row[j + 1] = before + 1
            elif row[j] > old:
                row[j + 1] = row[j]
            before = old
    return row[-1]


class Finder:
    """Finds every text that has a join. No text that has it can be missed.

    A text may lack one of the four left words, so of any two of them it has at least one. The
    same holds on the right, and of any (n + 1) overlap words where n may be lacking. The
    search looks at every place of the rarest such group and tests the words around it.
    """

    def __init__(self, corpus):
        self.corpus = corpus
        ids, size = corpus.ids, len(corpus.names)
        count = [0] * (size + 1)
        for x in ids:
            count[x + 1] += 1
        for x in range(size):
            count[x + 1] += count[x]
        self.start = array("L", count)
        self.places = array("I", bytes(4 * len(ids)))
        for i, x in enumerate(ids):
            self.places[count[x]] = i
            count[x] += 1
        self.memo = {}

    def number(self, word):
        return 0 if word is None else self.start[word + 1] - self.start[word]

    def rarest(self, words, count):
        order = sorted(range(len(words)), key=lambda i: (self.number(words[i]), i))[:count]
        return {words[i] for i in order if words[i] is not None}

    def exact(self, words):
        """The first token of every place, in any text, where all these words stand in a row.

        It looks at every place of their rarest word and stores nothing. A break is no word,
        so no such place crosses one.
        """
        if None in words:
            return
        at = min(range(len(words)), key=lambda i: (self.number(words[i]), i))
        ids, wanted = self.corpus.ids, array("I", words)
        for x in range(self.start[words[at]], self.start[words[at] + 1]):
            p = self.places[x] - at
            if p >= 0 and ids[p:p + len(wanted)] == wanted:
                yield p

    def holders(self, words, overlap):
        """{text: (first token, last token)} for every text with the join. None stands for an unknown word.

        One place for each text, near its beginning: the first that the search comes to. It
        settles whether the text has the join. The text can have it again elsewhere, and
        better. `exact` finds every unbroken place.
        """
        if (words, overlap) in self.memo:
            return self.memo[words, overlap]
        ids, rec_at = self.corpus.ids, self.corpus.rec_at
        left, over, right = words[:NEAR], words[NEAR:NEAR + overlap], words[NEAR + overlap:]
        need, room = limits(overlap)
        groups = [self.rarest(left, NEAR - KEEP + 1), self.rarest(over, overlap - need + 1),
                  self.rarest(right, NEAR - KEEP + 1)]
        chosen = min(groups, key=lambda g: sum(map(self.number, g)))
        inside = (set(words) - {None}).__contains__
        enough = KEEP + need + KEEP
        out = {}
        for i in sorted(p for w in chosen for p in self.places[self.start[w]:self.start[w + 1]]):
            if rec_at[i] in out:
                continue
            low = max(0, i - room + 1)
            around = ids[low:i + room]
            if sum(map(inside, around)) < enough:
                continue
            a = b = i - low
            while a and around[a - 1]:
                a -= 1
            while b < len(around) and around[b]:
                b += 1
            found = has(around[a:b], left, over, right)
            if found:
                out[rec_at[i]] = (low + a + found[0], low + a + found[1] - 1)
        self.memo[words, overlap] = out
        return out


# ---- the three kinds of join ----

# edges, path: the passage and the texts that cover it (None for a false join).
# without: the family left out for a known join. proof: how that join was made, or the fork of a false one.
Made = namedtuple("Made", "kind join edges path without proof holders")
AT_FORK = "at a fork, but a text has it"    # why such a join is no false one


class Build:
    """Every join that the rule makes from one corpus.

    new    no text of the corpus has it
    held   some text has it (listed, counted in no test)
    known  made without one family, had by a text of that family and by no other text
    false  the lead of one way into a fork, continued along another way, had by no text
    """

    def __init__(self, corpus, k=K, exposed=(), stages=("base", "known", "false")):
        self.corpus, self.k = corpus, k
        self.graph, self.finder = Graph(corpus, k), Finder(corpus)
        self.exposed = {tuple(corpus.vocab.get(w, 0) for w in string) for string in exposed}
        self.counts, self.made, self.minor = Counter(), [], []
        self._lone = defaultdict(list)
        for name in stages:
            getattr(self, "_" + name)()
        g = self.graph
        self.counts.update({"shared strings": len(g.places), "contexts": len(g.nexts)})
        some = {"shared strings": g.places, "stock phrases": [g.context_places[c] for c, f in enumerate(g.context_fams) if len(f) > STOCK]}
        for name, (_, reasons) in (("on", g.on), ("back", g.back)):
            for reason, n in sorted(Counter(map(chr, reasons)).items()):
                self.counts[f"reading {name}: {reason}"] = n
            some[f"forks reading {name}"] = [g.context_places[c] for c, why in enumerate(reasons) if why == ord("f")]
        for name, places in some.items():
            self.counts[name] = len(places)
            for where in places:
                self.counts[f"{name}, {self.voices(corpus.rec_at[p] for p in where)}"] += 1

    def families(self, texts):
        return {self.corpus.family[r] for r in texts}

    def voices(self, texts):
        """The authors of some texts by their catalogue numbers: BB, BH or BB and BH."""
        return " and ".join(sorted({self.corpus.pins[r][:2] for r in texts}))

    def exactly(self, found, join):
        """Families with a text that has the words across the join without a break."""
        a1, b1, a2, b2 = join.span
        return self.families(s.rec for s in found if s.a <= a2 - NEAR and s.b >= b1 + NEAR)

    def _base(self):
        g = self.graph
        seen = bytearray(len(g.nexts))
        for c in range(len(g.nexts)):
            if seen[c]:
                continue
            edges = g.passage(c)
            if edges is None:
                self.counts["passages dropped as circles"] += 1
                at = c
                while not seen[at]:
                    seen[at] = 1
                    at = g.suf[g.agreed(at, True)]
                continue
            seen[c] = 1
            if not edges:
                continue
            for at in g.contexts_of(edges):
                seen[at] = 1
            self.counts["passages"] += 1
            words, found = g.words(edges), stretches(g, edges)
            tongue = "Persian" if any(self.corpus.names[x] in PERSIAN for x in words) else "Arabic"
            self.counts[f"passages, {self.voices(s.rec for s in found)}, {tongue}"] += 1
            path = cover(found, len(words), self.k)
            if len(path) == 1:
                self.counts["passages that one text has whole"] += 1
                continue
            kinds = Counter()
            for kind, join in changes(g, words, path):
                if kind != "join":
                    self.counts[f"changes: {kind}"] += 1
                    self.minor.append((f"change of text, {kind}", join, None))
                    continue
                holders = self.finder.holders(join.words, join.overlap)
                kind = "held" if holders else "new"
                kinds[kind] += 1
                self.made.append(Made(kind, join, edges, path, None, None, holders))
                if len(self.families(holders)) == 1:
                    self._lone[min(self.families(holders))].append(self.made[-1])
            self.counts["passages with a new join"] += kinds["new"] > 0
            self.counts["passages whose every join some text has"] += kinds["held"] > 0 and not kinds["new"]

    def _known(self):
        """Leave out each family in turn.

        A step can change only at a context that the family has (see Graph.step), and a stretch
        disappears only from a passage with such a context. So it is enough to read again every
        passage through a context of the family, or through the old neighbor of one. Every other
        passage, with all its joins, is the same without the family.
        """
        g = self.graph
        for f in range(len(self.corpus.family_names)):
            left, done = Left(g, f), set()
            seeds = set(left.contexts)
            for c in left.contexts:
                for forward, other in ((True, g.suf), (False, g.pre)):
                    e = g.agreed(c, forward)
                    if e is not None:
                        seeds.add(other[e])
            for c in sorted(seeds):
                if c in done:
                    continue
                edges = g.passage(c, left)
                done.add(c)
                if not edges:
                    continue
                done.update(g.contexts_of(edges))
                words, found = g.words(edges), stretches(g, edges, f)
                path = cover(found, len(words), self.k)
                for kind, join in changes(g, words, path):
                    # An unbroken holder in another family settles the matter without a search.
                    if kind != "join" or self.exactly(found, join):
                        continue
                    holders = self.finder.holders(join.words, join.overlap)
                    if self.families(holders) == {f}:
                        self.made.append(Made("known", join, edges, path, f, "rebuilt", holders))
                    elif not holders:
                        self.counts["joins made without one family, had by no text"] += 1
                        self.minor.append(("made without one family, had by no text", join, f))
            for made in self._lone.get(f, ()):
                if done.isdisjoint(g.contexts_of(made.edges)):
                    self.made.append(made._replace(kind="known", without=f, proof="unchanged"))

    def _false(self):
        """The two crossings of each fork: the lead of either way continued along the other.

        Forks met reading on and reading back both count. The pairs of ways are tried from the
        strongest, and only the first pair that can make a join is used, so that a frame with
        many ways counts once. The families of the two ways must be separate, so families that
        go both ways are set aside. The left text is the one of its way that has come
        furthest, the right text the one that goes furthest, along strings that two families
        share and that are no stock phrase, as in a passage. Whether a text has the join is
        asked only after the join is chosen.
        """
        g, corpus, k = self.graph, self.corpus, self.k
        ids, fam_at, rec_at, edge_at = corpus.ids, corpus.fam_at, corpus.rec_at, g.edge_at
        stock = bytearray(len(f) > STOCK for f in g.context_fams)

        def shared(p):
            e = edge_at[p] if p >= 0 else -1
            return e >= 0 and not stock[g.pre[e]] and not stock[g.suf[e]]

        def lead(p):
            n = 0
            while shared(p - n - 1):
                n += 1
            return n

        def onward(p):
            n = 0
            while shared(p + n):
                n += 1
            return n

        def cross(first, second):
            """The lead of a text in first, the continuation of a text in second. Rows are (context's token, lead, onward)."""
            q, before, _ = min(first, key=lambda x: (-x[1], rec_at[x[0]], x[0]))
            p, _, after = min(second, key=lambda x: (-x[2], rec_at[x[0]], x[0]))
            back = ahead = 0
            while q > back and p > back and ids[q - back - 1] and ids[q - back - 1] == ids[p - back - 1]:
                back += 1
            while ids[q + k + ahead] and ids[q + k + ahead] == ids[p + k + ahead]:
                ahead += 1
            if min(before - back, after - ahead) < NEAR:
                return None
            end, then = q + k + ahead, p + k + ahead    # one past the overlap in each text
            return Join(tuple(ids[q - back - NEAR:end]) + tuple(ids[then:then + NEAR]), back + k + ahead,
                        (q - before, q - back, end - 1), (p - back, then - 1, p + k - 1 + after), None)

        def at_fork(c, forward):
            ways, going = g.branches(c, forward)[0], []
            for way in ways:
                along, rows = set(way.words), []
                for p in g.places[way.edge]:
                    # The new word stands after the context when reading on, before it when reading back.
                    at, low = (p, p + k) if forward else (p + 1, p - LOOK + 1)
                    if low >= 0 and tuple(ids[low:low + LOOK]) in along:
                        rows.append((at, lead(at), onward(at)))
                going.append(rows)
            for two in range(len(ways)):
                for one in range(two):
                    rows = [[x for x in going[i] if fam_at[x[0]] in ways[i].families - ways[j].families]
                            for i, j in ((one, two), (two, one))]
                    if min(len({fam_at[x[0]] for x in some}) for some in rows) >= FAMILIES:
                        joins = [j for j in (cross(rows[0], rows[1]), cross(rows[1], rows[0])) if j]
                        if joins:
                            return joins
            return []

        seen = set()
        for forward, (_, reasons) in ((True, g.on), (False, g.back)):
            for c, why in enumerate(reasons):
                if why != ord("f"):
                    continue
                joins = at_fork(c, forward)
                if not joins:
                    self.counts["forks that can make no false join"] += 1
                for join in joins:
                    if join.words in seen:
                        self.counts["false joins made at a second fork"] += 1
                        continue
                    seen.add(join.words)
                    if self.finder.holders(join.words, join.overlap):
                        self.counts["joins at a fork that a text has"] += 1
                        self.minor.append((AT_FORK, join, None))
                    else:
                        self.made.append(Made("false", join, None, None, None, (c, forward), {}))


# ---- records that can be checked by hand ----

EXPOSED = 8   # words in a row shared with fragments.csv


def plain_rows(rows):
    """[paragraph, word number, written form, matching form, flags] for each row of Corpus.written."""
    return [[n, w, word.written, word.key, word.flags] for n, w, word in rows]


class Report:
    """Turns the joins of a Build into plain records. Reads the build and changes nothing."""

    def __init__(self, build, catalogue=None):
        self.build, self.corpus, self.graph = build, build.corpus, build.graph
        self.catalogue = catalogue or {}
        self.passages = {}

    def keys(self, numbers):
        return [self.corpus.names[i] for i in numbers]

    def is_exposed(self, numbers):
        return any(tuple(numbers[i:i + EXPOSED]) in self.build.exposed for i in range(len(numbers) - EXPOSED + 1))

    def rows(self, i, j):
        return plain_rows(self.corpus.written(i, j))

    def support(self, join, without=None):
        """Every place where the whole overlap stands in a row, and how many words of each side stand there in a row.

        Rows are catalogue number, family, place of the overlap, words of the left side, words
        of the right side, whether the text's family was left out.
        """
        ids, corpus = self.corpus.ids, self.corpus
        size, (l0, l1, _), (r0, r1, r2) = join.overlap, join.left, join.right
        over, table = ids[r0:r0 + size], []
        for p in self.graph.context_places[self.graph.pre[self.graph.edge_at[r0]]]:
            if ids[p:p + size] != over:
                continue
            x = y = 0
            while x < l1 - l0 and p > x and ids[p - 1 - x] == ids[l1 - 1 - x]:
                x += 1
            while y < r2 - r1 and ids[p + size + y] == ids[r1 + 1 + y]:
                y += 1
            pin, *place = corpus.place(p)
            table.append([pin, corpus.labels[corpus.rec_at[p]], place, x, y, corpus.fam_at[p] == without])
        return table

    def exact_counts(self, table):
        """[texts, families] with unbroken words at one place. The family left out is not counted."""
        rows = [row for row in table if not row[5]]
        kinds = {"overlap": rows, "left": [r for r in rows if r[3] >= NEAR], "right": [r for r in rows if r[4] >= NEAR],
                 "across": [r for r in rows if min(r[3], r[4]) >= NEAR]}
        return {name: [len({r[0] for r in some}), len({r[1] for r in some})] for name, some in kinds.items()}

    def further(self, made):
        """Up to SHOW passage words after those shown, from the texts that the cover uses there."""
        if made.path is None:
            return []
        _, b1, _, b2 = made.join.span
        first = b1 + min(SHOW, b2 - b1) + 1
        last = min(first + SHOW, made.path[-1].b + 1)
        out, x = [], first
        while x < last:
            s = next(s for s in made.path if s.b >= x)
            stop = min(last - 1, s.b)
            out += [[self.corpus.pins[s.rec]] + row for row in self.rows(s.place + x - s.a, s.place + stop - s.a)]
            x = stop + 1
        return out

    def text(self, i):
        r = self.corpus.rec_at[i]
        pin = self.corpus.pins[r]
        return {"pin": pin, "family": self.corpus.labels[r], "catalogue_language": self.catalogue.get(pin, "")}

    def passage(self, made):
        """The passage as a record: every text with an unbroken stretch, and how each step was read."""
        g, f = self.graph, made.without
        words = g.words(made.edges)
        name = digest(" ".join(self.keys(words)) + "|" + ("" if f is None else self.corpus.family_names[f]))
        if name not in self.passages:
            found = stretches(g, made.edges, f)
            on, back = g.reasons(made.edges, None if f is None else Left(g, f))
            several = []
            for j, e in enumerate(made.edges):
                for forward, code, c in ((True, on[j], g.pre[e]), (False, back[j], g.suf[e])):
                    if code in "tv":
                        several.append([j, "on" if forward else "back", self.others(c, forward, e, f)])
            self.passages[name] = {
                "passage": name, "without": None if f is None else self.corpus.family_names[f],
                "words": self.keys(words), "exposed": self.is_exposed(words), "read_on": on, "read_back": back,
                "several": several,
                "stretches": [[self.corpus.pins[s.rec], self.corpus.labels[s.rec], self.corpus.place(s.place)[1:], s.a, s.b]
                              for s in found],
                "cover": [found.index(s) for s in made.path]}
        return name

    def others(self, c, forward, taken, without):
        """The ways not taken: [word, families that have it, families that go LOOK words along it]."""
        g, out = self.graph, []
        for e in g.nexts[c] if forward else g.prevs[c]:
            size = len(g.fams[e]) - (without in g.fams[e])
            if e != taken and size >= FAMILIES:
                along = {f for _, who in g.ways(e, forward) if len(who) - (without in who) >= FAMILIES for f in who}
                out.append([g.new_word(e, forward), size, len(along - {without})])
        return sorted(out)

    def fork(self, c, forward):
        """The fork of a false join: the seven words, and every way that is left with its families and runs."""
        g, names = self.graph, self.corpus.family_names
        p = g.context_places[c][0]
        return {"read": "on" if forward else "back", "words": self.keys(self.corpus.ids[p:p + g.k]), "ways": [
            {"word": g.new_word(w.edge, forward), "families": sorted(names[f] for f in w.families),
             "runs": [self.keys(run) for run in w.words]} for w in g.branches(c, forward)[0]]}

    def record(self, made):
        corpus, join = self.corpus, made.join
        (l0, l1, l2), (r0, r1, r2) = join.left, join.right
        words = self.keys(join.words)
        table = self.support(join, made.without)
        exact = self.exact_counts(table)
        shown_left, shown_right = max(l0, l1 - SHOW), min(r2, r1 + SHOW)
        out = {
            "id": digest(" ".join(words)), "kind": made.kind, "words": words, "overlap": join.overlap,
            "sides": [l1 - l0, r2 - r1], "authors": [corpus.author(corpus.rec_at[l0]), corpus.author(corpus.rec_at[r0])],
            "exact": exact, "overlap_families": exact["overlap"][1],
            "without": None if made.without is None else corpus.family_names[made.without],
            "made": None if made.kind == "false" else made.proof,
            "left": dict(self.text(l0), starts=corpus.place(l0)[1:], overlap=[corpus.place(l1)[1:], corpus.place(l2)[1:]]),
            "right": dict(self.text(r0), overlap=[corpus.place(r0)[1:], corpus.place(r1)[1:]], ends=corpus.place(r2)[1:])}
        if made.edges is None:
            out["passage"], out["span"] = None, None
            ids = corpus.ids
            out["exposed"] = self.is_exposed(list(ids[l0:l2 + 1]) + list(ids[r1 + 1:r2 + 1]))
            out["fork"] = self.fork(*made.proof)
        else:
            out["passage"], out["span"] = self.passage(made), list(join.span)
            out["exposed"] = self.passages[out["passage"]]["exposed"]
        out["loose"], out["support"] = self.loose(join, made.holders, table), table
        # The place that comes closest without a break: most words on its shorter side, then in all.
        out["nearest"] = max((row for row in table if not row[5]), key=lambda t: (min(t[3], t[4]), t[3] + t[4]))
        if made.kind != "held":
            left, right = corpus.written(shown_left, l2), corpus.written(r1 + 1, shown_right)
            out["language"] = language([w for _, _, w in left + right])
            out["language_detail"] = language_detail([w for _, _, w in left + right])
            out["left"]["shown"], out["right"]["shown"] = plain_rows(left), plain_rows(right)
            out["right"]["overlap_written"] = self.rows(r0, r1)
            # Where the first text goes after its last shown word, and whence the second comes to the overlap.
            out["left"]["after"], out["right"]["before"] = (
                {"words": plain_rows(rows), "break": end} for rows, end in (corpus.beside(l2, True), corpus.beside(r0, False)))
            out["flags"] = dict(sorted(Counter(flag for _, _, w in left + right for flag in w.flags).items()))
            out["further"] = self.further(made)
        return out

    def loose(self, join, holders, table):
        """Every text that has the join by the looser clause of the plan, unbroken holders included.

        Rows are catalogue number, family, first and last word of one place, words across found
        in order there, and the number of places in the whole text where all of them stand in a row.
        """
        corpus, whole = self.corpus, Counter(row[0] for row in table if min(row[3], row[4]) >= NEAR)
        return [[corpus.pins[r], corpus.labels[r], corpus.place(i)[1:], corpus.place(j)[1:],
                 found_words(corpus.ids, i, j, join.words), whole[corpus.pins[r]]] for r, (i, j) in sorted(holders.items())]

    def records(self):
        """All joins one by one, by kind and then in SHA-256 order of their words."""
        def order(made):
            return ["new", "known", "false", "held"].index(made.kind), digest(" ".join(self.keys(made.join.words)))

        for made in sorted(self.build.made, key=order):
            yield self.record(made)

    def smaller(self):
        """What the rule made and no test uses, one by one, so that nothing it did is lost."""
        corpus = self.corpus
        for kind, join, f in sorted(self.build.minor, key=lambda m: (m[0], *m[1][:4], -1 if m[2] is None else m[2])):
            row = {"set aside": kind, "words": self.keys(join.words), "overlap": join.overlap,
                   "left": corpus.place(join.left[0]), "right": corpus.place(join.right[0]),
                   "sides": [join.left[1] - join.left[0], join.right[2] - join.right[1]],
                   "without": None if f is None else corpus.family_names[f]}
            if kind == AT_FORK:
                row["loose"] = self.loose(join, self.build.finder.holders(join.words, join.overlap), self.support(join))
            yield row


def groups(rows, size=K + 1):
    """A label for joins that share `size` words in a row across them, directly or through others."""
    parent = {}

    def root(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    owner = {}
    for row in rows:
        parent.setdefault(row["id"], row["id"])
    for row in rows:
        for i in range(len(row["words"]) - size + 1):
            other = owner.setdefault(tuple(row["words"][i:i + size]), row["id"])
            a, b = sorted((root(other), root(row["id"])))
            parent[b] = a
    return {x: root(x) for x in parent}


def tally(rows, out):
    """Passes rows on, counting joins by kind, authors, language of the shown words and exposure."""
    for r in rows:
        names = [r["kind"], f"{r['kind']}, {r['authors'][0]} to {r['authors'][1]}"]
        if min(r["sides"]) >= READ_SIDE:
            names.append(f"{r['kind']}, eight words on each side")
        if "language" in r:
            names.append(f"{r['kind']}, {r['language']}")
        if r["exposed"]:
            names.append(f"{r['kind']}, seen before in fragments.csv")
        out.update(names)
        yield r


# ---- files ----

def write_new(path, data):
    """Write bytes to a file that must not exist yet, so that no earlier outcome is lost."""
    with path.open("xb") as f:
        f.write(data)
    return sha256(data).hexdigest()


def save_lines(path, rows):
    """JSON lines, compressed without a time stamp so that equal rows give equal bytes. Returns their hash."""
    raw = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as packed:
        for row in rows:
            packed.write((json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8"))
    return write_new(path, raw.getvalue())


def load_lines(path):
    """The rows one by one, so that a caller keeps only what it needs."""
    with gzip.GzipFile(fileobj=io.BytesIO(path.read_bytes())) as packed:
        for line in packed:
            yield json.loads(line.decode("utf-8"))


def save_json(path, value):
    return write_new(path, (json.dumps(value, ensure_ascii=False, indent=1, sort_keys=True) + "\n").encode("utf-8"))


def load_json(path):
    return json.loads(path.read_bytes().decode("utf-8"))


# ---- the pinned texts and the label files ----

COMPONENTS = HERE.parent / "text-families/components.csv"
COVERAGE = HERE.parent / "partial-inventory/coverage.csv"
FRAGMENTS = HERE.parent / "lost-words/fragments.csv"


def table(path, fields):
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        missing = set(fields) - set(reader.fieldnames or ())
        if missing:
            raise ValueError(f"{path.name} lacks {', '.join(sorted(missing))}")
        return list(reader)


def collection(folder, keep=None):
    """The texts of the parts in `keep` (all by default). Others are dropped before any word is counted."""
    sys.path.insert(0, str(HERE.parent / "all-records"))
    import inclusion
    index = table(COMPONENTS, ("pin", "words", "main"))
    expected = {r["pin"]: int(r["words"]) for r in index if keep is None or part_of(r["main"]) in keep}
    label = {r["pin"]: r["main"] for r in index}
    if (len(index), len(set(label.values())), sum(int(r["words"]) for r in index)) != (RECORDS, GROUPS, WORDS):
        raise ValueError("components.csv is not the published index")

    def chosen():
        for pin, family, paragraphs in inclusion.readings(Path(folder)):
            if family != label[pin]:
                raise ValueError(f"family of {pin} differs from components.csv")
            if pin in expected:
                yield pin, family, paragraphs

    corpus = Corpus(chosen(), expected)
    if set(corpus.pins) != set(expected):
        raise ValueError("texts are missing from the collection")
    if keep is None and Counter(p[:2] for p in corpus.pins) != {"BB": BAB, "BH": BAHA}:
        raise ValueError("the authors' totals differ from the plan")
    return corpus


def catalogue_languages():
    return {r["pin"]: r["catalogue_language"] for r in table(COVERAGE, ("pin", "catalogue_language"))}


def strings_seen(texts):
    """Every run of eight matching words in some texts, for the passages seen before."""
    out = set()
    for text in texts:
        run = []
        for word in list(words_of(text)) + [None]:
            if word is None or "E" in word.flags:
                run = []
            elif word.key:
                run.append(word.key)
                if len(run) >= EXPOSED:
                    out.add(tuple(run[-EXPOSED:]))
    return out


def fragments_seen():
    return strings_seen(r["text"] for r in table(FRAGMENTS, ("piece", "pin", "paragraph", "text")))


# ---- planted passages ----

def by_hand(pieces, length, k=K):
    """The joins that pieces of one stretch allow, from their end points alone.

    pieces are (first word, last word) in the order of their texts' catalogue numbers. Where
    every k+1 words are covered twice, start with the piece that has the first word and
    reaches furthest, change as the plan says, and keep the changes with four words on each
    side. A piece has such a join itself if it reaches three words beyond the overlap on both
    sides. Returns [(first, last word of the overlap), ...] for the joins that no piece has.
    """
    twice = [sum(a <= i and i + k <= b for a, b in pieces) >= 2 for i in range(length - k)] + [False]
    out, i = [], 0
    while i < len(twice):
        if not twice[i]:
            i += 1
            continue
        first = i
        while twice[i]:
            i += 1
        last = i - 1 + k
        parts = [(max(a, first), min(b, last)) for a, b in pieces if min(b, last) - max(a, first) >= k]
        now = max((p for p in parts if p[0] == first), key=lambda p: p[1])
        while now[1] < last:
            then = max((p for p in parts if p[0] <= now[1] - k + 1 and p[1] > now[1]), key=lambda p: p[1])
            if min(then[0] - now[0], then[1] - now[1]) >= NEAR and not any(
                    a <= then[0] - KEEP and b >= now[1] + KEEP for a, b in pieces):
                out.append((then[0], now[1]))
            now = then
    return out


def plant(corpus, k=K, seed=SEED, amount=PLANTED):
    """Hide the texts of unshared stretches, plant their pieces elsewhere, and see if the rule joins them."""
    rng = random.Random(seed)
    ids = corpus.ids
    found = hashes(ids, k + 1)
    shared = repeated(found, corpus.fam_at)
    texts = defaultdict(list)
    for r, f in enumerate(corpus.family):
        texts[f].append(r)
    order = sorted(texts, key=lambda f: digest("opus-third/plant/" + corpus.family_names[f]))
    sources = []
    for f in order:
        if len(sources) == amount:
            break
        starts = []
        for r in texts[f]:
            run = 0
            for p in range(corpus.starts[r], corpus.starts[r + 1]):
                run = run + 1 if found[p] and found[p] not in shared else 0
                if run >= PLANT_LENGTH - k:
                    starts.append(p - (PLANT_LENGTH - k) + 1)
        if starts:
            sources.append((f, rng.choice(starts)))
    hidden = {f for f, _ in sources}
    hosts = sorted((f for f in texts if f not in hidden),
                   key=lambda f: digest("opus-third/host/" + corpus.family_names[f]))
    if len(sources) < amount or len(hosts) < amount * PLANT_PIECES:
        raise ValueError(f"only {len(sources)} stretches and {len(hosts)} hosts for planting")
    added, report = defaultdict(list), []
    for n, (f, p) in enumerate(sources):
        stretch = list(ids[p:p + PLANT_LENGTH])
        pieces = []
        for host in hosts[n * PLANT_PIECES:(n + 1) * PLANT_PIECES]:
            size = rng.randint(*PLANT_SIZE)
            first = rng.randint(0, PLANT_LENGTH - size)
            r = texts[host][0]
            at = rng.randint(corpus.starts[r], corpus.starts[r + 1] - 1)
            added[r].append((at, stretch[first:first + size]))
            pieces.append((r, first, first + size - 1, at - corpus.starts[r]))
        pieces.sort()
        allowed = by_hand([(a, b) for _, a, b, _ in pieces], PLANT_LENGTH, k)
        report.append({"family": corpus.family_names[f], "place": corpus.place(p),
                       "pieces": [[corpus.pins[r], a, b, at] for r, a, b, at in pieces], "allowed": allowed,
                       "words": [tuple(stretch[a - NEAR:b + 1 + NEAR]) for a, b in allowed]})
    changed = []
    for r, pin in enumerate(corpus.pins):
        if corpus.family[r] in hidden:
            continue
        numbers = list(ids[corpus.starts[r]:corpus.starts[r + 1]])
        for at, piece in sorted(added.get(r, ()), reverse=True):
            at -= corpus.starts[r]
            numbers[at:at] = piece
        changed.append((pin, corpus.labels[r], numbers))
    del found, shared
    build = Build(Corpus.of_numbers(corpus, changed), k, stages=("base",))
    new = {made.join.words for made in build.made if made.kind == "new"}
    for row in report:
        row["made"] = [words in new for words in row.pop("words")]
    allowed, made = sum(len(r["allowed"]) for r in report), sum(sum(r["made"]) for r in report)
    return {"k": k, "stretches": report, "joins allowed": allowed, "joins made": made,
            "passed": allowed > 0 and PLANT_SHARE[1] * made >= PLANT_SHARE[0] * allowed}


# ---- the first test ----

TESTED = ("new", "known", "false")


class Repeated(ValueError):
    """Joins that one build lists more than once among the tested kinds: {join: [(round, line, kind), ...]}."""


def round_hash(name, part):
    """What deals a join to a round. It depends on the join's words and the number of the round alone."""
    return digest(f"opus-third/round/{name}/{part}")


def assign(folds):
    """One round for each distinct join, before any part left out is opened.

    folds maps the part left out to the rows of that build, in the order of its file. A join is
    its words across. Where several rounds make it, the one with the lowest `round_hash` is
    taken, whatever kind the join has in it. The choice sees only the builds, never a match in
    a part left out.

    One build cannot list a join twice among the tested kinds (the proof is in
    specification.md). If it did, nothing is chosen between the rows: Repeated names them all.
    """
    arises, lines = defaultdict(dict), defaultdict(list)
    for part, rows in folds.items():
        for line, row in enumerate(rows, 1):
            if row["kind"] not in TESTED:
                continue
            lines[row["id"], part].append((part, line, row["kind"]))
            kept = {field: row[field] for field in ("id", "kind", "words", "overlap", "overlap_families", "sides", "authors",
                                                    "language", "language_detail", "exposed", "without", "made", "passage")}
            kept.update({"round": part, "texts": [row["left"]["pin"], row["right"]["pin"]],
                         "text_families": [row["left"]["family"], row["right"]["family"]],
                         "families": sorted({r[1] for r in row["support"] if not r[5]})})
            arises[row["id"]][part] = kept
    repeats = defaultdict(list)
    for (name, _), places in sorted(lines.items()):
        if len(places) > 1:
            repeats[name] += places
    if repeats:
        raise Repeated(dict(repeats))
    label = groups([next(iter(rounds.values())) for _, rounds in sorted(arises.items())])
    out = []
    for name, rounds in sorted(arises.items()):
        part = min(rounds, key=lambda p: round_hash(name, p))
        out.append(dict(rounds[part], group=label[name], rounds={str(p): rounds[p]["kind"] for p in sorted(rounds)},
                        # Every row that lists the join, by line of the build's file, and the hash that dealt it.
                        sources={str(p): {"line": lines[name, p][0][1], "exposed": rounds[p]["exposed"],
                                          "round_hash": round_hash(name, p)} for p in sorted(rounds)}))
    return out


def look(corpus, rows):
    """Which of these joins the texts of a corpus have. One result for each join, found or not.

    A text is found if it has the join by the clause of the plan. from, to, in_order, unbroken
    and written describe one such place, near the beginning of the text. exact has every place
    in the whole text where all the words stand in a row, by its first and last word. So a
    text whose one place is broken can still have an exact one.
    """
    finder, out = Finder(corpus), []
    for row in rows:
        words = tuple(corpus.vocab.get(w) for w in row["words"])
        places, exact = finder.holders(words, row["overlap"]), defaultdict(list)
        for p in finder.exact(words):
            exact[corpus.rec_at[p]].append([corpus.place(p)[1:], corpus.place(p + len(words) - 1)[1:]])
        if not set(exact) <= set(places):
            raise ValueError("a text has all the words in a row and was not found")
        texts = []
        for r, (i, j) in sorted(places.items()):
            texts.append({"pin": corpus.pins[r], "family": corpus.labels[r], "from": corpus.place(i)[1:],
                          "to": corpus.place(j)[1:], "in_order": found_words(corpus.ids, i, j, words),
                          "unbroken": unbroken(corpus.ids, i, j, words), "exact": exact.get(r, []),
                          "written": plain_rows(corpus.written(i, j))})
        out.append({"id": row["id"], "found": bool(texts), "texts": texts})
    return out


def found_words(ids, i, j, words):
    """Words across a join found in order at one place, from the word before token i to the word after token j.

    The place is as short as the rule allows, so its two neighbors are looked at too. A word
    that stands farther off or at another place of the text is not counted. This is a
    description of the place and decides nothing.
    """
    return in_order(ids[max(0, i - 1):j + 2], words)


def unbroken(ids, i, j, words):
    """Do all the words across stand in a row around this one place, from token i to token j? For a text see Finder.exact."""
    size = len(words)
    return any(tuple(ids[p:p + size]) == words for p in range(max(0, j - size + 1), i + 1))


def fisher(a, n, b, m):
    """One-sided exact p for a of n against b of m, that the first share is no larger than the second."""
    total = math.comb(n + m, a + b)
    return sum(math.comb(n, x) * math.comb(m, a + b - x) for x in range(a, min(n, a + b) + 1)) / total


def needed(new, false):
    """The fewest new joins that must be found for the test to reach its level if no false one is, or None."""
    return next((a for a in range(FOUND_NEW, new + 1) if fisher(a, new, 0, false) <= LEVEL), None)


def distance(one, two):
    """How far apart two joins are in length of overlap and number of families that have it whole."""
    length = abs(one["overlap"] - two["overlap"])
    return length + abs(one["overlap_families"] - two["overlap_families"]), length


def pairs(rows):
    """A false join for each new one, nearest in overlap and families, from the same round, each used once.

    New joins choose in SHA-256 order. Ties go to the nearer overlap, then to the lower SHA-256.
    """
    free, out = defaultdict(list), []
    for r in sorted((r for r in rows if r["kind"] == "false"), key=lambda r: r["id"], reverse=True):
        free[r["round"], r["overlap"], r["overlap_families"]].append(r)    # the lowest SHA-256 last
    for one in sorted((r for r in rows if r["kind"] == "new"), key=lambda r: r["id"]):
        pool = [some for place, some in free.items() if some and place[0] == one["round"]]
        if pool:
            two = min(pool, key=lambda some: (*distance(one, some[-1]), some[-1]["id"])).pop()
            out.append((one["id"], two["id"], *distance(one, two)))
    return out


def first_test(assigned, opened):
    """The counts of Test 1, its decision under the plan, and descriptive breakdowns that decide nothing."""
    found = {r["id"]: r["found"] for r in opened}
    if set(found) != {r["id"] for r in assigned} or len(found) != len(opened):
        raise ValueError("the opened joins are not the assigned ones")
    rows = [r for r in assigned if not r["exposed"]]

    def share(some):
        some = list(some)
        return [sum(found[r["id"]] for r in some), len(some)]

    count = {kind: share(r for r in rows if r["kind"] == kind) for kind in TESTED}
    new, known, false = (count[kind] for kind in TESTED)
    p = fisher(*new, *false) if new[1] and false[1] else 1.0
    if known[0] < FOUND_KNOWN:
        verdict = "decides nothing: fewer than ten known joins are found"
    elif new[0] >= FOUND_NEW and p <= LEVEL:
        verdict = "passes"
    # The plan's table has no row for the next case or the last. Neither is support, and neither
    # speaks against the theory.
    elif not new[1] or not false[1]:
        verdict = "not reached: there is nothing to compare"
    elif new[0] * false[1] <= false[0] * new[1]:
        verdict = "fails: new joins are found no more often than false ones"
    else:
        verdict = "not reached: found more often than false joins, short of the numbers that support needs"
    matched = pairs(rows)
    one, two = [sum(found[p[i]] for p in matched) for i in (0, 1)]
    where = {r["id"]: {t["family"] for t in r["texts"]} for r in opened}
    whole = {r["id"]: any(t.get("exact") for t in r["texts"]) for r in opened}
    finders = {kind: Counter(f for r in rows if r["kind"] == kind for f in where[r["id"]]) for kind in TESTED}
    splits = {
        "authors": lambda r: " to ".join(r["authors"]), "language": lambda r: r["language"],
        "finer language": lambda r: r["language_detail"],
        "round": lambda r: str(r["round"]), "how a known join was made": lambda r: r["made"] or "from the whole build"}
    return {
        "found of all": count, "p": p, "verdict": verdict,
        "caution": "Joins share families, passages and wording. They are not independent, and p only applies the plan's threshold.",
        "matched": {"pairs": matched, "new found": one, "false found": two, "of": len(matched),
                    "only the new one found": sum(found[a] and not found[b] for a, b, *_ in matched),
                    "only the false one found": sum(found[b] and not found[a] for a, b, *_ in matched),
                    "p": fisher(one, len(matched), two, len(matched)) if matched else 1.0},
        "found with all words in a row, anywhere in a text": {
            kind: [sum(whole[r["id"]] for r in rows if r["kind"] == kind), count[kind][1]] for kind in TESTED},
        "groups of joins that share eight words": {
            kind: [len({r["group"] for r in rows if r["kind"] == kind and found[r["id"]]}),
                   len({r["group"] for r in rows if r["kind"] == kind})] for kind in TESTED},
        "families that support at least one join": {
            kind: len({f for r in rows if r["kind"] == kind for f in r["families"]}) for kind in TESTED},
        "unseen families that have at least one join, and the most joins in one of them": {
            kind: [len(many), max(many.values(), default=0)] for kind, many in finders.items()},
        "breakdown": {name: {f"{kind}, {value}": share(r for r in rows if r["kind"] == kind and by(r) == value)
                             for kind in TESTED for value in sorted({by(r) for r in rows if r["kind"] == kind})}
                      for name, by in splits.items()},
        "seen before in fragments.csv, not counted": {
            kind: share(r for r in assigned if r["exposed"] and r["kind"] == kind) for kind in TESTED}}


# ---- outside texts, after the ratings ----

QURAN = "d8a8adff387f60ce3ff7dbe3238dd9b27120bfe29d8fcb07ad2e89cad37cefd4"   # quran-json 3.1.2


def outside_texts(folder, quran=None):
    """(source, corpus) for 'Abdu'l-Bahá's records, first lines of works without a text, and the Qur'án."""
    sys.path.insert(0, str(HERE.parent / "partial-inventory"))
    import inventory
    folder, have = Path(folder), {r["pin"] for r in table(COMPONENTS, ("pin",))}
    files = dict(inventory.contents(folder, "metadata.tar"))
    withheld = set(json.loads(files["withheld-original-ids.json"]))
    name = next(n for n in files if n.endswith(".csv"))
    rows = list(csv.DictReader(io.StringIO(files[name].decode("utf-8-sig"), newline="")))
    listed = [r for r in rows if r["PIN"].strip() not in withheld]
    wanted = {r["PIN"].strip() for r in listed if re.fullmatch("AB[0-9]{5}", r["PIN"].strip())
              and any(r[f].replace(",", "").strip() for f in ("Manuscripts", "Publications"))}

    def records():
        for archive in inventory.SNAPSHOT["sha256"]:
            if archive.startswith("original-"):
                for filename, raw in inventory.contents(folder, archive):
                    pin = filename[:-4] if filename.endswith(".txt") else filename
                    if pin in wanted:
                        yield pin, pin, list(enumerate(inventory.paragraphs(raw), 1))

    yield "Abdu'l-Baha", Corpus(records())
    lines = {}
    for r in listed:
        pin, line = r["PIN"].strip(), (r.get("First line (original)") or "").strip()
        if re.fullmatch("B[BH][0-9]{5}", pin) and pin not in have and line:
            lines[pin] = line
    yield "first lines", Corpus((pin, pin, [(1, line)]) for pin, line in lines.items())
    if quran is not None:
        blob = Path(quran).read_bytes()
        if sha256(blob).hexdigest() != QURAN:
            raise ValueError("the Qur'án file is not quran-json 3.1.2")
        suras = {f"Q{s['id']:03d}": [(n, v["text"].replace("ۥ", "").replace("ۦ", "")) for n, v in enumerate(s["verses"], 1)]
                 for s in json.loads(blob)}
        yield "Qur'an", Corpus((pin, pin, verses) for pin, verses in suras.items())


def leads(corpus, passages):
    """First lines that share K words in a row with a passage. A lead to follow, never a match."""
    strings = {}
    for p in range(len(corpus.ids)):
        run = corpus.ids[p:p + K]
        if len(run) == K and 0 not in run:
            strings.setdefault(tuple(corpus.names[x] for x in run), set()).add(corpus.pins[corpus.rec_at[p]])
    out = []
    for row in passages:
        hits = {pin for i in range(len(row["words"]) - K + 1) for pin in strings.get(tuple(row["words"][i:i + K]), ())}
        if hits:
            out.append([row["passage"], sorted(hits)])
    return out


# ---- stages ----

OWN = ("plan.md", "specification.md", "study.py", "packet.py", "check.py")
USED = ("all-records/inclusion.py", "partial-inventory/inventory.py", "partial-inventory/snapshot.json",
        "partial-inventory/coverage.csv", "blind/predict.py", "text-families/components.csv", "lost-words/fragments.csv")


def fingerprints():
    paths = {name: HERE / name for name in OWN}
    paths.update({name: HERE.parent / name for name in USED})
    return {name: sha256(path.read_bytes()).hexdigest() for name, path in paths.items()}


def freeze(out):
    out.mkdir(parents=True, exist_ok=True)
    result = {"files": fingerprints(), "seed": SEED, "python": platform.python_version()}
    save_json(out / "frozen.json", result)
    return result


def guard(out):
    """Refuse to go on if a frozen file has changed. Returns the stamp that every outcome carries."""
    if not (out / "frozen.json").exists():
        raise SystemExit("run freeze first, before any text is opened")
    frozen = load_json(out / "frozen.json")
    changed = [n for n, v in fingerprints().items() if frozen["files"].get(n) != v]
    if changed:
        raise SystemExit("changed since the freeze: " + ", ".join(changed))
    return {"seed": frozen["seed"], "frozen.json": sha256((out / "frozen.json").read_bytes()).hexdigest()}


def peak():
    """Peak memory of this process in megabytes, or None where the system does not say."""
    try:
        import resource
    except ImportError:
        return None
    size = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return round(size / (1 << 20 if sys.platform == "darwin" else 1 << 10))


def note(out, stage, event, began, **more):
    """One line in the log when a stage begins and one when it ends, so that a run that stopped is on record too."""
    line = json.dumps(dict(stage=stage, event=event, seconds=round(time.time() - began), megabytes=peak(),
                           python=platform.python_version(),
                           time=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), **more), sort_keys=True)
    with (out / "log.jsonl").open("ab") as f:
        f.write((line + "\n").encode("utf-8"))


def census(corpus, catalogue):
    out = defaultdict(Counter)
    for r, pin in enumerate(corpus.pins):
        for name in (pin[:2], f"{pin[:2]} {catalogue.get(pin, '?')}", "all"):
            out[name].update({"texts": 1, "words": corpus.words[r],
                              "matching words": sum(1 for x in corpus.ids[corpus.starts[r]:corpus.starts[r + 1]] if x)})
    out["all"].update({"families": len(corpus.family_names), "different matching words": len(corpus.names) - 1})
    parts = Counter(part_of(name) for name in corpus.family_names)
    kinds = (("lone waw", "W"), ("ؤ or a waw with a lone hamza, which folding makes a lone waw", "fW"), ("lone hamza", "fh"))
    goes = (("goes with the word before it", "b"), ("goes with the word after it", "a"), ("goes with no word", "u"))
    return {"counts": {k: dict(v) for k, v in sorted(out.items())}, "families in each part": dict(sorted(parts.items())),
            "words left out": {f"{kind}, {where}": corpus.dropped[flags + flag] for kind, flags in kinds for where, flag in goes
                               if corpus.dropped[flags + flag]}, "breaks": dict(corpus.breaks)}


def save_build(folder, name, corpus, build, catalogue, stamp=()):
    """Write the joins, their passages and the smaller changes, then the counts with the files' hashes."""
    report, joins = Report(build, catalogue), Counter()
    written = {f"{name}.jsonl.gz": save_lines(folder / f"{name}.jsonl.gz", tally(report.records(), joins))}
    # The passages are gathered while the joins are written.
    for rest, rows in (("passages", (v for _, v in sorted(report.passages.items()))), ("smaller", report.smaller())):
        written[f"{name}-{rest}.jsonl.gz"] = save_lines(folder / f"{name}-{rest}.jsonl.gz", rows)
    summary = {"build": dict(sorted(build.counts.items())), "joins": dict(sorted(joins.items())), "files": written,
               "families": len(corpus.family_names), "texts": len(corpus.pins), "k": build.k}
    save_json(folder / f"{name}.json", {**summary, **dict(stamp)})
    return summary


def frozen_rows(folder, name, rest=""):
    """Rows of an earlier stage, refused if the file is not the one that stage wrote."""
    path = folder / f"{name}{rest}.jsonl.gz"
    if not path.exists():
        raise SystemExit(f"{name} has not been run")
    if sha256(path.read_bytes()).hexdigest() != load_json(folder / f"{name}.json")["files"][path.name]:
        raise SystemExit(f"{path.name} has changed since it was written")
    return load_lines(path)


# Everything that reads a text or a label file, so that check.py can put invented data in its place.
Sources = namedtuple("Sources", "texts languages seen outside")
SOURCES = Sources(collection, catalogue_languages, fragments_seen, outside_texts)


def run(stage, source, out, k=K, part=None, ratings=None, quran=None, sources=SOURCES):
    """One stage. Returns the counts that are printed and logged. Files are never overwritten."""
    began = time.time()
    if stage == "freeze":
        result = freeze(out)
        note(out, stage, "ends", began, result=result)
        return result
    stamp = guard(out)
    title = f"{stage}{'' if part is None else ' ' + str(part)} k{k}"
    note(out, title, "begins", began)
    folder = out / f"k{k}"
    folder.mkdir(exist_ok=True)
    if stage in ("fold", "full"):
        planted = out / f"k{K}" / "plant.json"
        if not planted.exists() or not load_json(planted)["passed"]:
            raise SystemExit("the planted check must pass first")
    if stage == "census":
        result = census(sources.texts(source), sources.languages())
        save_json(out / "census.json", {**result, **stamp})
    elif stage == "plant":
        result = plant(sources.texts(source), k)
        save_json(folder / "plant.json", {**result, **stamp})
        result = {name: result[name] for name in ("joins allowed", "joins made", "passed")}
    elif stage in ("fold", "full"):
        name = "full" if stage == "full" else f"fold-{part}"
        corpus = sources.texts(source, None if stage == "full" else set(range(PARTS)) - {part})
        result = save_build(folder, name, corpus, Build(corpus, k, sources.seen()), sources.languages(), stamp)
    elif stage == "assign":
        names = [f"fold-{n}" for n in range(PARTS)]
        try:
            rows = assign({n: frozen_rows(folder, name) for n, name in enumerate(names)})
        except Repeated as error:
            repeats, = error.args
            save_lines(folder / "repeats.jsonl.gz", ({"round": n, "line": line, "row": row} for n, name in enumerate(names)
                       for line, row in enumerate(frozen_rows(folder, name), 1) if row["id"] in repeats))
            raise SystemExit(f"{len(repeats)} joins stand twice in one build. Nothing is assigned. See repeats.jsonl.gz")
        kinds = Counter(f"{' and '.join(sorted(set(r['rounds'].values())))}, counted as {r['kind']}" for r in rows)
        counted = Counter(f"{r['kind']}, round {r['round']}" for r in rows if not r["exposed"])
        size = Counter(r["kind"] for r in rows if not r["exposed"])
        result = {"files": {"assigned.jsonl.gz": save_lines(folder / "assigned.jsonl.gz", rows)},
                  "made from": {name: load_json(folder / f"{name}.json")["files"][f"{name}.jsonl.gz"] for name in names},
                  "rule": "lowest SHA-256 of opus-third/round/<join>/<round>. No random number is used",
                  "rows of tested joins": sum(len(r["rounds"]) for r in rows), "distinct joins": len(rows),
                  "joins that stand twice in one build": 0,
                  "kinds in the rounds that make a join": dict(sorted(kinds.items())),
                  "eligible": dict(sorted(counted.items())), "eligible in all": dict(sorted(size.items())),
                  "new joins that must be found if no false one is": needed(size["new"], size["false"]),
                  "seen before": sum(r["exposed"] for r in rows),
                  "seen before in one round and not in another": sum(
                      len({s["exposed"] for s in r["sources"].values()}) > 1 for r in rows),
                  "made in several rounds": sum(len(r["rounds"]) > 1 for r in rows),
                  "groups": len({r["group"] for r in rows})}
        save_json(folder / "assigned.json", {**result, **stamp})
    elif stage == "open":
        rows, opened = list(frozen_rows(folder, "assigned")), []
        for n in range(PARTS):
            opened += look(sources.texts(source, {n}), [r for r in rows if r["round"] == n])
        result = {"files": {"opened.jsonl.gz": save_lines(folder / "opened.jsonl.gz", opened)}, "joins": len(opened)}
        save_json(folder / "opened.json", {**result, **stamp})
    elif stage == "test1":
        result = first_test(list(frozen_rows(folder, "assigned")), list(frozen_rows(folder, "opened")))
        save_json(folder / "test1.json", {**result, **stamp})
        result = {name: result[name] for name in ("found of all", "p", "verdict")}
    elif stage == "outside":
        if ratings is None or not ratings.is_file():
            raise SystemExit("outside texts are searched only after the ratings are fixed (--ratings FILE)")
        rows = [r for r in frozen_rows(folder, "full") if r["kind"] == "new"]
        used = {r["passage"] for r in rows}
        passages = [p for p in frozen_rows(folder, "full", "-passages") if p["passage"] in used]
        found = {"ratings": sha256(ratings.read_bytes()).hexdigest()}
        for name, corpus in sources.outside(source, quran):
            found[name] = {"texts": len(corpus.pins), "joins": [r for r in look(corpus, rows) if r["found"]]}
            if name == "first lines":
                found[name]["leads"] = leads(corpus, passages)
        save_json(folder / "outside.json", {**found, **stamp})
        result = {name: {"texts": v["texts"], "new joins found": len(v["joins"]), "of": len(rows)}
                  for name, v in found.items() if name != "ratings"}
    else:
        raise ValueError(stage)
    note(out, title, "ends", began, result=result)
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("stage", choices=("freeze", "census", "plant", "fold", "assign", "full", "open", "test1", "outside"))
    cli.add_argument("paths", nargs="+", type=Path, help="COLLECTION OUT, or OUT alone for freeze, assign and test1")
    cli.add_argument("--part", type=int, choices=range(PARTS), help="the part left out by fold")
    cli.add_argument("--k", type=int, default=K, choices=(K, *OTHER_K))
    cli.add_argument("--ratings", type=Path, help="the fixed ratings, needed before outside texts are searched")
    cli.add_argument("--quran", type=Path)
    a = cli.parse_args()
    alone = a.stage in ("freeze", "assign", "test1")
    if len(a.paths) != (1 if alone else 2):
        cli.error(f"{a.stage} takes {'OUT' if alone else 'COLLECTION OUT'}")
    if (a.stage == "fold") != (a.part is not None):
        cli.error("--part belongs to fold, and fold needs it")
    result = run(a.stage, a.paths[0], a.paths[-1], a.k, a.part, a.ratings, a.quran)
    print(json.dumps(result, ensure_ascii=False, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
