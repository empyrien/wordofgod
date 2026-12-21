"""Test orientation on indexed adjacencies with the previous endpoint families held out."""

import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product

import numpy as np

from materials import documents, family, holm, load, save
from sequence_direction import (
    ALPHABET_SEED,
    FLIP_SEED,
    METHODS,
    compare_values,
    contributions,
    flip_test,
    key_test,
    keys,
    link_scores,
    score_counts,
    title_positions,
    witnesses,
)
from volumes import BAGS, V, W

TARGET_VALUE = 176


def four_page_adjacencies(books):
    by_book = {}
    for book, rows in sorted(books.items()):
        neighbors = {}
        for (start, a), (end, b) in zip(rows, rows[1:]):
            if a is None or b is None:
                continue
            limit = 1 if book.endswith("#") else 4
            if end[0] - start[0] > limit:
                continue
            sign = 1 if a < b else -1
            k = tuple(sorted((a, b)))
            assert k not in neighbors
            neighbors[k] = (sign, start, end)
        by_book[book] = neighbors
    return by_book


def agreement(adjacencies, comparisons, direction):
    differences = {}
    total = 0
    for pair, comparison in sorted(comparisons.items()):
        a, b = pair.split("|")
        x, y = adjacencies[a], adjacencies[b]
        from_slots = {k: (x[k][0], y[k][0]) for k in x.keys() & y.keys()}
        frozen = {}
        for c, d, sign in comparison["links"]:
            k = tuple(sorted((c, d)))
            first = 1 if (c, d) == k else -1
            frozen[k] = (first, first * sign)
            recorded = direction["gap_settings"]["4"]["witnesses"]["|".join(k)]
            assert a in recorded[int(first < 0)][pair]
            assert b in recorded[int(first * sign < 0)][pair]
        missing = sorted(frozen.keys() - from_slots.keys())
        extra = sorted(from_slots.keys() - frozen.keys())
        wrong = sorted(
            k for k in from_slots.keys() & frozen.keys() if from_slots[k] != frozen[k]
        )
        if missing or extra or wrong:
            differences[pair] = dict(
                missing=missing, extra=extra, wrong_orientation=wrong
            )
        total += len(frozen)
    return dict(
        book_pairs=len(comparisons),
        repeated_links_with_multiplicity=total,
        agreeing_pairs=len(comparisons) - len(differences),
        differences=differences,
    )


def transfer_links(adjacencies, held_out):
    evidence = defaultdict(dict)
    exclusions = Counter()
    for book, links in adjacencies.items():
        for pair, occurrence in links.items():
            a, b = map(family, pair)
            if a in held_out or b in held_out:
                exclusions["held_family_occurrences"] += 1
            elif a == b:
                exclusions["within_family_occurrences"] += 1
            else:
                evidence[pair][book] = occurrence
    kept = {"two_or_more_books": {}, "one_book": {}}
    conflicts = {}
    for pair, matches in sorted(evidence.items()):
        signs = {m[0] for m in matches.values()}
        if len(signs) != 1:
            conflicts[pair] = matches
            continue
        group = "one_book" if len(matches) == 1 else "two_or_more_books"
        kept[group][pair] = (signs.pop(), matches)
    return kept, conflicts, exclusions


def with_document_positions(docs, keys):
    return {k: title_positions(docs[k]) for k in sorted(keys)}


def sign(value):
    return int(value > 0) - int(value < 0)


def contribution_profile(a, b, n, m):
    forward, reverse = contributions(a, b, n, m)
    placements = [
        dict(
            departure_word=numbers[0],
            arrival_word=numbers[1],
            departure_from_end=length - numbers[0] + 1,
            arrival_from_start=numbers[1],
        )
        for numbers, length in (
            ((a[-1][0] + 1, b[0][0] + 1), n),
            ((b[-1][0] + 1, a[0][0] + 1), m),
        )
    ]
    for p in placements:
        p["edge_count"] = int(p["departure_from_end"] <= 10) + int(
            p["arrival_from_start"] <= 10
        )
    return (forward, reverse), placements


def placement_counts(placements):
    return dict(
        Counter(
            ("both_interior", "one_edge", "both_edges")[p["edge_count"]]
            for p in placements
        )
    )


def length_audit(a, b, n, m, observed_sign, full=False):
    """Return exact true votes and an audit in the recorded book order."""
    shared = sorted(a.keys() & b.keys())
    exact = [Fraction(0), Fraction(0)]
    exact_loci = []
    for title in shared:
        distances, placements = contribution_profile(a[title], b[title], n, m)
        exact[0] += distances[0]
        exact[1] += distances[1]
        if full:
            exact_loci.append(
                dict(
                    title=W[title],
                    distances=list(map(float, distances)),
                    placements=placements,
                )
            )
    eligible = defaultdict(list)
    for x, y in product(sorted(a.keys() - b.keys()), sorted(b.keys() - a.keys())):
        if V[x] == V[y]:
            distances, placements = contribution_profile(a[x], b[y], n, m)
            eligible[int(V[x])].append((x, y, distances, placements))
    averaged = {
        value: tuple(sum(row[2][i] for row in rows) / len(rows) for i in (0, 1))
        for value, rows in eligible.items()
    }
    combined = [exact[i] + sum(ds[i] for ds in averaged.values()) for i in (0, 1)]
    without = [
        total - subtract
        for total, subtract in zip(combined, averaged.get(TARGET_VALUE, (0, 0)))
    ]
    votes = dict(
        spelling=sign(exact[1] - exact[0]),
        combined=sign(combined[1] - combined[0]),
        without_176=sign(without[1] - without[0]),
    )
    classes = {}
    for value, rows in sorted(eligible.items()):
        if value != TARGET_VALUE and not full:
            continue
        contributions_for_value = [
            dict(titles=[W[x], W[y]], distances=list(map(float, ds)), placements=places)
            for x, y, ds, places in rows
        ]
        class_distance = averaged[value]
        points = [combined[i] - class_distance[i] for i in (0, 1)]
        placement = [placement_counts(row[3][i] for row in rows) for i in (0, 1)]
        direct = [
            sum(int(row[3][i]["edge_count"] == 2) for row in rows) for i in (0, 1)
        ]
        classes[str(value)] = dict(
            mean_distances=list(map(float, class_distance)),
            signed_margin=float(class_distance[1] - class_distance[0]),
            cross_pairs=contributions_for_value,
            edge_placements=placement,
            direct_final_ten_to_first_ten=direct,
            direct_final_ten_to_first_ten_vote=sign(direct[0] - direct[1]),
            without_class=dict(
                distances=list(map(float, points)),
                signed_margin=float(points[1] - points[0]),
                vote=sign(points[1] - points[0]),
            ),
        )
    return dict(
        recorded_orientation=observed_sign,
        votes=votes,
        spelling=dict(
            distances=list(map(float, exact)),
            signed_margin=float(exact[1] - exact[0]),
            contributions=exact_loci,
        ),
        combined=dict(
            distances=list(map(float, combined)),
            signed_margin=float(combined[1] - combined[0]),
        ),
        without_176=dict(
            distances=list(map(float, without)),
            signed_margin=float(without[1] - without[0]),
        ),
        value_classes=classes,
    )


def recorded_audit(pair, orientation, docs, positions, full=False):
    a, b = pair if orientation == 1 else pair[::-1]
    detail = length_audit(
        positions[a],
        positions[b],
        docs[a].length,
        docs[b].length,
        orientation,
        full=full,
    )
    return dict(
        recorded_order=[a, b],
        alternative_order=[b, a],
        lengths=[docs[a].length, docs[b].length],
        **detail,
    )


def change_summary(change):
    return dict(
        changed=sum(v != 0 for v in change.values()),
        net_gain=sum(change.values()),
        _under_30_changed_links=sum(v != 0 for v in change.values()) < 30,
        change_sizes=sorted(Counter(change.values()).items()),
    )


def summarize_transfer(links, assignments, same_value, docs, positions):
    if not links:
        return dict(
            status="empty",
            links=0,
            names_both_works=0,
            links_with_shared_names=0,
            scores={},
            tests={},
            holm={},
            changed_links={},
            contributions_176={},
        )
    correct_votes = {m: {} for m in METHODS}
    without_176 = {}
    gained, gained_176 = {}, {}
    null_gain = np.zeros(len(assignments), dtype=int)
    null_literal = null_gain.copy()
    name_coverage = Counter()
    changed, target_loci, ledger = {}, {}, {}
    for pair, (direction, occurrences) in links.items():
        a, b = pair
        pa, pb = positions[a], positions[b]
        detail, numeric, literal = link_scores(
            docs[a], docs[b], pa, pb, assignments, same_value
        )
        all_classes = {
            r["value"] for r in detail["spelling_plus_value"]["added_classes"]
        }
        name_coverage["either"] += bool(pa or pb)
        name_coverage["both"] += bool(pa and pb)
        name_coverage["shared"] += bool(pa.keys() & pb.keys())
        name_coverage["has_added_value_class"] += bool(all_classes)
        for method in METHODS:
            correct_votes[method][pair] = direction * detail["votes"][method]
        base = correct_votes["spelling"][pair]
        combined = correct_votes["spelling_plus_value"][pair]
        gain = combined - base
        gained[pair] = gain
        null_gain += direction * numeric - base
        null_literal += direction * literal
        no_target = combined
        if gain or TARGET_VALUE in all_classes:
            audit = recorded_audit(pair, direction, docs, positions, full=bool(gain))
            assert (
                audit["votes"]["combined"] == combined
                and audit["votes"]["spelling"] == base
            )
            no_target = audit["votes"]["without_176"]
            if gain:
                changed["|".join(pair)] = audit
            if TARGET_VALUE in all_classes:
                target_loci["|".join(pair)] = dict(
                    recorded_order=audit["recorded_order"],
                    value_class=audit["value_classes"]["176"],
                    votes=audit["votes"],
                )
        without_176[pair] = no_target
        gained_176[pair] = combined - no_target
        ledger["|".join(pair)] = dict(
            occurrences=occurrences,
            correct_direction=direction,
            votes={m: v[pair] for m, v in correct_votes.items()},
            without_176=no_target,
            work_title_counts=[len(pa), len(pb)],
            shared_titles=len(pa.keys() & pb.keys()),
            value_classes=sorted(all_classes),
        )
    tests = dict(
        gain_substitute_alphabets=key_test(null_gain),
        gain_component_reversal=flip_test(gained),
        gain_176_component_reversal=flip_test(gained_176),
    )
    scores = {m: score_counts(list(v.values())) for m, v in correct_votes.items()}
    scores["without_176"] = score_counts(list(without_176.values()))
    assert int(null_gain[0]) == sum(gained.values())
    assert int(null_literal[0]) == scores["word_distance"]["correct_minus_wrong"]
    return dict(
        status="computed",
        links=len(links),
        names_both_works=name_coverage["both"],
        links_with_shared_names=name_coverage["shared"],
        name_coverage=name_coverage,
        scores=scores,
        gain=change_summary(gained),
        gain_176=change_summary(gained_176),
        gain_without_176=change_summary(
            {k: without_176[k] - correct_votes["spelling"][k] for k in links}
        ),
        tests=tests,
        holm=holm({m: v["p"] for m, v in tests.items()}),
        descriptive=dict(
            spelling_component_reversal=flip_test(correct_votes["spelling"]),
            literal_substitute_alphabets=key_test(null_literal),
        ),
        changed_links=changed,
        contributions_176=target_loci,
        ledger=ledger,
    )


def audit_previous(comparisons, direction, docs, positions):
    previous = {}
    for screen, c in comparisons.items():
        evidence, _, _ = witnesses(c)
        selected = {
            k: (-1 if d[1] else 1)
            for k, d in evidence.items()
            if not all(d) and any(c[p]["reordered"] for side in d for p in side)
        }
        components = {}
        components_176 = {}
        shifts = {}
        for pair, orientation in sorted(selected.items()):
            key = "|".join(pair)
            votes = direction["links"][key]["votes"]
            delta = orientation * (votes["spelling_plus_value"] - votes["spelling"])
            value_classes = direction["links"][key]["spelling_plus_value"][
                "added_classes"
            ]
            components[pair] = delta
            components_176[pair] = 0
            if delta or any(r["value"] == 176 for r in value_classes):
                audit = recorded_audit(
                    pair, orientation, docs, positions, full=bool(delta)
                )
                components_176[pair] = (
                    audit["votes"]["combined"] - audit["votes"]["without_176"]
                )
                if delta:
                    assert (
                        delta == audit["votes"]["combined"] - audit["votes"]["spelling"]
                    )
                    shifts[key] = dict(
                        witnesses=direction["gap_settings"][screen]["witnesses"][key],
                        **audit,
                    )
        assert (
            len(selected)
            == direction["gap_settings"][screen]["stats"]["reordered"]["nonconflicting"]
        )
        previous[screen] = dict(
            changes=shifts,
            gain=change_summary(components),
            gain_176=change_summary(components_176),
            descriptive_component_reversal=flip_test(components),
            descriptive_176_component_reversal=flip_test(components_176),
        )
    previous["0"]["additional_changes"] = sorted(
        previous["0"]["changes"].keys() - previous["4"]["changes"].keys()
    )
    return previous


def main(src, folder):
    books = load("sequence-positions.json.gz")["books"]
    comparisons = load("sequence-comparisons.json.gz")
    direction = load("sequence-direction.json.gz")
    adjacencies = four_page_adjacencies(books)
    consistency = agreement(adjacencies, comparisons["4"], direction)
    old_edges = {
        tuple(sorted((a, b)))
        for c in comparisons.values()
        for r in c.values()
        for a, b, _ in r["links"]
    }
    held_out = {family(w) for pair in old_edges for w in pair}
    kept, conflicts, exclusions = transfer_links(adjacencies, held_out)
    assignments = keys(9999, ALPHABET_SEED, True) @ BAGS.T
    assert np.array_equal(assignments[0], V)
    same_value = compare_values(assignments)
    ids = {w for pair in old_edges | set(conflicts) for w in pair}
    ids.update(w for group in kept.values() for pair in group for w in pair)
    docs = {k: d for k, d in documents(src, folder).items() if k in ids}
    positions = with_document_positions(docs, ids)
    results = {}
    for name, links in kept.items():
        results[name] = summarize_transfer(
            links, assignments, same_value, docs, positions
        )
        r = results[name]
        print(name, r["links"], r.get("gain"), r["holm"], flush=True)
    prior_audit = audit_previous(comparisons, direction, docs, positions)
    out = dict(
        seeds=dict(alphabet=ALPHABET_SEED, component=FLIP_SEED),
        masks=dict(
            earlier_unique_edges=len(old_edges),
            held_families=sorted(held_out),
            exclusions=exclusions,
            books=len(books),
        ),
        previous_four_page_agreement=consistency,
        conflicts=dict(
            count=len(conflicts),
            names_both_works=sum(all(positions[w] for w in k) for k in conflicts),
            links_with_shared_names=sum(
                bool(positions[k[0]].keys() & positions[k[1]].keys()) for k in conflicts
            ),
            links={"|".join(k): matches for k, matches in conflicts.items()},
        ),
        transfer=results,
        previous_audit=prior_audit,
    )
    save("sequence-transfer.json.gz", out)
    print(
        "Earlier four-page agreement",
        consistency["agreeing_pairs"],
        consistency["book_pairs"],
        "changes",
        len(prior_audit["4"]["changes"]),
        "additional",
        len(prior_audit["0"]["additional_changes"]),
    )


if __name__ == "__main__":
    main(*sys.argv[1:])
