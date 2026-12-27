"""Score the frozen panels and isolated judgments.
python3 -B score_stages.py OUT
"""

import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

from numeral_advice import write

D = Path(__file__).parent / "data"


def rows(k):
    return list(csv.DictReader((D / (k + ".csv")).open()))


def pop(r):
    return (
        "ordinary" if r["source"] in ("ar", "fa") else "shifted" if int(r["shift"]) else "selected"
    )


def main(out):
    out.mkdir(exist_ok=True, parents=True)
    jobs = {r["review"]: r for r in rows("stage-attempts")}
    ix = {r["packet"]: r for r in rows("stage-blind")}
    assert len(jobs) == 173 and len(ix) == 27
    mapping = {(r["unit"], r["line"]): r for r in rows("apart-map")}
    g = defaultdict(dict)
    choices = {}
    report = []
    table = []
    tot = defaultdict(Counter)
    for r in rows("stage-readers"):
        i, t, n = r["packet"], r["task"], r["review"]
        assert jobs[n]["packet"] == i and jobs[n]["task"] == t
        if r["status"] == "budget":
            continue
        assert (i, t) not in choices
        choices[i, t] = r
    assert len(choices) == 54
    for r in rows("apart-readers"):
        u, n = r["unit"], r["review"]
        assert jobs[n]["packet"] == u
        if jobs[n]["status"] == "budget":
            continue
        item = mapping[u, r["line"]]
        key = item["packet"], int(item["option"])
        assert u[0] not in g[key]
        g[key][u[0]] = r
    assert len(g) == 540 and all(len(t) == 2 for t in g.values())
    for i, x in ix.items():
        k = int(x["key"])
        p = pop(x)
        panels = [choices[i, t] for t in ("continuity", "syntax")]
        points = [r["choice"] for r in panels]
        win = sum(a == f"{k:02}" for a in points)
        clean = all(r["initial"] == r["review"] and r["status"] == "success" for r in panels)
        per = []
        for j in range(1, 21):
            a, b = [g[i, j][c] for c in "SG"]
            z = a["grade"] + b["grade"]
            assert "missing" not in z
            first = all(t["review"] == t["initial"] for t in (a, b))
            left = right = 0
            if z == "YY":
                left = max(int(t["start"]) for t in (a, b))
                right = min(int(t["end"]) for t in (a, b))
            qualify = right - left >= 7
            table.append(
                [
                    i,
                    j,
                    p,
                    int(j == k),
                    a["review"],
                    b["review"],
                    z,
                    int(first),
                    left,
                    right,
                    int(qualify),
                ]
            )
            per.append((z, int(first), int(qualify)))
            for group in ["all", "original"] if first else ["all"]:
                bucket = tot[p, "key" if j == k else "other", group]
                bucket["n"] += 1
                bucket["sense"] += z[0] == "Y"
                bucket["grammar"] += z[1] == "Y"
                bucket["both"] += z == "YY"
                bucket["shared"] += qualify
                bucket["partial_both"] += all(q in "PY" for q in z)
        report.append(
            [
                i,
                x["work"],
                x["shift"],
                p,
                k,
                *points,
                win,
                int(clean),
                *per[k - 1],
                sum(r[2] for j, r in enumerate(per, 1) if j != k),
            ]
        )
    write(
        out,
        "stage-outcomes",
        "packet work shift group key meaning syntax hits clean grades first shared others",
        report,
    )
    write(
        out,
        "apart-line",
        "packet option group key sense grammar grades first left right shared",
        table,
    )
    f = "n sense grammar both shared partial_both"
    write(
        out,
        "apart-results",
        "group position exposure " + f,
        [[*k, *(t[n] for n in f.split())] for k, t in sorted(tot.items())],
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
