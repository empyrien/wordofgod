"""Locate citations by their words before examining their surroundings."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import NamedTuple

from sources import excluded


SEEDS = (3, 4, 5)
CONTEXT = 24
SHIFT = 48
OMITTED = 12


class Span(NamedTuple):
    verse: int
    source_start: int
    source_end: int
    start: int
    end: int


@dataclass(slots=True)
class Candidate:
    pin: str
    paragraph: int
    span: Span
    seeds: set
    overlapping: bool
    continued_left: int
    continued_right: int
    remaining: int
    literal: tuple
    omissions: tuple
    contexts: tuple
    exclusion: str

    @property
    def rank(self):
        start, end = self.span[-2:]
        return end - start, self.remaining


class Index:
    def __init__(self, verses):
        self.verses = verses
        self.seeds = {size: {} for size in SEEDS}
        for number, verse in enumerate(verses):
            for size, items in self.seeds.items():
                for offset in range(len(verse.words) - size + 1):
                    fragment = verse.words[offset : offset + size]
                    position = (number, offset)
                    prior = items.get(fragment)
                    if prior is None:
                        items[fragment] = position
                    elif isinstance(prior, tuple):
                        items[fragment] = [prior, position]
                    else:
                        prior.append(position)

    def left_neighbor(self, n):
        return n > 0 and self.same_sequence(n - 1, n)

    def right_neighbor(self, n):
        return n + 1 < len(self.verses) and self.same_sequence(n, n + 1)

    def same_sequence(self, left, right):
        a, b = self.verses[left], self.verses[right]
        return a.book == b.book and (a.book != "Q" or a.chapter == b.chapter)


def extend(words, start, index, position, size):
    verse, first = position
    source = index.verses[verse].words
    end = start + size
    last = first + size
    while first > 0 and start > 0 and source[first - 1] == words[start - 1]:
        first -= 1
        start -= 1
    while last < len(source) and end < len(words) and source[last] == words[end]:
        last += 1
        end += 1
    return Span(verse, first, last, start, end)


def continuation(index, words, span):
    verse = span.verse
    start, end = span.start, span.end
    if span.source_start == 0:
        n = verse
        while index.left_neighbor(n):
            source = index.verses[n - 1].words
            width = 0
            for length in range(1, min(start, len(source)) + 1):
                if words[start - length] != source[-length]:
                    break
                width = length
            if width < 3:
                break
            start -= width
            if width != len(source):
                break
            n -= 1
    if span.source_end == len(index.verses[verse].words):
        n = verse
        while index.right_neighbor(n):
            source = index.verses[n + 1].words
            width = 0
            for length in range(min(len(source), len(words) - end)):
                if words[end + length] != source[length]:
                    break
                width = length + 1
            if width < 3:
                break
            end += width
            if width != len(source):
                break
            n += 1
    return start, end


def locate(indexes, words, pin, paragraph, ambiguities):
    found = {name: defaultdict(set) for name in indexes}
    for size in SEEDS:
        for start in range(len(words) - size + 1):
            fragment = words[start : start + size]
            for name, index in indexes.items():
                hit = index.seeds[size].get(fragment)
                if isinstance(hit, tuple):
                    span = extend(words, start, index, hit, size)
                    found[name][span].add(size)
                elif hit is not None:
                    key = (name, pin[:2], fragment)
                    row = ambiguities.get(key)
                    if row is None:
                        ambiguities[key] = [1, (pin, paragraph, start + 1)]
                    else:
                        row[0] += 1
                        row[1] = min(row[1], (pin, paragraph, start + 1))
    return found


def overlaps(spans):
    marked = set()
    active = []
    for span in sorted(spans, key=lambda s: (s.start, s.end, s)):
        active = [prior for prior in active if prior.end > span.start]
        if active:
            marked.update(active)
            marked.add(span)
        active.append(span)
    return marked


def candidates(indexes, citing_works):
    found = {name: [] for name in indexes}
    coverage = defaultdict(Counter)
    ambiguities = {}
    for pin, paragraphs in citing_works:
        full = tuple(word for _, words in paragraphs for word in words)
        part = coverage[pin[:2]]
        part["works"] += 1
        part["paragraphs"] += len(paragraphs)
        part["words"] += len(full)
        offset = 0
        for paragraph, words in paragraphs:
            aligned = locate(indexes, words, pin, paragraph, ambiguities)
            for name, matches in aligned.items():
                index = indexes[name]
                marked = overlaps(matches)
                for span, seeds in sorted(matches.items()):
                    verse = index.verses[span.verse]
                    start, end = continuation(index, words, span)
                    absolute_start, absolute_end = offset + start, offset + end
                    window = CONTEXT + SHIFT
                    contexts = (
                        full[max(0, absolute_start - window) : absolute_start][::-1],
                        full[absolute_end : absolute_end + window],
                    )
                    source_left = verse.words[: span.source_start]
                    source_right = verse.words[span.source_end :]
                    omissions = (source_left[-OMITTED:][::-1], source_right[:OMITTED])
                    found[name].append(
                        Candidate(
                            pin,
                            paragraph,
                            span,
                            seeds,
                            span in marked,
                            span.start - start,
                            end - span.end,
                            len(source_left) + len(source_right),
                            words[start:end],
                            omissions,
                            contexts,
                            excluded(pin, verse),
                        )
                    )
            offset += len(words)
    return found, coverage, ambiguities


def rank_key(item):
    length, remaining = item.rank
    return (-length, -remaining, item.pin, item.paragraph, item.span.start, item.span)


def select(items, size):
    groups = defaultdict(list)
    for item in items:
        if size in item.seeds:
            if not item.exclusion:
                groups[item.pin[:2], item.span.verse].append(item)
    chosen = {}
    for key, group in groups.items():
        chosen[key] = min(group, key=rank_key)
    return chosen, groups
