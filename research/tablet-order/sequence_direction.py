"""Test orientations of shared indexed adjacencies and stage masked readings."""

import sys
from collections import Counter, defaultdict
from contextlib import chdir
from fractions import Fraction
from functools import cache
from pathlib import Path
from itertools import product

import numpy as np

from interior import scramble
from language import nearby, packet
from materials import HERE, documents, family, holm, load, save, stable
from recover import groups
from refrain_factor import keys
from volumes import BAGS, TO, V, W, mark

ALPHABET_SEED = 483902
FLIP_SEED = 68319
PACKET_SEED = 483903
METHODS = ("spelling", "spelling_plus_value", "word_distance")


def witnesses(comparisons):
    evidence = defaultdict(lambda: [defaultdict(set), defaultdict(set)])
    runs = defaultdict(set)
    reordered_runs = defaultdict(set)
    for pair, comparison in sorted(comparisons.items()):
        books = pair.split("|")
        reordered = comparison["reordered"]
        for a, b, sign in comparison["links"]:
            link = tuple(sorted((a, b)))
            side = int(link != (a, b))
            evidence[link][side][pair].add(books[0])
            evidence[link][side ^ int(sign < 0)][pair].add(books[1])
        for sign, path in comparison["chains"]:
            if sign == 1:
                runs[tuple(path)].add(pair)
                if reordered:
                    reordered_runs[tuple(path)].add(pair)
    return evidence, reordered_runs, runs


def title_positions(doc):
    by_title = defaultdict(list)
    position = 0
    for p, row in doc.paragraphs.items():
        for i, (word, _, _) in enumerate(row):
            if title := mark(word):
                by_title[TO[title]].append((position, p, i))
            position += 1
    assert position == doc.length
    return dict(by_title)


def offset(doc, location, side=0):
    _, p, i = location
    return doc.word(p, i + side)


def centered(first, last, n):
    return Fraction(2 * n - 2 * last - 1, 2 * n), Fraction(2 * first + 1, 2 * n)


def contributions(a, b, n, m):
    a_end, a_start = centered(a[0][0], a[-1][0], n)
    b_end, b_start = centered(b[0][0], b[-1][0], m)
    return a_end + b_start, b_end + a_start


def compare_values(labels):
    @cache
    def equal_keys(x, y):
        return np.flatnonzero(labels[:, x] == labels[:, y])

    return equal_keys


def numeric_scores(a, b, n, m, basis, labels, equal_keys):
    """Sum one averaged distance contribution per value among unmatched titles."""
    keys_at, differences = [], []
    max_label = int(labels.max()) + 1
    for x, y in product(sorted(a.keys() - b.keys()), sorted(b.keys() - a.keys())):
        at = equal_keys(*sorted((x, y)))
        if len(at) == 0:
            continue
        keys_at.append(at * max_label + labels[at, x])
        # Difference of reverse and forward, in units of 1/(n*m).
        difference = (a[x][0][0] + a[x][-1][0] + 1) * m
        difference -= (b[y][0][0] + b[y][-1][0] + 1) * n
        differences.append(np.full(len(at), difference, dtype=np.int64))
    scores = np.full(len(labels), np.sign(basis), dtype=np.int8)
    if not keys_at:
        return scores
    cells, inverse = np.unique(np.concatenate(keys_at), return_inverse=True)
    sums = np.bincount(inverse, weights=np.concatenate(differences))
    counts = np.bincount(inverse)
    draws = cells // max_label
    margins = basis + np.bincount(draws, weights=sums / counts, minlength=len(labels))
    scores[:] = np.sign(margins)
    # Recheck near-equalities with exact fractions so that rounding never breaks ties.
    bounds = abs(basis) + np.bincount(
        draws, weights=abs(sums) / counts, minlength=len(labels)
    )
    possible_ties = np.flatnonzero((bounds > 0) & (abs(margins) <= 1e-12 * bounds))
    for draw in possible_ties:
        left, right = np.searchsorted(draws, [draw, draw + 1])
        exact = basis + sum(
            Fraction(int(sums[i]), int(counts[i])) for i in range(left, right)
        )
        scores[draw] = (exact > 0) - (exact < 0)
    return scores


def value_loci(a, b, da, db):
    by_value = defaultdict(list)
    for x, y in product(sorted(a.keys() - b.keys()), sorted(b.keys() - a.keys())):
        if V[x] == V[y]:
            values = contributions(a[x], b[y], da.length, db.length)
            by_value[int(V[x])].append(
                (
                    values,
                    dict(
                        titles=[W[x], W[y]],
                        first_last=[
                            [offset(da, a[x][i]) for i in (0, -1)],
                            [offset(db, b[y][i]) for i in (0, -1)],
                        ],
                    ),
                )
            )
    summary = []
    added = [Fraction(0), Fraction(0)]
    for value, rows in sorted(by_value.items()):
        averages = [sum(r[0][i] for r in rows) / len(rows) for i in (0, 1)]
        for i in (0, 1):
            added[i] += averages[i]
        summary.append(
            dict(
                value=value,
                distance=list(map(float, averages)),
                cross_pairs=[loci for _, loci in rows],
            )
        )
    return added, summary


def distance_draws(a, b, da, db, shared, labels):
    counts = np.zeros((2, len(labels)), dtype=np.int16)
    proofs = [[], []]
    for i, (source, target, doc_s, doc_t) in enumerate(
        ((a, b, da, db), (b, a, db, da))
    ):
        for title in shared:
            weights = labels[:, title]
            left = np.array([doc_s.length - loc[0] for loc in source[title]])
            right = np.array([loc[0] for loc in target[title]])
            # Distances outside the supported range cannot hit under any key.
            left = left[left <= weights.max()]
            right = right[right <= weights.max()]
            distances = np.unique(left[:, None] + right)
            hit = np.isin(weights, distances)
            counts[i] += hit
            if hit[0]:
                by_position = {loc[0]: loc for loc in target[title]}
                value = int(weights[0])
                pairs = []
                for loc in source[title]:
                    if arrival := by_position.get(value - (doc_s.length - loc[0])):
                        pairs.append([offset(doc_s, loc), offset(doc_t, arrival)])
                assert pairs
                proofs[i].append(dict(title=W[title], value=value, loci=pairs))
    return np.sign(counts[0] - counts[1]).astype(np.int8), proofs


def link_scores(da, db, a, b, labels, equal_keys):
    shared = sorted(a.keys() & b.keys())
    exact = [Fraction(0), Fraction(0)]
    locations = []
    for t in shared:
        forward, reverse = contributions(a[t], b[t], da.length, db.length)
        exact[0] += forward
        exact[1] += reverse
        locations.append(
            dict(
                title=W[t],
                distance=[float(forward), float(reverse)],
                first_last=[
                    [offset(da, a[t][i]) for i in (0, -1)],
                    [offset(db, b[t][i]) for i in (0, -1)],
                ],
            )
        )
    basis = (exact[1] - exact[0]) * da.length * db.length
    assert basis.denominator == 1
    spell = int(basis > 0) - int(basis < 0)
    numeric = numeric_scores(a, b, da.length, db.length, int(basis), labels, equal_keys)
    added, numeric_loci = value_loci(a, b, da, db)
    combined = [x + y for x, y in zip(exact, added)]
    assert (int(combined[1] > combined[0]) - int(combined[1] < combined[0])) == numeric[
        0
    ]
    distance, distance_loci = distance_draws(a, b, da, db, shared, labels)
    votes = [spell, int(numeric[0]), int(distance[0])]
    detail = dict(
        votes=dict(zip(METHODS, votes)),
        spelling=dict(distance=list(map(float, exact)), shared_titles=locations),
        spelling_plus_value=dict(
            distance=list(map(float, combined)), added_classes=numeric_loci
        ),
        word_distance=dict(hits=[len(z) for z in distance_loci], proofs=distance_loci),
    )
    return detail, numeric, distance


def score_counts(votes):
    correct = votes.count(1)
    wrong = votes.count(-1)
    return dict(
        correct=correct,
        wrong=wrong,
        ties=votes.count(0),
        informative=correct + wrong,
        underpowered=correct + wrong < 30,
        correct_minus_wrong=correct - wrong,
    )


def flip_test(votes):
    graph = defaultdict(set)
    for a, b in votes:
        graph[a].add(b)
        graph[b].add(a)
    remaining = set(graph)
    components = []
    while remaining:
        stack = [min(remaining)]
        seen = set(stack)
        while stack:
            for neighbor in graph[stack.pop()] - seen:
                stack.append(neighbor)
                seen.add(neighbor)
        remaining -= seen
        components.append(sorted(seen))
    component_id = {k: i for i, members in enumerate(components) for k in members}
    totals = np.zeros(len(components), dtype=int)
    for (a, b), vote in votes.items():
        totals[component_id[a]] += vote
    observed = int(totals.sum())
    exact = len(totals) <= 16
    if exact:
        null = np.array([0])
        for total in totals:
            null = np.concatenate((null + total, null - total))
        p = float(np.mean(null >= observed))
    else:
        rng = np.random.default_rng(FLIP_SEED)
        null = np.empty(99999, dtype=int)
        for start in range(0, len(null), 1000):
            stop = min(start + 1000, len(null))
            flips = (
                2 * rng.integers(0, 2, size=(stop - start, len(totals)), dtype=np.int8)
                - 1
            )
            null[start:stop] = flips @ totals
        p = (1 + int(np.count_nonzero(null >= observed))) / (len(null) + 1)
    return dict(
        p=p,
        draws=len(null),
        exact=exact,
        components=len(components),
        component_sizes=list(map(len, components)),
        component_scores=totals.tolist(),
        null_mean=float(null.mean()),
        null_ties=int(np.count_nonzero(null == observed)),
    )


def key_test(totals):
    null = totals[1:]
    return dict(
        p=(1 + int(np.count_nonzero(null >= totals[0]))) / len(totals),
        draws=len(null),
        observed=int(totals[0]),
        null_mean=float(null.mean()),
        null_ties=int(np.count_nonzero(null == totals[0])),
    )


def evaluate(links, evidence, details, draws, older):
    selected = {
        k: (-1 if evidence[k][1] else 1)
        for k in links
        if not (evidence[k][0] and evidence[k][1])
    }
    votes = {
        method: {k: s * details[k]["votes"][method] for k, s in selected.items()}
        for method in METHODS
    }
    new_votes = {
        method: [v for k, v in values.items() if all(family(w) not in older for w in k)]
        for method, values in votes.items()
    }
    excluded = len(selected) - len(new_votes["spelling"])
    stats = dict(
        unique_links=len(links),
        nonconflicting=len(selected),
        conflicts=len(links) - len(selected),
        tests={method: score_counts(list(v.values())) for method, v in votes.items()},
        without_older_inba=dict(
            excluded_links=excluded,
            nonconflicting=len(selected) - excluded,
            tests={method: score_counts(v) for method, v in new_votes.items()},
        ),
    )
    increment = np.zeros(10000, dtype=int)
    distance = np.zeros(10000, dtype=int)
    for k, orientation in selected.items():
        numeric, literal = draws[k]
        increment += orientation * numeric - votes["spelling"][k]
        distance += orientation * literal
    stats["tests"]["spelling"].update(flip_test(votes["spelling"]))
    stats["tests"]["spelling_plus_value"].update(key_test(increment))
    stats["tests"]["word_distance"].update(key_test(distance))
    return stats


def reading(documents_by_id, positions, path, side):
    joins, joined_loci = [], []
    for a, b in zip(path, path[1:]):
        start, finish = positions[a], positions[b]
        shared = start.keys() & finish.keys()
        if not shared:
            joins.append(None)
            joined_loci.append(None)
            continue
        title = min(shared, key=lambda t: (-start[t][-1][0], finish[t][0][0], t))
        x, y = start[title][-1], finish[title][0]
        joins.append(((a, x), (b, y)))
        joined_loci.append(
            dict(
                title=W[title],
                departure=offset(documents_by_id[a], x),
                arrival=offset(documents_by_id[b], y),
            )
        )
    anchors = [joins[0][0] if joins[0] else None] + [
        join[1] if join else None for join in joins
    ]
    row, outward = [], []
    gap = None
    for i, anchor in enumerate(anchors):
        if not anchor:
            gap = dict(position=i + 1, work=path[i], reason="no_shared_title")
            break
        work, loc = anchor
        doc = documents_by_id[work]
        word = offset(doc, loc, side)
        if not word:
            gap = dict(
                position=i + 1,
                work=work,
                reason="paragraph_boundary",
                anchor=offset(doc, loc),
            )
            break
        row.append(word)
        outward.append(offset(doc, loc, 2 * side))
    return dict(
        path=path,
        side=side,
        joins=joined_loci,
        prefix=len(row),
        gap=gap,
        first_six=row[:6],
        next_six=row[6:12],
        loci=row,
        outward=outward,
    )


def overlapping_witnesses(path, runs):
    at = {k: j for j, k in enumerate(path)}
    overlaps = []
    for other, witnesses_for_run in runs.items():
        for i, k in enumerate(other):
            j = at.get(k, -1)
            if j < 0 or (i > 0 and j > 0 and other[i - 1] == path[j - 1]):
                continue
            span = 0
            while (
                i + span < len(other)
                and j + span < len(path)
                and other[i + span] == path[j + span]
            ):
                span += 1
            if span >= 2:
                overlaps.append(
                    dict(
                        path_positions=[j + 1, j + span],
                        witness_path_positions=[i + 1, i + span],
                        witness_pairs=sorted(witnesses_for_run),
                    )
                )
    return sorted(overlaps, key=lambda r: (r["path_positions"], r["witness_pairs"]))


def paths_and_readings(docs, positions, runs, all_runs, details, evidence):
    longest = max(map(len, runs), default=0)
    chains, rows = [], []
    for path, pairs in sorted(runs.items()):
        if len(set(path)) < 6:
            continue
        steps = []
        for a, b in zip(path, path[1:]):
            k = tuple(sorted((a, b)))
            sign = 1 if (a, b) == k else -1
            steps.append(
                dict(
                    works=[a, b],
                    conflict=bool(all(evidence[k])),
                    votes={m: sign * v for m, v in details[k]["votes"].items()},
                )
            )
        chains.append(
            dict(
                path=path,
                witnesses=sorted(pairs),
                overlaps=overlapping_witnesses(path, all_runs),
                links=steps,
                orientations={
                    m: score_counts([s["votes"][m] for s in steps]) for m in METHODS
                },
            )
        )
        rows.extend(reading(docs, positions, path, side) for side in (-1, 1))
    if not chains:
        return dict(
            chains=[],
            longest_same_order_run=longest,
            reading_rows=[],
            reading_status="blocked",
            gap_reasons={"no_qualifying_run": 1},
            blocking_gap_reasons={"no_qualifying_run": 1},
            complete_rows=0,
            distinct_complete_rows=0,
            complete_continuations=0,
            selected_cases=[],
        ), []
    examples = []
    selected, seen = [], set()
    for row in sorted(
        rows, key=lambda x: stable("/".join(x["path"]) + "/" + str(x["side"]))
    ):
        if row["prefix"] < 6:
            continue
        seq = row["first_six"]
        text = tuple(locus[-1] for locus in seq)
        if text in seen:
            continue
        seen.add(text)
        if len(selected) == 12:
            continue
        case = stable("/".join(row["path"]) + "/" + str(row["side"]))
        selected.append(case)
        row["packet_case"] = case
        controls = [
            ("ordered", seq),
            ("shuffled", scramble(seq)),
            ("reversed", seq[::-1]),
        ]
        if all(row["outward"][:6]):
            controls.append(("outward", row["outward"][:6]))
        else:
            row["outward_gap_positions"] = [
                i + 1 for i, x in enumerate(row["outward"][:6]) if x is None
            ]
        try:
            controls.append(("prose", nearby(docs, seq, 6)))
        except ValueError:
            row["intact_comparison_gap"] = True
        examples.extend((case, role, loci) for role, loci in controls)
    gaps = Counter(row["gap"]["reason"] for row in rows if row["gap"])
    blocking = Counter(row["gap"]["reason"] for row in rows if row["prefix"] < 6)
    return dict(
        chains=chains,
        longest_same_order_run=longest,
        reading_rows=rows,
        reading_status="packet_ready" if selected else "blocked",
        gap_reasons=gaps,
        blocking_gap_reasons=blocking,
        complete_rows=sum(r["prefix"] >= 6 for r in rows),
        distinct_complete_rows=len(seen),
        complete_continuations=sum(r["prefix"] >= 12 for r in rows),
        selected_cases=selected,
    ), examples


def main(src, folder, output):
    comparisons = load("sequence-comparisons.json.gz")
    evidence_and_runs = {g: witnesses(c) for g, c in comparisons.items()}
    all_links = sorted(
        {k for evidence, _, _ in evidence_and_runs.values() for k in evidence}
    )
    added = {w for k in all_links for w in k}
    docs = {k: d for k, d in documents(src, folder).items() if k in added}
    positions = {k: title_positions(d) for k, d in docs.items()}
    with chdir(HERE):
        prior, _ = groups()
    older = {family(k) for paths in prior.values() for path in paths for k in path}
    assignments = keys(9999, ALPHABET_SEED, True) @ BAGS.T
    assert np.array_equal(assignments[0], V)
    same_value = compare_values(assignments)
    details = {}
    draws = {}
    for a, b in all_links:
        detail, numeric, distance = link_scores(
            docs[a], docs[b], positions[a], positions[b], assignments, same_value
        )
        details[a, b] = detail
        draws[a, b] = numeric, distance
    out = dict(
        seeds=dict(
            alphabet=ALPHABET_SEED, component_flip=FLIP_SEED, packet=PACKET_SEED
        ),
        vote_convention="1 favors listed order, -1 favors reverse, 0 ties",
        witness_convention="First entry supports the listed order, second supports reverse",
        null_statistics=dict(
            spelling="correct minus wrong",
            spelling_plus_value="change in correct minus wrong from spelling",
            word_distance="correct minus wrong",
        ),
        links={"|".join(k): dict(works=k, **v) for k, v in details.items()},
        older_inba_families=len(older),
        gap_settings={},
    )
    primary_examples = []
    for gap, (evidence, runs, all_runs) in evidence_and_runs.items():
        c = comparisons[gap]
        reordered = {
            k
            for k, d in evidence.items()
            if any(c[p]["reordered"] for side in d for p in side)
        }
        comparisons_only = set(evidence) - reordered
        sides = {
            "|".join(k): [
                {p: sorted(books) for p, books in sorted(direction.items())}
                for direction in directions
            ]
            for k, directions in sorted(evidence.items())
        }
        conflicts = [k for k, v in sides.items() if all(v)]
        stats = {}
        for name, subset in (
            ("reordered", reordered),
            ("nonreordered_only", comparisons_only),
        ):
            stats[name] = evaluate(subset, evidence, details, draws, older)
            counts = {
                m: [v[k] for k in ("correct", "wrong", "ties", "p")]
                for m, v in stats[name]["tests"].items()
            }
            print(gap, name, counts, flush=True)
        if gap == "4":
            stats["reordered"]["holm"] = holm(
                {m: v["p"] for m, v in stats["reordered"]["tests"].items()}
            )
        reading_report, examples = paths_and_readings(
            docs, positions, runs, all_runs, details, evidence
        )
        out["gap_settings"][gap] = dict(
            stats=stats, witnesses=sides, conflicts=conflicts, **reading_report
        )
        if gap == "4":
            primary_examples = examples
    out["blind"] = packet(Path(output), "chains", primary_examples, PACKET_SEED)
    save("sequence-direction.json.gz", out)
    print(
        "readings",
        {
            g: dict(
                chains=len(v["chains"]),
                **{
                    k: v.get(k)
                    for k in (
                        "complete_rows",
                        "distinct_complete_rows",
                        "complete_continuations",
                        "gap_reasons",
                    )
                },
            )
            for g, v in out["gap_settings"].items()
        },
        "packet",
        len(primary_examples),
    )


if __name__ == "__main__":
    main(*sys.argv[1:])
