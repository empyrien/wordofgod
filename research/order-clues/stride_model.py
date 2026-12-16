"""Two-sided word and function-class scores. No BH text enters training."""

from collections import Counter
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from itertools import accumulate, groupby
from math import log2
import sys
import numpy as np
from read_streams import AR, FA, Book, all_docs
from stage import read
from circle_text import conjunctions

HERE = Path(__file__).resolve().parent
CUE = {v: i + 1 for i, v in enumerate(sorted(AR | FA))}
assert len(CUE) < 64
LANG = ("ar", "fa", "mixed")
MIN = -100000000
DRIFT = 131
NROUTES = 159
SCALE = 1000000
SUFFIX = "اتها تكم يكم ون ين ان نا ها هم ات كم وا ية ند ست ام يد يم ا ي ه ك م ن ت".split()


def kind(w, common):
    if w in common:
        return "=" + w
    tag = "و" if w[:1] == "و" else "-"
    s = w[1:] if tag == "و" else w
    tag += "+" if s.startswith("ال") else "-"
    return tag + next((f for f in SUFFIX if len(s) > len(f) and s.endswith(f)), ".")


def routes():
    yield "seven", [7] * 14
    for m in range(128):
        yield f"paired-{m:03d}", sum(([8, 6] if m & (1 << i) else [6, 8] for i in range(7)), [])
    yield "six", [6] * 14
    yield "eight", [8] * 14
    for i in range(14):
        for d in (-1, 1):
            yield "join-%02d-%d" % (i + 1, 7 + d), [7 + d if j == i else 7 for j in range(14)]


LABELS, GAPS = zip(*routes())
ROUTES = [tuple(accumulate([0] + p)) for p in GAPS]
assert len(ROUTES) == len(set(ROUTES)) == NROUTES
assert LABELS[DRIFT] == "join-01-6"


def study(cache):
    for k, grp in groupby(read(cache), key=lambda a: a[0]):
        if k.startswith("BH"):
            yield Book(
                k, ((i, tuple(map(sys.intern, conjunctions(s).split()))) for _, i, s in grp)
            )


def pos(p, i):
    return [j + i for j in ROUTES[p]]


def passes(u):
    assert len(u) == 15
    return (
        len(set(u)) >= 10
        and len(set(u).intersection(CUE)) >= 3
        and any(x in CUE for x in u[:7])
        and any(x in CUE for x in u[8:])
    )


def source_language(w):
    a = sum(t in AR for t in w)
    f = sum(t in FA for t in w)
    return (
        0
        if a * 1000 >= 75 * len(w) and f * 1000 < 30 * len(w)
        else 1
        if f * 1000 >= 75 * len(w) and a * 1000 < 50 * len(w)
        else 2
    )


def clip(z):
    return min(4, max(-4, log2(z)))


class Table:
    def __init__(self):
        self.left = Counter()
        self.right = Counter()
        self.pair = Counter()
        self.n = 0

    def add(self, p):
        self.left.update(p[:-1])
        self.right.update(p[1:])
        self.pair.update(zip(p, p[1:]))
        self.n += len(p) - 1

    def weight(self, x, y):
        a, b = self.left[x], self.right[y]
        if not a or not b:
            return 0.0
        c = self.n * self.pair[x, y]
        return (clip((c / b + 20) / (a + 20)) + clip((c / a + 20) / (b + 20))) / 2


class Model:
    def __init__(self, paths):
        count = Counter()

        def unique():
            seen = set()
            for k, ps in all_docs(*paths):
                if k[:2] not in ("AB", "BB"):
                    continue
                for _, p in ps:
                    if len(p) < 12:
                        continue
                    h = sha256(" ".join(p).encode()).digest()
                    if h in seen:
                        continue
                    seen.add(h)
                    yield k[:2], p

        stats = Counter()
        for g, p in unique():
            count.update(p)
            stats[g + "_paragraphs"] += 1
            stats[g + "_tokens"] += len(p)
        self.common = set(sorted(count, key=lambda x: (-count[x], x))[:256])
        self.features = {w: kind(w, self.common) for w in count}
        self.stats = stats
        self.uni = count
        self.full = Table()
        self.morph = Table()
        for _, w in unique():
            self.full.add(tuple(map(sys.intern, w)))
            self.morph.add(tuple(map(self.features.__getitem__, w)))
        self.labels = {}
        self.stats["types"] = len(count)
        self.stats["transitions"] = self.full.n

    def feature(self, w):
        v = self.features.get(w)
        if v is None:
            v = self.features[w] = kind(w, self.common)
        return v

    @lru_cache(maxsize=262144)
    def classes(self, a, b):
        return self.morph.weight(a, b)

    @lru_cache(maxsize=375000)
    def value(self, x, y):
        left = self.full.weight(x, y)
        right = self.classes(self.feature(x), self.feature(y))
        return round((left + right) * SCALE / 2)

    def evaluate(self, seq):
        return sum(self.value(x, y) for x, y in zip(seq, seq[1:]))

    def keys(self, w):
        labels = self.labels
        a = np.zeros((len(w), 7), dtype=np.int32)
        a[:, 0] = [labels.setdefault(t, len(labels)) for t in w]
        a[:, 1] = [CUE.get(t, 0) for t in w]
        a[:, 2] = [int(t in AR) for t in w]
        a[:, 3] = [int(t in FA) for t in w]
        for gap in (6, 7, 8):
            if len(w) > gap:
                a[:-gap, gap - 2] = [self.value(x, y) for x, y in zip(w, w[gap:])]
        return a

    def explain(self, u):
        return dict(
            sum_micro=self.evaluate(u),
            known=sum(bool(self.uni[x]) for x in u),
            consecutive=sum(bool(self.full.pair[x, y]) for x, y in zip(u, u[1:])),
            cues=sum(t in CUE for t in u),
            distinct=len(set(u)),
            eligible=passes(u),
            digest=sha256(" ".join(u).encode()).hexdigest(),
        )
