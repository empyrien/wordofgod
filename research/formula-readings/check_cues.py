"""Exact sign enumeration for the small number of informative independent families."""

import csv
import sys
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path

from numeral_advice import write


def check(d):
    with (d / "other-cues-pairs.csv").open() as f:
        x = list(csv.DictReader(f))
    with (d / "other-cues-reuse.csv").open() as f:
        y = list(csv.DictReader(f))
    g = Counter()
    arms = Counter()
    amounts = Counter()
    for r in x:
        sign = {"cue": 1, "comparison": -1}[r["arm"]]
        keys = [s for s in y if (s["pair"], s["arm"]) == (r["pair"], r["arm"])]
        n = len(set(t["family"] for t in keys))
        assert n == int(r["introduced"])
        q = Fraction(n, int(r["denominator"]))
        assert abs(float(q) - float(r["rate"])) < 1e-10
        amounts[r["arm"]] += q
        g[r["family"]] += sign * q
        arms[r["pair"], r["arm"]] += 1
    assert all(arms[k, a] == 1 for k in {r["pair"] for r in x} for a in ("cue", "comparison"))
    m = len(x) // 2
    s = sum(g.values())
    z = [v for v in g.values() if v]
    if len(z) > 20:
        raise ValueError("Exact enumeration reserved for this small study")
    values = Counter(
        sum(t * u for t, u in zip(sign, z)) for sign in product((-1, 1), repeat=len(z))
    )
    p = Fraction(sum(v for u, v in values.items() if u >= s), sum(values.values()))
    print(m, len(g), len(z), amounts["cue"] / m, amounts["comparison"] / m, p)
    write(
        d,
        "other-cues-exact",
        "difference count observed_or_larger",
        [[str(k / m), v, int(k >= s)] for k, v in sorted(values.items())],
    )


if __name__ == "__main__":
    check(Path(sys.argv[1]))
