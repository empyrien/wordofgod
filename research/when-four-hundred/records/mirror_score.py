"""Score the fixed words. Keep intervals, copies and spacing separate."""

from collections import defaultdict, Counter
from math import comb
from fractions import Fraction
from mirror import (
    args,
    save,
    save_zip,
    SHORT,
    LONG,
    BASE,
    OTHER,
    IDENTITY,
    SUN,
    T,
    EMPTY,
    change,
    panels,
    record,
    checks,
    value,
    add_t,
    background,
    KNOWN,
    BH,
)
from sunset import grouped, position, signature, saved_zip


def labels(r):
    p = r["panel"]
    yield p + "_all"
    if p == "BH":
        if r["known"]:
            yield "known"
        else:
            yield "BH"
            if not r["earlier"]:
                yield "outside_prior_targets"
            if r["strict"] == "1":
                yield "strict"
            if r["group"] == "added":
                yield "added"
            if r["lang"] == "Ara":
                yield "Arabic_records"
    elif p == "BB":
        if r["id"] not in {"BB00002", "BB00012"}:
            yield "BB_other"


def kinds(r):
    test = r["test"]
    yield test
    if r["sign"]:
        yield test + "_" + r["sign"]
    if test in {"cue", "possessive"}:
        yield test + ("_prefixed" if r["kind"] else "_plain")
        yield test + "_cue_" + r["cue"]
    if test in {"self", "path", "narrow"}:
        yield test + "_cue_" + r["cue"]
    if test in {"sun", "other400"} and r["kind"]:
        yield "all494"
        yield test + "_494"
    if test == "sum494":
        yield "all494"
    if test == "sun" and r["cue"] == "شمس البيان":
        yield "literal"
    if test == "interval":
        yield "interval_" + r["kind"]
        if r["kind"] == "specific":
            yield "interval_" + r["cue"]


def fmt_price(x):
    return str(value(x)) if value(x) is not None else EMPTY


def outcomes(r, words):
    test = r["test"]
    y = " ".join(words)
    guess = r["guess"]
    readings = " ".join(map(fmt_price, words))
    expected = r["want"]
    if test in ("sun", "other400", "sum494") and expected:
        expected = expected + " " + expected
    good = bool(expected) and readings == expected
    marks = dict(
        n=True,
        priced=EMPTY not in readings,
        has_price=bool(expected),
        number=good,
        possible=EMPTY not in guess,
        exact=guess == y,
        has_control=bool(r["ordinary"]) and r["ordinary"] != EMPTY,
        control=y == r["ordinary"],
    )
    if test in ("sun", "other400", "sum494"):
        x = r["cue"].split()[-1]
        lhs, rhs = words
        marks.update(
            two_distinct=good and lhs != rhs,
            left=bool(expected) and r["want"] == fmt_price(lhs),
            right=bool(expected) and r["want"] == fmt_price(rhs),
            same=lhs == rhs,
        )
        if test != "sum494":
            s = -1 if r["sign"] == "-" else 1
            alt = str(value(x) + 400 * s) if value(x) is not None else ""
            marks.update(
                req=good and lhs.endswith(T) and rhs == change(x),
                rev=good and rhs.endswith(T) and lhs == change(x),
                signed=bool(alt) and fmt_price(lhs) == fmt_price(rhs) == alt,
                signed_word=bool(alt)
                and fmt_price(lhs) == alt
                and rhs == change(x, T, s)
                and (lhs.endswith(T) if s > 0 else not lhs.endswith(T)),
                right_spelling=rhs == change(x),
            )
    elif test == "interval":
        marks.update(distinct=good and y != r["cue"], copy=y == r["cue"])
    elif test in ("and", "as"):
        x = r["cue"].split()[0]
        marks.update(
            copy=y == x,
            other=y == add_t(x, r["sign"] == "-"),
            no_change=value(x) is not None and value(y) == value(x),
            survives_possible_alif=good
            and not (x if r["sign"] == "+" else y).endswith("ي"),
        )
    elif test == "two":
        marks.update(
            left=words[0] == guess.split()[0],
            right=words[1] == guess.split()[1],
            reverse=" ".join(words[::-1]) == guess,
        )
    else:
        p = r["kind"] if test in ("cue", "possessive") else ""
        marks.update(short=y == p + SHORT, long=y == p + LONG)
    return dict(
        id=r["id"],
        at=r["at"],
        test=test,
        actual=y,
        observed=readings,
        hits=" ".join(k for k, q in marks.items() if q and k != "n"),
    )


def scored(guesses, opt):
    idx = 0
    for g, k, ps, lang in panels(opt):
        paragraphs = tuple(ps.values())
        for r in record(g, k, ps, lang):
            stamped = guesses[idx]
            idx += 1
            for key, val in r.items():
                if key not in {"earlier", "para", "work", "library", "strict", "five"}:
                    if key == "ordinary" and val:
                        continue
                    assert str(val) == stamped[key], (key, val, stamped[key])
            text = paragraphs[int(r["no"]) - 1]
            words = [text[int(p.rsplit(".", 1)[-1]) - 1] for p in r["at"].split()]
            yield outcomes(stamped, words)
    assert idx == len(guesses)


def totals(rows):
    groups = defaultdict(lambda: defaultdict(lambda: defaultdict(Counter)))
    seen = set()
    for r in rows:
        hit = ["n"] + r["hits"].split()
        for scope in labels(r):
            for kind in kinds(r):
                t = groups[scope][kind]
                t["all"].update(hit)
                key = (scope, kind, r["id"])
                if key not in seen:
                    seen.add(key)
                    t["first"].update(hit)
    return groups


def scan(opt):
    rows = []
    pairs = []
    counts = defaultdict(Counter)
    spans = defaultdict(Counter)

    def bump(acc, seen, key, features):
        acc[key + ("positions",)].update(features)
        if key not in seen:
            acc[key + ("first",)].update(features)
            seen.add(key)

    for g, k, ps, _ in panels(opt):
        p = "BH" if g in BH else g
        if p == "BH" and (k in KNOWN or background(ps)):
            p = "known"
        seen = set()
        moved = set()
        for n, w in ps.items():
            if SUN in w:
                for fmt, text in [("written", w), ("joined", list(grouped(w)))]:
                    for i, z in enumerate(text):
                        if z != SUN or i + 1 >= len(text):
                            continue
                        x = text[i + 1]
                        b = value(x)
                        total = b + 400 if b is not None else None
                        d = min(i, len(text) - 1 - i, 38)
                        left = []
                        right = []
                        for r in range(4, 39):
                            lhs = text[i - r] if i >= r else None
                            rhs = text[i + r] if i + r < len(text) else None
                            aok = (
                                lhs is not None
                                and total is not None
                                and value(lhs) == total
                            )
                            bok = (
                                rhs is not None
                                and total is not None
                                and value(rhs) == total
                            )
                            if aok:
                                left.append(r)
                            if bok:
                                right.append(r)
                            if r > d:
                                if i < r and i + r >= len(text):
                                    break
                                continue
                            m = dict(
                                n=True,
                                asked=total is not None,
                                priced=None not in (total, value(lhs), value(rhs)),
                                left=aok,
                                right=bok,
                                both=aok and bok,
                                distinct=aok and bok and lhs != rhs,
                                req=aok
                                and bok
                                and lhs.endswith(T)
                                and rhs == change(x),
                                rev=aok
                                and bok
                                and rhs.endswith(T)
                                and lhs == change(x),
                                literal=x == BASE and lhs == LONG and rhs == OTHER,
                            )
                            ok = [key for key, b in m.items() if b]
                            for label in ["all", "literal"] if x == BASE else ["all"]:
                                bump(counts, seen, (p, fmt, label, r), ok)
                        if left and right:
                            lhs = [r for r in left if r <= d]
                            rhs = [r for r in right if r <= d]
                            shared = sorted(set(lhs) & set(rhs))
                            chance = (
                                1
                                - Fraction(
                                    comb(d - 3 - len(rhs), len(lhs)),
                                    comb(d - 3, len(lhs)),
                                )
                                if d >= 4
                                else Fraction(0)
                            )
                            rows.append(
                                dict(
                                    panel=p,
                                    id=k,
                                    fmt=fmt,
                                    at=position(n, i),
                                    x=x,
                                    want=total,
                                    left=" ".join(f"{r}:{text[i - r]}" for r in left),
                                    right=" ".join(f"{r}:{text[i + r]}" for r in right),
                                    room=d,
                                    shared=" ".join(map(str, shared)),
                                    chance=str(chance),
                                )
                            )
            if not any(t in {SHORT, LONG, OTHER} for t in w):
                continue
            for i, x in enumerate(w):
                if x not in {SHORT, LONG, OTHER}:
                    continue
                if x in IDENTITY:
                    y = IDENTITY[x]
                    for h in range(1, min(41, len(w) - i)):
                        z = w[i + h]
                        ok = ["n"]
                        if z == y:
                            ok.append("exact")
                        if z == x:
                            ok.append("copy")
                        if value(z) == 494:
                            ok.append("number")
                            if z != x:
                                ok.append("distinct")
                        bump(spans, moved, (p, x, h), ok)
                for j in range(i + 1, min(i + 41, len(w)) if x == SHORT else len(w)):
                    z = w[j]
                    action = {x, z} == {LONG, SHORT} and j - i <= 40
                    both = {x, z} == {LONG, OTHER}
                    if not action and not both:
                        continue
                    context = w[i + 1 : j]
                    pairs.append(
                        dict(
                            panel=p,
                            id=k,
                            kind="verb" if action else "494",
                            at=position(n, i) + " " + position(n, j),
                            x=x,
                            y=z,
                            distance=j - i,
                            as_word=int("كما" in context),
                            sun=int(SUN in context),
                            phrase=int(
                                any(
                                    z0 == SUN and z1 == BASE
                                    for z0, z1 in zip(context, context[1:])
                                )
                            ),
                            mask=signature(" ".join(context)),
                        )
                    )
    return rows, pairs, counts, spans


def dump(opts):
    frozen = saved_zip(opts.out / "mirror-guesses.csv.gz")
    table = list(scored(frozen, opts))
    save_zip(opts.out / "mirror-answers.csv.gz", table)
    data = totals([a | b for a, b in zip(frozen, table, strict=True)])
    save(opts.out / "mirror-results.json", data)
    for key in [
        "two",
        "sun",
        "literal",
        "cue",
        "possessive",
        "narrow",
        "self",
        "path",
        "as",
        "and",
        "interval_specific",
        "other400",
        "sum494",
    ]:
        print(key, data["BH"].get(key, {}).get("all", {}), flush=True)
    del frozen, table
    matches, pairs, radii, deltas = scan(opts)
    save_zip(opts.out / "mirror-pairs.csv.gz", pairs)
    save(opts.out / "mirror-centres.json", matches)
    for name, fields, book in [
        ("radii", ["panel", "fmt", "stratum", "radius", "unit"], radii),
        ("intervals", ["panel", "first_word", "distance", "unit"], deltas),
    ]:
        scores = sorted(set().union(*(s.keys() for s in book.values())))
        out = [
            dict(zip(fields, k, strict=True)) | {q: v[q] for q in scores}
            for k, v in sorted(book.items())
        ]
        save_zip(opts.out / f"mirror-{name}.csv.gz", out)
    print(len(pairs), "pairs,", len(matches), "possible shared centres")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    checks()
    dump(args())
