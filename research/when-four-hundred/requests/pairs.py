"""Test whether a later suffix identifies the whole earlier word. Write guesses first."""

from collections import Counter, defaultdict
from ask import (
    j,
    args,
    HOME,
    DIRECT,
    INDIRECT,
    BARE,
    eligible,
    school,
    frames,
    exposure,
    mark,
    span,
)

LATER = set((HOME / "later.txt").read_text().split())
KNOWN = {"BH02254", "BH02453", "BH10075", "BH11065"}
FLIP = {"ك": "ه", "ه": "ك"}
SPECIAL = {
    "علي نفس": ("كتب", "BB00002.1448", "BB00002.1498"),
    "كل شييء بقدرت": ("خلق", "BB00003.602", "BB00003.552"),
    "كل شيء بقدرت": ("خلق", "BB00003.602", "BB00003.552"),
    "كل خلق": ("بشر", "BB00003.2977", "BB00003.2968"),
    "في سبيل": ("حزن", "BB00003.1295", "BB00086.10"),
}
SOURCES = ("BB", "BH", "LOO")
KEY = {DIRECT: "تفتح", INDIRECT: "يفتح", BARE: "فتح"}


def trial(g, k):
    return eligible(g, k) and k not in LATER


def slots(w):
    for y in range(3, len(w)):
        if len(w[y]) < 4 or w[y][-1] not in FLIP:
            continue
        for d in (3, 2):
            x = y - d
            if x >= 1:
                yield x, d, " ".join(w[x + 1 : y + 1])[:-1], w[y][-1], w[x - 1]


def base(word, side):
    if side == "ه" and len(word) == 3:
        return word
    if side == "ك" and len(word) == 4 and word.endswith("ت"):
        return word[:-1]


def form(b, side):
    return b + ("ت" if side == "ك" else "")


def targets(opt):
    """Selected on visible continuations alone, keeping both possible distances."""
    donors = set()
    want = set()
    sizes = Counter()
    for g, k, ps, _ in j.records(opt):
        tag = "LOO" if trial(g, k) else school(g)
        if tag is None:
            continue
        sizes[tag] += 1
        for w in ps.values():
            for x, _, tail, side, left in slots(w):
                if tag == "LOO":
                    want.add((tail, side))
                if base(w[x], side):
                    donors.add((tail, FLIP[side]))
    # The extra spelling in the four individual frames is diagnostic only.
    match = want.intersection(donors | {(s, k) for s in SPECIAL for k in FLIP})
    return match, sizes


def train(opt, match):
    """The held-out ID never participates in its own source or fallback."""
    data = defaultdict(list)
    fallback = defaultdict(Counter)
    starts = {tail.split()[0] for tail, side in match}
    used = {(t, FLIP[s]) for t, s in match} | match
    for g, k, ps, _ in j.records(opt):
        tag = "LOO" if trial(g, k) else school(g)
        if tag is None:
            continue
        for n, w in ps.items():
            for x, _, tail, side, left in slots(w):
                if (tail, side) not in used:
                    continue
                data[tag, tail, side].append((k, left, w[x], j.position(n, x)))
            if tag == "BH":
                for x in range(len(w) - 1):
                    right = w[x + 1]
                    if right in starts:
                        fallback[None, right][w[x]] += 1
                        if x:
                            fallback[w[x - 1], right][w[x]] += 1
    return data, {k: j.mode(v) for k, v in fallback.items()}


def control(data, fallback, tail, side, left):
    counts = Counter()
    same = Counter()
    for _, prev, y, _ in data.get(("BH", tail, side), ()):
        counts[y] += 1
        if prev == left:
            same[y] += 1
    if same:
        return j.mode(same), "both"
    if counts:
        return j.mode(counts), "right"
    right = tail.split()[0]
    for c, label in ((left, "one"), (None, "next")):
        if (c, right) in fallback:
            return fallback[c, right], label
    return "—", "absent"


def proposals(k, tail, side, left, data, fallback):
    opp = FLIP[side]
    ordinary, backoff = control(data, fallback, tail, side, left)
    for source in SOURCES:
        pool = data.get((source, tail, opp), ())
        counts = {d: Counter() for d in ("same", "any")}
        keys = {d: Counter() for d in ("same", "any")}
        examples = {}
        for record, prev, word, pos in pool:
            if k == record:
                continue
            b = base(word, opp)
            for d in ("any", "same") if prev == left else ("any",):
                counts[d][word] += 1
                if b:
                    keys[d][b] += 1
                    examples.setdefault((d, b), record + "." + pos)
        for d in ("same", "any"):
            opposite = j.mode(counts[d])
            if d == "same" and left == "قد" and source == "BB" and tail in SPECIAL:
                b, sh, lo = SPECIAL[tail]
                yield dict(
                    test="specific",
                    source="BB",
                    example=sh if opp == "ه" else lo,
                    opposite=opposite,
                    options=1,
                    support="",
                    ordinary=ordinary,
                    backoff=backoff,
                    short=b,
                )
            if not keys[d]:
                continue
            b = j.mode(keys[d])
            r = dict(
                source=source,
                example=examples[d, b],
                opposite=opposite,
                options=len(keys[d]),
                support=keys[d][b],
                ordinary=ordinary,
                backoff=backoff,
                short=b,
            )
            if d == "same" and left == "قد":
                yield dict(test="qad", **r)
            yield dict(test=d, **r)


def key_positions(w):
    labels = {x: kind for x, kind, _ in frames(w)}
    for x in range(len(w) - 4):
        if w[x + 1] != "بمفتاح":
            continue
        kind = labels.get(x, "")
        if kind:
            # Mask the verb and all three closing words, including the name.
            yield x, "context", kind, KEY[kind], "اسمك" if kind == DIRECT else "اسمه"
        if w[x + 2] in ("اسمك", "اسمه"):
            guess = (
                "تفتح"
                if w[x + 2] == "اسمك"
                else ("يفتح" if kind == INDIRECT else "فتح")
            )
            yield x, "suffix", kind, guess, w[x + 2]


def key_trials(g, k, n, w):
    for x, test, kind, word, name in key_positions(w):
        category = "known" if k in KNOWN else ("test" if trial(g, k) else "previous")
        yield dict(
            id=k,
            at=j.position(n, x),
            group=g,
            category=category,
            test=test,
            frame=kind,
            mask=span(w, x, 5),
            guess=word,
            name=name,
            end="الاعظم ابواب",
        )


def flag(points, selected, opt):
    exposure(points, selected, opt.volumes)
    starts = set()
    paras = set()
    for q in j.saved_zip(opt.out / "asking-guesses.csv.gz"):
        for a in q["at"].split():
            starts.add((q["id"], a))
            paras.add((q["id"], a.split(".")[0]))
    for (k, at), p in points.items():
        if (k, at) in starts:
            p["earlier"] = (p["earlier"] + " asking").strip()
            p["unmarked"] = 0
        if (k, at.split(".")[0]) in paras:
            p["strict"] = 0
            p["para"] = 1


def add(points, selected, g, k, ps, at):
    points.setdefault(
        (k, at),
        dict(
            panel="BH",
            group=g,
            id=k,
            at=at,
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


def key_span(q):
    n, t = map(int, q["at"].split("."))
    return " ".join(
        j.position(n, t - 1 + d)
        for d in ([0, 2, 3, 4] if q["test"] == "context" else [0, 3, 4])
    )


def run(opt):
    match, sizes = targets(opt)
    print(sizes, len(match), flush=True)
    data, fallback = train(opt, match)
    points = {}
    selected = {}
    pairs = []
    keys = []
    for g, k, ps, lang in j.records(opt):
        if g == "BB":
            continue
        for n, w in ps.items():
            if "بمفتاح" in w:
                for q in key_trials(g, k, n, w):
                    if q["category"] == "test":
                        for a in key_span(q).split():
                            add(points, selected, g, k, ps, a)
                    keys.append(q)
            if not trial(g, k):
                continue
            for x, d, tail, side, left in sorted(slots(w), key=lambda p: (p[0], -p[1])):
                if (tail, side) not in match:
                    continue
                for q in proposals(k, tail, side, left, data, fallback):
                    b = q["short"]
                    guess = form(b, side)
                    donor = form(b, FLIP[side])
                    delta = 400 if side == "ك" else -400
                    if j.value(b) is not None:
                        assert j.value(guess) - j.value(donor) == delta
                    at = j.position(n, x)
                    add(points, selected, g, k, ps, at)
                    pairs.append(
                        dict(
                            id=k,
                            at=at,
                            lang=lang,
                            mask=span(w, x, 1),
                            left=left,
                            tail=tail + side,
                            side=side,
                            width=d,
                            change=delta,
                            donor=donor,
                            guess=guess,
                            front="ت" + b,
                            long=b + "ت",
                            **q,
                        )
                    )
    flag(points, selected, opt)
    for r in pairs:
        mark(r, points)
    for q in keys:
        if q["category"] == "test":
            pos = dict(id=q["id"], at=key_span(q))
            mark(pos, points)
            q.update({name: pos[name] for name in ("earlier", "unmarked", "strict")})
        else:
            q.update(earlier="known", unmarked=0, strict=0)
    j.save_zip(opt.out / "pair-guesses.csv.gz", pairs)
    j.save_zip(opt.out / "key-guesses.csv.gz", keys)
    j.save(
        opt.out / "pair-sources.json",
        dict(
            sizes=sizes,
            shared_endings=len(match),
            later=sorted(LATER),
            sites=len(points),
            records=len(selected),
        ),
    )
    print(Counter((p["test"], p["source"], p["change"]) for p in pairs))
    print(Counter((p["test"], p["category"]) for p in keys))


def checks():
    assert list(slots("قد كتب علي نفسه".split())) == [(1, 2, "علي نفس", "ه", "قد")]
    assert list(slots("قد كتبت علي نفسك".split())) == [(1, 2, "علي نفس", "ك", "قد")]
    assert not list(slots("قد كتبت منه".split()))
    assert list(key_positions("الذي س بمفتاح اسمه ثالث رابع".split())) == [
        (1, "context", "bare", "فتح", "اسمه"),
        (1, "suffix", "bare", "فتح", "اسمه"),
    ]
    seed = {("LOO", "علي نفس", "ه"): [("BH1", "قد", "كتب", "1.2")]}
    assert not [
        r
        for r in proposals("BH1", "علي نفس", "ك", "قد", seed, {})
        if r["source"] == "LOO"
    ]
    assert any(
        r["test"] == "qad" and r["short"] == "كتب"
        for r in proposals("BH2", "علي نفس", "ك", "قد", seed, {})
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    checks()
    run(args())
