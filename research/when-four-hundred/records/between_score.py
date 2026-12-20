"""Reveal recipient and speech forecasts. Recheck gate answers in matched surroundings."""

from collections import defaultdict, Counter
from between import (
    args,
    save,
    save_zip,
    saved_zip,
    table,
    panels,
    checks,
    gates,
    mode,
    signature,
    value,
    ONE,
    MANY,
    OPEN,
    FULL,
)
from gate_score import tail


def open_all(opt):
    previous = saved_zip(opt.out / "middle-guesses.csv.gz")
    ex, *_ = gates(opt.out)
    seen = saved_zip(opt.out / "gate-guesses.csv.gz")
    gold = saved_zip(opt.out / "gate-answers.csv.gz")
    gate = defaultdict(list)
    for r, a in zip(seen, gold, strict=True):
        if r["test"] == "gate" and r["panel"] == "BH" and r["known"] == "0":
            gate[r["id"]].append(r | a)
    allgate = []
    ans = []
    for g, k, ps, lang in panels(opt):
        pars = list(ps.values())
        for r in table(g, k, ps, lang, ex):
            old = previous[len(ans)]
            for name, x in r.items():
                if name in (
                    "earlier",
                    "para",
                    "work",
                    "strict",
                    "library",
                    "ordinary",
                    "five",
                ):
                    continue
                assert str(x) == old[name]
            w = pars[int(r["no"]) - 1]
            y = w[int(r["at"].rsplit(".", 1)[-1]) - 1]
            ans.append(
                dict(id=k, at=r["at"], test=r["test"], actual=y, price=value(y) or "")
            )
        for r in gate.get(k, []):
            w = pars[int(r["no"]) - 1]
            j = int(r["at"].split(".")[1]) - 1
            assert w[j] == r["actual"] and w[j + 1] == r["cue"]
            sig = signature(" ".join(w[max(0, j - 2) : j] + ["_"] + w[j + 1 : j + 3]))
            a = w[j - 1] if j else ""
            allgate.append(r | dict(pre=a, local=sig))
    assert len(ans) == len(previous)
    return previous, ans, allgate


def tiers(r):
    test = r["test"]
    if test == "after":
        yield test
        yield f"{test}_{r['cue']}_{r['gap']}"
        yield f"{test}_{r['cue']}_{r['gap']}_{r['kind']}"
    elif test == "speech":
        yield test
        if r["kind"]:
            yield test + "_" + r["kind"]
    else:
        yield test
        yield test + "_" + r["cue"]
        yield test + "_" + r["gap"]
        yield test + "_" + r["cue"] + "_" + r["gap"]


def panels_for(r):
    p = r["panel"]
    if p != "BH":
        yield p
        return
    if r["known"] == "1":
        yield "known"
        return
    yield "BH"
    if not r["earlier"]:
        yield "unmarked"
    if r["strict"] == "1":
        yield "strict"


def unique(rr, key="id"):
    used = set()
    for r in rr:
        if r[key] not in used:
            used.add(r[key])
            yield r


def examine(rows, gate=False):
    x = [q["actual"] for q in rows]
    if gate:
        options = dict(
            number=[r["model"] for r in rows],
            simple=[OPEN] * len(rows),
            other=[FULL] * len(rows),
            bb=[r["ordinary"] for r in rows],
            learned=[r["learned"] for r in rows],
        )
    else:
        options = {
            name: [r[name] for r in rows] for name in ("guess", "other", "ordinary")
        }
        if rows[0]["test"] == "speech":
            options["copy"] = [r["cue"] for r in rows]
        elif rows[0]["test"] != "after":
            for q in [OPEN, FULL, "ليفتح", "افتح"]:
                options[q] = [q] * len(rows)
    results = {}
    for name, choices in options.items():
        results[name] = sum(a == b for a, b in zip(x, choices, strict=True))
    core = options["number" if gate else "guess"]
    choices = {}
    for name, y in options.items():
        if y is core:
            continue
        a = sum(p == q and p != r for p, q, r in zip(x, core, y, strict=True))
        b = sum(p == r and p != q for p, q, r in zip(x, core, y, strict=True))
        choices[name] = dict(won=a, lost=b, p=tail(a, b))
    out = dict(
        n=len(rows), works=len({r["id"] for r in rows}), right=results, paired=choices
    )
    if not gate:
        for col in ("target", "alternative"):
            out[col] = sum(str(r["price"]) == r[col] and bool(r[col]) for r in rows)
    return out


def grade(rr, gate=False):
    return {
        name: examine(seq, gate)
        for name, seq in [
            ("all", rr),
            ("first", list(unique(rr))),
            ("contexts", list(unique(rr, "local" if gate else "mask"))),
        ]
    }


def original(rows):
    totals = defaultdict(Counter)
    own = defaultdict(Counter)
    for r in rows:
        key = r["cue"], r["near"]
        totals[key][r["actual"]] += 1
        own[r["id"], key][r["actual"]] += 1
    stats = defaultdict(list)
    matched = defaultdict(lambda: defaultdict(list))
    for r in sorted(rows, key=lambda r: (r["id"], tuple(map(int, r["at"].split("."))))):
        key = r["cue"], r["near"]
        r["learned"] = mode(totals[key] - own[r["id"], key])
        for c in (False, True):
            if c and r["actual"] not in {OPEN, FULL}:
                continue
            label = "conditional" if c else "open"
            if r["pre"] and r["near"]:
                matched[label, r["pre"], r["near"]][r["cue"]].append(r)
            for prefix in ["all", "by"] if r["pre"] == "به" else ["all"]:
                s = label + "_" + prefix
                stats[s].append(r)
                if not r["earlier"]:
                    stats[s + "_unmarked"].append(r)
                if r["strict"] == "1":
                    stats[s + "_strict"].append(r)
    pairs = []
    for (label, pre, post), lists in sorted(matched.items()):
        found = next(
            ((u, v) for u in lists[ONE] for v in lists[MANY] if u["id"] != v["id"]),
            None,
        )
        if not found:
            continue
        a, b = found
        x, y = a["actual"], b["actual"]
        diff = "" if value(x) is None or value(y) is None else value(y) - value(x)
        pairs.append(
            dict(
                scope=label,
                before=pre,
                after=post,
                first=a["id"],
                left=a["at"],
                first_word=x,
                prior_left=a["earlier"],
                second=b["id"],
                right=b["at"],
                second_word=y,
                prior_right=b["earlier"],
                delta=diff,
                exact=int((x, y) == (OPEN, FULL)),
                reverse=int((x, y) == (FULL, OPEN)),
            )
        )
    # stats must follow the original paragraph order within the work.
    return {s: grade(seq, True) for s, seq in stats.items()}, pairs


def main(opt):
    old, ans, gate = open_all(opt)
    save_zip(opt.out / "middle-answers.csv.gz", ans)
    panels0 = defaultdict(lambda: defaultdict(list))
    for r, a in zip(old, ans, strict=True):
        for name in panels_for(r):
            for label in tiers(r):
                panels0[name][label].append(r | a)
    results = {
        p: {q: grade(v) for q, v in table0.items()} for p, table0 in panels0.items()
    }
    revisit, pairs = original(gate)
    save_zip(opt.out / "middle-pairs.csv.gz", pairs)
    # Retain the following-word counts for both outcomes and the alternatives.
    freq = Counter((r["cue"], r["near"], r["actual"]) for r in gate)
    save_zip(
        opt.out / "middle-heads.csv.gz",
        [
            dict(gate=x, following=y, before=z, n=tot)
            for (x, y, z), tot in sorted(freq.items())
        ],
    )
    save(opt.out / "middle-results.json", dict(main=results, earlier=revisit))
    for label in ["before", "god", "space", "after_يفتح_1", "speech"]:
        q = results["BH"][label]["first"]
        print(label, q["n"], q["right"])
    print(Counter((a["scope"], a["exact"], a["reverse"]) for a in pairs))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    checks()
    main(args())
