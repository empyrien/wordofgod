"""The prepared texts (corpus.bin of prepare.py) for reading stretches back out."""

from array import array
from bisect import bisect_right

ABJAD = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"


class Texts:
    def __init__(self, work):
        with open(work / "corpus.bin", "rb") as f:
            def take(n, kind="i"):
                a = array(kind)
                a.fromfile(f, n)
                return a
            nt, nw, nv, np, nvs, ns = take(6)
            self.words, self.forms = take(nw), take(nw)
            self.text_start, self.text_para, self.para_start, self.persian = take(nt + 1), take(nt + 1), take(np + 1), take(np)
            self.text_verse, self.verse_start = take(nt + 1), take(nvs + 1)
            self.fold, self.author, self.group = take(nt), take(nt), take(nt)
            at, spell = take(nv + 1), take(ns, "B")
        self.spelling = ["".join(ABJAD[c] for c in spell[at[i]:at[i + 1]]) for i in range(nv)]
        self.written = (work / "vocab.txt").read_text(encoding="utf-8").split("\n")
        self.ids = (work / "pins.txt").read_text().split()
        self.letter_start = array("i", [0])
        for w in self.words:
            self.letter_start.append(self.letter_start[-1] + at[w + 1] - at[w])

    def letter(self, i):
        w = bisect_right(self.letter_start, i) - 1
        return self.spelling[self.words[w]][i - self.letter_start[w]]

    def read(self, group, places):
        """(as written, in the 28 letters)"""
        if group in ("W", "Pw", "Kw", "Gw"):
            return " ".join(self.written[self.forms[i]] for i in places), " ".join(self.spelling[self.words[i]] for i in places)
        s = "".join(self.letter(i) for i in places)
        return s, s

    def where(self, group, place):
        """(text, paragraph from 1, word of the paragraph from 1, letter of the word from 1 or None)"""
        w, c = place, None
        if group not in ("W", "Pw", "Kw", "Gw"):
            w = bisect_right(self.letter_start, place) - 1
            c = place - self.letter_start[w] + 1
        t = bisect_right(self.text_start, w) - 1
        p = bisect_right(self.para_start, w) - 1
        return self.ids[t], p - self.text_para[t] + 1, w - self.para_start[p] + 1, c

    def running(self):
        """All words in the 28 letters, with spaces, and all letters without; texts divided by a line."""
        if not hasattr(self, "_running"):
            parts = [[self.spelling[w] for w in self.words[a:b]] for a, b in zip(self.text_start, self.text_start[1:])]
            self._running = "\n".join(" " + " ".join(p) + " " for p in parts), "\n".join("".join(p) for p in parts)
        return self._running

    def quoted(self, group, places):
        """Share of the stretch that lies in strings of 4 words or 12 letters found in running text."""
        spaced, solid = self.running()
        if group in ("W", "Pw", "Kw", "Gw"):
            units, size, look = [self.spelling[self.words[i]] for i in places], 4, lambda u: " " + " ".join(u) + " " in spaced
        else:
            units, size, look = self.read(group, places)[1], 12, lambda u: u in solid
        inside = [False] * len(units)
        for i in range(len(units) - size + 1):
            if look(units[i:i + size]):
                inside[i:i + size] = [True] * size
        return sum(inside) / len(units)
