"""Recover dispersed positive passages by their planted shared frames."""

from hashlib import sha256
import json
from pathlib import Path
import sys

from distance_cases import build, excerpts, reservations
from distance_model import SCALE, training
from intact_carriers import anchors, block_scores, plant
from intact_spans import REQUIRE, payload
from number_lookup import write


HERE = Path(__file__).resolve().parent
ORDERS = {"ordinary": (0, 1, 2, 3, 4, 5), "exchanged": (0, 4, 2, 3, 1, 5)}


def check_placement(model, extract, words, ps, width, pieces, tags, hurdle):
    modified, starts, targets = plant(words, ps, width, pieces, tags, "dispersed")
    triggers = extract(modified, starts, width)
    exact = [span in triggers.get(tag, []) for tag, span in zip(tags, targets)]
    intended = None
    if len(set(tags)) == 1 and all(exact):
        selections = triggers[tags[0]]
        at = selections.index(targets[0])
        if selections[at : at + 6] == targets:
            intended = at

    result = dict(
        sha256=sha256(payload([modified, starts])).hexdigest(),
        target_spans=targets,
        recovered=exact,
        all_recovered=all(exact),
        sliding_start=intended,
        score=None,
        eligible=None,
        above_BH=None,
    )
    if intended is not None:
        _, scores, eligible, inherited = block_scores(model, modified, targets)
        observed = int(scores[1, 0])
        result.update(
            score=observed,
            eligible=bool(eligible[0]),
            above_BH=bool(eligible[0] and (hurdle is None or observed > hurdle)),
            inherited_joins=inherited.tolist(),
        )
    return result


def compare_orders(results):
    ordinary = results["ordinary"]
    exchanged = results["exchanged"]
    assert ordinary["target_spans"] == exchanged["target_spans"]
    comparable = ordinary["score"] is not None and exchanged["score"] is not None
    comparable_eligible = comparable and ordinary["eligible"] and exchanged["eligible"]
    return dict(
        both_scored=comparable,
        both_eligible=comparable_eligible,
        ordinary_higher=ordinary["score"] > exchanged["score"] if comparable else None,
        ordinary_tied=ordinary["score"] == exchanged["score"] if comparable else None,
    )


def run(paths):
    from shared_frames import extract

    original = json.loads((HERE / "shared-frames.json").read_text())
    hurdles = {
        str(width): original["panels"][f"{width}BH"]["all"]["maximum"] for width in REQUIRE
    }
    assert all(value is None or isinstance(value, int) for value in hurdles.values())
    model, training_stats = training(paths[:2])
    prior = json.loads((HERE / "distance-model.json").read_text())
    assert all(prior[k] == value for k, value in training_stats.items())
    hosts, sources, _ = reservations(paths[0])
    by_pin = {book.k: book for books in hosts.values() for book, _ in books}
    controls = json.loads((HERE / "intact-carriers.json").read_text())["cases"]
    rows = []
    authored = excerpts(HERE / "distance-prose.tsv")
    for meta, _, target in build(hosts, sources, authored):
        if meta["length"] != 45 or meta["change"] != "intact":
            continue
        book = by_pin[meta["host"]]
        words = tuple(book.w)
        row = {k: meta[k] for k in ("id", "language", "kind", "host")}
        row["rules"] = {}
        for width in REQUIRE:
            first, size = (13, 3) if width == 2 else (19, 1)
            pieces = [target[j : j + size] for j in range(first, first + 6 * size, size)]
            choices = anchors(words, book.p, width)
            conditions = {}
            for placement, required in (("repeated", 1), ("distinct", 6)):
                if len(choices) < required:
                    conditions[placement] = None
                    continue
                tags = [tag for tag, _ in choices[:required]] * (6 // required)
                trials = {
                    name: check_placement(
                        model,
                        extract,
                        words,
                        book.p,
                        width,
                        [pieces[j] for j in order],
                        tags,
                        hurdles[str(width)],
                    )
                    for name, order in ORDERS.items()
                }
                conditions[placement] = dict(trials, comparison=compare_orders(trials))
            row["rules"][str(width)] = dict(eligible_strings=len(choices), conditions=conditions)
        rows.append(row)
    assert [(r["id"], r["host"]) for r in rows] == [(r["id"], r["host"]) for r in controls]
    return dict(
        score_divisor=24 * SCALE,
        sliding_start_convention="Zero-based piece index within the intended frame",
        original_BH_hurdles=hurdles,
        cases=rows,
    )


if __name__ == "__main__":
    write(run(sys.argv[1:4]), sys.argv[4])
