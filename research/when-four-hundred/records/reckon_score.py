"""Reveal the whole words, including pronouns and every failed comparison."""

from collections import defaultdict, Counter
from reckon import (
    NAME,
    NONE,
    SECOND,
    BH,
    args,
    panels,
    checks,
    seq,
    prompts,
    learn,
    key,
    mode,
    value,
    save,
    saved_zip,
    save_zip,
)
from bounty_score import tail, subset


def read_rows(opt):
    g = saved_zip(opt.out / "reckon-guesses.csv.gz")
    keys = prompts(r for r in g if r["panel"] == "BH")
    book = defaultdict(Counter)
    own = {}
    ans = []
    for group, k, ps, lang in panels(opt):
        if group in BH:
            own[k] = defaultdict(Counter)
            learn(keys, ps, book)
            learn(keys, ps, own[k])
        by_name = {str(n): words for n, words in ps.items()}
        assert len(by_name) == len(ps)
        for r in seq(group, k, ps, lang):
            prev = g[len(ans)]
            for s, v in r.items():
                if s not in {
                    "earlier",
                    "para",
                    "work",
                    "strict",
                    "library",
                    "lookback",
                    "known",
                    "bb",
                    "five",
                }:
                    assert prev[s] == str(v), (prev["id"], s)
            expected = []
            for coord in r["at"].split():
                n, i = coord.rsplit(".", 1)
                expected.append(by_name[n][int(i) - 1])
            y = " ".join(expected)
            a = value(y)
            delta = (
                a - value(r["x"]) if a is not None and value(r["x"]) is not None else ""
            )
            ans.append(
                dict(
                    id=k,
                    at=r["at"],
                    test=r["test"],
                    actual=y,
                    observed=a or "",
                    delta=delta,
                    learned=NONE,
                )
            )
    assert len(g) == len(ans)
    for x, a in zip(g, ans, strict=True):
        if x["panel"] == "BH":
            s = key(x)
            a["learned"] = mode(book[s] - own[x["id"]][s])
    return g, ans


def strata(x):
    if x["panel"] != "BH":
        yield x["panel"]
        return
    if x["known"] == "1":
        yield "known"
        return
    yield "BH"
    if x["group"] == "added":
        yield "added"
    if not x["earlier"]:
        yield "unmarked"
        if not int(x["lookback"]):
            yield "uncued"
    if x["strict"] == "1":
        yield "strict"


def categories(x):
    test = x["test"]
    first = x["kind"] == "direct"
    if test in ("alif", "undo"):
        if x["kind"] == "after_qad":
            yield test + "_qad"
            return
        yield test
        if first:
            yield test + "_direct"
            yield test + "_" + x["inner"]
        if x["shift"]:
            yield test + "_" + x["shift"]
        if test == "alif" and x["x"] in NAME:
            yield "named"
            yield "named_" + x["x"]
            if first:
                yield "named_direct"
    elif test == "restore":
        yield test + "_" + x["pronoun"]
    else:
        if x["kind"] == "extended":
            yield test + "_extended"
            return
        yield test
        if x["x"] in SECOND:
            yield test + "_" + x["x"]
        yield test + "_" + x["bridge"]


def grade(v):
    res = dict(
        n=len(v),
        exact=sum(r["guess"] == r["actual"] for r in v),
        valued=sum(r["delta"] != "" for r in v),
        prices=sum(r["shift"] != "" and r["shift"] == str(r["delta"]) for r in v),
        other={},
    )
    for name in ("alternative1", "alternative2", "bb", "learned", "x"):
        correct = called = won = lost = 0
        for r in v:
            if r[name] == NONE:
                continue
            called += 1
            a = r["actual"] == r["guess"]
            b = r["actual"] == r[name]
            correct += b
            won += a and not b
            lost += b and not a
        if called:
            res["other"][name] = dict(
                n=called, right=correct, won=won, lost=lost, p=tail(won, lost)
            )
    return res


def main(opt):
    checks()
    g, a = read_rows(opt)
    save_zip(opt.out / "reckon-answers.csv.gz", a)
    board = defaultdict(lambda: defaultdict(list))
    for x, y in zip(g, a, strict=True):
        r = x | y
        for scope in strata(r):
            for t in categories(r):
                board[scope][t].append(r)
    st = {}
    for scope, panel in board.items():
        st[scope] = {}
        for label, group in panel.items():
            st[scope][label] = dict(
                all=grade(group),
                first=grade(list(subset(group, "id"))),
                unique=grade(list(subset(group, "mask"))),
            )
            if scope in ("BH", "strict") and label in (
                "alif",
                "alif_direct",
                "undo",
                "ask",
                "restore_0",
                "two",
            ):
                print(scope, label, len(group), st[scope][label]["all"]["exact"])
    save(opt.out / "reckon-results.json", st)


if __name__ == "__main__":
    main(args())
