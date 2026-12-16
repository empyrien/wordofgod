"""Assess ordered phrase joins. The labels for the reading test are made separately."""

from collections import Counter
from hashlib import sha256
from pathlib import Path
from statistics import median
import sys, json

from number_lookup import write
from intact_spans import payload, load, save, fetch, load_pieces
from distance_model import training, SCALE
from intact_scores import verify, score, simulation, controls


def summarize(rows):
    if not rows:
        return {}
    n = len(rows)
    return dict(
        n=n,
        observed=sum(x["observed"] for x in rows),
        joins=n * 5,
        expected_times_six=sum(x["directed_sum"] for x in rows),
        internal=sum(x["internal_sum"] for x in rows),
        internal_joins=sum(x["internal_count"] for x in rows),
        above_expected=sum(x["observed"] * 6 > x["directed_sum"] for x in rows),
        observed_vs_reverse=dict(
            Counter(
                "greater"
                if r["observed"] > r["reversed"]
                else "tie"
                if r["observed"] == r["reversed"]
                else "lower"
                for r in rows
            )
        ),
        unique_first=sum(not x["better"] and x["tied"] == 1 for x in rows),
        first=sum(not x["better"] for x in rows),
        all_tied=sum(x["tied"] == 720 for x in rows),
        upper_5_percent_including_ties=sum(x["better"] + x["tied"] <= 36 for x in rows),
        median_midrank=median([x["better"] + (1 + x["tied"]) / 2 for x in rows]),
    )


def run(paths, dump):
    source = load("intact-spans.json.gz")
    model, stats = training(paths[:2])
    prior = json.loads(Path(__file__).with_name("distance-model.json").read_text())
    assert all(stats[k] == prior[k] for k in stats)
    assert verify(model)
    print("Trained and verified", flush=True)
    positive = controls(model, paths[0])
    by_type = {}
    for length in ("three", "singles"):
        by_type[length] = {}
        for kind in ["all", "source", "composed", "ar", "fa"]:
            by_type[length][kind] = summarize(
                [
                    p[length]
                    for p in positive
                    if kind == "all"
                    or (kind == "composed" and p["kind"] != "source")
                    or kind in (p["language"], p["kind"])
                ]
            )
    panels = source["panels"]
    by_pin = fetch(paths, panels)
    results = {}
    archive = {}
    for label, s in panels.items():
        print(label, s["blocks"], flush=True)
        rows = []
        points = []
        extra = {}
        for r in s["chosen"]:
            pieces = load_pieces(r, by_pin[r["pin"]])
            prev = len(rows)
            for i in range(r["blocks"]):
                vs = pieces[i * 6 : i * 6 + 6]
                d, a = score(model, vs)
                points.append(a)
                rows.append(
                    dict(
                        pin=r["pin"],
                        family=r["family"],
                        block=i + 1,
                        first_piece=i * 6 + 1,
                        words=sum(map(len, vs)),
                        **d,
                    )
                )
            extra[r["pin"]] = summarize(rows[prev:])
        assert len(rows) == s["blocks"]
        archive[label] = rows
        research = label[1:] in ("BH", "BB")
        selected = []
        used = set()
        for r in sorted(rows, key=lambda row: (-row["observed"], row["pin"], row["block"])):
            if r["family"] in used:
                continue
            used.add(r["family"])
            selected.append(r)
            if len(selected) == 3:
                break
        counts = {k: v for k, v in s.items() if k not in ("chosen", "other_eligible")}
        results[label] = dict(
            coverage=counts,
            summary=summarize(rows),
            randomization=simulation(points, research),
            leading=selected,
            by_record=extra,
        )
    save(archive, dump)
    return dict(
        scale=SCALE,
        span_check=source["check"],
        hash_uncompressed={
            k: sha256(payload(v)).hexdigest() for k, v in [("spans", source), ("blocks", archive)]
        },
        positive_summary=by_type,
        positive=positive,
        panels=results,
    )


if __name__ == "__main__":
    write(run(sys.argv[1:4], sys.argv[4]), sys.argv[5])
