"""Report all submitted choices, including disputed edits and successful alternatives."""

import sys
from collections import Counter, defaultdict
from statistics import mean
from pathlib import Path

from blind import results
from patterns import LABELS
from sample_texts import table, write


def run(out):
    grades = {k: v for s in LABELS for k, v in results(out, s).items()}
    selected = {r["id"]: r for r in table(out, "targets")}
    selected_width = {r["item"]: r for s in LABELS for r in table(out, s + "-choices")}
    conditions = [
        ("both", None, None),
        ("A", "set", "A"),
        ("B", "set", "B"),
        ("ar", "lang", "ar"),
        ("fa", "lang", "fa"),
    ]
    details = []
    for row in table(out, "matches"):
        t, item = row["target"], row["item"]
        good = grades[item, "edit"]["pass"]
        other = grades.get((item, "comparison"), {}).get("pass", "")
        attr = selected[t]
        direct = int(row["hits"])
        another = int(row["other_hits"] or 0)
        options = int(row["alternatives"])
        q = selected_width[item]
        details.append(
            dict(
                item=item,
                target=t,
                set=attr["set"],
                lang=attr["lang"],
                good=good,
                other=other,
                sources=direct,
                matched=int(direct > 0),
                families=int(row["families"]),
                without_shared=int(int(row["excluding_shared"]) > 0),
                other_covered=int(another > 0) if other != "" else "",
                alternatives=options,
                covered=int(row["alternatives_hit"]),
                not_shared=int(row["alternatives_excluding_shared"]),
                loss=int(q["loss"]),
                sumloss=int(q["sumloss"]),
            )
        )
    attrs = list(details[0])
    write(out, "readability", " ".join(attrs), [[r[c] for c in attrs] for r in details])
    summaries = []
    joint = []
    lengths = []
    for name, field, value in conditions:
        pool = [r for r in details if not field or r[field] == value]
        eligible = [r for r in pool if r["other"] != ""]
        for language_set, entries in [
            ("all", eligible),
            ("approved", [r for r in eligible if r["good"]]),
            ("exclusive", [r for r in eligible if r["good"] and not r["other"]]),
        ]:
            if not entries:
                continue
            by = defaultdict(list)
            for r in entries:
                real = r["matched"]
                alt = r["other_covered"]
                by[r["target"]].append(
                    [
                        real,
                        r["covered"] / r["alternatives"],
                        r["without_shared"],
                        r["not_shared"] / r["alternatives"],
                        alt,
                    ]
                )
            avg = list(map(mean, zip(*(list(map(mean, zip(*v))) for v in by.values()))))
            summaries.append(
                [
                    name,
                    language_set,
                    len(by),
                    len(entries),
                    sum(r["matched"] for r in entries),
                    sum(r["other_covered"] for r in entries),
                    sum(r["matched"] and not r["other_covered"] for r in entries),
                    sum(r["other_covered"] and not r["matched"] for r in entries),
                    sum(r["without_shared"] for r in entries),
                    *avg,
                ]
            )
        for condition in ("good", "other"):
            which = "matched" if condition == "good" else "other_covered"
            for approved in (1, 0):
                keep = [r for r in pool if r[condition] == approved]
                joint.append([name, condition, approved, len(keep), sum(r[which] for r in keep)])
        accepted = [r for r in eligible if r["good"]]
        if accepted:
            lengths.append(
                [
                    name,
                    len(accepted),
                    sum(r["loss"] == 0 for r in accepted),
                    mean(r["loss"] for r in accepted),
                    mean((r["sumloss"] - r["loss"]) / r["alternatives"] for r in accepted),
                ]
            )
    write(
        out,
        "match-summary",
        "sample screen targets n hits comparison edit_only other_only without_shared "
        "rate mean_other_orders rate_excluding_shared mean_orders_excluding_shared rate_comparison",
        summaries,
    )
    write(out, "reading-totals", "sample arm passed n matched", joint)
    write(out, "gap-letters", "sample n perfect mean_loss others_loss", lengths)
    if (out / "order-test.csv").exists():
        checks = [r for r in table(out, "order-test") if r["sample"] == "joint"]
        top = next(r for r in summaries if r[0:2] == ["both", "approved"])
        assert len(checks) == 1 and abs(float(checks[0]["difference"]) - (top[9] - top[10])) < 1e-9
    print("Approved, hits", Counter((r["good"], r["matched"]) for r in details))
    for r in summaries[:3]:
        print(r)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
