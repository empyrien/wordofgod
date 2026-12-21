"""Test the first following words of each eligible maximal slot frame."""

from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
import random
import sys

from nine_frame import books
from positions import val
from partners import ab

HERE = Path(__file__).resolve().parent
NAMES = dict(
    zip(
        [
            "ال" + word
            for word in "الف باء جيم دال هاء واو زاي حاء طاء ياء كاف لام ميم نون سين عين فاء صاد قاف راء شين تاء ثاء خاء ذال ضاد ظاء غين".split()
        ],
        "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ",
    )
)
assert len(NAMES) == 28 and all(letter in word for word, letter in NAMES.items())


def trials(fixed, tail, width):
    for extra in range(7):
        if width + extra > len(tail):
            break
        for gap in range(1, width) if extra else (0,):
            misses = sum(
                tail[slot + (extra if slot >= gap else 0)] != word for slot, word in fixed.items()
            )
            yield extra, gap, misses


def verify():
    rng = random.Random(533)
    cases = 0
    for width in range(4, 13):
        for length in range(width - 2, width + 7):
            for _ in range(5):
                fixed = {
                    slot: rng.randrange(3) for slot in rng.sample(range(width), (width + 1) // 2)
                }
                tail = [rng.randrange(3) for _ in range(length)]
                expected = {}
                for stop in range(width, min(length, width + 6) + 1):
                    for kept in combinations(range(stop), width):
                        deleted = [i for i in range(stop) if i not in kept]
                        if deleted and (
                            deleted[0] == 0
                            or deleted[-1] == stop - 1
                            or deleted[-1] - deleted[0] + 1 != len(deleted)
                        ):
                            continue
                        key = (len(deleted), deleted[0] if deleted else 0)
                        expected[key] = sum(tail[kept[slot]] != fixed[slot] for slot in fixed)
                assert {(e, g): m for e, g, m in trials(fixed, tail, width)} == expected
                cases += 1
    assert score("الثاء", 533, 33) == (True, "ث", ["ث"], ["ث"])
    assert score("الثاء", 533, 34) == (True, "ث", [], [])
    numeric_cases = 0
    for word in [*NAMES, "وامنعها", "حمامة", "بب", "ءا"]:
        whole = val(word)
        for body in (whole - 1, whole, whole + 1):
            for continuation in {33, whole + 1, *(whole - ab[ch] for ch in word)}:
                expected = sorted(
                    {
                        ch
                        for i, ch in enumerate(word)
                        if val(word[:i] + word[i + 1 :]) == continuation + whole - body
                    }
                )
                exact, letter, constituents, joint = score(word, body, continuation)
                assert exact == (whole == body) and letter == NAMES.get(word)
                assert constituents == expected and joint == (expected if exact else [])
                numeric_cases += 1
    return dict(alignment_oracle_cases=cases, value_oracle_cases=numeric_cases)


def score(word, body, continuation):
    target = val(word)
    difference = body - continuation
    letter = NAMES.get(word)
    exact = body == target
    constituents = sorted({ch for ch in word if ab.get(ch) == difference})
    return exact, letter, constituents, constituents if exact else []


def groups(pin, seed, pair, exceptional):
    for label in ("all", pin[:2]) if not seed else ("all", pin[:2], "seed_family"):
        yield "all_phases", label
        if pair:
            yield "fixed_1_2", label
        if exceptional:
            yield "fixed_1_2_exceptional", label
    if not seed:
        yield "all_phases", "outside_seed"
        if pair:
            yield "fixed_1_2", "outside_seed"
        if exceptional:
            yield "fixed_1_2_exceptional", "outside_seed"


class Census:
    def __init__(self):
        self.events = Counter()
        self.unique = defaultdict(set)

    def add(self, metric, pin, family, units=None):
        self.events[metric] += 1
        self.unique[(metric, "records")].add(pin)
        self.unique[(metric, "families")].add(family)
        if units is not None:
            self.unique[(metric, "locations")].add((pin, *units))

    def report(self):
        return {
            metric: dict(
                events=self.events[metric],
                **{
                    unit: len(self.unique[(metric, unit)])
                    for unit in ("records", "families", "locations")
                },
            )
            for metric in METRICS
        }


METRICS = (
    "frames",
    "baseline_available",
    "baseline_continues",
    "structural_trials",
    "one_fixed_slot_miss",
    "frame_one_slot_near_miss_only",
    "placements",
    "endpoints",
    "candidate_frames",
    "word_trials",
    "definite_name",
    "name_exact",
    "name_bare",
    "name_joint",
    "word_exact",
    "word_any_letter_difference",
    "word_joint",
    "nominal_final_word_trials",
)


def analyze(paths):
    frame_path = HERE / "slots-frames.json"
    frames = defaultdict(list)
    original = json.loads(frame_path.read_text(encoding="utf-8"))
    seed = original["motivating_frame"]["family"]
    for row in original["maximal_frames"]:
        if len(row["variable"]) >= 3:
            frames[row["pin"]].append(row)
    census = defaultdict(Census)
    candidates = []
    named = []
    exact_words = []
    near = {}
    difference_words = []
    structural_near_misses = []
    for pin, words, at in books(paths):
        for row in frames.get(pin, ()):
            first, border, width = row["first"] - 1, row["last"], row["width"]
            fixed = {j - 1: words[first + j - 1] for j in row["fixed"]}
            group = row["family"]
            tail = words[border : border + width + 6]
            outcomes = list(trials(fixed, tail, width))
            baseline = outcomes[0][2] if outcomes else None
            pair = 0 in fixed and 1 in fixed
            exceptional = pair and baseline is not None and baseline > 0
            buckets = list(groups(pin, group == seed, pair, exceptional))

            def add(metric, units=None, preserve_start=True):
                for bucket in buckets:
                    if preserve_start or bucket[0] != "fixed_1_2_exceptional":
                        census[bucket].add(metric, pin, group, units)

            add("frames", (first + 1, border))
            if baseline is not None:
                add("baseline_available", (border + 1, border + width))
                if baseline == 0:
                    add("baseline_continues", (border + 1, border + width))
            endpoints = defaultdict(list)
            one_misses = []
            for extra, gap, misses in outcomes:
                if extra == 0:
                    continue
                end = border + width + extra
                add("structural_trials", (border + 1, end, border + gap), gap >= 2)
                if misses == 1:
                    one_misses.append((extra, gap))
                    add("one_fixed_slot_miss", (border + 1, end, border + gap), gap >= 2)
                if misses == 0:
                    endpoints[extra].append(gap)
                    add("placements", (border + 1, end, border + gap), gap >= 2)
            pair_preserved = any(gap >= 2 for gaps in endpoints.values() for gap in gaps)
            if not endpoints and one_misses:
                add(
                    "frame_one_slot_near_miss_only",
                    (first + 1, border),
                    any(gap >= 2 for _, gap in one_misses),
                )
            if (
                exceptional
                and not pair_preserved
                and endpoints
                and any(gap >= 2 for _, gap in one_misses)
            ):
                for bucket in buckets:
                    if bucket[0] == "fixed_1_2_exceptional":
                        census[bucket].add(
                            "frame_one_slot_near_miss_only", pin, group, (first + 1, border)
                        )
            if one_misses and (not endpoints or exceptional and not pair_preserved):
                structural_near_misses.append(
                    dict(
                        pin=pin,
                        family=group,
                        first=first + 1,
                        border=border + 1,
                        width=width,
                        fixed=row["fixed"],
                        placements=one_misses,
                        has_admissible_endpoint=bool(endpoints),
                        exceptional_pair=exceptional,
                    )
                )
            if not endpoints:
                continue
            add("candidate_frames", (first + 1, border), pair_preserved)
            body = sum(map(len, words[first:border]))
            frame = dict(
                pin=pin,
                family=group,
                first=first + 1,
                border=border + 1,
                start=at(first),
                continuation_start=at(border),
                width=width,
                rows=row["length"],
                phase=row["phase"],
                fixed=row["fixed"],
                body=body,
                fixed_1_2=pair,
                exceptional=exceptional,
                baseline_misses=baseline,
                nominal_final=border + width,
            )
            continuations = []
            for extra, gaps in sorted(endpoints.items()):
                continuation = tail[: width + extra]
                end = border + len(continuation)
                length = sum(map(len, continuation))
                preserve_start = max(gaps) >= 2
                add("endpoints", (border + 1, end), preserve_start)
                continuations.append(
                    dict(
                        last=end,
                        end=at(end - 1),
                        length=length,
                        extra=extra,
                        gaps=gaps,
                        preserves_1_2=pair and preserve_start,
                    )
                )
                for pos, word in enumerate(continuation, border + 1):
                    location = (pos,)
                    add("word_trials", location, preserve_start)
                    if pos == border + width:
                        add("nominal_final_word_trials", location, preserve_start)
                    exact, letter, constituents, joint = score(word, body, length)
                    if constituents:
                        add("word_any_letter_difference", location, preserve_start)
                    if exact:
                        add("word_exact", location, preserve_start)
                    if joint:
                        add("word_joint", location, preserve_start)
                    if not (letter or exact or constituents):
                        continue
                    hit = dict(
                        frame=len(candidates),
                        last=end,
                        length=length,
                        word=word,
                        position=pos,
                        address=at(pos - 1),
                        value=val(word),
                        delta_body=body - val(word),
                        constituent_matches=constituents,
                        joint_constituents=joint,
                    )
                    if exact:
                        exact_words.append(hit)
                    if constituents:
                        difference_words.append(hit)
                    if letter:
                        letter_delta = body - length - ab[letter]
                        hit = dict(hit, letter=letter, delta_letter=letter_delta)
                        named.append(hit)
                        add("definite_name", location, preserve_start)
                        if exact:
                            add("name_exact", location, preserve_start)
                        if letter_delta == 0:
                            add("name_bare", location, preserve_start)
                        if exact and letter_delta == 0:
                            add("name_joint", location, preserve_start)
                        elif group != seed:
                            distance = abs(hit["delta_body"]) + abs(letter_delta)
                            for subset, _ in buckets:
                                if subset == "fixed_1_2_exceptional" and not preserve_start:
                                    continue
                                if subset not in near or distance < near[subset]:
                                    near[subset] = distance
            candidates.append(dict(frame, continuations=continuations))

    return dict(
        tests=verify(),
        summary={
            subset: {
                label: census[(subset, label)].report()
                for label in ("all", "BB", "BH", "AB", "IT", "seed_family", "outside_seed")
            }
            for subset in ("all_phases", "fixed_1_2", "fixed_1_2_exceptional")
        },
        candidates=candidates,
        named_words=named,
        exact_words=exact_words,
        difference_words=difference_words,
        structural_near_misses=structural_near_misses,
        nearest_outside_seed_total_absolute_error=near,
    )


if __name__ == "__main__":
    data = analyze(sys.argv[1:4])
    Path(sys.argv[4]).write_text(
        json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8"
    )
