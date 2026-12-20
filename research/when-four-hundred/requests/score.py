"""Score only sealed positions. A letter, an entire word, and a phrase are distinct tests."""

from collections import Counter, defaultdict
from ask import j, args, eligible, frames, span, phrase, DIRECT, INDIRECT
from joined_score import first, paired


def price(word):
    if not word or " " in word:
        return ""
    return str(j.value(word) or "")


def verify(w, r):
    size = int(r["size"])
    n, x = map(int, r["at"].split()[0].split("."))
    x -= 1
    assert " ".join(j.position(n, i) for i in range(x, x + size)) == r["at"]
    assert span(w, x, size) == r["mask"]
    assert r["cue"] == w[x - 1]
    assert tuple(w[x + size : x + size + int(r["width"])]) == tuple(r["tail"].split())
    answer = phrase(w, x, size)
    if r["test"] == "initial":
        answer = answer[0]
    r.update(actual=answer, observed=price(answer), expected=price(r["guess"]))
    if r["donor"] and price(r["donor"]):
        assert int(r["expected"]) - int(price(r["donor"])) == int(r["change"])


def open_answers(opt):
    rows = j.saved_zip(opt.out / "asking-guesses.csv.gz")
    by = defaultdict(list)
    for r in rows:
        by[r["id"]].append(r)
    for g, k, ps, _ in j.records(opt):
        if k not in by:
            continue
        assert eligible(g, k)
        sites = {(n, x): (kind, i) for n, w in ps.items() for x, kind, i in frames(w)}
        for r in by.pop(k):
            n, x = map(int, r["at"].split()[0].split("."))
            w = ps[n]
            kind, i = sites[n, x - 1]
            assert (
                kind == r["frame"]
                and w[i] == r["address"]
                and int(r["distance"]) == x - 2 - i
            )
            verify(w, r)
    assert not by
    return rows


def score(rows, comparisons):
    result = dict(
        n=len(rows),
        works=len({r["id"] for r in rows}),
        masks=len({r["mask"] for r in rows}),
        exact=sum(r["guess"] == r["actual"] for r in rows),
        control={k: paired(rows, k) for k in comparisons},
    )
    if rows[0]["test"] != "three":
        priced = [r for r in rows if r["observed"] and r["expected"]]
        result.update(
            comparable=len(priced),
            equal=sum(r["observed"] == r["expected"] for r in priced),
        )
    return result


def summarize(rows):
    vs = ["ordinary"]
    if rows[0]["test"] in ("initial", "word", "three"):
        vs += ["bb_particle", "bh_particle"]
    if rows[0]["test"] == "initial":
        vs += ["front", "other"]
    if rows[0]["test"] in ("step", "change"):
        vs += ["donor", "base", "front", "other"]
    return dict(
        all=score(rows, vs),
        first=score(list(first(rows, "id")), vs),
        local=score(list(first(rows, "mask")), vs),
    )


def aggregate(rows):
    pieces = defaultdict(list)
    for r in rows:
        test = r["test"]
        if test == "step":
            if r["frame"] == INDIRECT:
                test = "ten"
        if r["tail"] == "بمفتاح":
            pieces["key_" + test + "_" + r["source"]].append(r)
        if test in ("initial", "three", "word"):
            if r["distance"] == ("1" if r["frame"] == DIRECT else "2"):
                pieces[test + "_adjacent_" + r["frame"]].append(r)
            label = test
        else:
            label = test + "_" + r["source"] + r["width"]
        for group in ["full", "unmarked", "strict"]:
            if group != "full" and r[group] != "1":
                continue
            pieces[label + "_" + group].append(r)
            pieces[label + "_" + group + "_" + r["frame"]].append(r)
    return {k: summarize(g) for k, g in pieces.items()}


def run(opt):
    rows = open_answers(opt)
    ans = [
        {
            k: r[k]
            for k in (
                "id",
                "at",
                "test",
                "source",
                "width",
                "actual",
                "expected",
                "observed",
            )
        }
        for r in rows
    ]
    j.save_zip(opt.out / "asking-answers.csv.gz", ans)
    results = aggregate(rows)
    j.save(opt.out / "asking-scores.json", results)
    for name in (
        "initial",
        "word",
        "three",
        "step_BB2",
        "step_BH2",
        "change_BB2",
        "change_BH2",
    ):
        for group in ("full", "unmarked", "strict"):
            v = results.get(name + "_" + group)
            if v:
                a = v["first"]
                print(
                    name,
                    group,
                    a["exact"],
                    "/",
                    a["n"],
                    {k: f["hits"] for k, f in a["control"].items()},
                )
    print(
        "Initial errors",
        Counter(
            (r["frame"], r["actual"])
            for r in rows
            if r["test"] == "initial" and r["guess"] != r["actual"]
        ),
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use assertions")
    run(args())
