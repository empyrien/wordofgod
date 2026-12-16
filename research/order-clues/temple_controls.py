"""Census of within-paragraph four-word anchors and their event orders."""

from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import sys

from intact_spans import STRANDS, family, library, payload, save
from read_streams import groups as registered_groups
from shared_frames import extract
from number_lookup import write

TARGET = "AABBBAABBBAA"
REVERSE_COMPLEMENT = TARGET[::-1].translate(str.maketrans("AB", "BA"))
SEED = ("ان", "يا", "هذا", "الهيكل")


def without(word, i):
    return word[:i] + word[i + 1 :]


def matches(order):
    n = len(order)
    m = len(TARGET)
    mismatch = [i for i, (a, b) in enumerate(zip(order, TARGET)) if a != b]
    windows = [i + 1 for i in range(n - m + 1) if order[i : i + m] == TARGET]
    swaps = []
    if n == m and len(mismatch) == 2:
        i, j = mismatch
        if order[i] == TARGET[j] and order[j] == TARGET[i]:
            swaps.append([i + 1, j + 1])
    return {
        "exact": order == TARGET,
        "reverse_complement": order == REVERSE_COMPLEMENT,
        "balanced_six_each": n == m and order.count("A") == 6,
        "length_matched_palindrome": n == m
        and order == order[::-1]
        and min(order.count("A"), order.count("B")) >= 2,
        "period_five": n > 5 and order[5:] == order[:-5],
        "mixed_period_five": n > 5
        and order[5:] == order[:-5]
        and min(order.count("A"), order.count("B")) >= 2,
        "target_window_starts": windows,
        "target_window_after_dropping_first": n > m and order[1 : m + 1] == TARGET,
        "target_window_before_last": n > m and order[-m - 1 : -1] == TARGET,
        "target_at_strictly_internal_starts": [i for i in windows if 1 < i <= n - m],
        "one_event_cyclic_shifts": [
            direction
            for direction, shifted in [
                ("left", order[1:] + order[:1]),
                ("right", order[-1:] + order[:-1]),
            ]
            if order != TARGET and shifted == TARGET
        ],
        "one_substitution_sites": [mismatch[0] + 1] if n == m and len(mismatch) == 1 else [],
        "drop_observed_event_sites": [i + 1 for i in range(n) if without(order, i) == TARGET]
        if n == m + 1
        else [],
        "add_target_event_sites": [i + 1 for i in range(m) if without(TARGET, i) == order]
        if n == m - 1
        else [],
        "one_distinct_letter_swap": swaps,
        "one_distinct_letter_adjacent_swap": [pair for pair in swaps if pair[1] == pair[0] + 1],
    }


def enumerate_sites(words, starts, tags):
    intact, longer = defaultdict(list), defaultdict(list)
    for lo, hi in zip(starts, starts[1:]):
        for start in range(lo, hi - 3):
            tag = words[start : start + 4]
            if tag in tags:
                intact[tag].append(start)
            for length in range(2, min(6, hi - start - 4) + 1):
                end = start + 2 + length
                tag = words[start : start + 2] + words[end : end + 2]
                if tag in tags:
                    longer[tag].append((start + 2, end))
    return intact, longer


def event(words, starts, ids, start, stop, gap=None):
    para = bisect_right(starts, start) - 1
    return {
        "span": [start + 1, stop],
        "paragraph": ids[para],
        "paragraph_word": start - starts[para] + 1,
        **({"gap": [gap[0] + 1, gap[1]], "words": words[slice(*gap)]} if gap else {}),
    }


def stream(intact, additions):
    # Keep ties without dropping either event, ordering by start, end, then type.
    hits = [(s, s + 4, "A") for s in intact]
    hits.extend((a - 2, b + 2, "B") for a, b in additions)
    hits.sort()
    word = "".join(hit[2] for hit in hits)
    overlaps = [
        [i + 1, j + 1]
        for j, (start, _, _) in enumerate(hits)
        for i in range(j)
        if hits[i][1] > start
    ]
    return dict(order=word, overlaps=overlaps, matches=matches(word))


def read_record(key, words, starts, ids):
    packed = {tag: spans for tag, spans in extract(words, starts, 2).items() if len(spans) >= 5}
    singles = defaultdict(list)
    for lo, hi in zip(starts, starts[1:]):
        for start in range(lo, hi - 4):
            tag = words[start : start + 2] + words[start + 3 : start + 5]
            singles[tag].append((start + 2, start + 3))
    tags = set(packed) | {tag for tag, spans in singles.items() if len(spans) >= 5}
    if not tags:
        return []
    intact, longer = enumerate_sites(words, starts, tags)
    para_starts = set(starts)
    results = []
    for tag in sorted(tags):
        aa, one, many, retained = intact[tag], singles[tag], longer[tag], packed.get(tag, [])
        exact_six = len(one) == 6 and len({words[a] for a, _ in one}) == 6 and not many
        views = {}
        for name, gaps in [("packed", retained), ("singleton", one)]:
            if len(gaps) < 5:
                continue
            views[name] = stream(aa, gaps)
            views[name]["paragraph_initial"] = stream(
                [a for a in aa if a in para_starts],
                [(a, b) for a, b in gaps if a - 2 in para_starts],
            )
        results.append(
            {
                "record": key,
                "family": family(key),
                "anchors": tag,
                "address": "an_ya"
                if tag[:2] == SEED[:2]
                else "ends_ya"
                if tag[1] == "يا"
                else "other_first_pairs",
                "exactly_six_distinct_singletons_no_longer": exact_six,
                "six_singleton_word_types_no_longer": len({words[a] for a, _ in one}) == 6
                and not many,
                "intact": [event(words, starts, ids, a, a + 4) for a in aa],
                "singletons": [event(words, starts, ids, a - 2, b + 2, (a, b)) for a, b in one],
                "longer": [event(words, starts, ids, a - 2, b + 2, (a, b)) for a, b in many],
                "retained": [
                    event(words, starts, ids, a - 2, b + 2, (a, b)) for a, b in retained
                ],
                "streams": views,
            }
        )
    return results


def summarizes(rows):
    sets = defaultdict(set)
    for row in rows:
        groups = ["all", row["address"]]
        if row["address"] in ("an_ya", "ends_ya"):
            groups.append("any_first_pair_ending_ya")
        for name, view in row["streams"].items():
            size = view["order"].count("B")
            panels = [(name + "_minimum_five", view)]
            if size >= 6:
                panels.extend(
                    [(name, view), (name + "_paragraph_initial", view["paragraph_initial"])]
                )
            if name == "singleton" and row["exactly_six_distinct_singletons_no_longer"]:
                panels.extend(
                    [
                        ("exact_six", view),
                        ("exact_six_paragraph_initial", view["paragraph_initial"]),
                    ]
                )
            if name == "singleton" and row["six_singleton_word_types_no_longer"]:
                panels.append(("six_word_types", view))
            for panel, result in panels:
                for corpus in [row["record"][:2], "all"]:
                    for group in groups:
                        sets[corpus, group, panel].add((row["record"], tuple(row["anchors"])))
    lookup = {(row["record"], tuple(row["anchors"])): row for row in rows}
    summary = defaultdict(lambda: defaultdict(dict))
    registered = registered_groups()
    for (corpus, group, panel), keys in sorted(sets.items()):
        name = "packed" if panel.startswith("packed") else "singleton"
        record_list = [lookup[key] for key in sorted(keys)]
        view = [row["streams"][name] for row in record_list]
        initial = panel.endswith("_paragraph_initial")
        if initial:
            view = [item["paragraph_initial"] for item in view]
        counts = Counter({flag: 0 for flag in matches("")})
        lengths = Counter()
        sites = Counter()
        gap_sites = set()
        for row, item in zip(record_list, view):
            order = item["order"]
            lengths[len(order)] += 1
            counts.update(flag for flag, yes in item["matches"].items() if yes)
            key = row["record"]
            categories = [
                ("intact", "A"),
                ("retained" if name == "packed" else "singletons", "B"),
            ]
            for category, kind in categories:
                for hit in row[category]:
                    if initial and hit["paragraph_word"] != 1:
                        continue
                    sites[(key, *hit["span"])] += 1
                    if kind == "B":
                        gap_sites.add((key, *hit["gap"]))
        summary[corpus][group][panel] = dict(
            anchor_streams=len(keys),
            anchor_types=len({tag for _, tag in keys}),
            records=len({key for key, _ in keys}),
            family_anchor_streams=len(
                {(row["family"], tuple(row["anchors"])) for row in record_list}
            ),
            families=len({row["family"] for row in record_list}),
            named_families=len(
                {row["family"] for row in record_list if row["record"] in registered}
            ),
            A=sum(item["order"].count("A") for item in view),
            B=sum(item["order"].count("B") for item in view),
            unique_full_spans=len(sites),
            unique_gap_spans=len(gap_sites),
            repeated_full_spans=sum(value > 1 for value in sites.values()),
            within_stream_overlaps=sum(len(item["overlaps"]) for item in view),
            length_histogram=dict(sorted(lengths.items())),
            stream_hits=dict(counts),
        )
    return summary


def run(paths):
    records, rows = Counter(), []
    for key, words, starts, ids in library(paths):
        records[key[:2]] += 1
        rows.extend(read_record(key, words, starts, ids))
    assert set(records) == set(STRANDS)
    rows.sort(key=lambda row: (row["record"], row["anchors"]))
    return dict(
        target=TARGET,
        reverse_complement=REVERSE_COMPLEMENT,
        coordinates="Normalized joined source. Span endpoints, paragraph words, and event indexes are 1-based. Span endpoints are inclusive.",
        event_order="Start of left anchor, end of right anchor, event type. Overlap indexes refer to that order. Paragraph-initial views subset the same classified sites.",
        packed_panel="Fixed width-two trigger with two disjoint intact attestations outside each gapped example, and earliest-end packing with a free token between gaps.",
        singleton_panel="All within-paragraph one-token gaps, including overlaps and tags with zero intact attestations. Longer alternatives are 2–6 tokens, measured before old filters.",
        minimum_five="Only the secondary full-order near-miss panels lower the minimum B count to five.",
        address="ends_ya omits an_ya; any_first_pair_ending_ya includes both.",
        period="At least six events and equality whenever five apart.",
        records=dict(sorted(records.items())),
        summary=summarizes(rows),
        rows=rows,
    )


if __name__ == "__main__":
    result = run(sys.argv[1:4])
    details = dict(rows=result.pop("rows"))
    output = Path(sys.argv[4])
    details_output = output.with_name("temple-details.json.gz")
    result["details"] = dict(
        file=details_output.name,
        rows=len(details["rows"]),
        payload_sha256=sha256(payload(details)).hexdigest(),
    )
    save(details, details_output)
    write(result, output)
