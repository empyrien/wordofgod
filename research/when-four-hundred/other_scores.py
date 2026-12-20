"""Raw comparison, disjoint spelling frames, and leave-one-work-out verbal expectations."""

from itertools import groupby
from collections import Counter
from dots import first
from horizon import V
from horizon_scores import tally
from score import sign_tail


def inspect(rows):
    z = list(first(rows))
    a = []
    for r in z:
        a.append(
            r
            | {
                k + "_hit": int(r["actual"] == r[k])
                for k in ("literal", "sun", "near", "outside", "inside")
            }
            | dict(plus=int(r["actual"] == V["+"]), minus=int(r["actual"] == V["-"]))
        )
    result = tally(
        a,
        "hit",
        ("plus", "minus", "literal_hit", "sun_hit", "outside_hit", "inside_hit"),
    )
    result["near"] = tally([r for r in a if r["near"]], "hit", ("near_hit",))
    result["table"] = Counter(r["sign"] + " " + r["actual"] for r in a)
    result["sun_only"] = Counter(r["actual"] for r in a if r["z"].endswith("شمس"))
    result["ledgers"] = Counter(r["ledger"] or "none" for r in a)
    for k in ("adjacent_word", "relaxed_word"):
        common = [r for r in rows if r[k]]
        for key, group in [("all", common), ("first", list(first(common)))]:
            answers = Counter((r["hit"], int(r[k] == r["guess"])) for r in group)
            x, y = answers[1, 0], answers[0, 1]
            result[k + "_" + key] = dict(
                n=len(group),
                right=x + answers[1, 1],
                ordinary=y + answers[1, 1],
                wins=x,
                losses=y,
                p=sign_tail(x, y),
            )
    return result


def metrics(rows):
    out = {}
    for panel, rs in groupby(
        sorted(rows, key=lambda r: r["panel"]), key=lambda r: r["panel"]
    ):
        cells = list(rs)
        h = [r for r in cells if r["end"] == "horizon"]
        seen = set()
        unique = []
        for r in h:
            if r["masked"] not in seen:
                unique.append(r)
            seen.add(r["masked"])
        out[panel] = dict(
            all=inspect(h),
            unique=inspect(unique),
            novel=inspect([r for r in h if not r["full"]]),
            new_frame=inspect([r for r in h if not r["reuse"]]),
            no_sun=inspect([r for r in h if not r["z"].endswith("شمس")]),
            sun=inspect([r for r in h if r["z"].endswith("شمس")]),
            no_ledger=inspect([r for r in h if not r["ledger"]]),
            other=inspect([r for r in cells if r["end"] == "wider"]),
            time=inspect(cells),
        )
    return out
