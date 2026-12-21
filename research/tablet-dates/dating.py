"""Score, interval and the question “before 1291?” for any tablet, always without its own month, family and volumes."""
import csv, math, sys
from array import array
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

sys.dont_write_bytecode = True
import common as C, words as W, model as M  # noqa: E402

RIDGE, GRAMS, LEAST = .1, "12", 3
NEAR, LENGTH, CAP, LOW, HIGH = 400, .5, 8, .1, .9
GATE, SHORTEST, WIDEST, NARROW = .3, 70, 8, 6


def split():
    with open(C.HERE / "split.csv", encoding="utf-8") as f:
        return {r["pin"]: r for r in csv.DictReader(f)}


class Texts:
    def __init__(self, rows, prepare=W.words):
        self.rows, self.prepare, self.memo = rows, prepare, {}
    def __getitem__(self, pin):
        if pin not in self.memo: self.memo[pin] = self.prepare(self.rows[pin]["raw"].decode("utf-8-sig"))
        return self.memo[pin]


def quantile(pairs, q):
    total, c = sum(w for _, w in pairs), 0
    for a, w in pairs:
        c += w
        if c >= q * total: return a
    return pairs[-1][0]


class Fit:
    """A ridge fit on training tablets. target maps a pin to a number, block to the label of what must be held out with it."""
    def __init__(self, rows, texts, train, target, block, volumes=("codices", "prints"), bag=None, ridge=RIDGE, hold=True):
        self.rows, self.texts, self.train, self.volumes, self.hold = rows, texts, list(train), volumes, hold
        self.y = [target(p) for p in self.train]; self.block = [block(p) for p in self.train]
        self.bag = bag or (lambda p: W.grams(texts[p], GRAMS))
        bags = [self.bag(p) for p in self.train]
        self.vocabulary = M.Words(bags, LEAST); self.x = self.vocabulary.rows(bags); self.n = len(self.train)
        self.k = M.gram(self.x, self.x, len(self.vocabulary.index))
        self.ridge = M.Ridge(self.k, self.y, self.block, ridge, 0)
        self.by = defaultdict(set)
        for i, p in enumerate(self.train):
            self.by["family", rows[p]["family"]].add(i); self.by["block", self.block[i]].add(i); self.by["pin", p].add(i)
            if rows[p]["m"]: self.by["month", rows[p]["y"], rows[p]["m"]].add(i)
            for key in volumes:
                for v in rows[p][key]: self.by[key, v].add(i)

    def leave(self, p, block=None):
        r = self.rows[p]
        if not self.hold: return self.by.get(("pin", p), set())
        keys = [("pin", p), ("family", r["family"]), ("month", r["y"], r["m"]), ("block", block)] + [(k, v) for k in self.volumes for v in r[k]]
        return set().union(*(self.by.get(k, ()) for k in keys))

    def score(self, pins):
        """{pin: (score, share of variance explained, rows left out)}"""
        out, at = {}, {p: i for i, p in enumerate(self.train)}
        new = [p for p in pins if p not in at]
        k = M.gram(self.vocabulary.rows([self.bag(p) for p in new]), self.x, len(self.vocabulary.index)) if new else None
        for j, p in enumerate(new):
            s = self.leave(p); out[p] = (*self.ridge.predict(k[j * self.n:(j + 1) * self.n], s), s)
        for p in pins:
            if p in at:
                i = at[p]; s = self.leave(p, self.block[i]); out[p] = (*self.ridge.predict(self.k[i * self.n:(i + 1) * self.n], s), s)
        return out


class Dater(Fit):
    def calibrate(self):
        s = self.score(self.train)
        self.s = [s[p][0] for p in self.train]; self.known = sorted(s[p][1] for p in self.train)
        self.len = [math.log(len(self.texts[p]) + 1) for p in self.train]
        self.familiar = self.known[int(.05 * self.n)]
        return self

    def interval(self, score, length, leave):
        l = math.log(length + 1)
        near = sorted((abs(self.s[j] - score) + LENGTH * abs(self.len[j] - l), j) for j in range(self.n) if j not in leave)[:NEAR]
        size = Counter(self.block[j] for _, j in near)
        pairs = sorted((self.y[j], min(1, CAP / size[self.block[j]])) for _, j in near)
        lo, hi = quantile(pairs, LOW), quantile(pairs, HIGH)
        return min(max(score, lo), hi), lo, hi

    def date(self, pins):
        out = {}
        for p, (s, v, leave) in self.score(pins).items():
            e, lo, hi = self.interval(s, len(self.texts[p]), leave)
            out[p] = dict(score=s, known=v, estimate=e, low=lo, high=hi, words=len(self.texts[p]), left_out=len(leave))
        return out


def early_group(rows, dated):
    """Records that the catalogue puts in 1290 or before, without a plain or queried date, in halves by family."""
    taken = {rows[p]["family"] for p in dated}
    out = {}
    for p, r in rows.items():
        if r["family"] in taken: continue
        name = "1290 or earlier" if r["kind"] == "earlier" else None
        if r["kind"] in ("none", "other"):
            name = "Baghdad" if r["period"] == "E" else "Adrianople" if r["period"] == "F" else "early 'Akká" if r["label"] == "G-'Akka1" else None
        if name:
            out[p] = (name, "dev" if int(sha256(("tablet-dates-gate:" + r["family"]).encode()).hexdigest(), 16) % 2 else "test")
    return out


def gate(rows, texts, early, later, sp):
    """The fit for “1291 or later” (+1) against “1290 or earlier” (−1)."""
    e = set(early)
    return Fit(rows, texts, list(early) + list(later), lambda p: -1.0 if p in e else 1.0,
               lambda p: ("family", rows[p]["family"]) if p in e else ("block", sp[p]["block"]))


def verdict(d, g, familiar):
    """The first rule for publishing a date from wording that a tablet fails, or ''."""
    if d["words"] < SHORTEST: return "fewer than 70 words"
    if g < -GATE: return "reads as 1290 or earlier"
    if g <= GATE: return "undecided whether before 1291"
    if d["known"] < familiar: return "wording too unfamiliar"
    if d["high"] - d["low"] > WIDEST: return "interval wider than 8 years"
    return ""
