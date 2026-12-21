"""Three written forms. Save forecasts, hiding the receiving words in all outputs.

The supplied-base and value trials deliberately use information from the answer.
The open tests use neither. They are held in distinct rows.
"""

from pathlib import Path
from collections import Counter, defaultdict
from argparse import ArgumentParser
from between import gates, HEADS
from gates import OPEN, ONE, MANY
from sunset import (
    FOLDER,
    flags,
    mode,
    position,
    sites,
    saved_zip,
    save_zip,
    save,
    value,
    signature,
)
from corpus import corpora
from measure import STEMS

THAT, DONE, ASK = "الذي قد ان".split()
CUES = (THAT, DONE, ASK)
PRE = {DONE: "فيها", ASK: "لنا"}
BOUNTY = "فضلك"
FUTURE = {THAT: (ONE,), **{a: (p, MANY, BOUNTY) for a, p in PRE.items()}}
MISSING = "—"


def form(c, s):
    return {THAT: s, DONE: s + "ت", ASK: "ت" + s}[c]


ROOT = {}
for s in sorted(STEMS):
    for c in CUES:
        ROOT.setdefault(form(c, s), s)


def shape(word, base):
    return next(c for c in CUES if form(c, base) == word)


def locations(w):
    for i, x in enumerate(w[:-1]):
        if x in CUES:
            yield i + 1, x


class Donors:
    """BB only. A first pass selects continuation keys to limit memory use."""

    def __init__(self):
        self.bases = defaultdict(Counter)
        self.codes = defaultdict(Counter)
        self.responses = defaultdict(Counter)
        self.predecessor = defaultdict(Counter)
        self.forms = defaultdict(Counter)
        self.count = Counter()
        self.works = Counter()

    def learn(self, w):
        for i, c in locations(w):
            y = w[i]
            if y in ROOT:
                s = ROOT[y]
                self.forms[c, s][y] += 1
                if y == form(c, s):
                    for n in [1, 2]:
                        end = tuple(w[i + 1 : i + n + 1])
                        if len(end) != n:
                            continue
                        for other in CUES:
                            if c == other:
                                continue
                            self.bases[other, end][s] += 1
                            self.codes[other, end, s][y] += 1
                            self.responses[other, end][y] += 1

    def neighbours(self, w):
        for i in range(1, len(w)):
            if w[i] not in self.starts:
                continue
            for end in ((w[i],), tuple(w[i : i + 2]) if i + 1 < len(w) else ()):
                if end in self.ends:
                    self.predecessor[end][w[i - 1]] += 1

    def finish(self):
        self.ends = {end for _, end in self.bases}
        self.starts = {t[0] for t in self.ends}


def train(base, update):
    spec = Donors()
    for _, k, ps, _ in corpora(base, update):
        if not k.startswith("BB"):
            continue
        spec.works["BB"] += 1
        for w in ps.values():
            spec.learn(w)
    spec.finish()
    # Re-read BB without loading the BH answers into any choice of base.
    for _, k, ps, _ in corpora(base, update):
        if k.startswith("BB"):
            for w in ps.values():
                spec.neighbours(w)
    return spec


def propose(spec, w):
    for j, c in locations(w):
        opening = form(c, OPEN)
        end = tuple(w[j + 1 : j + 4])
        for m in (0, 1):
            if len(end) > m and end[m] in (ONE, MANY):
                context = "adjacent" if m == 0 else "spaced"
                if end[m] == MANY and m == 1 and end[2:] == (BOUNTY,):
                    context = "bounty"
                if end[: len(FUTURE[c])] == FUTURE[c] and m == int(c != THAT):
                    context = "source"
                yield j, ("gate", c, context, m, OPEN, opening, "", end[: m + 2])
        if c in PRE and end[:1] == (PRE[c],):
            yield j, ("prep", c, PRE[c], 0, OPEN, opening, "", end[:1])
        for n in (2, 1):
            tail = end[:n]
            if len(tail) == n and (c, tail) in spec.bases:
                s = mode(spec.bases[c, tail])
                source = mode(spec.codes[c, tail, s])
                yield j, ("transfer", c, "", n, s, form(c, s), source, tail)
        if w[j] == opening and j + len(FUTURE[c]) < len(w):
            yield (
                j + 1,
                ("next", c, "", len(FUTURE[c]), OPEN, " ".join(FUTURE[c]), opening, ()),
            )
        if w[j] in ROOT:
            s = ROOT[w[j]]
            kind = "both" if c != THAT and w[j] != s else "other"
            yield j, ("base", c, kind, 0, s, form(c, s), "", ())
        if c in PRE and value(w[j]) == 888:
            yield j, ("price", c, "888", 0, OPEN, opening, "", ())


def rows(spec, k, group, ps, lang):
    for n, w in ps.items():
        for j, (test, c, kind, gap, s, pred, source, continuation) in propose(spec, w):
            length = len(pred.split())
            masked = " ".join(
                w[max(0, j - 5) : j] + ["_"] + w[j + length : j + length + 5]
            )
            shift = value(pred) - value(source) if test == "transfer" else ""
            benchmark = copy = other = MISSING
            if test == "transfer":
                copy = mode(spec.responses[c, continuation])
                benchmark = mode(spec.predecessor[continuation])
            if test == "base":
                other = mode(spec.forms[c, s])
            yield dict(
                panel="BH",
                id=k,
                group=group,
                lang=lang,
                test=test,
                kind=kind,
                at=" ".join(position(n, u) for u in range(j, j + length)),
                cue=c,
                gap=gap,
                following=" ".join(continuation),
                base=s,
                source=source,
                shift=shift,
                guess=pred,
                copy=copy,
                bb=benchmark,
                given=other,
                mask=signature(masked),
                earlier="",
                para=0,
                work=0,
                library="",
                strict=0,
                lookback=0,
                five="",
            )


def exclusions(folder):
    ex, mirror, gate, cue, para = gates(folder)
    ex |= set((FOLDER / "bounty-seen.txt").read_text().split())
    middle = defaultdict(set)
    for r in saved_zip(folder / "middle-guesses.csv.gz"):
        if r["panel"] != "BH":
            continue
        k = r["id"]
        middle[k].add(r["at"])
        cue[k].add(r["anchor"])
        para[k].add(r["at"].split(".")[0])
    return ex, para, cue, dict(mirror=mirror, gate=gate, middle=middle)


def mark(table, selection, folder, volumes):
    ex, para, cue, ledgers = exclusions(folder)
    sun = defaultdict(set)
    for k, ps in selection.items():
        for _, n, fmt, _, a, _, j in sites(ps):
            sun[k].add(position(n, j))
            para[k].add(str(n))
            if a.test == "sun" and a.length == 19 and fmt == "written":
                sun[k].update(position(n, d) for d in range(j - 4, j))
        for n, w in ps.items():
            for i, x in enumerate(w):
                if x in HEADS:
                    cue[k].update(position(n, d) for d in range(max(0, i - 9), i))
    ledgers["sunset"] = sun
    flags(table, selection, volumes)
    for r in table:
        del r["five"]
        k = r["id"]
        r["known"] = int(k in ex)
        loc = set(r["at"].split())
        for key, db in ledgers.items():
            if loc & db[k]:
                r["earlier"] = (r["earlier"] + " " + key).strip()
        if r["at"].split(".")[0] in para[k]:
            r["para"] = 1
        r["lookback"] = int(bool(loc & cue[k]))
        if r["para"] or r["lookback"] or r["earlier"] or r["known"]:
            r["strict"] = 0
    return ex


def options():
    p = ArgumentParser()
    for key in ("base", "update", "volumes"):
        p.add_argument(key, type=Path)
    p.add_argument("--out", type=Path, default=FOLDER)
    return p.parse_args()


def main(opt):
    spec = train(opt.base, opt.update)
    table = []
    selected = {}
    for group, k, ps, lang in corpora(opt.base, opt.update):
        if group == "BB":
            continue
        spec.works["BH"] += 1
        added = list(rows(spec, k, group, ps, lang))
        if added:
            selected[k] = ps
            table.extend(added)
    ex = mark(table, selected, opt.out, opt.volumes)
    save_zip(opt.out / "bounty-guesses.csv.gz", table)
    save(
        opt.out / "bounty-sources.json",
        dict(
            excluded=sorted(ex),
            stems=sorted(STEMS),
            sizes=spec.works,
            forms={c: {s: spec.forms[c, s] for s in sorted(STEMS)} for c in CUES},
            keys=len(spec.bases),
            distinct=len(ROOT),
        ),
    )
    print(len(table), "forecasts")
    for t in ("gate", "prep", "transfer", "next", "base", "price"):
        print(
            t,
            Counter(
                (r["gap"], r["strict"])
                for r in table
                if r["test"] == t and not r["known"]
            ),
        )


def checks():
    assert len(STEMS) == 55
    assert [value(form(x, OPEN)) for x in CUES] == [488, 888, 888]
    d = Donors()
    d.learn("قد فتحت فيها ابواب فضلك".split())
    d.learn("الذي فتح باب".split())
    d.finish()
    for y in ("يغفر", "فتحت", "تفتح", "فتح", "زيد"):
        g = list(propose(d, ["ان", y, "فيها", "ابواب", "فضلك"]))
        assert any(
            r[0] == "transfer" and r[3] == 2 and r[5] == "تفتح" and r[6] == "فتحت"
            for _, r in g
        )
        assert any(r[0] == "gate" and r[2] == "bounty" for _, r in g)
    assert any(r[0] == "next" for _, r in propose(d, "ان تفتح لها خزائن رحمتك".split()))


if __name__ == "__main__":
    checks()
    main(options())
