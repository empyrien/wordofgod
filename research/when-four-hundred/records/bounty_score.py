"""Read the withheld words after saving the full list and earlier exposure."""

from collections import defaultdict, Counter
from functools import lru_cache
from bounty import (
    THAT,
    DONE,
    ASK,
    OPEN,
    MISSING,
    form,
    value,
    saved_zip,
    save_zip,
    save,
    mode,
    corpora,
    locations,
    options,
    train,
    rows,
    checks,
)


@lru_cache(maxsize=None)
def tail(wins, loss):
    # P[Bin(n,1/2)>=wins], computed in integers, converted only at the end.
    n = wins + loss
    t = 1
    s = 0
    for k in range(min(wins, loss + 1)):
        s += t
        t = t * (n - k) // (k + 1)
    return ((1 << n) - s if wins <= loss + 1 else s) / (1 << n)


def read_out(opt):
    g = saved_zip(opt.out / "bounty-guesses.csv.gz")
    asked = {(r["cue"], r["following"]) for r in g if r["test"] == "transfer"}
    all_counts = defaultdict(Counter)
    self_counts = defaultdict(Counter)
    ans = []
    spec = train(opt.base, opt.update)
    for group, k, ps, lang in corpora(opt.base, opt.update):
        if group == "BB":
            continue
        for w in ps.values():
            for j, c in locations(w):
                for n in (1, 2):
                    if j + n >= len(w):
                        continue
                    key = (c, " ".join(w[j + 1 : j + n + 1]))
                    if key in asked:
                        all_counts[key][w[j]] += 1
                        self_counts[k, key][w[j]] += 1
        for r in rows(spec, k, group, ps, lang):
            prev = g[len(ans)]
            for name, x in r.items():
                if name not in {
                    "earlier",
                    "para",
                    "work",
                    "library",
                    "strict",
                    "lookback",
                    "five",
                }:
                    assert str(x) == prev[name], (k, r["at"], name)
            words = []
            for coord in r["at"].split():
                n, i = map(int, coord.split("."))
                words.append(ps[n][i - 1])
            y = " ".join(words)
            ans.append(
                dict(
                    id=k,
                    test=r["test"],
                    at=r["at"],
                    actual=y,
                    observed=value(y) or "",
                    learned=MISSING,
                )
            )
    assert len(ans) == len(g)
    for r, a in zip(g, ans, strict=True):
        if r["test"] == "transfer":
            key = (r["cue"], r["following"])
            a["learned"] = mode(all_counts[key] - self_counts[(r["id"], key)])
    return g, ans


def subset(rows, key):
    seen = set()
    for r in rows:
        if r[key] not in seen:
            yield r
            seen.add(r[key])


def categories(r):
    label = r["test"]
    if label == "transfer":
        label += r["gap"]
        yield label
        yield label + "_" + r["shift"]
        if r["base"] != OPEN:
            yield label + "_other"
            yield label + "_other_" + r["shift"]
        if r["learned"] != MISSING:
            yield label + "_shared"
    else:
        yield label
    yield label + "_" + r["cue"]
    if label == "gate":
        yield label + "_" + r["gap"]
        if r["kind"] == "source":
            yield "three_sources"
            yield "source_" + r["cue"]
        if r["kind"] == "bounty" or (r["kind"] == "source" and r["cue"] != THAT):
            yield "shared_bounty"
    if label == "base":
        if r["base"] != OPEN:
            yield "base_other"
        if r["kind"] == "both":
            yield "edge"
            yield "edge_" + r["cue"]
            if r["base"] != OPEN:
                yield "edge_other"
    if label == "next":
        yield "first_word"
        yield "first_word_" + r["cue"]


def labels(r):
    if r["known"] == "1":
        yield "known"
        return
    yield "BH"
    if not r["earlier"]:
        yield "unmarked"
    if not r["earlier"] and r["lookback"] != "1":
        yield "uncued"
    if r["strict"] == "1":
        yield "strict"
    if r["group"] == "added":
        yield "added"


def assess(v, key):
    correct = sum(r["guess"] == r["actual"] for r in v)
    if key.startswith("first_word") or key.startswith("next"):
        if key.startswith("first_word"):
            correct = sum(r["guess"].split()[0] == r["actual"].split()[0] for r in v)
        return dict(n=len(v), exact=correct)
    methods = {"bare": THAT, "end": DONE, "front": ASK}
    competitors = {name: [form(c, r["base"]) for r in v] for name, c in methods.items()}
    if v[0]["test"] == "transfer":
        competitors.update(
            {s: [r[s] for r in v] for s in ["copy", "source", "bb", "learned"]}
        )
        # Compare only identical continuation donors at the SAME preceding particle in other BH works.
    if v[0]["test"] == "base":
        competitors["bb_given"] = [r["given"] for r in v]
    table = {}
    for name, choices in competitors.items():
        wins = loss = matches = asked = tied = 0
        for r, other in zip(v, choices, strict=True):
            called = other != MISSING
            a = r["guess"] == r["actual"]
            b = other == r["actual"]
            wins += a and called and not b
            loss += b and not a
            matches += b
            asked += called
            tied += a and b
        table[name] = dict(
            asked=asked,
            exact=matches,
            overlap=tied,
            won=wins,
            lost=loss,
            p=tail(wins, loss),
        )
    return dict(
        n=len(v),
        exact=correct,
        valued=sum(bool(r["observed"]) for r in v),
        price=sum(value(r["guess"]) == value(r["actual"]) for r in v),
        other=table,
    )


def matched(rows0):
    # The earliest possible first, then earliest second. Each work has one vote.
    works = defaultdict(list)
    for x in rows0:
        if x["test"] == "base":
            works[x["id"]].append(x)
    pairs = []
    for k, v in works.items():
        for same in (False, True):
            for fresh in (False, True):
                pool = [r for r in v if not fresh or r["strict"] == "1"]
                p = next(
                    (
                        (a, b)
                        for i, a in enumerate(pool)
                        for b in pool[i + 1 :]
                        if a["base"] == b["base"]
                        and (a["cue"] == THAT) != (b["cue"] == THAT)
                        and (not same or a["at"].split(".")[0] == b["at"].split(".")[0])
                    ),
                    None,
                )
                if not p:
                    continue
                a, b = p
                diff = value(b["guess"]) - value(a["guess"])
                got = value(b["actual"]) - value(a["actual"])
                pairs.append(
                    dict(
                        id=k,
                        same=int(same),
                        strict=int(fresh),
                        base=a["base"],
                        at=a["at"] + " " + b["at"],
                        cue=a["cue"] + " " + b["cue"],
                        expect=a["guess"] + " " + b["guess"],
                        answer=a["actual"] + " " + b["actual"],
                        change=diff,
                        delta=got,
                        edge=b["cue"] if diff == 400 else a["cue"],
                        exact=int(
                            a["guess"] == a["actual"] and b["guess"] == b["actual"]
                        ),
                        right=int(diff == got),
                    )
                )
    return pairs


def main(opt):
    checks()
    assert (
        tail(1, 0) == 0.5
        and tail(0, 4) == 1
        and tail(3, 2) == 0.5
        and tail(1, 2) == 0.875
    )
    g, a = read_out(opt)
    save_zip(opt.out / "bounty-answers.csv.gz", a)
    r = [x | y for x, y in zip(g, a, strict=True)]
    groups = defaultdict(lambda: defaultdict(list))
    for x in r:
        for scope in labels(x):
            for key in categories(x):
                groups[scope][key].append(x)
    result = {}
    for scope, group in groups.items():
        result[scope] = {}
        for key, v in group.items():
            result[scope][key] = {
                "all": assess(v, key),
                "first": assess(list(subset(v, "id")), key),
                "contexts": assess(list(subset(v, "mask")), key),
            }
    save(opt.out / "bounty-results.json", result)
    pairs = matched([a for a in r if a["known"] == "0"])
    save_zip(opt.out / "bounty-pairs.csv.gz", pairs)
    print("Verified", len(r), "forecasts and", len(pairs), "paired tests.")
    for scope in ("BH", "strict"):
        for name in (
            "gate",
            "prep",
            "transfer2",
            "transfer1",
            "next",
            "base",
            "edge",
            "price",
        ):
            if name in result[scope]:
                d = result[scope][name]["first"]
                print(scope, name, d["exact"], d["n"])


if __name__ == "__main__":
    main(options())
