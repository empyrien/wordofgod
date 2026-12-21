"""Predictions on reciprocal sacrifice and at fixed distances from the sun."""

from collections import Counter, defaultdict
from typing import NamedTuple
from sunset import (
    args,
    flags,
    mode,
    panels,
    position,
    save_zip,
    save,
    signature,
    sites,
    value,
    SUN,
    T,
    EMPTY,
    change,
)
from corners import BH

SHORT, LONG, BASE, OTHER = "فدي", "فديت", "البيان", "التبيان"
KNOWN = {"BH00421", "BH00587"}
ACTIONS = {p + x: (p, x) for x in (SHORT, LONG) for p in ("", "و", "ف")}
IDENTITY = {LONG: OTHER, OTHER: LONG}
NEXT = {x: LONG for x in "نفسي سبيله سبيلك بكلي لك".split()} | {
    x: SHORT for x in ("نفسه", "سبيلي")
}
POSSESS = set("نفسي نفسه سبيلي سبيله سبيلك".split())
ROAD = set("سبيلي سبيله سبيلك".split())
SELF = {"سبيلي": "نفسه", "سبيله": "نفسي", "سبيلك": "نفسي"}
PASSAGES = {
    "remnant": "يا بقية الله قد فديت بكلي لك",
    "reciprocal": "فدي نفسه في سبيلي كما فديت في سبيله",
    "ridvan": "فديت نفسي في سبيله و بعثت لذكره",
}
REALMS = {"كما", "و"}


class Point(NamedTuple):
    test: str
    i: int
    slots: tuple
    cue: str
    guess: str
    orient: str = ""
    tag: str = ""
    target: str = ""
    baseline: str = ""


def background(ps):
    seen = set()
    for w in ps.values():
        if LONG in w:
            s = " " + " ".join(w) + " "
            for name, block in PASSAGES.items():
                if " " + block + " " in s:
                    seen.add(name)
    return " ".join(sorted(seen))


def add_t(a, up):
    if up:
        return a + T if not a.endswith(T) else EMPTY
    return a[:-1] if len(a) > 2 and a.endswith(T) else EMPTY


def amount(x):
    return "" if x is None else str(x)


def costs(w):
    v = [value(t) for t in w]
    return v


def feature(w, v):
    n = len(w)
    roads = []
    for i, x in enumerate(w):
        a = v[i]
        if i >= 17 and i + 17 < n:
            b = v[i + 1]
            c = None if a is None or b is None else a + b
            if a == 400 or c == 494:
                cat = "sun" if x == SUN else ("other400" if a == 400 else "sum494")
                y = w[i + 1]
                lower = change(y, T, -1) != EMPTY
                named = LONG if x == SUN and y == BASE else EMPTY
                right = change(y) if a == 400 else EMPTY
                yield Point(
                    cat,
                    i,
                    (i - 17, i + 17),
                    x + " " + y,
                    named + " " + right,
                    "-" if lower else "+",
                    "also494" if c == 494 else "",
                    amount(c),
                )
        if a == 494 and i + 34 < n:
            yield Point(
                "interval",
                i,
                (i + 34,),
                x,
                IDENTITY.get(x, EMPTY),
                "",
                "specific" if x in IDENTITY else "other",
                "494",
            )
        if x in ACTIONS:
            pre, _ = ACTIONS[x]
            for t, cues in [("cue", NEXT), ("possessive", POSSESS)]:
                for j in range(i + 1, min(i + 9, n)):
                    if w[j] in cues:
                        guess = NEXT[w[j]]
                        yield Point(
                            t,
                            j,
                            (i,),
                            w[j],
                            pre + guess,
                            "+" if guess == LONG else "-",
                            pre,
                            amount(value(pre + guess)),
                            "forms",
                        )
                        break
        if i and x in {"نفسه", "نفسي", "بكلي"}:
            guess = NEXT[x]
            sign = "+" if guess == LONG else "-"
            yield Point(
                "self",
                i,
                (i - 1,),
                x,
                guess,
                sign,
                "",
                amount(value(guess)),
                "before:" + x,
            )
            if (
                i + 2 < n
                and w[i + 1] == "في"
                and (x, w[i + 2]) in {("نفسه", "سبيلي"), ("نفسي", "سبيله")}
            ):
                yield Point(
                    "narrow",
                    i,
                    (i - 1,),
                    " ".join(w[i : i + 3]),
                    guess,
                    sign,
                    "",
                    amount(value(guess)),
                    "before:" + x,
                )
        if i >= 2 and x in ROAD and w[i - 1] == "في":
            guess = NEXT[x]
            yield Point(
                "path",
                i,
                (i - 2,),
                "في " + x,
                guess,
                "+" if guess == LONG else "-",
                "",
                amount(value(guess)),
                "before:في " + x,
            )
            s = i - 3 if w[i - 2] in {"نفسه", "نفسي"} else i - 2
            if s >= 0:
                for j, t in reversed(roads):
                    if i - j > 20:
                        break
                    if (
                        s > j
                        and "كما" in w[j + 1 : s]
                        and ((x == "سبيلي") != (w[j] == "سبيلي"))
                    ):
                        two = NEXT[w[j]], guess
                        yield Point(
                            "two",
                            j,
                            (t, s),
                            w[j] + " " + x,
                            " ".join(two),
                            "+" if guess == LONG else "-",
                            "third" if "سبيله" in (w[j], x) else "second",
                            " ".join(amount(value(p)) for p in two),
                        )
                roads.append((i, s))
        if x in REALMS and 2 <= i < n - 2 and len(w[i - 2]) >= 2:
            left, right = w[i - 1], w[i + 2]
            if (
                len(left) < 3
                or left[:-1] != right[:-1]
                or {left[-1], right[-1]} != {"ي", "ه"}
            ):
                continue
            up = left[-1] == "ه"
            start = w[i - 2]
            price = v[i - 2]
            want = price + (400 if up else -400) if price is not None else None
            yield Point(
                "as" if x == "كما" else "and",
                i,
                (i + 1,),
                start + " " + left + " " + right,
                add_t(start, up),
                "+" if up else "-",
                "",
                amount(want),
                "after:" + x,
            )


def record(g, k, ps, lang):
    label = "BH" if g in BH else g
    known = background(ps)
    if k in KNOWN:
        known = ("seen " + known).strip()
    for no, (n, w) in enumerate(ps.items(), 1):
        if not w:
            continue
        for a in feature(w, costs(w)):
            sig = signature(
                " | ".join(
                    " ".join(
                        "_" if z in a.slots else w[z]
                        for z in range(max(0, j - 5), min(len(w), j + 6))
                    )
                    for j in a.slots
                )
            )
            yield dict(
                panel=label,
                group=g,
                id=k,
                lang=lang,
                no=no,
                test=a.test,
                start=position(n, a.i),
                at=" ".join(position(n, j) for j in a.slots),
                cue=a.cue,
                guess=a.guess,
                sign=a.orient,
                kind=a.tag,
                want=a.target,
                ordinary=a.baseline,
                known=known,
                mask=sig,
                earlier="",
                para="",
                work="",
                library="",
                strict=0,
                five="",
            )


def train(w):
    for i, x in enumerate(w):
        if x in (SHORT, LONG):
            yield "forms", x
        if i and x in {"نفسه", "نفسي", "بكلي"}:
            yield "before:" + x, w[i - 1]
        if i >= 2 and x in ROAD and w[i - 1] == "في":
            yield "before:في " + x, w[i - 2]
        if x in REALMS and i + 1 < len(w):
            yield "after:" + x, w[i + 1]


def collect(opts):
    select = {}
    table = []
    targets = defaultdict(set)
    paragraphs = defaultdict(set)
    counts = defaultdict(Counter)
    training = defaultdict(Counter)
    parts = defaultdict(Counter)
    for g, k, ps, lang in panels(opts):
        rows = list(record(g, k, ps, lang))
        label = "BH" if g in BH else g
        counts[label]["works"] += 1
        counts[label]["words"] += sum(map(len, ps.values()))
        if label == "BB":
            for w in ps.values():
                for name, x in train(w):
                    training[name][x] += 1
                    parts[k, name][x] += 1
        if not rows:
            continue
        table.extend(rows)
        if label == "BH":
            select[k] = ps
            for _, n, _, _, a, i, j in sites(ps):
                targets[k].add(position(n, j))
                paragraphs[k].add(str(n))
                if a.test == "sun" and a.length == 19 and a.j == j:
                    targets[k].update(position(n, d) for d in range(j - 4, j))
    flags(table, select, opts.volumes)
    cache = {}
    for r in table:
        k = r["id"]
        del r["five"]
        label = r["ordinary"]
        code = k if r["panel"] == "BB" else "", label
        if label:
            if code not in cache:
                d = training[label]
                if code in parts:
                    d = d - parts[code]
                cache[code] = mode(d)
            ctr = cache[code]
            r["ordinary"] = r["kind"] + ctr if label == "forms" else ctr
        if r["panel"] == "BH":
            if targets[k].intersection(r["at"].split()):
                r["earlier"] = (r["earlier"] + " sunset").strip()
            if r["at"].split(".")[0] in paragraphs[k]:
                r["para"] = 1
            if r["para"] or r["known"]:
                r["strict"] = 0
    return table, {"panels": counts, "forms": training["forms"]}


def checks():
    assert value(SHORT) == value(BASE) == 94
    assert value(LONG) == value(OTHER) == value(SUN) + 94 == 494
    assert (value("فدا"), value(LONG) - value("فدا")) == (85, 409)
    w = PASSAGES["reciprocal"].split()

    def f(w):
        return list(feature(w, costs(w)))

    assert next(a.slots for a in f(w) if a.test == "two") == (0, 5)
    assert next(a.guess for a in f(w) if a.test == "two") == "فدي فديت"
    w = "فديت نفسي في سبيله كما فدي نفسه في سبيلي".split()
    assert next(a.guess for a in f(w) if a.test == "two") == "فديت فدي"
    assert len([a for a in f(w) if a.test == "narrow"]) == 2
    w = [LONG] + ["ك"] * 16 + [SUN, BASE] + ["ص"] * 15 + [OTHER]
    s = next(a for a in f(w) if a.test == "sun")
    assert s.slots == (0, 34) and s.target == "494" and s.guess == "فديت التبيان"
    assert next(a for a in f(w) if a.test == "interval").slots == (34,)
    assert not any(a.test == "sun" for a in f(w[:-1]))
    for z, r in [
        ("ذكر اسمه كما ذكرت اسمي", "ذكرت"),
        ("ذكرت اسمي كما ذكر اسمه", "ذكر"),
        ("ذكرت اسمه كما ذكر اسمي", EMPTY),
    ]:
        a = next(q for q in f(z.split()) if q.test == "as")
        assert a.guess == r
    x = next(a for a in f("وفديت في سبيله".split()) if a.test == "cue")
    assert x.guess == "وفديت"
    assert not list(f("نفسه في سبيلي كما فديت في سبيله".split()))[0].test == "two"


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    checks()
    opts = args()
    rows, src = collect(opts)
    save_zip(opts.out / "mirror-guesses.csv.gz", rows)
    save(opts.out / "mirror-sources.json", src)
    print(len(rows), "positions")
    print(Counter(r["test"] for r in rows if r["panel"] == "BH" and not r["known"]))
