"""Are the extremes in fixed positions? See magnitude-plan.md."""

from collections import Counter
from pathlib import Path
import json
from chart import VALUE, TARGET, FIRST
from gate_month import SEVEN
from materials import load
from materials import save
from itertools import product
import sys

OUT = Path(__file__).parent / "results/magnitude.json.gz"


def label(v):
    low, high = min(v), max(v)
    ok = v.count(low) == 1 and v.count(high) == 1
    first = (
        "high"
        if v[0] == high and v.count(high) == 1
        else "low"
        if v[0] == low and v.count(low) == 1
        else "middle"
    )
    last = (
        "high"
        if v[-1] == high and v.count(high) == 1
        else "low"
        if v[-1] == low and v.count(low) == 1
        else "middle"
    )
    return dict(
        first=first,
        last=last,
        both="down"
        if ok and (high, low) == (v[0], v[-1])
        else "up"
        if ok and (low, high) == (v[0], v[-1])
        else "neither",
        direction="down" if v[0] > v[-1] else "up" if v[0] < v[-1] else "equal",
        full="down"
        if all(b < a for a, b in zip(v, v[1:]))
        else "up"
        if all(a < b for a, b in zip(v, v[1:]))
        else "neither",
    )


def case(pool):
    stats = {}
    for author, clean, name in product(["BB", "BH", "both"], [0, 1], [0, 1]):
        rows = sorted(
            {
                tuple(r["seq"])
                for r in pool
                if len(r["seq"]) >= 3
                and (not clean or not SEVEN.intersection(r["seq"]))
                and (not name or r["name"])
                and (author == "both" or r["source"][0].startswith(author))
            }
        )
        report = {}
        for key in ("value", "index"):
            v = [label([VALUE[i] for i in s] if key == "value" else s) for s in rows]
            report[key] = {k: Counter(e[k] for e in v) for k in label([1, 2])}
        stats[f"{author}_{clean}_{name}"] = dict(lists=rows, **report)
    return stats


def run():
    obj = load(OUT.with_name("start-title.json.gz"))
    tests = {}
    for s in [TARGET, FIRST]:
        for alif, double in product([0, 1], repeat=2):
            vals = [
                VALUE[i]
                - (9 if alif and i in (6, 28) else 0)
                + (double * {7: 30, 8: 7}.get(i, 0))
                for i in s
            ]
            tests[f"{len(s)}_{alif}_{double}"] = dict(values=vals, **label(vals))
            assert label(vals)["both"] == "down"
    return dict(
        local=tests,
        strict=case(obj["strict"]["examples"]),
        wide=case(obj["wide"]["examples"]),
    )


if __name__ == "__main__":
    x = run()
    if "--save" in sys.argv:
        save(OUT, x)
    assert json.loads(json.dumps(x)) == load(OUT)
    print("Confirmed", OUT.name)
