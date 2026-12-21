"""The first word of a request. All responding words are hidden at prediction time."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
import sys

HOME = Path(__file__).resolve().parent
SPEC = HOME.parent / "specificity"
sys.path.insert(0, str(SPEC))
import joined as j  # noqa: E402
from measure import STEMS  # noqa: E402

DIRECT = "direct"
INDIRECT = "indirect"
BARE = "bare"
LET = {DIRECT: "ت", INDIRECT: "ي", BARE: ""}
OPP = {DIRECT: INDIRECT, INDIRECT: DIRECT}
SUB = {DIRECT: BARE, INDIRECT: BARE, BARE: DIRECT}
ASK = {p + w for p in ["", "ف", "و"] for w in ["اسئل", "اسال", "نسئل", "نسال"]}
THEE = {w + "ك" for w in ASK}
CUE = {"ان", "بان"}
UNAVAILABLE = "—"
EXCLUDE = j.EXCLUDE | set((HOME / "reports.txt").read_text().split())


def args():
    p = ArgumentParser()
    for key in ("base", "update", "volumes"):
        p.add_argument(key, type=Path)
    p.add_argument("--out", type=Path, default=HOME)
    return p.parse_args()


def eligible(group, k):
    return group == "unlisted" and k not in EXCLUDE


def frames(w, raw=None):
    # There is exactly one nearest eligible request per position.
    requests = {}
    for i, a in enumerate(w):
        if a in THEE:
            kind = DIRECT
        elif a in ASK and w[i + 1 : i + 2] == ["الله"]:
            kind = INDIRECT
        else:
            continue
        for z in range(i + 1, min(len(w) - 1, i + 41)):
            if w[z] in CUE:
                if raw is not None:
                    raw[kind] += 1
                requests[z + 1] = (kind, i)
                break
    for x in range(1, len(w)):
        if x in requests:
            yield x, *requests[x]
        elif w[x - 1] == "الذي":
            yield x, BARE, x - 1


def tails(w, x):
    for width in (2, 1):
        if len(w) > x + width:
            yield tuple(w[x + 1 : x + width + 1])


def phrase(w, x, width):
    return " ".join(w[x : x + width])


def span(w, x, size):
    return j.signature(
        " ".join(w[max(x - 5, 0) : x] + ["_"] + w[x + size : x + size + 5])
    )


def bump(c, key, word):
    c[key][word] += 1


class School:
    def __init__(self):
        self.chain = defaultdict(Counter)
        self.bases = defaultdict(Counter)
        self.other = defaultdict(Counter)
        self.full = defaultdict(Counter)
        self.raw = Counter()
        self.initial = defaultdict(Counter)
        self.eg = {}

    def learn(self, k, n, w):
        for x, kind, i in frames(w, self.raw):
            word = w[x]
            cue = w[x - 1]
            pre = LET[kind]
            if kind != BARE:
                self.initial[kind][word[0]] += 1
                for size in [0, 1, 3]:
                    if x + size > len(w):
                        continue
                    target = word[0] if size == 0 else phrase(w, x, size)
                    for a, c in [(kind, cue), (kind, "*"), ("*", cue)]:
                        bump(self.chain, (size, a, c), target)
            for tail in tails(w, x):
                key = kind, tail
                bump(self.full, key, word)
                if not word.startswith(pre) or len(word) <= len(pre):
                    continue
                base = word[len(pre) :]
                if kind != BARE:
                    bump(self.other, key, base)
                if base in STEMS:
                    bump(self.bases, key, base)
                self.eg.setdefault((kind, tail, base), k + "." + j.position(n, x))

    def response(self, size, kind, cue):
        return j.mode(self.chain[size, kind, cue] or self.chain[size, kind, "*"])


def school(g):
    if g == "BB":
        return "BB"
    if g in j.TRAIN:
        return "BH"
    return None


def train(opt):
    models = {"BB": School(), "BH": School()}
    sizes = Counter()
    for g, k, ps, _ in j.records(opt):
        source = school(g)
        if eligible(g, k):
            sizes["testing"] += 1
        if not source:
            continue
        sizes[source] += 1
        for n, w in ps.items():
            models[source].learn(k, n, w)
    # Obtain a generic BH word for the secondary control on the same continuations.
    tails0 = {
        tail for m in models.values() for d in (m.bases, m.other) for (_, tail) in d
    }
    first = {tail[0] for tail in tails0}
    generic = defaultdict(Counter)
    for g, k, ps, _ in j.records(opt):
        if school(g) != "BH":
            continue
        for w in ps.values():
            for i in range(len(w) - 1):
                if w[i + 1] not in first:
                    continue
                for tail in tails(w, i):
                    if tail in tails0:
                        bump(generic, tail, w[i])
    return models, generic, sizes


def predictions(w, x, kind, models, generic):
    bb, bh = models["BB"], models["BH"]
    cue = w[x - 1]
    if kind != BARE:
        for size, name in ((0, "initial"), (1, "word"), (3, "three")):
            if x + size > len(w):
                continue
            bb0 = j.mode(bb.chain.get((size, "*", cue)))
            bh0 = j.mode(bh.chain.get((size, "*", cue)))
            yield dict(
                test=name,
                source="BB",
                size=max(1, size),
                width=0,
                tail="",
                guess=LET[kind] if size == 0 else bb.response(size, kind, cue),
                donor="",
                example="",
                change="",
                base="",
                front="ت" if size == 0 else "",
                other="ي" if size == 0 else "",
                ordinary=bh.response(size, kind, cue),
                bb_particle=bb0,
                bh_particle=bh0,
                backoff="request",
                support="",
                options="",
            )
    for tail in tails(w, x):
        keyed = bh.full.get((kind, tail))
        ordinary = j.mode(keyed or generic.get(tail))
        label = "matched" if keyed else ("any" if tail in generic else "absent")
        for source, model in models.items():
            for test, queries, rows in (
                ("step", SUB, model.bases),
                ("change", OPP, model.other),
            ):
                if kind not in queries:
                    continue
                origin = queries[kind]
                d = rows.get((origin, tail))
                if not d:
                    continue
                base = j.mode(d)
                donor = LET[origin] + base
                word = LET[kind] + base
                delta = (j.value(LET[kind]) or 0) - (j.value(LET[origin]) or 0)
                if j.value(donor) is not None:
                    assert j.value(word) - j.value(donor) == delta
                yield dict(
                    test=test,
                    source=source,
                    size=1,
                    width=len(tail),
                    tail=" ".join(tail),
                    guess=word,
                    donor=donor,
                    example=model.eg[origin, tail, base],
                    change=delta,
                    base=base,
                    front="ت" + base,
                    other="ي" + base,
                    ordinary=ordinary,
                    bb_particle="",
                    bh_particle="",
                    backoff=label,
                    support=d[base],
                    options=len(d),
                )


def exposure(points, selected, volumes):
    rows = list(points.values())
    j.exposure(rows, selected, volumes)
    old = defaultdict(set)
    para = set()
    for name in ("joined-guesses", "same-price", "occurrences"):
        for r in j.saved_zip(SPEC / (name + ".csv.gz")):
            if r["panel"] != "BH":
                continue
            old[r["id"], r["at"]].add(name)
            para.add((r["id"], r["at"].split(".")[0]))
    for (k, at), r in points.items():
        added = sorted(old[k, at])
        if added:
            r["earlier"] = (r["earlier"] + " " + " ".join(added)).strip()
            r["unmarked"] = 0
        if (k, at.split(".")[0]) in para:
            r["para"] = 1
            r["strict"] = 0


def mark(q, points):
    rr = [points[q["id"], a] for a in q["at"].split()]
    q["earlier"] = " ".join(sorted({s for r in rr for s in r["earlier"].split()}))
    q["library"] = " ".join(sorted({r["library"] for r in rr}))
    for name in ("para", "work", "lookback", "prior_start"):
        q[name] = max(r[name] for r in rr)
    for name in ("strict", "unmarked"):
        q[name] = min(r[name] for r in rr)


def run(opt):
    models, generic, sizes = train(opt)
    result = []
    points = {}
    selected = {}
    count = Counter()
    for g, k, ps, lang in j.records(opt):
        if not eligible(g, k):
            continue
        for n, w in ps.items():
            for x, kind, i in frames(w):
                count[kind] += 1
                for r in predictions(w, x, kind, models, generic):
                    at = [j.position(n, t) for t in range(x, x + r["size"])]
                    for a in at:
                        points.setdefault(
                            (k, a),
                            dict(
                                panel="BH",
                                group=g,
                                id=k,
                                at=a,
                                earlier="",
                                para=0,
                                work=0,
                                library="",
                                lookback=0,
                                strict=0,
                                five="",
                            ),
                        )
                    selected[k] = ps
                    result.append(
                        dict(
                            id=k,
                            at=" ".join(at),
                            lang=lang,
                            frame=kind,
                            address=w[i],
                            cue=w[x - 1],
                            distance=x - 1 - i,
                            mask=span(w, x, r["size"]),
                            **r,
                        )
                    )
    exposure(points, selected, opt.volumes)
    for r in result:
        mark(r, points)
    sizes["forecast_works"] = len(selected)
    details = {k: dict(raw=m.raw, initial=m.initial) for k, m in models.items()}
    j.save(
        opt.out / "asking-sources.json",
        dict(sizes=sizes, details=details, available=count, excluded=sorted(EXCLUDE)),
    )
    j.save_zip(opt.out / "asking-guesses.csv.gz", result)
    print(sizes, count, details["BB"])
    for source in ("BB", "BH"):
        print(
            source,
            Counter(
                (r["test"], r["width"], r["change"], r["strict"])
                for r in result
                if r["source"] == source
            ),
        )


def checks():
    assert list(frames("نسئل الله ان لا".split())) == [(3, INDIRECT, 0)]
    assert list(frames("اسئلك اسئلك بان يفتح".split())) == [(3, DIRECT, 1)]
    assert list(frames("الذي فتح".split())) == [(1, BARE, 0)]
    assert list(frames("اسئلك ان".split())) == []
    assert list(frames(["اسالك"] + ["ب"] * 40 + ["ان", "ا"])) == []
    for n in [1, 39]:
        assert list(frames(["اسئلك"] + ["ب"] * n + ["ان", "ا"])) == [(n + 2, DIRECT, 0)]


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use assertions")
    checks()
    run(args())
