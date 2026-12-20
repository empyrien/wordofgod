"""Open the specified endpoints, compare lengths and enumerate conditional matches."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import permutations
import json
from math import comb, factorial, perm

from sunset import (
    BOTH,
    Controls,
    EMPTY,
    SCENE,
    SUN,
    args,
    art,
    checks,
    complete,
    document,
    forecast,
    panels,
    position,
    save,
    saved_zip,
    save_zip,
    seal,
    shape,
    signature,
    sites,
    tag,
    value,
)


def convolution(a, b):
    result = [0] * (len(a) + len(b) - 1)
    for i, u in enumerate(a):
        for j, v in enumerate(b):
            result[i + j] += u * v
    return result


def matching(gold, pred):
    """Distribution of #exact words among uniformly permuted labels.

    The bipartite board is a disjoint union of complete rectangles, one
    per spelling. Count placements of l disjoint correct edges, multiply
    by remaining permutations, then invert the binomial transform.
    """
    n = len(gold)
    assert n == len(pred)
    rows, cols = Counter(gold), Counter(pred)
    many = [1]
    for k in sorted(rows.keys() & cols.keys()):
        a, b = rows[k], cols[k]
        many = convolution(
            many, [comb(a, j) * perm(b, j) for j in range(min(a, b) + 1)]
        )
    d = len(many) - 1
    if d == 0:
        return [Fraction(1)]
    # Factor all denominators through n falling d.
    denom = perm(n, d)
    num = [total * perm(n - j, d - j) for j, total in enumerate(many)]
    result = []
    for j in range(d + 1):
        result.append(
            Fraction(
                sum((-1) ** (k - j) * comb(k, j) * num[k] for k in range(j, d + 1)),
                denom,
            )
        )
    assert sum(result) == 1 and min(result) >= 0
    assert sum(j * x for j, x in enumerate(result)) == Fraction(
        sum(rows[t] * cols[t] for t in rows), n
    )
    return result


def answer(rows, how):
    buckets = defaultdict(list)
    for r in rows:
        label = (art(r["x"]), r["x"][-2:]) if r["test"] == "sun" else r["right"]
        buckets[label].append(r)
    law = [Fraction(1)]
    live = 0
    live_n = 0
    for b in buckets.values():
        d = matching([r["actual"] for r in b], [r[how] for r in b])
        if sum(j > 0 for j in d) > 1:
            live += 1
            live_n += len(b)
        law = convolution(law, d)
    obs = sum(r[how] == r["actual"] for r in rows)
    mean = sum(j * v for j, v in enumerate(law))
    tail = sum(law[obs:])
    assert law[obs] > 0
    return dict(
        n=len(rows),
        buckets=len(buckets),
        variable=live,
        exchangeable_in_variable=live_n,
        observed=obs,
        expected=str(mean),
        possible=[j for j, v in enumerate(law) if v],
        tail=str(tail),
        tail_decimal=float(tail),
    )


def checks2():
    for u, v in [
        ("abcdef", "zdefbb"),
        ("aabbcd", "caabdc"),
        ("aaa", "aaa"),
        ("abbac", "cabda"),
        ("ab", "ff"),
        ("a", "f"),
    ]:
        c = Counter(sum(a == b for a, b in zip(q, v)) for q in permutations(u))
        assert matching(u, v) == [
            Fraction(c[i], factorial(len(u))) for i in range(max(c) + 1)
        ]


def classify(y, fc, a, ctrl, terms):
    b = value(y)
    scored = fc["add"] != "" and b is not None
    up = scored and b == fc["add"]
    down = scored and b == fc["subtract"]
    close = scored and 0 < abs(b - fc["signed"]) <= 5
    hits = dict(
        n=1,
        priced=scored,
        insertable=fc["insert"] != EMPTY,
        possible=fc["direct"] != EMPTY,
        plus=up,
        minus=down,
        either=up or down,
        number=scored and fc["signed"] == b,
        close=close,
        insert_word=y == fc["insert"],
        direction_word=y == fc["direct"],
        copy=y == a.x,
        bb=y == ctrl,
        bb_asked=ctrl != EMPTY,
        five_words=terms != "" and terms == fc["five"],
        flex_words=terms != "" and terms == fc["flex"],
    )
    return tuple(k for k, x in hits.items() if x)


def groups(a, w, fmt):
    yield "all"
    if a.full:
        yield "same_room"
    if a.test == "pair":
        yield a.tier
        if a.x in BOTH:
            yield "literal"
        if a.m == SUN:
            yield "initial_sun"
        if value(a.m) == 400:
            yield "opening_400"
        return
    if a.test in ("realm", "other"):
        yield a.tier
        if a.x in w[: max(0, a.i)]:
            yield "earlier_X"
        if a.i >= 3 and a.x in w[max(1, a.i - 34) : a.i - 1]:
            yield "earlier_MX"
    if a.x in BOTH:
        yield "literal"
        yield a.x
        if a.x in ("بيان", "تبيان"):
            yield "bare_noun"
    else:
        yield "other_X"
    yield "remove" if a.sign == -1 else "add"
    if a.test == "sun" and fmt == "written" and shape(w, a.j, a.x):
        yield "repeat"
        yield "repeat_known" if a.x in BOTH else "repeat_other"


def prior(rows, first=False):
    by = defaultdict(list)
    seen = set()
    for r in rows:
        if r["fmt"] != "written" or r["test"] not in ("sun", "realm"):
            continue
        for g in [r["panel"]] + (
            ["BH_including_discovery"] if r["panel"] in {"BH", "discovery"} else []
        ):
            key = g, r["test"]
            if first and (key, r["id"]) in seen:
                continue
            by[key].append(r)
            seen.add((key, r["id"]))
    table = {}
    for (panel, test), group in by.items():
        table[panel + "_" + test] = {
            field: answer(group, field)
            for field in ("direct", "insert", "x", "ordinary")
        }
    return table


def read_sites(opt, ctrl):
    totals = defaultdict(Counter)
    hashes = defaultdict(sha256)
    archive = saved_zip(opt.out / "sunset-guesses.csv.gz")
    ledger = []
    copies = []
    lucky = []
    for g, k, ps, lang in panels(opt):
        panel = tag(g, k)
        for n, w in ps.items():
            for i, t in enumerate(w):
                if t == SUN and w[i : i + 19] == SCENE:
                    copies.append(dict(panel=panel, id=k, start=position(n, i)))
        seen = set()
        for no, n, fmt, w, a, i, j in sites(ps):
            seal(hashes[panel], k, n, fmt, a, w)
            f = forecast(fmt, a, w)
            ordinary = ctrl.pick(k, fmt, f["prev"])
            y = w[a.j]
            tail = " ".join(w[a.j - 4 : a.j + 1]) if f["five"] else ""
            metrics = classify(y, f, a, ordinary, tail)
            if (
                "number" in metrics
                or "either" in metrics
                or "direction_word" in metrics
                or "insert_word" in metrics
            ):
                lucky.append(
                    dict(
                        panel=panel,
                        id=k,
                        fmt=fmt,
                        test=a.test,
                        length=a.length,
                        start=position(n, i),
                        at=position(n, j),
                        m=a.m,
                        x=a.x,
                        y=y,
                        type=a.tier,
                        sign=a.sign,
                        diff=value(y) - value(a.x)
                        if None not in [value(a.x), value(y)]
                        else "",
                        signed=f["signed"],
                        exact=int("direction_word" in metrics),
                    )
                )
            if complete(a):
                orig = archive[len(ledger)]
                gen = document(panel, g, k, no, n, fmt, w, a, i, j, lang)
                gen["ordinary"] = ordinary
                for key, expected in gen.items():
                    if key not in (
                        "earlier",
                        "para",
                        "work",
                        "library",
                        "strict",
                        "five_strict",
                    ):
                        assert str(expected) == orig[key], (k, key, expected, orig[key])
                detail = dict(
                    id=k,
                    start=position(n, i),
                    at=position(n, j),
                    test=a.test,
                    fmt=fmt,
                    actual=y,
                    price=value(y) or "",
                    left=w[a.j - 4] if a.test in ("pair", "realm", "other") else "",
                    right=w[a.j - 1] if a.test in ("pair", "realm", "other") else "",
                    repeat=int(
                        a.test == "sun" and fmt == "written" and shape(w, a.j, a.x)
                    ),
                    earlier_x=int(a.test in ("realm", "other") and a.x in w[: a.i]),
                    lastfive=signature(tail) if tail else "",
                    hits=" ".join(metrics[1:]),
                )
                ledger.append(detail)
            labels = list(groups(a, w, fmt))
            if panel == "BH" and complete(a):
                if not orig["earlier"]:
                    labels.append("outside_prior_targets")
                if orig["strict"] == "1":
                    labels.append("strict")
                if orig["group"] == "added":
                    labels.append("added")
            for label in set(labels):
                key = panel, fmt, a.test, a.length, label
                totals[(*key, "positions")].update(metrics)
                if key not in seen:
                    totals[(*key, "first")].update(metrics)
                    seen.add(key)
    assert len(ledger) == len(archive)
    src = json.loads((opt.out / "sunset-sources.json").read_text())
    assert {p: h.hexdigest() for p, h in hashes.items()} == {
        p: v["sha256"] for p, v in src.items()
    }
    return totals, archive, ledger, copies, lucky


def output(opt, totals, archive, ledger, copies, lucky):
    save_zip(opt.out / "sunset-answers.csv.gz", ledger)
    fields = ["panel", "fmt", "test", "length", "stratum", "unit"]
    scores = [
        "n",
        "priced",
        "plus",
        "minus",
        "either",
        "number",
        "close",
        "insertable",
        "possible",
        "insert_word",
        "direction_word",
        "copy",
        "bb",
        "bb_asked",
        "five_words",
        "flex_words",
    ]
    rows = [
        dict(zip(fields, key, strict=True)) | {k: d[k] for k in scores}
        for key, d in sorted(totals.items())
    ]
    save_zip(opt.out / "sunset-lengths.csv.gz", rows)
    save_zip(opt.out / "sunset-equalities.csv.gz", lucky)
    both = [a | b for a, b in zip(archive, ledger, strict=True)]
    save(
        opt.out / "sunset-chances.json",
        dict(copies=copies, positions=prior(both), first=prior(both, True)),
    )
    print(
        len(ledger),
        "primary results,",
        len(rows),
        "groups,",
        len(lucky),
        "equalities,",
        len(copies),
        "appearances of original.",
    )
    for key, r in sorted(totals.items()):
        p, fmt, test, length, label, unit = key
        if (
            label == "all"
            and p == "BH"
            and fmt == "written"
            and unit == "positions"
            and (length == 19 or test in ("realm", "other"))
        ):
            print(test, dict(r))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    checks()
    checks2()
    config = args()
    ctrl_bb = Controls()
    for g, k, ps, _ in panels(config):
        if g != "BB":
            break
        ctrl_bb.learn(k, ps)
    output(config, *read_sites(config, ctrl_bb))
