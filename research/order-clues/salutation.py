"""Run the frozen paragraph salutation and praise comparisons."""

from collections import Counter, defaultdict
from itertools import accumulate
import json
from pathlib import Path
import sys

from name_paras import diagnostics, measures, rows
from nine_frame import ORDER
from partners import ab, val
from tha_windows import NAMES

CONVENTIONS = ("ordinary", "final_target_hamza_zero", "omit_standalone_hamza")
SALUTATIONS = ("named_strict", "named_wide", "any_strict", "any_wide")
SEEDS = {"BH03994", "BH00181"}
TESTIMONY = {"اشهد", "واشهد"}
ADDRESS = {"عليك", "وعليك"}
PRAISE = {"الحمد", "والحمد"}


def testimony(words, name, border):
    return next(
        (j for j in range(name + 1, min(len(words), border + 20)) if words[j] in TESTIMONY),
        None,
    )


def prefix_lengths(words):
    return tuple(
        list(accumulate(lengths, initial=0))
        for lengths in (map(len, words), (len(w) - w.count("ء") for w in words))
    )


def targets(word, consonant):
    ordinary = val(word)
    for convention, target in zip(
        CONVENTIONS, (ordinary, ordinary - word.endswith("ء"), val(word.replace("ء", "")))
    ):
        unit = ab.get(consonant)
        if convention == CONVENTIONS[2] and consonant == "ء":
            unit = 0
        yield convention, target if ordinary >= 0 else None, unit


def scores(body, ending, target, unit):
    flags = {"sites"}
    if body is None:
        return flags, {}, ()
    flags.add("eligible_body")
    if ending is not None:
        flags.add("eligible_window")
    if target is None:
        return flags, {}, ()
    flags.add("eligible_valued_body")
    body_error = body - target
    errors = {"body": body_error}
    if abs(body_error) <= 1:
        flags.add("body_exact" if body_error == 0 else "body_near")
        if ending is None:
            flags.add(
                "body_exact_without_ending" if body_error == 0 else "body_near_without_ending"
            )
    if ending is None or unit is None:
        return flags, errors, ()
    flags.add("eligible_joint")
    closing_error = ending - target + unit
    difference_error = body - ending - unit
    errors.update(closing=closing_error, difference=difference_error)
    for kind, error in (("closing", closing_error), ("difference", difference_error)):
        if abs(error) <= 1:
            flags.add(kind + ("_exact" if error == 0 else "_near"))
    distances = abs(body_error) + abs(closing_error), abs(body_error) + abs(difference_error)
    if distances[0] == 0:
        flags.add("joint_exact")
    if distances[0] == 1:
        flags.add("joint_length_near")
    if distances[1] == 1:
        flags.add("joint_relation_near")
    return flags, errors, distances


def verify():
    checks = 0
    for size in range(4, 25):
        for name in range(3, size):
            border = name - 3
            for mark in range(size):
                words = tuple("اشهد" if j == mark else "باء" for j in range(size))
                expected = mark if mark > name and mark - border <= 19 else None
                assert testimony(words, name, border) == expected
                plain, omitted = prefix_lengths(words)
                for prefix, transform in ((plain, str), (omitted, lambda t: t.replace("ء", ""))):
                    body, eight = measures(prefix, name, None)[0]
                    if border == 0:
                        assert body is eight is None
                    else:
                        assert body == len(transform("".join(words[:border])))
                        if size >= border + 8:
                            assert eight == len(transform("".join(words[border : border + 8])))
                        else:
                            assert eight is None
                checks += 1
    assert [list(t[1:]) for t in targets("الحاء", "ح")] == [[41, 8], [40, 8], [40, 8]]
    for b in range(38, 43):
        for c in range(30, 35):
            flags, _, _ = scores(b, c, 40, 8)
            assert flags.issuperset(set(diagnostics(b, c, 40, 8)) - {"names"})
            checks += 1
    return checks


def panel_memberships(words, i, name):
    word = words[i]
    if name:
        yield "definite_census", name
    if i < 2 or words[i - 2 : i] != ("يا", "اسم"):
        return
    strict = i >= 3 and words[i - 3] in ADDRESS
    pos = 2 if word.startswith("ال") else 0
    consonant = word[pos : pos + 1]
    yield "any_wide", consonant
    if strict:
        yield "any_strict", consonant
    if name:
        yield "named_wide", name
        if strict:
            yield "named_strict", name


def run(paths):
    checks = verify()
    coverage = {stream: Counter() for stream in ORDER}
    praise = defaultdict(Counter)
    praise_work_sites = []
    counts = defaultdict(Counter)
    salutation_sites = []
    matches = []
    nearest = {}
    seed_checks = {}
    unscorable_joint = []
    fields = (
        "sites",
        "eligible_body",
        "eligible_valued_body",
        "eligible_window",
        "eligible_joint",
        "body_exact",
        "body_near",
        "body_exact_without_ending",
        "body_near_without_ending",
        "closing_exact",
        "closing_near",
        "difference_exact",
        "difference_near",
        "joint_exact",
        "joint_length_near",
        "joint_relation_near",
        "testimony_within_19",
        "testimony_at_eight",
    )
    for stream in (*ORDER, "all"):
        for inclusion in ("all", "excluding_seeds"):
            for panel in (*SALUTATIONS, "definite_census"):
                for rule in ("eight_words", "testimony"):
                    if panel == "definite_census" and rule == "testimony":
                        continue
                    for convention in CONVENTIONS:
                        counts[stream, inclusion, panel, rule, convention].update(
                            dict.fromkeys(fields, 0)
                        )

    for _, work, para, words in rows(*paths):
        stream = work[:2]
        if not words:
            continue
        coverage[stream].update(paragraphs=1, words=len(words))
        prefixes = None
        for i, word in enumerate(words):
            if stream == "BB" and word in PRAISE and words[i + 1 : i + 2] == ("لله",):
                scope = "BB00021" if work == "BB00021" else "other_BB"
                position = "internal" if i else "paragraph_start"
                strict = words[i + 2 : i + 4] == ("الذي", "قد")
                for continuation in ("all", "الذي قد") if strict else ("all",):
                    praise[scope, position, continuation].update(
                        occurrences=1, with_waw=int(word.startswith("و"))
                    )
                if work == "BB00021":
                    praise_work_sites.append(
                        dict(loc=[work, para, i + 1], form=word, strict=strict)
                    )

            name = NAMES.get(word)
            if not name and (i < 2 or words[i - 2 : i] != ("يا", "اسم")):
                continue
            if prefixes is None:
                prefixes = prefix_lengths(words)
            border = i - 3
            eight = border + 8 if border > 0 and border + 8 <= len(words) else None
            test = testimony(words, i, border) if border >= 0 else None
            loc = [work, para, i + 1]
            memberships = tuple(panel_memberships(words, i, name))
            if any(panel in SALUTATIONS for panel, _ in memberships):
                salutation_sites.append(
                    dict(
                        loc=loc,
                        word=word,
                        panels=[p for p, _ in memberships if p in SALUTATIONS],
                        targets={
                            p: list(targets(word, c)) for p, c in memberships if p in SALUTATIONS
                        },
                        closing_start=border + 1 if border >= 0 else None,
                        testimony_word=test + 1 if test is not None else None,
                        testimony_closing_words=test - border if test is not None else None,
                        testimony_at_eight=test is not None and test == border + 8,
                        eight_measured=eight is not None,
                        lengths={
                            rule: [
                                [
                                    prefix[border] if border > 0 else None,
                                    prefix[end] - prefix[border]
                                    if end is not None and border > 0
                                    else None,
                                ]
                                for prefix in prefixes
                            ]
                            for rule, end in (("eight_words", eight), ("testimony", test))
                        },
                    )
                )
            for panel, consonant in memberships:
                rules = (("eight_words", eight),)
                if panel != "definite_census":
                    rules += (("testimony", test),)
                for rule, end in rules:
                    for index, (convention, target, unit) in enumerate(targets(word, consonant)):
                        prefix = prefixes[int(index == 2)]
                        body = prefix[border] if border > 0 else None
                        closing = (
                            prefix[end] - body if body is not None and end is not None else None
                        )
                        flags, errors, distances = scores(body, closing, target, unit)
                        if panel != "definite_census" and test is not None:
                            flags.add("testimony_within_19")
                            if test == border + 8:
                                flags.add("testimony_at_eight")
                        rec = dict(
                            loc=loc,
                            panel=panel,
                            rule=rule,
                            convention=convention,
                            word=word,
                            consonant=consonant,
                            value=target,
                            consonant_value=unit,
                            body_words=border if body is not None else None,
                            closing_words=end - border if closing is not None else None,
                            body=body,
                            closing=closing,
                            errors=errors,
                            joint_distances=distances,
                            flags=sorted(flags),
                        )
                        if (
                            convention == "ordinary"
                            and end is not None
                            and "eligible_joint" not in flags
                        ):
                            unscorable_joint.append(rec)
                        if any(flag.endswith(("_exact", "_near", "_ending")) for flag in flags):
                            matches.append(rec)
                        if (work, para, i + 1) in {
                            ("BH03994", 2, 14),
                            ("BH00181", 22, 142),
                            ("BB00021", 4, 13),
                        }:
                            seed_checks.setdefault(work, []).append(rec)
                        for collection in (stream, "all"):
                            for inclusion in ("all", "excluding_seeds"):
                                if inclusion == "excluding_seeds" and work in SEEDS:
                                    continue
                                key = collection, inclusion, panel, rule, convention
                                counts[key].update(flags)
                                for mode, distance in zip(("length", "relation"), distances):
                                    nearest_key = (*key, mode)
                                    if (
                                        nearest_key not in nearest
                                        or distance < nearest[nearest_key][0]
                                    ):
                                        nearest[nearest_key] = distance, [loc]
                                    elif distance == nearest[nearest_key][0]:
                                        nearest[nearest_key][1].append(loc)

    assert sum(coverage[s]["words"] for s in ORDER) == 8_658_547
    for stream in ORDER:
        key = (stream, "all", "definite_census", "eight_words", "ordinary")
        assert counts[key]["eligible_window"] == dict(BB=1395, BH=958, AB=192, IT=308)[stream]
    assert [
        (r["body"], r["closing"], r["value"])
        for r in seed_checks["BH03994"]
        if r["panel"] == "named_strict" and r["rule"] == "testimony"
    ] == [(40, 32, 41), (40, 32, 40), (39, 30, 40)]
    assert any(
        "joint_exact" in r["flags"]
        for r in seed_checks["BH00181"]
        if r["convention"] == "ordinary"
    )
    return dict(
        toy_checks=checks,
        coverage=coverage,
        omitted_seed_works=sorted(SEEDS),
        praise=[
            dict(
                work_group=group,
                position=position,
                continuation=continuation,
                occurrences=praise[group, position, continuation]["occurrences"],
                with_waw=praise[group, position, continuation]["with_waw"],
            )
            for group in ("BB00021", "other_BB")
            for position in ("paragraph_start", "internal")
            for continuation in ("all", "الذي قد")
        ],
        praise_BB00021_sites=praise_work_sites,
        counts=[
            dict(collection=c, inclusion=i, panel=p, rule=r, convention=v, **stats)
            for (c, i, p, r, v), stats in counts.items()
        ],
        seed_checks=seed_checks,
        salutation_sites=salutation_sites,
        exact_and_single_unit_cases=matches,
        unscorable_joint=unscorable_joint,
        nearest=[
            dict(
                collection=c,
                inclusion=i,
                panel=p,
                rule=r,
                convention=v,
                metric=m,
                distance=d,
                locations=locs,
            )
            for (c, i, p, r, v, m), (d, locs) in sorted(nearest.items())
        ],
    )


if __name__ == "__main__":
    Path(sys.argv[4]).write_text(
        json.dumps(run(sys.argv[1:4]), ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf8",
    )
