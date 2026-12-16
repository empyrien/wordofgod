"""Locate and rank dispersed planted paths with up to one intervening extraction."""

from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
import sys

from distance_cases import build, excerpts, reservations
from distance_model import training
from intact_carriers import anchors, block_scores, plant
from intact_spans import REQUIRE, payload
from number_lookup import write
from shared_carriers import HERE, ORDERS
from shared_frames import extract


def candidates(spans):
    successive = {tuple(spans[i : i + 6]) for i in range(len(spans) - 5)}
    skipped = {
        tuple(spans[i : i + skip] + spans[i + skip + 1 : i + 7])
        for i in range(len(spans) - 6)
        for skip in range(1, 6)
    }
    return successive, skipped


def judge(paths, values, target):
    eligible_scores = [values[path][0] for path in paths if values[path][1]]
    score, eligible, inherited = values[target] if target in paths else (None, None, None)
    best = max(eligible_scores, default=None)
    tied = eligible_scores.count(score) if eligible else None
    return dict(
        candidates=len(paths),
        eligible_candidates=len(eligible_scores),
        exact=target in paths,
        score=score,
        eligible=eligible,
        inherited_joins=inherited,
        maximum=best,
        maximum_tied=eligible_scores.count(best),
        rank=1 + sum(other > score for other in eligible_scores) if eligible else None,
        tied=tied,
        highest=bool(eligible and score == best),
        unique=bool(eligible and score == best and tied == 1),
    )


SCOPES = ("intended", "host")
GROUPS = ("successive", "skipped", "combined")


def no_placement():
    return dict(
        placed=False,
        recovered=[False] * 6,
        all_recovered=False,
        intervening_pieces=None,
        frames_reaching_six=0,
        frame_opportunities=dict(successive=0, skipped=0),
        scopes={scope: {group: judge(set(), {}, ()) for group in GROUPS} for scope in SCOPES},
    )


def check_placement(model, words, ps, width, pieces, tag, hurdle):
    modified, starts, targets = plant(words, ps, width, pieces, [tag] * 6, "dispersed")
    triggers = extract(modified, starts, width)
    intended = triggers.get(tag, [])
    recovered = [span in intended for span in targets]
    indices = [intended.index(span) for span in targets] if all(recovered) else None
    target = tuple(targets)
    by_frame = {key: candidates(spans) for key, spans in triggers.items() if len(spans) >= 6}
    counts = [sum(len(paths[i]) for paths in by_frame.values()) for i in (0, 1)]
    successive, skipped = (
        set().union(*(paths[i] for paths in by_frame.values())) for i in (0, 1)
    )
    intended_sets = by_frame.get(tag, (set(), set()))
    values = {}
    for path in successive | skipped:
        _, scores, eligible, inherited = block_scores(model, modified, path)
        values[path] = (int(scores[1, 0]), bool(eligible[0]), inherited.tolist())
    scopes = {}
    for scope, (six, seven) in (
        ("intended", intended_sets),
        ("host", (successive, skipped)),
    ):
        scopes[scope] = {
            label: judge(paths, values, target)
            for label, paths in (
                ("successive", six),
                ("skipped", seven),
                ("combined", six | seven),
            )
        }
    old = scopes["intended"]["successive"]
    return dict(
        placed=True,
        sha256=sha256(payload([modified, starts])).hexdigest(),
        target_spans=targets,
        recovered=recovered,
        all_recovered=all(recovered),
        intended_frame_sha256=sha256(payload(tag)).hexdigest(),
        intended_pieces=len(intended),
        frames_reaching_six=len(by_frame),
        frame_opportunities=dict(successive=counts[0], skipped=counts[1]),
        target_indices=indices,
        gap_counts=[b - a - 1 for a, b in zip(indices, indices[1:])] if indices else None,
        intervening_pieces=indices[-1] - indices[0] - 5 if indices else None,
        sliding_start=indices[0] if old["exact"] else None,
        above_BH=bool(old["eligible"] and (hurdle is None or old["score"] > hurdle))
        if old["exact"]
        else None,
        scopes=scopes,
    )


def summarize(cases, width, name):
    trials = [row["rules"][str(width)][name] for row in cases]
    positioned = [trial for trial in trials if trial["placed"]]
    summary = dict(
        hosts=len(trials),
        placed=len(positioned),
        no_position=len(trials) - len(positioned),
        all_pieces=sum(trial["all_recovered"] for trial in positioned),
        intervening_pieces=Counter(
            str(trial["intervening_pieces"])
            if trial["intervening_pieces"] is not None
            else "missing_target"
            for trial in positioned
        ),
        scopes={},
    )
    for scope in SCOPES:
        summary["scopes"][scope] = {}
        for group in GROUPS:
            rows = [trial["scopes"][scope][group] for trial in trials]
            totals = {
                key: sum(bool(row[key]) for row in rows)
                for key in ("exact", "eligible", "highest", "unique")
            }
            totals.update(
                candidates=sum(row["candidates"] for row in rows),
                eligible_candidates=sum(row["eligible_candidates"] for row in rows),
                no_candidates=sum(row["candidates"] == 0 for row in rows),
                no_eligible_candidates=sum(row["eligible_candidates"] == 0 for row in rows),
                tied_highest=totals["highest"] - totals["unique"],
            )
            summary["scopes"][scope][group] = totals
    return summary


def verify():
    for size in range(30):
        successive, skipped = candidates(list(range(size)))
        expected = {p for p in combinations(range(size), 6) if p[-1] - p[0] <= 6}
        assert successive | skipped == expected and not successive & skipped
        assert len(successive) == max(0, size - 5)
        assert len(skipped) == 5 * max(0, size - 6)
    paths = {(0,), (1,), (2,), (3,)}
    scores = {(0,): (5, True, []), (1,): (5, True, []), (2,): (4, True, []), (3,): (7, False, [])}
    tied = judge(paths, scores, (0,))
    lower = judge(paths, scores, (2,))
    assert tied["highest"] and not tied["unique"] and tied["tied"] == 2
    assert lower["rank"] == 3 and not lower["highest"]
    assert judge(paths, scores, (3,))["rank"] is None
    assert judge(paths, scores, (4,))["exact"] is False
    return dict(enumeration_lengths=30, synthetic_rank_cases=4)


def run(paths):
    checks = verify()
    prior = json.loads((HERE / "shared-carriers.json").read_text())
    hurdles = prior["original_BH_hurdles"]
    model, training_stats = training(paths[:2])
    prior_training = json.loads((HERE / "distance-model.json").read_text())
    assert all(prior_training[k] == value for k, value in training_stats.items())
    hosts, sources, _ = reservations(paths[0])
    by_pin = {book.k: book for books in hosts.values() for book, _ in books}
    rows = []
    authored = excerpts(HERE / "distance-prose.tsv")
    for meta, _, target in build(hosts, sources, authored):
        if meta["length"] != 45 or meta["change"] != "intact":
            continue
        book = by_pin[meta["host"]]
        words = tuple(book.w)
        row = {key: meta[key] for key in ("id", "language", "kind", "host")}
        old_row = prior["cases"][len(rows)]
        assert all(old_row[key] == row[key] for key in row)
        row["rules"] = {}
        for width in REQUIRE:
            first, size = (13, 3) if width == 2 else (19, 1)
            pieces = [target[j : j + size] for j in range(first, first + 6 * size, size)]
            choices = anchors(words, book.p, width)
            old_rule = old_row["rules"][str(width)]
            assert len(choices) == old_rule["eligible_strings"]
            old_condition = old_rule["conditions"]["repeated"]
            conditions = {}
            for name, order in ORDERS.items():
                if not choices:
                    assert old_condition is None
                    conditions[name] = no_placement()
                    continue
                result = check_placement(
                    model,
                    words,
                    book.p,
                    width,
                    [pieces[j] for j in order],
                    choices[0][0],
                    hurdles[str(width)],
                )
                old = old_condition[name]
                old_path = result["scopes"]["intended"]["successive"]
                for key, value in old.items():
                    actual = (
                        old_path[key]
                        if key in ("score", "eligible", "inherited_joins")
                        else result[key]
                    )
                    assert (json.loads(json.dumps(actual))) == value, (
                        row["id"],
                        width,
                        name,
                        key,
                    )
                conditions[name] = result
            row["rules"][str(width)] = conditions
        rows.append(row)
    assert len(rows) == len(prior["cases"]) == 48
    checks["previous_trial_matches_including_no_position"] = (
        len(rows) * len(REQUIRE) * len(ORDERS)
    )
    return dict(
        score_divisor=prior["score_divisor"],
        original_BH_hurdles=hurdles,
        convention=(
            "Zero-based piece indices and half-open token spans. Competition ranks use eligible "
            "location tuples and include the target in tie counts."
        ),
        checks=checks,
        summary={
            str(width): {name: summarize(rows, width, name) for name in ORDERS}
            for width in REQUIRE
        },
        cases=rows,
    )


if __name__ == "__main__":
    write(run(sys.argv[1:4]), sys.argv[4])
