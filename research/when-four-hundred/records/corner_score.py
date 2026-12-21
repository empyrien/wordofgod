"""Reveal only after comparing every forecast row to the committed table."""

from collections import Counter, defaultdict
from corners import (
    args,
    collect,
    checks,
    held,
    panels,
    value,
    signature,
    KINDS,
    save_zip,
    save,
    BE,
    YOU,
    ONE,
    WAS,
)
from four_places import saved_zip
from score import sign_tail


def visible(sites, w):
    return [w[int(pt.rsplit(".", 1)[-1]) - 1] for pt in sites.split()]


def response(w, r):
    target = visible(r["at"], w)
    assert " ".join(visible(r["start"], w)) == r["cue"]
    vs = [value(z) for z in target]
    ac = " ".join(target)
    out = dict(
        id=r["id"],
        start=r["start"],
        at=r["at"],
        test=r["test"],
        actual=ac,
        observed=" ".join("?" if t is None else str(t) for t in vs),
        hit=int(ac == r["guess"]),
        number_hit="",
        one_number="",
        repeat="",
        reverse="",
        toggle="",
        fixed="",
        initial_sign="",
        near_left="",
        near_right="",
        two_sum="",
    )
    x, y = r["cue"].split()[0], r["cue"].split()[-1]
    if r["test"] == "value":
        a, b = value(x), value(y)
        exp = list(map(int, r["values"].split()))
        inc = r["shift"] if abs(b - a) == 381 else -r["shift"]
        out.update(
            number_hit=int(vs == exp),
            one_number=sum(u == v for u, v in zip(vs, exp, strict=True)),
            repeat=int(vs == [a, b]),
            reverse=int(vs == [b, a]),
            toggle=int(vs == exp[::-1]),
            fixed=int(vs == [51, 470]),
            initial_sign=int(vs == [b - inc, a + inc]),
        )
    if r["test"] in ("rectangle", "extended"):
        out.update(
            number_hit=int(
                None not in vs and vs == [value(z) for z in r["guess"].split()]
            ),
            repeat=int(ac == r["cue"]),
            reverse=int(ac == y + " " + x),
            toggle=int(ac == " ".join(r["guess"].split()[::-1])),
            fixed=int(ac == "ان كنت"),
        )
    if r["test"] in ("rectangle", "extended", "four"):
        n = int(r["at"].split()[-1].rsplit(".", 1)[1])
        wanted = r["guess"].split()[-2:]
        out["near_left"] = int(w[n - 3 : n - 1] == wanted)
        out["near_right"] = int(w[n - 1 : n + 1] == wanted) if n < len(w) else ""
    if r["test"] == "space":
        out["repeat"] = int(ac == r["cue"])
        if None not in vs:
            out["two_sum"] = sum(vs)
    if r["test"] == "pair":
        out.update(
            reverse=int(ac == " ".join(r["guess"].split()[::-1])),
            repeat=int(ac == BE + " " + BE),
            fixed=int(ac == WAS + " " + WAS),
        )
    return out


def gap_stats(g, k, n, w, gaps, locations):
    panel = held(g, k)
    for i, x in enumerate(w):
        if x not in {"انك", ONE} or i + 1 >= len(w):
            continue
        key = x + " " + w[i + 1]
        if key not in KINDS:
            continue
        desired = KINDS[key]
        full = i + 20 < len(w)
        for d in range(2, min(41, len(w) - i - 1)):
            a = w[i + d] + " " + w[i + d + 1]
            need = a == desired
            if need:
                locations.append(
                    dict(
                        panel=panel,
                        id=k,
                        paragraph=str(n),
                        word=i + 1,
                        second=i + d + 1,
                        gap=d,
                        start=key,
                        following=a,
                        masked=signature(" ".join(w[max(0, i - 4) : i + d + 6])),
                    )
                )
            if d > 19:
                continue
            for subset in ("all", "complete") if full else ("all",):
                acc = gaps[panel, key, subset, d]
                acc["n"] += 1
                acc["same"] += a == key
                acc["hit"] += need


def open_answers(opts, table):
    index = defaultdict(list)
    for j, r in enumerate(table):
        index[(r["panel"], r["id"], r["paragraph_order"])].append(j)
    ys = [None] * len(table)
    gaps = defaultdict(Counter)
    loc = []
    for g, k, ps, _ in panels(opts):
        for order, (n, w) in enumerate(ps.items(), 1):
            for j in index.pop((held(g, k), k, order), []):
                r = table[j]
                assert r["start"].split()[0].rsplit(".", 1)[0] == str(n)
                ys[j] = response(w, r)
            gap_stats(g, k, n, w, gaps, loc)
    assert not index and all(ys)
    return (
        ys,
        [
            dict(panel=p, source=key, scope=t, gap=d, **v)
            for (p, key, t, d), v in sorted(gaps.items())
        ],
        loc,
    )


def profiles(r):
    yield r["panel"]
    if r["panel"] != "BH":
        return
    yield "base" if r["group"] in {"unlisted", "recorded"} else r["group"]
    if not r["earlier"]:
        yield "no_target"
    if r["strict"]:
        yield "strict"


def groups(r):
    tag = r["test"]
    yield tag
    if tag in {"space", "rectangle", "pair", "single"}:
        yield tag + "_" + r["cue"]
    if tag == "value":
        yield "value_" + str(r["shift"])
    if tag == "outer" or tag == "middle":
        if r["cue"].split()[0] == "فاعرف":
            yield tag + "_know"


def once(rr, f):
    marked = set()
    for r in rr:
        k = r[f]
        if k not in marked:
            yield r
            marked.add(k)


def compare(rr, key):
    def right(r):
        return r["number_hit"] if r["test"] == "value" else r["hit"]

    def alt(r):
        if key in {"كن", "كنت", "انت"}:
            return r["actual"] == key
        if key == "ordinary":
            return r["ordinary"] == r["actual"]
        return r[key]

    wins = sum(bool(right(r)) and not alt(r) for r in rr)
    losses = sum(bool(alt(r)) and not right(r) for r in rr)
    return dict(
        right=sum(bool(alt(r)) for r in rr),
        win=wins,
        loss=losses,
        tail=sign_tail(wins, losses),
    )


def score(rr):
    u = rr[0]
    kind = u["test"]
    out = dict(
        n=len(rr),
        works=len(set(r["id"] for r in rr)),
        contexts=len(set(r["masked"] for r in rr)),
        earliest=[
            u[t] for t in ("id", "at", "cue", "guess", "values", "actual", "observed")
        ],
        exact=sum(r["number_hit"] if kind == "value" else r["hit"] for r in rr),
    )
    if kind in {"value", "rectangle", "extended"}:
        out["both_values"] = sum(r["number_hit"] for r in rr)
        out["unpriced"] = sum("?" in r["observed"] for r in rr)
    if kind == "value":
        out["one_value"] = sum(r["one_number"] == 1 for r in rr)
    if kind in {"rectangle", "extended", "four"}:
        out["early_pair"] = sum(r["near_left"] for r in rr)
        out["late_pair"] = sum(r["near_right"] == 1 for r in rr)
        out["late_n"] = sum(r["near_right"] != "" for r in rr)
    if kind == "space":
        out["sum_only"] = sum(
            r["two_sum"] == sum(map(value, r["guess"].split())) for r in rr
        )
    for key in ("repeat", "reverse", "toggle", "fixed", "initial_sign", "ordinary"):
        if u[key] != "":
            out[key] = compare(rr, key)
    if kind in {"middle", "single"}:
        for key in (BE, WAS, YOU):
            out[key] = compare(rr, key)
    return out


def summary(rows):
    results = {}
    blocks = defaultdict(list)
    for r in rows:
        for p in profiles(r):
            for test in groups(r):
                blocks[(p, test)].append(r)
    for (p, test), rr in blocks.items():
        results.setdefault(p, {})[test] = {
            "all": score(rr),
            "first": score(list(once(rr, "id"))),
            "unique": score(list(once(rr, "masked"))),
        }
    return results


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    opt = args()
    checks()
    table, counts = collect(opt)
    frozen = saved_zip(opt.out / "corner-guesses.csv.gz")
    assert len(table) == len(frozen)
    for u, v in zip(table, frozen, strict=True):
        assert {k: str(x) for k, x in u.items()} == v
    del frozen
    print("Verified", len(table), "forecasts.", flush=True)
    answers, spacing, near = open_answers(opt, table)
    save_zip(opt.out / "corner-answers.csv.gz", answers)
    save_zip(opt.out / "gap-counts.csv.gz", spacing)
    save_zip(opt.out / "within-forty.csv.gz", near)
    results = summary([x | y for x, y in zip(table, answers, strict=True)])
    save(opt.out / "corner-results.json", results)
    for k, v in results["BH"].items():
        print(k, *[f"{item['exact']}/{item['n']}" for item in v.values()])
