"""Letter streams, letter models and the scan used by the acrostic study."""

from array import array
from collections import Counter
import math
from pathlib import Path
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
from inventory import paragraphs, records

ABJAD = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
CODE = {c: i for i, c in enumerate(ABJAD)}
for variants, letter in (("آأإٱ", "ا"), ("ةۀہەھ", "ه"), ("ىئیې", "ي")):
    for char in variants:
        CODE[char] = CODE[letter]
CODE["ؤ"] = CODE["و"]
CODE["ک"] = CODE["گ"] = CODE["ك"]
CODE["پ"], CODE["چ"], CODE["ژ"] = CODE["ب"], CODE["ج"], CODE["ز"]
M = 28
ORDER = 5
FAMILIES = "ABCDEFG"
KEY = [CODE[c] for c in "قيوم"]


def words_of(paragraph):
    """Words of a paragraph as tuples of letter numbers."""
    out, word = [], []
    for char in unicodedata.normalize("NFKC", paragraph):
        if char in CODE:
            word.append(CODE[char])
        elif char == "ء" or char == "ـ" or char in "‌‍" or unicodedata.category(char).startswith("M"):
            continue
        elif word:
            out.append(tuple(word))
            word = []
    if word:
        out.append(tuple(word))
    return out


def load(collection):
    texts = []
    for pin, _, raw in records(Path(collection)):
        parts = [w for w in (words_of(p) for p in paragraphs(raw)) if w]
        if parts:
            texts.append((pin, parts))
    return sorted(texts)


def pick(word, place):
    """place 0 first, -1 last, 1 second, -2 last but one; short words give their only letter."""
    if place == 1:
        return word[min(1, len(word) - 1)]
    if place == -2:
        return word[max(-2, -len(word))]
    return word[place]


def streams(parts, control=False):
    """Yield (family, label, letters, places); places are (paragraph, word) for display."""
    first, last = (1, -2) if control else (0, -1)
    flat = [(i, j, w) for i, p in enumerate(parts) for j, w in enumerate(p) if len(w) > 1]
    places = [(i, j) for i, j, _ in flat]
    yield "A", "words", [pick(w, first) for *_, w in flat], places
    yield "B", "words", [pick(w, last) for *_, w in flat], places
    ends = [(i, 0) for i in range(len(parts))]
    yield "C", "paragraphs", [pick(p[0], first) for p in parts], ends
    yield "D", "paragraphs", [pick(p[-1], last) for p in parts], ends
    letters, where = [], []
    by_part = []
    for i, p in enumerate(parts):
        start = len(letters)
        for j, w in enumerate(p):
            letters.extend(w)
            where.extend([(i, j)] * len(w))
        by_part.append((start, len(letters)))
    a, b = (5, 9) if control else (0, 0)
    yield "E", "ten", letters[a::10], where[a::10]
    if len(parts) > 1:
        yield ("E", "ten, each paragraph", [c for s, e in by_part for c in letters[s + a:e:10]],
               [c for s, e in by_part for c in where[s + a:e:10]])
    yield "E", "nineteen", letters[b::19], where[b::19]
    spots = {}
    for k, (_, _, w) in enumerate(flat):
        spots.setdefault(w, []).append(k)
    for w, ks in spots.items():
        if len(ks) < 12:
            continue
        name = "".join(ABJAD[c] for c in w)
        after = [k + 1 for k in ks if k + 1 < len(flat)]
        before = [k - 1 for k in ks if k]
        yield "F", name, [pick(flat[k][2], first) for k in after], [places[k] for k in after]
        yield "G", name, [pick(flat[k][2], first) for k in before], [places[k] for k in before]


def counts(sequences, order):
    size = M ** order
    table = array("I", bytes(4 * size))
    for seq in sequences:
        index = 0
        for n, c in enumerate(seq):
            index = (index * M + c) % size
            if n >= order - 1:
                table[index] += 1
    return table


def model(table, order):
    """Witten-Bell log probabilities, a list by number of context letters."""
    by_order = {order: table}
    for k in range(order - 1, 0, -1):
        size, big = M ** k, by_order[k + 1]
        small = array("I", bytes(4 * size))
        for c in range(M):
            block = big[c * size:(c + 1) * size]
            for i, v in enumerate(block):
                if v:
                    small[i] += v
        by_order[k] = small
    total = sum(by_order[1])
    previous = array("d", ((v + 1) / (total + M) for v in by_order[1]))
    logs = [array("f", map(math.log, previous))]
    for k in range(2, order + 1):
        size, table = M ** k, by_order[k]
        lower = M ** (k - 1)
        current = array("d", bytes(8 * size))
        for start in range(0, size, M):
            row = table[start:start + M]
            n = sum(row)
            back = start % lower
            base = previous[back:back + M]
            if n:
                kinds = sum(1 for v in row if v)
                base = array("d", ((v + kinds * p) / (n + kinds) for v, p in zip(row, base)))
            current[start:start + M] = base
        logs.append(array("f", map(math.log, current)))
        previous = current
    return logs


def decoders(keyed):
    """Each decoder is a list of letter maps used in turn."""
    if not keyed:
        return [("plain", [list(range(M))])]
    out = [("mirror", [[M - 1 - c for c in range(M)]])]
    for phase in range(4):
        out.append((f"qayyum {phase}", [[(c - KEY[(i + phase) % 4]) % M for c in range(M)] for i in range(4)]))
    return out


def background(seq, stream_model):
    """Log probability of each letter under the stream model with two letters of context."""
    out, index = [], 0
    for n, c in enumerate(seq):
        index = (index * M + c) % (M ** 3)
        out.append(stream_model[min(n, 2)][index % (M ** (min(n, 2) + 1))])
    return out


def scan(seq, base, text_model, maps):
    """Best stretch: (score, start, end)."""
    best, best_start, best_end = 0.0, 0, 0
    total, start, index, depth = 0.0, 0, 0, 0
    period, top, keep = len(maps), ORDER - 1, M ** (ORDER - 1)
    for n, c in enumerate(seq):
        index = index * M + maps[n % period][c]
        total += text_model[depth][index] - base[n]
        if total <= 0:
            total, start, index, depth = 0.0, n + 1, 0, 0
            continue
        if total > best:
            best, best_start, best_end = total, start, n + 1
        if depth < top:
            depth += 1
        else:
            index %= keep
    return best, best_start, best_end


def show(seq):
    return "".join(ABJAD[c] for c in seq)


def half(pin):
    return int(pin[2:]) % 2
