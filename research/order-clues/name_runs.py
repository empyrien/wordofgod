"""Test the opening and closing cues in Test 1 of letter-boundaries-plan.md."""

from collections import Counter, defaultdict
from itertools import accumulate
import json
from pathlib import Path
from random import Random
import sys

from nine_frame import books
from tha_windows import NAMES, SEED, ab, family, values


def partition(positions):
    first = 0
    for i in range(1, len(positions)):
        if not 4 <= positions[i] - positions[i - 1] <= 19:
            if i - first >= 4:
                yield positions[first:i], positions[i]
            first = i
    if len(positions) - first >= 4:
        yield positions[first:], None


def closing_cue(words, starts):
    finals = [words[i - 1] for i in starts[1:]]
    if len(set(finals)) == 1:
        return (finals[0],)
    preceding = {words[i - 2] for i in starts[1:]}
    prefixes = {word[:3] for word in finals}
    if len(preceding) == len(prefixes) == 1 and min(map(len, finals)) >= 4:
        return (preceding.pop(), prefixes.pop())
    return ()


def endpoint(words, start, next_start, cue):
    upper = min(len(words), start + 25)
    if next_start is not None:
        upper = min(upper, next_start)
    for end in range(start + 4, upper + 1):
        last = words[end - 1]
        if len(cue) == 1:
            if last == cue[0]:
                return end
        elif words[end - 2] == cue[0] and len(last) >= 4 and last.startswith(cue[1]):
            return end
    return None


def names_after_replacement(body, final, word):
    return [
        name
        for name, letter in NAMES.items()
        if values(name)[0] == body and body - (final - len(word) + len(name)) == ab[letter]
    ]


def verify():
    rng = Random(533033)
    for _ in range(500):
        positions = sorted(rng.sample(range(200), rng.randrange(4, 35)))
        brute = []
        for lo in range(len(positions)):
            for hi in range(lo + 4, len(positions) + 1):
                inside = all(
                    4 <= b - a <= 19 for a, b in zip(positions[lo:hi], positions[lo + 1 : hi])
                )
                left = lo == 0 or not 4 <= positions[lo] - positions[lo - 1] <= 19
                right = hi == len(positions) or not 4 <= positions[hi] - positions[hi - 1] <= 19
                if inside and left and right:
                    brute.append(
                        (positions[lo:hi], positions[hi] if hi < len(positions) else None)
                    )
        assert list(partition(positions)) == brute
        words = rng.choices(("x", "y", "abc", "abcd", "abcde"), k=40)
        next_start = rng.choice([None, *range(15, 36)])
        start = rng.randrange(12)
        cue = rng.choice([("x",), ("y", "abc")])
        possible = []
        for end in range(start + 1, len(words) + 1):
            row = words[start:end]
            if not 4 <= len(row) <= 25 or next_start in range(start, end):
                continue
            if len(cue) == 1 and row[-1:] == list(cue):
                possible.append(end)
            if len(cue) == 2 and (row[-2], row[-1][:3]) == cue and len(row[-1]) >= 4:
                possible.append(end)
        assert endpoint(words, start, next_start, cue) == min(possible, default=None)
    assert closing_cue("a b x end a b y end a b z end a b".split(), [0, 4, 8, 12]) == ("end",)
    assert closing_cue("a b x abcw a b x abct a b x abcu a b".split(), [0, 4, 8, 12]) == (
        "x",
        "abc",
    )
    for name, letter in NAMES.items():
        body = values(name)[0]
        for observed in NAMES:
            final = body - ab[letter] - len(name) + len(observed)
            assert name in names_after_replacement(body, final, observed)
            assert name not in names_after_replacement(body, final + 1, observed)
    return {"partition_and_endpoint_cases": 500, "cue_examples": 2, "replacement_cases": 1568}


def analyze(paths):
    tables = defaultdict(Counter)
    # Family totals and family-level presence are kept alongside occurrence counts.
    family_presence = defaultdict(set)
    structure = defaultdict(Counter)
    intervals = []
    seed_rows = []
    works = Counter()
    seed_family = family(SEED)
    for pin, words, at in books(paths):
        works[pin[:2]] += 1
        fam = family(pin)
        openings = defaultdict(list)
        for i, pair in enumerate(zip(words, words[1:])):
            openings[pair].append(i)
        prefix = list(accumulate(map(len, words), initial=0))
        seen = set()
        for opening, positions in openings.items():
            for starts, next_start in partition(positions):
                counts = structure[pin[:2]]
                counts["maximal_runs"] += 1
                first, border = starts[0], starts[-1]
                widths = [b - a for a, b in zip(starts, starts[1:])]
                if len({tuple(words[a:b]) for a, b in zip(starts, starts[1:])}) < 2:
                    counts["identical_prior_rows"] += 1
                    continue
                cue = closing_cue(words, starts)
                if not cue:
                    counts["no_closing_cue"] += 1
                    continue
                end = endpoint(words, border, next_start, cue)
                if end is None:
                    counts["no_admissible_endpoint"] += 1
                    continue
                counts["qualifying_run_phases"] += 1
                if (first, border, end) in seen:
                    counts["duplicate_intervals"] += 1
                    continue
                seen.add((first, border, end))
                extended = end - border > max(widths)
                equal = extended and len(set(widths)) == 1
                paragraph = at(first)[0] == at(end - 1)[0]
                scopes = ["all"]
                if extended:
                    scopes.append("longer")
                if equal:
                    scopes.append("longer_equal_prior_widths")
                body, final = prefix[border] - prefix[first], prefix[end] - prefix[border]
                interval = dict(
                    pin=pin,
                    family=fam,
                    opening=opening,
                    cue=cue,
                    starts=[i + 1 for i in starts],
                    first_location=at(first),
                    final_start_location=at(border),
                    end=end,
                    end_location=at(end - 1),
                    widths=widths,
                    final_words=end - border,
                    paragraph=paragraph,
                    longer=extended,
                    longer_equal_prior_widths=equal,
                    body_letters=body,
                    final_letters=final,
                    diagnostics=[],
                )
                outcomes = Counter(intervals=1, final_words=end - border)
                for i in range(border, end):
                    word = words[i]
                    total, _, constituents = values(word)
                    if total > 0:
                        outcomes["valued_words"] += 1
                    difference = body - final
                    constituent = difference in constituents
                    control_joint = constituent and body == total
                    if total > 0 and body == total:
                        outcomes["word_body_exact"] += 1
                    if constituent:
                        outcomes["word_difference_constituent"] += 1
                    if control_joint:
                        outcomes["word_joint"] += 1
                    if word not in NAMES:
                        if total > 0 and (body == total or constituent):
                            interval["diagnostics"].append(
                                dict(
                                    position=i + 1,
                                    location=at(i),
                                    word=word,
                                    value=total,
                                    body_exact=body == total,
                                    constituent=constituent,
                                    control_joint=control_joint,
                                )
                            )
                        continue
                    letter = ab[NAMES[word]]
                    body_delta = body - total
                    relation_delta = difference - letter
                    closing_delta = final - (total - letter)
                    replacements = names_after_replacement(body, final, word)
                    outcomes["definite_names"] += 1
                    outcomes["name_body_exact"] += body_delta == 0
                    outcomes["name_difference_exact"] += relation_delta == 0
                    outcomes["name_closing_exact"] += closing_delta == 0
                    outcomes["name_joint"] += body_delta == relation_delta == 0
                    relation_near = abs(body_delta) + abs(relation_delta) == 1
                    closing_near = abs(body_delta) + abs(closing_delta) == 1
                    outcomes["name_relation_near"] += relation_near
                    outcomes["name_closing_near"] += closing_near
                    outcomes["name_replacement_sites"] += bool(replacements)
                    outcomes["name_replacement_choices"] += len(replacements)
                    interval["diagnostics"].append(
                        dict(
                            position=i + 1,
                            location=at(i),
                            word=word,
                            value=total,
                            letter_value=letter,
                            body_delta=body_delta,
                            relation_delta=relation_delta,
                            closing_delta=closing_delta,
                            relation_near=relation_near,
                            closing_near=closing_near,
                            constituent=constituent,
                            control_joint=control_joint,
                            replacements=replacements,
                        )
                    )
                for scope in scopes:
                    for containment in ("work", "paragraph") if paragraph else ("work",):
                        for grouping, key in (
                            ("all", "all"),
                            ("collection", pin[:2]),
                            ("family", fam),
                        ):
                            bucket = (scope, containment, grouping, key)
                            tables[bucket].update(outcomes)
                            for metric, count in outcomes.items():
                                if count:
                                    family_presence[bucket, metric].add(fam)
                intervals.append(interval)
                if pin == SEED and outcomes["name_joint"]:
                    seed_rows.append(len(intervals) - 1)
    names = [
        (i, j, r)
        for i, item in enumerate(intervals)
        if item["family"] != seed_family
        for j, r in enumerate(item["diagnostics"])
        if "letter_value" in r
    ]
    nearest_names = {}
    for scope, field in (
        ("all", None),
        ("longer", "longer"),
        ("longer_equal_prior_widths", "longer_equal_prior_widths"),
    ):
        for mode in ("relation_delta", "closing_delta"):
            eligible = [
                (abs(r["body_delta"]) + abs(r[mode]), i, j)
                for i, j, r in names
                if field is None or intervals[i][field]
            ]
            if eligible:
                nearest_names[f"{scope}/{mode}"] = [
                    [dist, i, j] for dist, i, j in sorted(eligible) if dist == min(eligible)[0]
                ]
    analogues = defaultdict(list)
    for i, row in enumerate(intervals):
        if row["family"] == seed_family:
            continue
        if row["opening"] == ("الا", "ان"):
            analogues["same_opening"].append(i)
        if row["cue"] == ("قد", "است"):
            analogues["same_closing_cue"].append(i)
        if row["paragraph"] and row["longer_equal_prior_widths"] and row["widths"][0] == 6:
            analogues["paragraph_prior_width_6_and_longer"].append(i)
    for group, indices in analogues.items():
        indices.sort(
            key=lambda i: (
                abs(intervals[i]["final_words"] - 8),
                abs(len(intervals[i]["widths"]) - 23),
                intervals[i]["pin"],
                intervals[i]["starts"][0],
            )
        )
    return dict(
        verification=verify(),
        works=works,
        structure=structure,
        counts=[
            dict(
                key=key,
                counts=counts,
                families={metric: len(family_presence[key, metric]) for metric in counts},
            )
            for key, counts in sorted(tables.items())
        ],
        intervals=intervals,
        seed_joint_interval_indices=seed_rows,
        closest_nonseed_names=nearest_names,
        nonseed_structural_analogues=analogues,
    )


if __name__ == "__main__":
    output = analyze(sys.argv[1:4])
    Path(sys.argv[4]).write_text(
        json.dumps(output, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8"
    )
