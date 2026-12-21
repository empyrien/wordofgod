"""Score the frozen insertion placements and adjacent pairs in closing rows."""

from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

from nine_frame import books
from positions import val
from partners import ab
from tha_frames import NAMES

HERE = Path(__file__).resolve().parent
SEED = "BH00181"
BASIC = {ab[letter] for letter in NAMES.values()}


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


class Counts:
    def __init__(self):
        self.events = Counter()
        self.families = defaultdict(set)
        self.locations = defaultdict(set)

    def add(self, key, family, loc):
        self.events[key] += 1
        self.families[key].add(family)
        self.locations[key].add(tuple(loc))

    def report(self):
        return {
            key: dict(
                occurrences=count,
                families=len(self.families[key]),
                locations=len(self.locations[key]),
            )
            for key, count in sorted(self.events.items())
        }


def measure(words):
    totals = [val(word) for word in words]
    if any(total <= 0 for total in totals):
        return None
    score = sum(totals) - sum(map(len, words))
    assert score == sum(ab[letter] - 1 for word in words for letter in word)
    return score


def analyze(paths):
    slots = read("slots-frames.json")
    motivating = slots["motivating_frame"]
    frame_rows = defaultdict(list)
    frozen_rows = defaultdict(list)
    run_rows = defaultdict(list)
    for frame in slots["maximal_frames"]:
        if len(frame["variable"]) >= 3:
            frame_rows[frame["pin"]].append(frame)
    for frame in read("tha-frames.json")["candidates"]:
        frozen_rows[frame["pin"]].append(frame)
    for row in read("name-runs.json")["intervals"]:
        run_rows[row["pin"]].append(row)

    counts = defaultdict(Counts)
    hits = []
    seed_gaps = []
    length_hits = []
    pair_oracle_checks = 0
    verified_frames = 0

    for pin, words, at in books(paths):
        oracle = {}
        for frame in frozen_rows[pin]:
            key = (frame["first"], frame["border"], frame["width"], *frame["fixed"])
            assert key not in oracle
            oracle[key] = {
                (row["extra"], gap) for row in frame["continuations"] for gap in row["gaps"]
            }

        def site(position):
            return dict(position=position + 1, address=at(position))

        def tally(scopes, metric, family, loc):
            for scope in scopes:
                counts[scope + "/all"].add(metric, family, (pin, *loc))
                group = "seed" if pin == SEED else "copies" if family == SEED else "outside"
                counts[scope + "/" + group].add(metric, family, (pin, *loc))

        def named_checks(
            scopes,
            family,
            row_start,
            row_end,
            body_start,
            body,
            start,
            stop,
            score,
            named,
            context,
            mode,
        ):
            loc = (row_start + 1, row_end, start + 1, stop)
            if not named:
                return
            tally(scopes, mode + "_eligible_blocks", family, loc)
            present = set()
            for i in named:
                word = words[i]
                delta = score - ab[NAMES[word]]
                body_delta = body - val(word)
                overlap = start <= i < stop
                target_loc = (*loc, i + 1)
                tally(scopes, mode + "_comparisons", family, target_loc)
                states = []
                if not overlap:
                    states.append("nonoverlap")
                if body_delta == 0:
                    states.append("body_exact")
                if abs(delta) <= 1:
                    level = "exact" if delta == 0 else "one_off"
                    states.append(level)
                    states.append(level + ("_overlap" if overlap else "_nonoverlap"))
                if abs(body_delta) + abs(delta) <= 1:
                    states.append("joint_exact" if body_delta == delta == 0 else "joint_one_off")
                if abs(delta) <= 1:
                    hits.append(
                        dict(
                            pin=pin,
                            family=family,
                            scopes=scopes,
                            comparison=mode,
                            **context,
                            body_start=site(body_start),
                            row_start=site(row_start),
                            row_end=site(row_end - 1),
                            block_start=site(start),
                            block_end=site(stop - 1),
                            target=site(i),
                            name=word,
                            score=score,
                            name_letter_value=ab[NAMES[word]],
                            delta=delta,
                            body_delta=body_delta,
                            overlaps_target=overlap,
                        )
                    )
                for state in states:
                    tally(scopes, mode + "_comparison_" + state, family, target_loc)
                    present.add(state)
            for state in present:
                tally(scopes, mode + "_block_" + state, family, loc)

        def pairs(scopes, family, row_start, row_end, body_start, body, context):
            nonlocal pair_oracle_checks
            loc = (row_start + 1, row_end)
            named = [i for i in range(row_start, row_end) if words[i] in NAMES]
            tally(scopes, "rows", family, loc)
            if named:
                tally(scopes, "rows_with_names", family, loc)
            row_states = set()
            first_hit = len(hits)
            for start in range(row_start, row_end - 1):
                pair_loc = (*loc, start + 1, start + 2)
                tally(scopes, "pairs", family, pair_loc)
                score = measure(words[start : start + 2])
                if score is None:
                    continue
                tally(scopes, "valued_pairs", family, pair_loc)
                named_checks(
                    scopes,
                    family,
                    row_start,
                    row_end,
                    body_start,
                    body,
                    start,
                    start + 2,
                    score,
                    named,
                    context,
                    "pair",
                )
                for i in named:
                    delta = abs(score - ab[NAMES[words[i]]])
                    body_delta = abs(body - val(words[i]))
                    if delta <= 1:
                        row_states.add("exact" if delta == 0 else "one_off")
                    if delta + body_delta <= 1:
                        row_states.add(
                            "joint_exact" if delta + body_delta == 0 else "joint_one_off"
                        )
            oracle_hits = {
                (
                    start + 1,
                    i + 1,
                    val(words[start] + words[start + 1])
                    - len(words[start] + words[start + 1])
                    - ab[NAMES[words[i]]],
                )
                for i in named
                for start in range(row_start, row_end - 1)
                if val(words[start]) > 0
                and val(words[start + 1]) > 0
                and abs(
                    val(words[start] + words[start + 1])
                    - len(words[start] + words[start + 1])
                    - ab[NAMES[words[i]]]
                )
                <= 1
            }
            actual_hits = {
                (hit["block_start"]["position"], hit["target"]["position"], hit["delta"])
                for hit in hits[first_hit:]
            }
            assert actual_hits == oracle_hits
            pair_oracle_checks += 1
            for state in row_states:
                tally(scopes, "rows_with_pair_" + state, family, loc)

        for frame in frame_rows[pin]:
            first, border, width = frame["first"] - 1, frame["last"], frame["width"]
            family = frame["family"]
            fixed = {j - 1: words[first + j - 1] for j in frame["fixed"]}
            tail = words[border : border + width + 6]

            # Enumerate by span deletion, then verify against raw alignment below.
            placements = defaultdict(list)
            expected = set()
            for extra in range(1, min(6, len(tail) - width) + 1):
                for gap in range(1, width):
                    end = width + extra
                    kept = tail[:gap] + tail[gap + extra : end]
                    if all(kept[j] == word for j, word in fixed.items()):
                        placements[end].append(gap)
                        expected.add((extra, gap))
            brute = {
                (end - width, gap)
                for end in range(width + 1, min(len(tail), width + 6) + 1)
                for gap in range(1, width)
                if all(tail[j + (end - width if j >= gap else 0)] == w for j, w in fixed.items())
            }
            key = (frame["first"], border + 1, width, *frame["fixed"])
            assert expected == brute == oracle.pop(key, set())
            verified_frames += 1

            strict_frame = {0, 1} <= fixed.keys()
            exceptional = (
                strict_frame and any(tail[j] != word for j, word in fixed.items())
                if placements
                else False
            )
            body = sum(map(len, words[first:border]))
            context = dict(width=width, phase=frame["phase"], fixed=frame["fixed"])
            for length, gaps in placements.items():
                row_end = border + length
                final = sum(map(len, words[border:row_end]))
                row_scopes = ["frames/pairs"]
                if strict_frame and max(gaps) >= 2:
                    row_scopes.append("frames/pairs_preserved_1_2")
                    if exceptional:
                        row_scopes.append("frames/pairs_exceptional_1_2")
                pairs(row_scopes, family, border, row_end, first, body, context)

                for gap in gaps:
                    scopes = ["frames/placements"]
                    if strict_frame:
                        scopes.append("frames/placements_fixed_1_2")
                        if gap >= 2:
                            scopes.append("frames/placements_preserved_1_2")
                            if exceptional:
                                scopes.append("frames/placements_exceptional_1_2")
                    start, stop = border + gap, row_end - width + gap
                    loc = (border + 1, row_end, start + 1, stop)
                    tally(scopes, "placements", family, loc)
                    tally(scopes, "placements_frozen_location_key", family, loc[:-1])
                    score = measure(words[start:stop])
                    if score is None:
                        continue
                    tally(scopes, "valued", family, loc)
                    difference = body - final
                    remaining = [*range(border, start), *range(stop, row_end)]
                    named = [i for i in remaining if words[i] in NAMES]
                    if frame == motivating:
                        seed_gaps.append(
                            dict(
                                start=site(start),
                                end=site(stop - 1),
                                gap=gap,
                                score=score,
                                tokens=words[start:stop],
                                body=body,
                                final=final,
                                body_minus_final=difference,
                                immediate_name=words[start - 1] if start - 1 in named else None,
                            )
                        )
                    body_names = [i for i in named if val(words[i]) == body]
                    states = {
                        "basic_letter": score in BASIC,
                        "body_minus_final": score == difference,
                        "both": score in BASIC and score == difference,
                        "body_name_exists": bool(body_names),
                        "both_body_name": score in BASIC
                        and score == difference
                        and bool(body_names),
                        "both_same_body_name": score == difference
                        and any(score == ab[NAMES[words[i]]] for i in body_names),
                        "body_minus_final_one_off": abs(score - difference) == 1,
                    }
                    if abs(score - difference) <= 1:
                        length_hits.append(
                            dict(
                                pin=pin,
                                family=family,
                                scopes=scopes,
                                **context,
                                body_start=site(first),
                                row_start=site(border),
                                row_end=site(row_end - 1),
                                block_start=site(start),
                                block_end=site(stop - 1),
                                score=score,
                                delta=score - difference,
                                body=body,
                                final=final,
                                both_same_body_name=states["both_same_body_name"],
                            )
                        )
                    for state, matches in states.items():
                        if matches:
                            tally(scopes, state, family, loc)
                    for mode, targets in (
                        ("immediate_name", [i for i in named if i == start - 1]),
                        ("elsewhere_name", [i for i in named if i != start - 1]),
                        ("remaining_name", named),
                    ):
                        named_checks(
                            scopes,
                            family,
                            border,
                            row_end,
                            first,
                            body,
                            start,
                            stop,
                            score,
                            targets,
                            context,
                            mode,
                        )
                    control_states = set()
                    for i in remaining:
                        word = words[i]
                        if val(word) <= 0:
                            continue
                        tally(scopes, "constituent_comparisons", family, (*loc, i + 1))
                        delta = min(abs(score - ab[ch]) for ch in word)
                        body_delta = body - val(word)
                        control = []
                        if delta == 0:
                            control.append("exact")
                        elif delta == 1:
                            control.append("one_off")
                        if delta + abs(body_delta) <= 1:
                            control.append(
                                "joint_exact" if delta == body_delta == 0 else "joint_one_off"
                            )
                        for state in control:
                            tally(
                                scopes, "constituent_comparison_" + state, family, (*loc, i + 1)
                            )
                            control_states.add(state)
                        if control:
                            hits.append(
                                dict(
                                    pin=pin,
                                    family=family,
                                    scopes=scopes,
                                    comparison="constituent",
                                    **context,
                                    body_start=site(first),
                                    row_start=site(border),
                                    row_end=site(row_end - 1),
                                    block_start=site(start),
                                    block_end=site(stop - 1),
                                    target=site(i),
                                    word=word,
                                    score=score,
                                    constituents=sorted(
                                        {ch for ch in word if abs(score - ab[ch]) <= 1}
                                    ),
                                    abs_delta=delta,
                                    body_delta=body_delta,
                                    overlaps_target=False,
                                )
                            )
                    for state in control_states:
                        tally(scopes, "constituent_block_" + state, family, loc)
        assert not oracle

        for row in run_rows[pin]:
            first, border, end = row["starts"][0] - 1, row["starts"][-1] - 1, row["end"]
            assert at(border) == tuple(row["final_start_location"])
            assert at(end - 1) == tuple(row["end_location"])
            assert sum(map(len, words[border:end])) == row["final_letters"]
            assert sum(map(len, words[first:border])) == row["body_letters"]
            pairs(["runs/pairs"], row["family"], border, end, first, row["body_letters"], {})

    report = {scope: c.report() for scope, c in sorted(counts.items())}
    assert verified_frames == 2971
    assert report["frames/placements/all"]["placements"]["occurrences"] == 5106
    assert report["frames/placements_exceptional_1_2/all"]["placements"]["occurrences"] == 631
    assert report["frames/pairs/all"]["rows"]["occurrences"] == 1722
    assert report["runs/pairs/all"]["rows"]["occurrences"] == 2004
    assert report["frames/placements/all"]["placements_frozen_location_key"]["locations"] == 4307
    assert pair_oracle_checks == 3726
    assert len(seed_gaps) == 3
    return dict(
        verified_frames=verified_frames,
        zero_metrics_omitted=True,
        counts=report,
        seed_gaps=seed_gaps,
        length_diagnostics=length_hits,
        pair_oracle_checks=pair_oracle_checks,
        diagnostics=hits,
    )


if __name__ == "__main__":
    result = analyze(sys.argv[1:4])
    Path(sys.argv[4]).write_text(
        json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8"
    )
