"""Identify the address of unfamiliar prose with no target words and count failures."""

from pathlib import Path
from collections import defaultdict
from statistics import median
import sys
import numpy as np
from distance_model import HERE
from distance_joins import arrays
from distance_windows import uniform, single, exact, steps, path
from distance_cases import ORDERS, CHANGES
from read_screen import load
from number_lookup import write

BANDS = ("starts", "records", "families")
TYPES = ("total15", "total45", "sustained45", "drift45")


def read_background(folder):
    data = {}
    window = load(HERE / "distance-windows.json")
    for name in TYPES:
        ref = (
            window["drift"]["BH"]
            if name == "drift45"
            else next(
                t
                for t in window["statistics"]
                if t["author"] == "BH"
                and t["peak"]["step"] == 7
                and t["method"] + str(t["peak"]["words"]) == name
            )
        )
        sets = {u: np.load(Path(folder) / f"{name}-{u}.npy") for u in BANDS}
        for a in sets.values():
            assert a[-1] == ref["maximum"] and np.all(a[1:] >= a[:-1])
        assert ref["n"] == len(sets["starts"])
        data[name] = sets
    return data


def background(r, control):
    return {u: int(len(a) - np.searchsorted(a, r)) for u, a in control.items()}


def assess(row, a, target, ref, method, scanned, routes=None):
    n = row["length"]
    j = int(np.argmax(scanned))
    code = int(routes[j]) if routes is not None else None
    best = path(j, steps(n, code))
    recovered = len(set(target).intersection(best))
    planted = exact(a, target[0], row["true_steps"])
    points = int(scanned[j])
    at = int(scanned[target[0]])
    if method.startswith("sustained"):
        adjust = [exact(a, target[i], steps(15)) for i in (0, 15, 30)]
        planted = min(adjust)
        assert points == min(exact(a, best[i], steps(15)) for i in (0, 15, 30))
    else:
        assert points == exact(a, j, steps(n, code))
    if method.startswith("drift"):
        assert row["change"] in ("added", "omitted") and planted <= at
    elif row["change"] not in ("added", "omitted"):
        assert planted == at
    else:
        # A straight path in a damaged copy cannot contain all 45 chosen positions.
        assert recovered < n
        planted = None
    return dict(
        peak=points,
        first=j + 1,
        drift=code,
        peak_ties=int((scanned == points).sum()),
        shared=recovered,
        starts=int(len(scanned)),
        correct_start_score=at,
        above_start=int((scanned > at).sum()),
        ties_at_start=int((scanned == at).sum()),
        gold=planted,
        above_gold=int((scanned > planted).sum()) if planted is not None else None,
        gold_background=background(planted, ref[method]) if planted is not None else None,
        start_background=background(at, ref[method]),
    )


def score(row, a, ref):
    n = row["length"]
    target = path(row["start"] - 1, row["true_steps"])
    p = uniform(a[:, 5], 7, n)
    full = "total" + str(n)
    result = {full: assess(row, a, target, ref, full, p)}
    if n == 45:
        if row["change"] in ("added", "omitted"):
            s, t = single(a)
            result["drift45"] = assess(row, a, target, ref, "drift45", s, t)
        else:
            u = uniform(a[:, 5], 7, 15)
            s = np.minimum.reduce([u[t : t + len(p)] for t in (0, 105, 210)])
            result["sustained45"] = assess(row, a, target, ref, "sustained45", s)
    return dict(
        **{k: row[k] for k in ("id", "kind", "language", "length", "host", "change", "start")},
        scores=result,
    )


def count(data, method):
    n = int(method[-2:])
    p = [v["scores"][method] for v in data]
    truth = [q for q in p if q["gold"] is not None]
    return dict(
        n=len(p),
        exact=sum(q["shared"] == n for q in p),
        exact_unique=sum(q["shared"] == n and q["peak_ties"] == 1 for q in p),
        substantial=sum(5 * q["shared"] >= 4 * n for q in p),
        half=sum(2 * q["shared"] >= n for q in p),
        same_start=sum(q["first"] == v["start"] for q, v in zip(p, data)),
        median_overlap=median(q["shared"] for q in p),
        median_rank_at_start=median(1 + q["above_start"] for q in p),
        truth_testable=len(truth),
        beats_all=sum(q["gold_background"]["starts"] == 0 for q in truth) if truth else None,
        median_records_ge=median(q["gold_background"]["records"] for q in truth)
        if truth
        else None,
        median_starts_ge=median(q["gold_background"]["starts"] for q in truth) if truth else None,
    )


def orders(lookup, measure):
    output = {}
    for trial in ORDERS[1:]:
        pairs = [
            (a["intact"]["scores"][measure]["gold"], a[trial]["scores"][measure]["gold"])
            for a in lookup.values()
        ]
        output[trial] = dict(
            n=len(pairs),
            intact_higher=sum(x > y for x, y in pairs),
            same=sum(x == y for x, y in pairs),
            lower=sum(x < y for x, y in pairs),
            median_delta=median(x - y for x, y in pairs),
        )
    return output


def summary(data):
    ans = {}
    for subtype in (
        "overall",
        "new",
        "source",
        "ar",
        "fa",
        "ar_source",
        "ar_new",
        "fa_source",
        "fa_new",
        "story",
        "formal",
    ):
        select = []
        for r in data:
            group = "source" if r["kind"] == "source" else "new"
            if subtype in (
                "overall",
                group,
                r["kind"],
                r["language"],
                r["language"] + "_" + group,
            ):
                select.append(r)
        out = {}
        for name in TYPES:
            effective = [r for r in select if name in r["scores"]]
            c = {}
            by = defaultdict(dict)
            for row in effective:
                by[row["id"]][row["change"]] = row
            for state in CHANGES:
                ss = [r for r in effective if r["change"] == state]
                if ss:
                    c[state] = count(ss, name)
            if name != "drift45":
                c["paired"] = orders(by, name)
            out[name] = c
        ans[subtype] = out
    return ans


def report(root):
    _, meta, a, _ = arrays(root)
    controls = load(HERE / "distance-cases.json")["rows"]
    ref = read_background(root)
    main = []
    assert len(controls) == 480
    for i, (k, g, n, start) in enumerate(meta[-480:]):
        assert k == str(i)
        main.append(score(controls[i], a[start : start + n], ref))
    for r in main:
        if "drift45" in r["scores"]:
            # With the right shift, all 44 individual joins must be identical to intact.
            base = next(
                q
                for q in main
                if q["id"] == r["id"] and q["length"] == 45 and q["change"] == "intact"
            )
            assert r["scores"]["drift45"]["gold"] == base["scores"]["total45"]["gold"]
    return dict(
        bands={k: {m: len(a) for m, a in z.items()} for k, z in ref.items()},
        summary=summary(main),
        rows=main,
        note="Only test copies. Shared counts overlap of absolute selected positions, including the shifted positions after one extra or absent word. The score at the true start can differ from the score of the intended words if change location is unknown. A strictly regular route has no gold in a disrupted text. Background counts include ties with each unmodified start, work and family maximum in BH. Changed-step searches use the best of all valid shifted routes at each start. Drift code 2j is the change to six after the (j+1)th word, 2j+1 the change to eight. No change in the historical text is implied.",
    )


if __name__ == "__main__":
    write(report(sys.argv[1]), sys.argv[2])
