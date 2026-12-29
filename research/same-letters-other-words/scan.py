"""Find passages that carry the same letters in different words. See plan.md."""

from array import array
from collections import Counter, defaultdict
import csv
import json
import math
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "acrostics"))
from streams import ABJAD, CODE, load  # noqa: E402

BA, KAF = CODE["ب"], CODE["ك"]
SMALL = ("P", "Q1", "Q2", "R1", "R2")
LARGE = ("S1", "S2")
FAMILIES = SMALL + LARGE
SEED = {f: (4, 4) if f in SMALL else (8, 6) for f in FAMILIES}
PENALTY = 4.0
DISTINCT = 7
MIN_SLOTS = 8
MARKER = 12


def text(word):
    return "".join(ABJAD[c] for c in word)


def slots(parts):
    """Yield (kind, label, [index into flat]) and the flat word list itself."""
    flat = [(i, j, w) for i, p in enumerate(parts) for j, w in enumerate(p) if len(w) > 1]
    out = [("P", "ب…ك", [k for k, (_, _, w) in enumerate(flat)
                          if len(w) >= 5 and w[0] == BA and w[-1] == KAF])]
    heads, tails = {}, {}
    for k, (i, _, _) in enumerate(flat):
        heads.setdefault(i, k)
        tails[i] = k
    out.append(("Q", "¶ first", list(heads.values())))
    out.append(("R", "¶ last", list(tails.values())))
    spots = defaultdict(list)
    for k, (_, _, w) in enumerate(flat):
        spots[w].append(k)
    seen = set()
    for w, ks in spots.items():
        if len(ks) < MARKER:
            continue
        for side, step in (("after", 1), ("before", -1)):
            places = [k + step for k in ks if 0 <= k + step < len(flat)]
            key = tuple(places)
            if key not in seen:
                seen.add(key)
                out.append(("S", f"{side} {text(w)}", places))
    return flat, [s for s in out if len(s[2]) >= MIN_SLOTS]


class Family:
    """All streams of one family laid end to end."""

    def __init__(self, texts, name):
        self.name = name
        self.at = 0 if name[-1] == "1" else 1  # P reads the second letter
        kind = name[0]
        self.a, self.b = array("b"), array("b")      # scored letter, next letter
        self.word = array("i")                       # index into the flat words of the text
        self.stream = array("i")
        self.start, self.meta = [], []
        for t, (pin, flat, lists) in enumerate(texts):
            for k, label, places in lists:
                if k != kind:
                    continue
                s = len(self.meta)
                self.meta.append((t, label))
                self.start.append(len(self.a))
                for p in places:
                    w = flat[p][2]
                    self.a.append(w[self.at] if len(w) > self.at else 28)
                    self.b.append(w[self.at + 1] if len(w) > self.at + 1 else 28)
                    self.word.append(p)
                    self.stream.append(s)
        self.start.append(len(self.a))

    def role(self, control):
        return (self.b, self.a) if control else (self.a, self.b)

    def weight(self, letters):
        n = Counter(letters)
        total = sum(n[c] for c in range(28))
        return [-math.log(n[c] / total) if n[c] else 0.0 for c in range(28)] + [0.0]


def segment(x, y, weight, i, j, n):
    """Best run on a diagonal: (score, first, last, distinct) with offsets from i and j."""
    best, score, first = (0.0, 0, 0), 0.0, 0
    for k in range(n):
        c = x[i + k]
        if c == x[j + k] and c != 28:
            if y[i + k] != y[j + k]:
                score += weight[c]
        else:
            score -= PENALTY
        if score <= 0:
            score, first = 0.0, k + 1
        elif score > best[0]:
            best = (score, first, k)
    score, first, last = best
    kinds = {x[i + k] for k in range(first, last + 1)
             if x[i + k] == x[j + k] != 28 and y[i + k] != y[j + k]} if score else ()
    return score, first, last, len(kinds)


def seeds(x, y, stream, size, kinds, shard=(0, 1)):
    """Pairs of positions with the same letters in a window, words not all the same.

    A shard takes a share of the letter windows, so that several processes can divide a family.
    """
    table = defaultdict(list)
    n = len(x)
    raw, other = x.tobytes(), y.tobytes()
    for p in range(n - size + 1):
        if stream[p] != stream[p + size - 1]:
            continue
        gram = raw[p:p + size]
        if len(set(gram)) < kinds or 28 in gram or sum(gram) % shard[1] != shard[0]:
            continue
        table[gram].append(p)
    for gram, places in table.items():
        if len(places) < 2:
            continue
        groups = defaultdict(list)
        for p in places:
            groups[other[p:p + size]].append(p)
        if len(groups) < 2:
            continue
        lists = list(groups.values())
        for u in range(len(lists)):
            for v in range(u):
                for p in lists[u]:
                    for q in lists[v]:
                        yield (p, q) if p < q else (q, p)


def scan(fam, control, floor, shard=(0, 1)):
    x, y = fam.role(control)
    weight = fam.weight(x)
    size, kinds = SEED[fam.name]
    done, found = set(), []
    pairs = 0
    for p, q in seeds(x, y, fam.stream, size, kinds, shard):
        pairs += 1
        s, t = fam.stream[p], fam.stream[q]
        if s == t:
            i, j = fam.start[s], fam.start[s] + (q - p)
        else:
            back = min(p - fam.start[s], q - fam.start[t])
            i, j = p - back, q - back
        key = (i, j)
        if key in done:
            continue
        done.add(key)
        n = min(fam.start[s + 1] - i, fam.start[t + 1] - j)
        score, first, last, letters = segment(x, y, weight, i, j, n)
        if score < floor or letters < DISTINCT:
            continue
        a, b = (i + first, i + last), (j + first, j + last)
        same = fam.meta[s][0] == fam.meta[t][0]
        if same:
            wa = (fam.word[a[0]], fam.word[a[1]])
            wb = (fam.word[b[0]], fam.word[b[1]])
            if wa[0] <= wb[1] and wb[0] <= wa[1]:
                continue
        found.append((round(score, 3), same, s, t, a, b))
    found.sort(key=lambda r: (-r[0], r[2], r[3], r[4]))
    return found, dict(seed_pairs=pairs, diagonals=len(done), slots=len(x), streams=len(fam.meta))


def groups():
    with (HERE.parent / "text-families/components.csv").open(encoding="utf8", newline="") as f:
        return {r["pin"]: r["main"] for r in csv.DictReader(f)}


def prepare(collection):
    out = []
    for pin, parts in load(collection):
        flat, lists = slots(parts)
        out.append((pin, flat, lists))
    return out


def describe(fam, texts, row, control=False):
    score, same, s, t, a, b = row
    out = dict(family=fam.name, score=score, within=same)
    for side, st, span in (("a", s, a), ("b", t, b)):
        text_no, label = fam.meta[st]
        pin, flat, _ = texts[text_no]
        ks = [fam.word[p] for p in range(span[0], span[1] + 1)]
        out[side] = dict(id=pin, stream=label,
                         places=[[flat[k][0] + 1, flat[k][1] + 1] for k in ks],
                         words=[text(flat[k][2]) for k in ks])
    x, y = fam.role(control)
    out["letters"] = "".join(
        ABJAD[x[a[0] + k]] if x[a[0] + k] == x[b[0] + k] != 28 else "·" for k in range(a[1] - a[0] + 1))
    out["different"] = sum(x[a[0] + k] == x[b[0] + k] != 28 and y[a[0] + k] != y[b[0] + k]
                           for k in range(a[1] - a[0] + 1))
    return out


if __name__ == "__main__":
    mode, collection, name = sys.argv[1:4]
    texts = prepare(collection)
    fam = Family(texts, name)
    assert mode in ("control", "test")
    shard = tuple(map(int, sys.argv[5].split("/"))) if len(sys.argv) > 5 else (0, 1)
    found, sizes = scan(fam, mode == "control", 8.0, shard)
    rows = [describe(fam, texts, r, mode == "control") for r in found]
    dest = Path(sys.argv[4]) / (f"{mode}-{name}.json" if shard[1] == 1 else f"{mode}-{name}-{shard[0]}.json")
    dest.write_text(json.dumps(dict(sizes=sizes, rows=rows), ensure_ascii=False) + "\n", encoding="utf8")
    print(mode, name, sizes, "segments", len(rows), "best",
          [max((r["score"] for r in rows if r["within"] == w), default=0) for w in (False, True)], flush=True)
