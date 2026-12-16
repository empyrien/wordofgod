"""Test literal definite letter names around consecutive numeric word pairs."""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import groupby, permutations
import json
from pathlib import Path
import sys

from positions import val
from read_streams import family
from tha_windows import MARKERS, NAMES, ab
from verbs import rows

SCHEMES = ("raw", "adjusted")
MODES = ("all", "marked")
EVENTS = ("either", "immediately_preceding", "preceding_19", "following_19", "repeated")
BY_VALUE = {ab[letter]: name for name, letter in NAMES.items()}


@lru_cache(maxsize=100_000)
def value(word):
    return val(word)


def geometry(i, n):
    if n == 1:
        return "only_pair"
    if i == 0:
        return "start"
    if i == n - 1:
        return "end"
    return "internal"


def outcomes(i, positions):
    left = any(j < i for j, _ in positions)
    right = any(j > i + 1 for j, _ in positions)
    return (
        bool(positions),
        any(j == i - 1 for j, _ in positions),
        left,
        right,
        len(positions) > 1,
    )


def neighborhoods(words, names):
    nearby = defaultdict(dict)
    for j, name, marker in names:
        for i in range(max(0, j - 20), min(len(words) - 1, j + 20)):
            if i <= j <= i + 1:
                continue
            all_names, marked = nearby[i].setdefault(name, ([], []))
            all_names.append((j, marker))
            if marker and j - 1 not in (i, i + 1):
                marked.append((j, marker))
    return nearby


def expectation(size, sources, targets, observed):
    product = sources * targets
    if size == 1:
        return 0, 0, product, size
    return product - observed, size - 1, product, size


def verify():
    assert len(BY_VALUE) == 28
    assert BY_VALUE[500] == "الثاء"
    for n in range(1, 5):
        for incoming in range(1 << n):
            for cue in range(1 << n):
                source = [i for i in range(n) if incoming & (1 << i)]
                targets = [j for j in range(n) if cue & (1 << j)]
                actual = len(set(source) & set(targets))
                a, ad, b, bd = expectation(n, len(source), len(targets), actual)
                alternatives = sum(i != j for i in source for j in targets)
                assert a == alternatives and ad == n - 1
                permutations_hits = [
                    sum(p[i] in targets for i in source) for p in permutations(range(n))
                ]
                assert Fraction(b, bd) == Fraction(sum(permutations_hits), len(permutations_hits))
    words = ["ب"] * 43
    names = [(j, "الثاء", "حرف") for j in (0, 1, 18, 20, 21, 22, 23, 40, 41, 42)]
    nearby = neighborhoods(words, names)
    for i in range(len(words) - 1):
        for marked in (False, True):
            brute = [
                (j, marker)
                for j, _, marker in names
                if (1 <= i - j <= 19 or 1 <= j - i - 1 <= 19)
                and (not marked or j - 1 not in (i, i + 1))
            ]
            assert nearby[i]["الثاء"][marked] == brute
    return True


def flush_work(pin, pool, sources, targets, observed, totals, terms, unpaired):
    for (bin_name, scheme, name), count in sources.items():
        size = pool[bin_name]
        author = pin[:2]
        totals[author, scheme, name]["qualifying_pairs"] += count
        if size == 1:
            totals[author, scheme, name]["qualifying_pairs_without_alternative"] += count
            unpaired[author, scheme, name].add(pin)
        else:
            totals[author, scheme, name]["alternative_assignments"] += count * (size - 1)
        for mode in MODES:
            for event in EVENTS:
                hits = observed[bin_name, scheme, name, mode, event]
                if size > 1:
                    totals[author, scheme, name][f"{mode}_{event}_with_alternative"] += hits
                a, ad, b, bd = expectation(
                    size, count, targets[bin_name, name, mode, event], hits
                )
                alternative, exchange, raw = terms[author, scheme, name, mode, event]
                if a:
                    alternative[ad] += a
                    raw[0] += a
                if b:
                    exchange[bd] += b


def run(paths):
    verify()
    totals = defaultdict(Counter)
    terms = defaultdict(lambda: (Counter(), Counter(), Counter()))
    literal = defaultdict(Counter)
    family_units = defaultdict(set)
    unpaired = defaultdict(set)
    coverage = defaultdict(Counter)
    evidence = []
    same_number_links = []
    author_family_units = defaultdict(set)
    author_unpaired = defaultdict(set)
    seen_works = set()
    for pin, record in groupby(rows(*paths), key=lambda row: row[1]):
        assert pin not in seen_works, pin
        seen_works.add(pin)
        seen_paragraphs = set()
        author = pin[:2]
        pool, sources, targets, observed = (Counter() for _ in range(4))
        family_key = family(pin)
        for stream, _, paragraph, words in record:
            assert paragraph not in seen_paragraphs, (pin, paragraph)
            seen_paragraphs.add(paragraph)
            paragraph_hits = defaultdict(list)
            coverage[author]["paragraphs"] += 1
            coverage[author]["tokens"] += len(words)
            coverage[author]["omitted_label_paragraphs"] += stream == "omitted"
            names = []
            for j, word in enumerate(words):
                if word in NAMES:
                    marker = words[j - 1] if j and words[j - 1] in MARKERS else None
                    names.append((j, word, marker))
                    literal[author, word]["tokens"] += 1
                    literal[author, word]["marked_tokens"] += marker is not None
                    family_units[author, word, "literal"].add(family_key)
                    if marker:
                        family_units[author, word, "literal_marked"].add(family_key)
            nearby = neighborhoods(words, names)
            scores = list(map(value, words))
            for i, (left, right) in enumerate(zip(scores, scores[1:])):
                if min(left, right) <= 0:
                    continue
                bin_name = geometry(i, len(words) - 1)
                pool[bin_name] += 1
                local = nearby.get(i, {})
                events = {}
                for name, forms in local.items():
                    for mode, positions in zip(MODES, forms):
                        events[name, mode] = tuple(
                            event for event, found in zip(EVENTS, outcomes(i, positions)) if found
                        )
                        for event in events[name, mode]:
                            targets[bin_name, name, mode, event] += 1
                raw = left + right
                for scheme, score in zip(SCHEMES, (raw, raw - len(words[i]) - len(words[i + 1]))):
                    name = BY_VALUE.get(score)
                    if name is None:
                        continue
                    sources[bin_name, scheme, name] += 1
                    family_units[author, scheme, name].add(family_key)
                    author_family_units[author, scheme].add(family_key)
                    if name not in local:
                        continue
                    for mode in MODES:
                        for event in events[name, mode]:
                            observed[bin_name, scheme, name, mode, event] += 1
                            totals[author, scheme, name][f"{mode}_{event}"] += 1
                            family_units[author, scheme, name, mode, event].add(family_key)
                            author_family_units[author, scheme, mode, event].add(family_key)
                    paragraph_hits[scheme, name].append(len(evidence))
                    evidence.append(
                        dict(
                            work=pin,
                            family=family(pin),
                            paragraph=paragraph,
                            pair_start=i + 1,
                            pair=list(words[i : i + 2]),
                            bin=bin_name,
                            scheme=scheme,
                            score=score,
                            name=name,
                            name_tokens=[
                                dict(
                                    token=j + 1,
                                    preceding_marker=marker,
                                    qualifies_as_marked=(j, marker) in local[name][1],
                                )
                                for j, marker in local[name][0]
                            ],
                        )
                    )
            for (scheme, name), indexes in paragraph_hits.items():
                for u, left_index in enumerate(indexes):
                    left = evidence[left_index]
                    for right_index in indexes[u + 1 :]:
                        right = evidence[right_index]
                        if right["pair_start"] - left["pair_start"] > 20:
                            break
                        mode_links = {}
                        for mode in MODES:
                            cue_sets = [
                                {
                                    x["token"]
                                    for x in hit["name_tokens"]
                                    if mode == "all" or x["qualifies_as_marked"]
                                }
                                for hit in (left, right)
                            ]
                            shared = cue_sets[0] & cue_sets[1]
                            distinct = {
                                (a, b)
                                for a in cue_sets[0]
                                for b in cue_sets[1]
                                if 1 <= abs(a - b) <= 19
                            }
                            if shared or distinct:
                                mode_links[mode] = dict(
                                    shared_cues=sorted(shared),
                                    distinct_cue_pairs=sorted(distinct),
                                )
                        if mode_links:
                            same_number_links.append(
                                dict(
                                    work=pin,
                                    family=family_key,
                                    paragraph=paragraph,
                                    scheme=scheme,
                                    name=name,
                                    pair_starts=[left["pair_start"], right["pair_start"]],
                                    outcomes=mode_links,
                                )
                            )
        for bin_name, scheme, name in sources:
            if pool[bin_name] == 1:
                author_unpaired[author, scheme].add(pin)
        if pool:
            coverage[author]["works_with_valid_pair"] += 1
            coverage[author].update({f"valid_{key}": n for key, n in pool.items()})
        flush_work(pin, pool, sources, targets, observed, totals, terms, unpaired)

    def exact(counter):
        return sum((Fraction(a, d) for d, a in counter.items()), Fraction())

    report = {}
    for author in sorted(coverage):
        name_rows = {}
        for name in NAMES:
            name_rows[name] = dict(
                value=ab[NAMES[name]],
                **literal[author, name],
                literal_families=len(family_units[author, name, "literal"]),
                marked_literal_families=len(family_units[author, name, "literal_marked"]),
            )
            for scheme in SCHEMES:
                key = (author, scheme, name)
                counts = totals[key]
                details = {}
                for mode in MODES:
                    details[mode] = {}
                    for event in EVENTS:
                        alt, full, raw = terms[key + (mode, event)]
                        details[mode][event] = dict(
                            observed=counts[f"{mode}_{event}"],
                            observed_with_alternative=counts[f"{mode}_{event}_with_alternative"],
                            observed_families=len(family_units[key + (mode, event)]),
                            alternative_matches=raw[0],
                            expected_alternatives=float(exact(alt)),
                            expected_exchange=float(exact(full)),
                            alternative_numerators_by_denominator=dict(sorted(alt.items())),
                            exchange_numerators_by_denominator=dict(sorted(full.items())),
                        )
                name_rows[name][scheme] = dict(
                    qualifying_pairs=counts["qualifying_pairs"],
                    qualifying_families=len(family_units[key]),
                    alternative_assignments=counts["alternative_assignments"],
                    qualifying_pairs_without_alternative=counts[
                        "qualifying_pairs_without_alternative"
                    ],
                    works_without_alternative=sorted(unpaired[key]),
                    outcomes=details,
                )
        scheme_rows = {}
        for scheme in SCHEMES:
            breakdown = [x[scheme] for x in name_rows.values()]
            scheme_rows[scheme] = dict(
                qualifying_pairs=sum(x["qualifying_pairs"] for x in breakdown),
                qualifying_families=len(author_family_units[author, scheme]),
                qualifying_pairs_without_alternative=sum(
                    x["qualifying_pairs_without_alternative"] for x in breakdown
                ),
                works_without_alternative=sorted(author_unpaired[author, scheme]),
                alternative_assignments=sum(x["alternative_assignments"] for x in breakdown),
                outcomes={},
            )
            for mode in MODES:
                scheme_rows[scheme]["outcomes"][mode] = {}
                for event in EVENTS:
                    entries = [x["outcomes"][mode][event] for x in breakdown]
                    alternative, exchange = Counter(), Counter()
                    for name in NAMES:
                        alt, full, _ = terms[author, scheme, name, mode, event]
                        alternative.update(alt)
                        exchange.update(full)
                    scheme_rows[scheme]["outcomes"][mode][event] = dict(
                        observed=sum(x["observed"] for x in entries),
                        observed_with_alternative=sum(
                            x["observed_with_alternative"] for x in entries
                        ),
                        observed_families=len(author_family_units[author, scheme, mode, event]),
                        alternative_matches=sum(x["alternative_matches"] for x in entries),
                        expected_alternatives=float(exact(alternative)),
                        expected_exchange=float(exact(exchange)),
                    )
        report[author] = dict(coverage=coverage[author], schemes=scheme_rows, names=name_rows)
    return dict(
        streams=report,
        matches=evidence,
        linked_pairs=same_number_links,
        verification="exhaustive permutation toys through size 4 and direct window check",
    )


if __name__ == "__main__":
    Path(sys.argv[4]).write_text(
        json.dumps(run(sys.argv[1:4]), ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf8",
    )
