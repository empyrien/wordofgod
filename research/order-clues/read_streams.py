"""Three selections of open-ended Arabic or Persian. See reading-plan.md.
All local offsets are zero-based. Published word positions are one-based.
"""

import csv
from hashlib import sha256
from itertools import groupby
from pathlib import Path
from collections import defaultdict, Counter
from bisect import bisect_right
from dataclasses import dataclass
from functools import lru_cache
import sys
from stage import read
from circle_text import conjunctions
from number_lookup import write

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "fragments"))
from learn import Pairs
from sample import AR, FA, lang

CODES = ("ar", "fa")
RULES = ("between", "after", "three")


@lru_cache(None)
def groups():
    with (ROOT / "text-families" / "components.csv").open(encoding="utf-8") as f:
        return {r["pin"]: r["main"] for r in csv.DictReader(f)}


def family(k):
    return groups().get(k, k)


def part(k):
    key = family(k)
    if key in {family("BB00038"), family("BB00342")}:
        return "excluded"
    v = int(sha256(("open-reading-1/" + key).encode()).hexdigest(), 16) % 5
    if k.startswith("AB"):
        return "related" if v == 4 else "train"
    if v < 2:
        return "train"
    return "repeat" if v == 4 else "explore"


def all_docs(cache, extra):
    for path in [cache, extra]:
        for k, grp in groupby(read(path), key=lambda r: r[0]):
            yield k, ((i, tuple(conjunctions(t).split())) for _, i, t in grp)


def train(paths):
    models = {c: Pairs() for c in CODES}
    seen = set()
    counts = Counter()
    stats = defaultdict(Counter)
    grpids = defaultdict(set)
    for k, ps in all_docs(*paths):
        s = part(k)
        counts[(s, k[:2])] += 1
        grpids[s].add(family(k))
        if s != "train":
            continue
        for i, p in ps:
            if len(p) < 12:
                continue
            c = lang(p)
            if c not in models:
                continue
            code = sha256(" ".join(p).encode()).digest()
            if code in seen:
                continue
            seen.add(code)
            models[c].add(p)
            stats[c]["paragraphs"] += 1
            stats[c]["tokens"] += len(p)
    desc = {
        s: dict(
            records={pref: n for (u, pref), n in sorted(counts.items()) if u == s},
            families=len(grpids[s]),
        )
        for s in sorted(grpids)
    }
    for k in grpids:
        for j in grpids:
            if k != j:
                assert not grpids[k].intersection(grpids[j])
    return models, dict(split=desc, training=stats)


class Book:
    def __init__(self, k, ps):
        self.k = k
        self.p = []
        self.lines = []
        self.w = []
        self.ar = [0]
        self.fa = [0]
        for i, p in ps:
            self.lines.append(i)
            self.p.append(len(self.w))
            self.w.extend(p)
            for t in p:
                self.ar.append(self.ar[-1] + (t in AR))
                self.fa.append(self.fa[-1] + (t in FA))
        self.p.append(len(self.w))

    def at(self, j):
        assert 0 <= j < len(self.w)
        i = bisect_right(self.p, j) - 1
        return [self.lines[i], j - self.p[i] + 1]

    def region(self, idx):
        a = max(0, min(idx) - 40)
        b = min(len(self.w), max(idx) + 41)
        u = self.ar[b] - self.ar[a]
        v = self.fa[b] - self.fa[a]
        n = b - a
        if u >= 0.075 * n and v < 0.03 * n:
            return "ar"
        if v >= 0.075 * n and u < 0.05 * n:
            return "fa"
        return "-"

    def take(self, idx):
        return tuple(self.w[i] for i in idx)


def books(paths, mode):
    for k, ps in all_docs(*paths):
        if part(k) == mode:
            yield Book(k, ps)


@dataclass(frozen=True)
class Window:
    rule: str
    idx: tuple
    marker: tuple
    next: tuple
    alt: tuple


def seq_ok(a):
    return all(3 <= y - x <= 190 for x, y in zip(a, a[1:]))


def triple(a):
    p = []
    for i, j in zip(a, a[1:]):
        # markers start at i and j. interior i+2 ... j-1
        n = j - i - 2
        if not (5 <= n <= 189 and n % 2 == 1):
            return ()
        p.extend((i + 2, j - 1, i + 2 + n // 2))
    return tuple(p)


def scan(book):
    w = book.w
    pairs = defaultdict(list)
    between = defaultdict(list)
    after = defaultdict(list)
    for a, b in zip(book.p, book.p[1:]):
        for i in range(a, b - 1):
            m = (w[i], w[i + 1])
            pairs[m].append(i)
            if i + 2 < b:
                between[(w[i], w[i + 2])].append(i + 1)
                after[m].append(i + 2)
    for rule, d in (("between", between), ("after", after)):
        for key, li in d.items():
            for j in range(len(li) - 6):
                v = tuple(li[j : j + 7])
                if not seq_ok(v):
                    continue
                assert len(set(v)) == len(v)
                rest = (
                    tuple(li[j + 7 : j + 14])
                    if j + 14 <= len(li) and seq_ok(li[j + 6 : j + 14])
                    else ()
                )
                # A comparison keeping the same marker and grammar, skipping
                # alternate repetitions. It is available only on longer runs.
                alt = (
                    tuple(li[j : j + 13 : 2])
                    if j + 13 <= len(li) and seq_ok(li[j : j + 13])
                    else ()
                )
                yield Window(rule, v, key, rest, alt)
    for key, li in pairs.items():
        for j in range(len(li) - 3):
            v = triple(li[j : j + 4])
            if v:
                rest = triple(li[j + 3 : j + 7]) if j + 7 <= len(li) else ()
                other = tuple(p + d for p, d in zip(v, (1, -1, 0) * 3))
                yield Window("three", v, key, rest, other)


def windows(book, counts):
    seen = set()
    for a in scan(book):
        key = (a.rule, a.idx)
        label = counts[a.rule]
        label["windows"] += 1
        if key in seen:
            label["duplicate"] += 1
            continue
        seen.add(key)
        if len(set(book.take(a.idx))) < (6 if a.rule == "three" else 5):
            label["few_distinct"] += 1
            continue
        c = book.region(a.idx)
        label[c] += 1
        yield c, a


def census(paths, mode):
    if mode not in ("related", "explore", "repeat"):
        raise ValueError(mode)
    counts = defaultdict(Counter)
    per = defaultdict(Counter)
    loc = defaultdict(set)
    digest = sha256()
    for b in books(paths, mode):
        for c, a in windows(b, counts):
            k = b.k
            t = f"{a.rule}/{c}"
            loc[t].add(family(k))
            per[t][k] += 1
            digest.update(
                (k + "\t" + t + "\t" + " ".join(str(i + 1) for i in a.idx) + "\n").encode()
            )
    return dict(
        mode=mode,
        sha256=digest.hexdigest(),
        counts=counts,
        units={
            t: dict(
                works=len(u),
                families=len(loc[t]),
                windows=sum(u.values()),
                top_work=u.most_common(1)[0],
            )
            for t, u in sorted(per.items())
        },
    )


if __name__ == "__main__":
    write(census(sys.argv[1:3], sys.argv[3]), sys.argv[4])
