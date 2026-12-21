"""Audit Arabic Bible and Qur’an quotations against their omitted verse vocabulary."""

import argparse
import csv
import gzip
import io
import json
from collections import Counter
from pathlib import Path
from statistics import mean

from quotations import SEEDS, Index, candidates, select
from scores import MODES, holm, information, matched_test, paired_control, sides
from sources import PANELS, bible, quran, works


def write_rows(stream, rows):
    rows = iter(rows)
    first = next(rows, None)
    if first is not None:
        writer = csv.DictWriter(stream, fieldnames=list(first), lineterminator="\n")
        writer.writeheader()
        writer.writerow(first)
        writer.writerows(rows)


def csv_output(path, rows):
    if path.suffix == ".gz":
        with path.open("wb") as raw:
            with gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as archive:
                with io.TextIOWrapper(archive, encoding="utf-8", newline="") as stream:
                    write_rows(stream, rows)
    else:
        with path.open("w", encoding="utf-8", newline="") as stream:
            write_rows(stream, rows)


def location(item, index):
    source = index.verses[item.span.verse]
    return dict(
        panel=item.pin[:2],
        source=source.label,
        pin=item.pin,
        paragraph=item.paragraph,
        citing_start=item.span.start + 1,
        citing_end=item.span.end,
        source_start=item.span.source_start + 1,
        source_end=item.span.source_end,
        seeds="".join(map(str, sorted(item.seeds))),
        overlap=int(item.overlapping),
        continued_left=item.continued_left,
        continued_right=item.continued_right,
        exclusion=item.exclusion,
    )


def ambiguity_rows(ambiguous, indexes):
    for (name, panel, fragment), (count, first) in sorted(
        ambiguous.items(), key=lambda line: (line[0][:2], len(line[0][2]), line[0][2])
    ):
        index = indexes[name]
        hits = index.seeds[len(fragment)][fragment]
        yield dict(
            reference=name,
            panel=panel,
            length=len(fragment),
            fragment=" ".join(fragment),
            citing_occurrences=count,
            first_pin=first[0],
            first_paragraph=first[1],
            first_word=first[2],
            reference_verses=len({verse for verse, _ in hits}),
            reference_locations=" | ".join(
                f"{index.verses[verse].label}@{n + 1}" for verse, n in hits
            ),
        )


def observed(row):
    return row.score(row.window("local"))


def witness(item, index, modes, strata):
    result = location(item, index)
    result["quotation"] = " ".join(item.literal)
    for direction, side in enumerate(("left", "right")):
        omission = item.omissions[direction]
        words = item.contexts[direction][:24]
        if not direction:
            omission = omission[::-1]
            words = words[::-1]
        result[f"{side}_omitted"] = " ".join(omission)
        result[f"{side}_context"] = " ".join(words)
        result[f"{side}_context_words"] = len(words)
        focus = {
            mode: next((row for row in rows if row.direction == direction), None)
            for mode, rows in modes.items()
        }
        primary = focus[MODES[0]]
        result[f"{side}_permutation_eligible"] = int(
            primary is not None
            and not item.exclusion
            and len(words) == 24
            and primary.key + (24,) in strata
        )
        for mode, row in focus.items():
            result[f"{side}_score_{mode}"] = observed(row) if row else None
            result[f"{side}_matches_{mode}"] = (
                " ".join(row.matching(words)) if row else ""
            )
    return result


def summarize(out, indexes, found, coverage, ambiguous):
    tests = []
    strata_rows = []
    controls = []
    top = []
    known = []
    citation_rows = []
    scored_rows = []
    frequency_rows = []
    diagnostics = {}

    for name, index in indexes.items():
        information_by_mode = {mode: information(index.verses, mode) for mode in MODES}
        weights = {mode: value[0] for mode, value in information_by_mode.items()}
        diagnostics[name] = dict(
            verses=len(index.verses),
            words=sum(len(verse.words) for verse in index.verses),
            unique_seeds={
                size: sum(isinstance(hit, tuple) for hit in index.seeds[size].values())
                for size in SEEDS
            },
            shared_seeds={
                size: sum(isinstance(hit, list) for hit in index.seeds[size].values())
                for size in SEEDS
            },
            citing_counts={},
        )
        for mode, (_, frequency, common) in information_by_mode.items():
            for form in sorted(common, key=lambda form: (-frequency[form], form)):
                frequency_rows.append(
                    dict(reference=name, mode=mode, form=form, verses=frequency[form])
                )
        selections = {size: select(found[name], size) for size in SEEDS}
        selected_ids = {
            size: {id(item) for item in selection[0].values()}
            for size, selection in selections.items()
        }
        alignments = Counter((item.pin[:2], item.span.verse) for item in found[name])
        copies = Counter(
            (item.pin[:2], item.span.verse, item.literal) for item in found[name]
        )
        for item in sorted(
            found[name], key=lambda item: (item.pin, item.paragraph, item.span)
        ):
            citation_rows.append(
                dict(
                    reference=name,
                    **location(item, index),
                    repeated=alignments[item.pin[:2], item.span.verse],
                    exact_copies=copies[item.pin[:2], item.span.verse, item.literal],
                    kept="".join(
                        str(size) for size in SEEDS if id(item) in selected_ids[size]
                    ),
                )
            )
            if item.exclusion and (
                item.pin in {"BH00033", "BH00243"}
                and item.paragraph in {16, 42}
                and index.verses[item.span.verse].label in {"ISA 46:13", "ISA 52:7"}
            ):
                modes = {mode: sides(item, mode, weights[mode]) for mode in MODES}
                known.append(dict(reference=name, **witness(item, index, modes, set())))
        for size, (selected, groups) in selections.items():
            for panel in PANELS:
                group = [
                    item
                    for (which, _), item in sorted(selected.items())
                    if which == panel
                ]
                diagnostic = Counter(
                    eligible_before_dedup=sum(
                        len(items)
                        for (which, _), items in groups.items()
                        if which == panel
                    ),
                    excluded=sum(
                        item.exclusion != ""
                        for item in found[name]
                        if item.pin[:2] == panel and size in item.seeds
                    ),
                    citations=len(group),
                    overlapping=sum(item.overlapping for item in group),
                    adjoining=sum(
                        bool(item.continued_left or item.continued_right)
                        for item in group
                    ),
                    no_omitted_side=sum(not any(item.omissions) for item in group),
                )
                diagnostic["shared_citing_windows"] = sum(
                    row[0]
                    for (ref, which, fragment), row in ambiguous.items()
                    if ref == name and which == panel and len(fragment) == size
                )
                diagnostics[name]["citing_counts"][f"{panel}{size}"] = dict(diagnostic)
                primary_strata = set()
                for mode in MODES:
                    all_sides = [
                        row
                        for item in group
                        for row in sides(item, mode, weights[mode])
                    ]
                    main = size == 5 and mode == MODES[0]
                    summary, strata = matched_test(all_sides, collect=main)
                    totals = dict(reference=name, panel=panel, seed=size, mode=mode)
                    tests.append(
                        dict(
                            **totals,
                            citations=len(group),
                            sides=len(all_sides),
                            local_weight=mean(observed(row) for row in all_sides)
                            if all_sides
                            else None,
                            local_hits=sum(observed(row) > 0 for row in all_sides),
                            **summary,
                            holm=None,
                        )
                    )
                    strata_rows.extend(dict(**totals, **row) for row in strata)
                    if main:
                        primary_strata = {
                            (row["direction"], row["size"], row["context_words"])
                            for row in strata
                            if row["n"] >= 5
                        }
                        run_controls(all_sides, name, panel, controls, strata_rows)
                        for side in all_sides:
                            window = side.window("local")
                            scored_rows.append(
                                dict(
                                    reference=name,
                                    **location(side.item, index),
                                    direction=side.direction,
                                    omitted_words=len(
                                        side.item.omissions[side.direction]
                                    ),
                                    context_words=len(window),
                                    tested=int(
                                        side.key + (len(window),) in primary_strata
                                    ),
                                    matches=" ".join(side.matching(window)),
                                    weight=side.score(window),
                                )
                            )

                if size == 5 and panel in {"BB", "BH"}:
                    eligible = []
                    for item in group:
                        modes = {
                            mode: sides(item, mode, weights[mode]) for mode in MODES
                        }
                        primary = modes[MODES[0]]
                        if primary:
                            score = mean(observed(row) for row in primary)
                            eligible.append((-score, item.span.verse, item, modes))
                    for rank, (negative, _, item, modes) in enumerate(
                        sorted(eligible)[:10], 1
                    ):
                        top.append(
                            dict(
                                reference=name,
                                rank=rank,
                                mean_weight=-negative,
                                **witness(item, index, modes, primary_strata),
                            )
                        )

    p_values = {
        (row["reference"], row["panel"]): row["p"]
        for row in tests
        if row["seed"] == 5 and row["mode"] == MODES[0]
    }
    assert len(p_values) == 10
    adjusted = holm(p_values)
    for row in tests:
        if row["seed"] == 5 and row["mode"] == MODES[0]:
            row["holm"] = adjusted[row["reference"], row["panel"]]
    for filename, rows in (
        ("tests.csv", tests),
        ("controls.csv", controls),
        ("strata.csv", strata_rows),
        ("top.csv", top),
        ("known.csv", known),
        ("candidates.csv.gz", citation_rows),
        ("scored-sides.csv.gz", scored_rows),
        ("ambiguous.csv.gz", ambiguity_rows(ambiguous, indexes)),
        ("common-forms.csv", frequency_rows),
    ):
        csv_output(out / filename, rows)
    data = dict(panels=coverage, references=diagnostics)
    (out / "coverage.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def run_controls(all_sides, name, panel, controls, strata_rows):
    comparisons = {}
    for kind in ("opposite", "distant"):
        comparisons[kind] = paired_control(all_sides, kind)
    abridged, detail = matched_test(all_sides, abridged=True, collect=True)
    strata_rows.extend(
        dict(reference=name, panel=panel, seed=5, mode="abridged", **row)
        for row in detail
    )
    by_work = Counter()
    for row in all_sides:
        by_work[row.item.pin] += observed(row)
    strongest = min(by_work, key=lambda pin: (-by_work[pin], pin)) if by_work else ""
    removed, _ = matched_test(
        [row for row in all_sides if row.item.pin != strongest], collect=True
    )
    comparisons["abridged"] = abridged
    comparisons["drop_work"] = dict(removed_work=strongest, **removed)
    keys = list(dict.fromkeys(key for row in comparisons.values() for key in row))
    for kind, result in comparisons.items():
        controls.append(
            dict(
                reference=name,
                panel=panel,
                control=kind,
                **{key: result.get(key) for key in keys},
            )
        )


def run(collection, school, qfile, bible_zip, out):
    out.mkdir(exist_ok=True, parents=True)
    indexes = dict(Bible=Index(bible(bible_zip)), Quran=Index(quran(qfile)))
    found, coverage, ambiguous = candidates(indexes, works(collection, school))
    summarize(out, indexes, found, coverage, ambiguous)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection", type=Path)
    parser.add_argument("school_docx", type=Path)
    parser.add_argument("quran_json", type=Path)
    parser.add_argument("bible_usfm_zip", type=Path)
    parser.add_argument("output", type=Path)
    run(*vars(parser.parse_args()).values())


if __name__ == "__main__":
    main()
