"""Compare each gate forecast with the registered alternatives, with no stemming."""

from collections import Counter, defaultdict
from math import comb
from gates import (
    BASE,
    OTHER,
    OPEN,
    FULL,
    GATE,
    SUN,
    args,
    panels,
    position,
    rows,
    checks,
    previous,
    value,
    EMPTY,
    save,
    save_zip,
    saved_zip,
    BH,
)


def names(r):
    yield (
        r["panel"] if r["panel"] != "BH" else "BH_known" if r["known"] == "1" else "BH"
    )
    if r["panel"] == "BH" and r["known"] == "0":
        if r["strict"] == "1":
            yield "strict"
        if not r["earlier"]:
            yield "unmarked"
        if r["group"] == "added":
            yield "added"


def categories(r):
    t = r["test"]
    yield t
    yield t + "_" + r["kind"]
    if t in {"gate", "article"}:
        yield t + "_" + r["cue"]
        if r["explicit"] and r["explicit"] != r["model"]:
            yield t + "_conflict"
        if r["actual"] in (OPEN, FULL):
            yield t + "_conditional"
            if r["explicit"] and r["explicit"] != r["model"]:
                yield t + "_conditional_conflict"
            yield t + "_conditional_" + r["cue"]
    if t in {"gate", "noun", "article"}:
        if r["solar"] and r["relative"]:
            yield t + "_both"
            yield t + ("_agree" if r["solar"] == r["relative"] else "_disagree")
        if r["tight"] == "1":
            yield t + "_strict_shape"
        if t == "noun" and r["actual"] in (BASE, OTHER):
            yield t + "_conditional"
    if t == "speaker":
        yield t + "_" + r["orientation"]


def methods(t):
    if t == "speaker":
        return ["add1", "add400"]
    if t == "noun":
        return ["solar", "relative", "by_verb"]
    return ["model", "explicit", "previous", "solar", "relative"]


def controls(r):
    t = r["test"]
    if t == "speaker":
        return dict(bb=r["ordinary"], same=r["stem"])
    out = dict(
        bb=r["ordinary"],
        short=BASE if t == "noun" else OPEN,
        long=OTHER if t == "noun" else FULL,
    )
    for m in methods(t):
        if r[m]:
            out[m] = r[m]
    return out


def score(r):
    word = r["actual"]
    v = value(word)
    for method in methods(r["test"]):
        expect = r[method]
        if not expect:
            continue
        actual = word == expect
        if r["test"] == "speaker":
            a = value(r["stem"])
            number = (
                a + int(r["orientation"]) * (1 if method == "add1" else 400)
                if a is not None
                else None
            )
        else:
            number = value(expect)
        hit = ["n"]
        if expect != EMPTY:
            hit.append("possible")
        if actual:
            hit.append("exact")
        if number is not None and v is not None:
            hit.append("priced")
            if number == v:
                hit.append("number")
        for tag, c in controls(r).items():
            if tag == method:
                continue
            hit.append(tag + "_ask")
            ok = c == word
            if ok:
                hit.append(tag + "_right")
            if ok != actual:
                hit.append(tag + ("_lost" if ok else "_won"))
        yield method, hit


def side(w, n, k, g, ex):
    if SUN not in w or not set(GATE).intersection(w):
        return
    for i, x in enumerate(w):
        if not i or x not in GATE:
            continue
        for q in range(max(i - 40, 0), min(i + 41, len(w))):
            if w[q] != SUN or q == i - 1:
                continue
            lhs = next(
                (h for h in range(q - 1, max(-1, q - 41), -1) if w[h] in (BASE, OTHER)),
                None,
            )
            r = next(
                (h for h in range(q + 1, min(len(w), q + 41)) if w[h] in (BASE, OTHER)),
                None,
            )
            yield dict(
                panel="BH" if g in BH else g,
                id=k,
                known=int(k in ex),
                gate=position(n, i),
                head=x,
                before=w[i - 1],
                sun=position(n, q),
                left="" if lhs is None else w[lhs],
                right="" if r is None else w[r],
                left_at="" if lhs is None else position(n, lhs),
                right_at="" if r is None else position(n, r),
            )


def tail(wins, losses):
    n = wins + losses
    if not n:
        return 1.0
    return sum(comb(n, k) for k in range(wins, n + 1)) / (2**n)


def evaluate(both):
    tally = defaultdict(Counter)
    seen = set()
    for r in both:
        for m, hits in score(r):
            for scope in names(r):
                for test in categories(r):
                    key = scope, test, m
                    tally[key + ("all",)].update(hits)
                    if key + (r["id"],) not in seen:
                        tally[key + ("first",)].update(hits)
                        seen.add(key + (r["id"],))
    out = {}
    for (scope, test, m, unit), c in sorted(tally.items()):
        data = {k: c[k] for k in ("n", "possible", "priced", "exact", "number")}
        data["controls"] = {}
        for tag in [x[:-4] for x in c if x.endswith("_ask")]:
            comp = {
                field: c[tag + "_" + field] for field in ("ask", "right", "won", "lost")
            }
            if scope in {"BH", "unmarked", "strict", "added"}:
                comp["p"] = tail(comp["won"], comp["lost"])
            data["controls"][tag] = comp
        out.setdefault(scope, {}).setdefault(test, {}).setdefault(m, {})[unit] = data
    return out


def main(opt):
    ex, _, _ = previous(opt.out)
    frozen = saved_zip(opt.out / "gate-guesses.csv.gz")
    answers = []
    sides = []
    for g, k, ps, lang in panels(opt):
        order = list(ps.values())
        for r in rows(g, k, ps, lang, ex):
            saved = frozen[len(answers)]
            for name, v in r.items():
                if name not in {
                    "five",
                    "earlier",
                    "work",
                    "para",
                    "strict",
                    "library",
                    "ordinary",
                }:
                    assert str(v) == saved[name], (k, name, v, saved[name])
            w = order[r["no"] - 1]
            y = w[int(r["at"].rsplit(".", 1)[1]) - 1]
            answers.append(
                dict(id=k, at=r["at"], test=r["test"], actual=y, price=value(y) or "")
            )
        for n, w in ps.items():
            sides.extend(side(w, n, k, g, ex))
    assert len(answers) == len(frozen)
    save_zip(opt.out / "gate-answers.csv.gz", answers)
    save_zip(opt.out / "gate-flanks.csv.gz", sides)
    result = evaluate([a | b for a, b in zip(frozen, answers, strict=True)])
    save(opt.out / "gate-results.json", result)
    for test in ("gate", "gate_conditional", "gate_agree", "noun", "speaker"):
        print(
            test,
            [
                (name, d["all"]["exact"], d["all"]["n"])
                for name, d in result["BH"].get(test, {}).items()
            ],
        )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    checks()
    main(args())
