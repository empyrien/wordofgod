"""Open the paired words. Separate changing an ending from choosing its actual stem."""

from collections import defaultdict
from pairs import j, trial, form, FLIP, key_trials, span, args
from joined_score import first

CONTROLS = ("ordinary", "opposite", "short", "long", "front", "donor")


def price(w):
    return str(j.value(w) or "")


def open_answers(opt):
    pairs = j.saved_zip(opt.out / "pair-guesses.csv.gz")
    keys = j.saved_zip(opt.out / "key-guesses.csv.gz")
    todo = defaultdict(list)
    test = defaultdict(list)
    for p in pairs:
        todo[p["id"]].append(p)
    for r in keys:
        test[r["id"]].append(r)
    for g, k, ps, _ in j.records(opt):
        if k in todo:
            assert trial(g, k)
            for p in todo.pop(k):
                n, x = map(int, p["at"].split("."))
                x -= 1
                w = ps[n]
                actual = w[x]
                assert p["left"] == w[x - 1] and span(w, x, 1) == p["mask"]
                assert " ".join(w[x + 1 : x + 1 + int(p["width"])]) == p["tail"]
                assert p["tail"][-1] == p["side"]
                assert p["guess"] == form(p["short"], p["side"])
                assert p["donor"] == form(p["short"], FLIP[p["side"]])
                assert p["example"].split(".")[0] != k
                if p["test"] in ("qad", "specific"):
                    assert p["left"] == "قد"
                p.update(
                    actual=actual, expected=price(p["guess"]), observed=price(actual)
                )
                if p["expected"]:
                    assert int(p["expected"]) - int(price(p["donor"])) == int(
                        p["change"]
                    )
        if k in test:
            check = [q for n, w in ps.items() for q in key_trials(g, k, n, w)]
            for r, q in zip(test.pop(k), check, strict=True):
                assert all(r[key] == v for key, v in q.items())
                n, x = map(int, r["at"].split("."))
                x -= 1
                w = ps[n]
                r.update(
                    actual=w[x],
                    actual_name=w[x + 2],
                    actual_end=" ".join(w[x + 3 : x + 5]),
                )
                if r["test"] == "suffix":
                    assert r["actual_name"] == r["name"]
    assert not todo and not test
    return pairs, keys


def compare(rows, c):
    wins = losses = together = 0
    for p in rows:
        ok = p["actual"] == p["guess"]
        ref = p["actual"] == p[c]
        if ok and ref:
            together += 1
        elif ok:
            wins += 1
        elif ref:
            losses += 1
    n = wins + losses
    # Exact paired sign tail P(X >= wins) = P(X <= losses) under p=1/2.
    coefficient = total = 1
    for i in range(1, losses + 1):
        coefficient = coefficient * (n - i + 1) // i
        total += coefficient
    return dict(
        hits=together + losses,
        wins=wins,
        losses=losses,
        together=together,
        tail=total / 2**n,
    )


def score(rows):
    priced = [p for p in rows if p["expected"] and p["observed"]]
    return dict(
        n=len(rows),
        works=len({p["id"] for p in rows}),
        masks=len({p["mask"] for p in rows}),
        exact=sum(p["actual"] == p["guess"] for p in rows),
        either=sum(p["actual"] in (p["short"], p["long"]) for p in rows),
        comparable=len(priced),
        equal=sum(p["expected"] == p["observed"] for p in priced),
        control={c: compare(rows, c) for c in CONTROLS},
    )


def summarize(rows):
    return dict(
        all=score(rows),
        first=score(list(first(rows, "id"))),
        local=score(list(first(rows, "mask"))),
    )


def key_score(rows):
    named = rows[0]["test"] == "context"
    v = m = z = e = 0
    for r in rows:
        a = r["actual"] == r["guess"]
        b = r["name"] == r["actual_name"]
        c = r["end"] == r["actual_end"]
        v += a
        m += b
        z += c
        e += a and b and c
    return dict(
        n=len(rows),
        works=len({r["id"] for r in rows}),
        verb=v,
        name=m if named else None,
        end=z,
        joint=e,
    )


def aggregate(pairs, keys):
    parts = defaultdict(list)
    for r in pairs:
        for mark in ("full", "strict", "unmarked"):
            if mark != "full" and r[mark] != "1":
                continue
            name = "_".join((r["test"], r["source"], mark))
            parts[name].append(r)
            parts[name + "_" + r["change"]].append(r)
    which = defaultdict(list)
    for q in keys:
        name = q["test"] + "_" + q["category"]
        which[name].append(q)
        if q["unmarked"] == "1":
            which[name + "_unmarked"].append(q)
    return dict(
        words={name: summarize(rows) for name, rows in parts.items()},
        key={
            name: dict(all=key_score(rows), first=key_score(list(first(rows, "id"))))
            for name, rows in which.items()
        },
    )


def run(opt):
    pairs, keys = open_answers(opt)
    for prefix, rows, fields in (
        ("pair", pairs, "id at test source width actual observed expected"),
        ("key", keys, "id at test actual actual_name actual_end"),
    ):
        j.save_zip(
            opt.out / (prefix + "-answers.csv.gz"),
            [{f: r[f] for f in fields.split()} for r in rows],
        )
    result = aggregate(pairs, keys)
    j.save(opt.out / "pair-scores.json", result)
    for name, s in result["words"].items():
        if name.count("_") != 2:
            continue
        e = s["first"]
        print(
            name,
            e["exact"],
            "/",
            e["n"],
            "or",
            e["control"]["ordinary"]["hits"],
            "either",
            e["either"],
        )
    for name, s in result["key"].items():
        print(name, s["all"])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    run(args())
