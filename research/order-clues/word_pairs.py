"""Compare documented 15-word orders with fixed, matched two-word exchanges."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys

import numpy as np

from distance_cases import excerpts as distance_excerpts
from distance_model import SCALE, training, view
from read_streams import all_docs, family, lang
from stride_controls import excerpts as stride_excerpts, key, number
from stride_model import CUE, kind

HERE = Path(__file__).resolve().parent
RATINGS = ("read-ratings", "read-repeat-ratings", "stride-ratings")
INSERTIONS = ("stride-controls", "distance-cases")
MEASURES = ("pairs", "triples", "detector", "without_word")
AUTHOR = {"BB": "BB", "BH": "BH"}


def records(name):
    return json.loads((HERE / (name + ".json")).read_text(encoding="utf-8"))["rows"]


def exclusions():
    counts = {}
    excluded = set()
    for name in RATINGS + INSERTIONS:
        if name in RATINGS:
            pins = {r["pin"] for r in records(name) if (r["pin"] or "")[:2] in AUTHOR}
        else:
            rows = records(name)
            pins = {r["host"] for r in rows} | {r["source"][0] for r in rows if r["source"]}
        families = set(map(family, pins))
        counts[name] = dict(pins=len(pins), families=len(families))
        excluded.update(families)
    return excluded, counts


def choose_passages(paths, excluded):
    chosen = {}
    diagnostics = Counter()
    for pin, ps in all_docs(*paths):
        if pin[:2] not in AUTHOR:
            continue
        group = family(pin)
        diagnostics["records"] += 1
        if group in excluded:
            diagnostics["records_excluded"] += 1
            continue
        rank = (key("swap-family", pin), pin)
        if group in chosen and rank >= chosen[group][0]:
            continue
        eligible = []
        for line, words in ps:
            if len(words) >= 25 and (language := lang(words)) in ("ar", "fa"):
                eligible.append((line, words, language))
        case = None
        if eligible:
            line, words, language = eligible[number("swap-paragraph", pin) % len(eligible)]
            start = 5 + number("swap-start", pin) % (len(words) - 24)
            assert start >= 5 and len(words) - start - 15 >= 5
            case = (line, start, language, words[start : start + 15])
        chosen[group] = rank, case
    for group, ((_, pin), case) in sorted(chosen.items()):
        if case is None:
            diagnostics[f"{pin[:2]}_no_eligible_paragraph"] += 1
            continue
        line, start, language, words = case
        yield ("documented", pin, group, line, start, language, words)
    yield dict(diagnostics, families_remaining=len(chosen))


def exchange(pin, words, common):
    movable = [i for i in range(1, 14) if words[i] not in CUE]
    tags = [view(w, common)[5][1:] for w in words]
    classes = [kind(w, common) for w in words]
    pairs = (
        (
            classes[i] != classes[j],
            abs(len(words[i]) - len(words[j])),
            key("swap-match", pin, i, j),
            i,
            j,
        )
        for i, j in combinations(movable, 2)
        if j - i >= 3 and words[i] != words[j] and tags[i] == tags[j]
    )
    return min(pairs, default=None)


def changed(words, swapped, size):
    pairs = [(words[i : i + size], swapped[i : i + size]) for i in range(16 - size)]
    return [(a, b) for a, b in pairs if a != b]


def attestation(paths, targets):
    # A single owner is sufficient until a second family attests the same n-gram.
    both = "*"
    lookups = [{word: None for word in target} for target in targets]
    for pin, ps in all_docs(*paths):
        if pin[:2] not in ("BB", "BH", "AB"):
            continue
        group = family(pin)
        for _, words in ps:
            for lookup, tails in zip(
                lookups, (zip(words, words[1:]), zip(words, words[1:], words[2:]))
            ):
                for words_here in tails:
                    owner = lookup.get(words_here, False)
                    if owner is not False and owner != both and owner != group:
                        lookup[words_here] = group if owner is None else both
    return lookups


def model_scores(model, data):
    if not data:
        return np.empty((0, 2), dtype=np.int32)
    codes = model.codes.matrix(
        [w for originals, swapped in data for words in (originals, swapped) for w in words]
    )
    left = np.flatnonzero(np.arange(len(codes)) % 15 != 14)
    return model.values(codes, left, left + 1).reshape(-1, 2, 14).sum(axis=2)


def summaries(scored):
    groups = defaultdict(list)
    for row in scored:
        source, _, _, _, language, author, _, same_class, unseen, pairs, triples, _, _ = row
        for unit in (
            source,
            f"{source}/{language}",
            f"{source}/{author}",
            f"{source}/{author}/{language}",
        ):
            for subset in (
                "all",
                "full_class" if same_class else "different_class",
                "no_pairs" if not any(pairs) else "pair_evidence",
                "no_triples" if not any(triples) else "triple_evidence",
                "unseen_swapped_word" if unseen else "both_swapped_words_seen",
            ):
                groups[unit, subset].append(row[-4:])
    report = defaultdict(dict)
    for (unit, subset), values in sorted(groups.items()):
        scores = {}
        for i, measure in enumerate(MEASURES):
            pairs = [v[i] for v in values]
            wins = sum(a > b for a, b in pairs)
            ties = sum(a == b for a, b in pairs)
            scores[measure] = dict(
                wins=wins,
                ties=ties,
                losses=len(values) - wins - ties,
                abstention_rate=ties / len(values),
                only_documented=sum(a > 0 and b == 0 for a, b in pairs) if i < 2 else None,
                only_swapped=sum(b > 0 and a == 0 for a, b in pairs) if i < 2 else None,
                evidence_both=sum(a > 0 and b > 0 for a, b in pairs) if i < 2 else None,
                evidence_neither=sum(a == 0 and b == 0 for a, b in pairs) if i < 2 else None,
            )
        report[unit][subset] = dict(n=len(values), **scores)
    return report


def run(paths):
    excluded, exclusion_counts = exclusions()
    *passages, diagnostics = choose_passages(paths, excluded)
    for source, load, filename in (
        ("stride_authored", stride_excerpts, "stride-authored.tsv"),
        ("distance_authored", distance_excerpts, "distance-prose.tsv"),
    ):
        for language, items in load(HERE / filename).items():
            for pin, _, words, _ in items:
                start = (len(words) - 15) // 2
                passages.append(
                    (source, pin, None, None, start, language, words[start : start + 15])
                )
    model, training_stats = training(paths)
    targets = [set(), set()]
    cases = []
    ineligible = []
    comparisons = []
    tokens = []
    for source, pin, group, line, start, language, words in passages:
        author = AUTHOR[pin[:2]] if source == "documented" else "newly_composed"
        info = (source, pin, line, start, language, author)
        selected = exchange(pin, words, model.codes.common)
        if selected is None:
            ineligible.append(info)
            continue
        mismatch, _, _, i, j = selected
        swapped = list(words)
        swapped[i], swapped[j] = swapped[j], swapped[i]
        unseen = sum(not model.codes.encode(words[k])[0] for k in (i, j))
        cases.append((*info, [i, j], not mismatch, unseen))
        swapped = tuple(swapped)
        tokens.append((words, swapped))
        joins = [changed(words, swapped, size) for size in (2, 3)]
        assert len(joins[0]) == 4
        comparisons.append((group, joins))
        for target, joins_of_size in zip(targets, joins):
            target.update(t for pair in joins_of_size for t in pair)
    lookups = attestation(paths, targets)
    original = model_scores(model, tokens)
    weights = model.w.copy()
    try:
        model.w[1] = 0
        ablated = model_scores(model, tokens)
        for index in range(min(12, len(tokens))):
            assert ablated[index].tolist() == [int(model.score(w).sum()) for w in tokens[index]]
    finally:
        model.w[:] = weights
    for index in range(min(12, len(tokens))):
        assert original[index].tolist() == [int(model.score(w).sum()) for w in tokens[index]]
    scored = []
    for case, (group, joins), a, b in zip(cases, comparisons, original, ablated):
        exact = [
            [
                sum(lookup[p[i]] is not None and lookup[p[i]] != group for p in pairs)
                for i in (0, 1)
            ]
            for lookup, pairs in zip(lookups, joins)
        ]
        scored.append((*case, *exact, a.tolist(), b.tolist()))
    return dict(
        plan_sha256=sha256((HERE / "word-pairs-plan.md").read_bytes()).hexdigest(),
        exclusion_counts=exclusion_counts,
        excluded_families=len(excluded),
        sampling=diagnostics,
        before_exchange={
            "|".join(k): v for k, v in sorted(Counter((r[0], r[5]) for r in passages).items())
        },
        training=training_stats,
        detector_scale=SCALE,
        scores_in_order=["documented", "swapped"],
        columns=[
            "set",
            "pin",
            "paragraph_line",
            "zero_based_start",
            "language",
            "author",
            "zero_based_exchange",
            "full_class",
            "unseen_swapped_words",
            *MEASURES,
        ],
        ineligible_columns=[
            "set",
            "pin",
            "paragraph_line",
            "zero_based_start",
            "language",
            "author",
        ],
        ineligible=ineligible,
        summary=summaries(scored),
        cases=scored,
    )


if __name__ == "__main__":
    cache, ab, output = sys.argv[1:]
    result = run((cache, ab))
    with open(output, "w", encoding="utf-8") as file:
        file.write("{\n")
        for name, value in result.items():
            if name != "cases":
                file.write(json.dumps(name) + ":" + json.dumps(value, ensure_ascii=False) + ",\n")
        file.write('"cases":[\n')
        file.write(",\n".join(json.dumps(row, ensure_ascii=False) for row in result["cases"]))
        file.write("\n]}\n")
