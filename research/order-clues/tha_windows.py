"""Count numeral matches around written letter names and control words."""

from bisect import bisect_left
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import accumulate
from pathlib import Path
from random import Random
import json
import sys

from nine_frame import books
from positions import val
from partners import ab
from read_streams import family

NAMES = dict(
    zip(
        (
            "ال" + name
            for name in "الف باء جيم دال هاء واو زاي حاء طاء ياء كاف لام ميم نون سين عين فاء صاد قاف راء شين تاء ثاء خاء ذال ضاد ظاء غين".split()
        ),
        "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ",
    )
)
MARKERS = {"حرف", "وحرف", "حمامة", "وحمامة"}
SEED = "BH00181"
REGIMES = ("fixed_138", "multiples_of_6", "any_words")


@lru_cache(maxsize=100_000)
def values(word):
    total = val(word)
    if total <= 0:
        return total, None, frozenset()
    return total, ab[word[2]] if len(word) >= 3 else None, frozenset(ab[c] for c in word)


def matches(prefix, border, total, lower):
    """Return a possible exact body start, respecting the word bound."""
    target = prefix[border] - total
    start = bisect_left(prefix, target, lower, border)
    return start if start < border and prefix[start] == target else None


def outcome(counts, isolated, difference, designated, all_values):
    if isolated:
        counts["isolated"] += 1
        if difference == designated:
            counts["joint_designated"] += 1
        if difference in all_values:
            counts["joint_any_letter"] += 1


def sight(k, words, at, i, start, border, finish):
    return dict(
        pin=k,
        family=family(k),
        word=words[i],
        position=i + 1,
        location=at(i),
        body_start=start + 1,
        body_location=at(start),
        exception_start=border + 1,
        exception_location=at(border),
        exception=words[border:finish],
    )


def one_away(row):
    return abs(row["body"] - row["value"]) + abs(
        row["exception_length"] - (row["value"] - row["letter_value"])
    )


def run(paths):
    local = defaultdict(Counter)
    seed_local = defaultdict(Counter)
    coverage = defaultdict(Counter)
    name_results = defaultdict(Counter)
    frequency = defaultdict(Counter)
    names_found = []
    control_examples = defaultdict(list)
    replication = defaultdict(Counter)
    replication_matches = []
    near = []
    closest = defaultdict(list)

    for k, words, at in books(paths):
        collection = k[:2]
        ends = {}
        starts = {}
        previous = {}
        prior = None
        for i in range(len(words)):
            paragraph, offset = at(i)
            if offset == 1:
                starts[paragraph] = i
                previous[paragraph] = prior
                if prior is not None:
                    ends[prior] = i
                prior = paragraph
        if prior is not None:
            ends[prior] = len(words)
        prefix = list(accumulate(map(len, words), initial=0))
        eligible_family = family(k) != family(SEED)

        for paragraph, para_start in starts.items():
            para_end = ends[paragraph]
            for i in range(para_start, para_end):
                word = words[i]
                name_letter = NAMES.get(word)
                total, third, constituents = values(word)
                coverage[collection]["words"] += 1
                if total <= 0:
                    coverage[collection]["unvalued_words"] += 1
                marked = bool(i > para_start and words[i - 1] in MARKERS)
                if name_letter:
                    frequency[collection][word] += 1
                    if marked:
                        frequency[collection][word + " marked"] += 1
                if name_letter and marked and eligible_family:
                    for rule, start, border in (
                        ("paragraph_name_minus_3", para_start, i - 3),
                        ("paragraph_marker_pair", para_start, i - 1),
                        ("previous_paragraph", starts.get(previous[paragraph]), para_start),
                    ):
                        counter = replication[(collection, rule)]
                        counter["markers"] += 1
                        if (
                            start is None
                            or border <= start
                            or (rule == "previous_paragraph" and i - 1 >= para_start + 8)
                        ):
                            continue
                        counter["eligible_body"] += 1
                        plen = prefix[border] - prefix[start]
                        full_exception = border + 8 <= para_end and i < border + 8
                        if plen == total:
                            counter["isolated_body"] += 1
                            if not full_exception:
                                row = sight(
                                    k, words, at, i, start, border, min(border + 8, para_end)
                                )
                                replication_matches.append(
                                    dict(
                                        rule=rule,
                                        body=plen,
                                        value=total,
                                        match="body_only",
                                        **row,
                                    )
                                )
                        if not full_exception:
                            continue
                        counter["eligible_joint_window"] += 1
                        qlen = prefix[border + 8] - prefix[border]
                        letter_value = ab[name_letter]
                        if plen - qlen == letter_value:
                            counter["difference_only"] += 1
                        row = dict(
                            rule=rule,
                            body=plen,
                            exception_length=qlen,
                            value=total,
                            letter_value=letter_value,
                            marker=words[i - 1],
                            **sight(k, words, at, i, start, border, border + 8),
                        )
                        errors = (plen - total, qlen - (total - letter_value))
                        row["length_errors"] = errors
                        row["relation_errors"] = (plen - total, plen - qlen - letter_value)
                        if errors == (0, 0):
                            counter["joint"] += 1
                        if plen == total:
                            replication_matches.append(
                                dict(match="joint" if errors == (0, 0) else "body_only", **row)
                            )
                        if one_away(row) == 1 or sum(map(abs, row["relation_errors"])) == 1:
                            near.append(row)
                        closest_rows = closest[(collection, rule)]
                        closest_rows.append(row)
                        closest_rows.sort(key=lambda r: (one_away(r), r["pin"], r["position"]))
                        del closest_rows[5:]

                border = i - 3
                finish = border + 8
                if total <= 0 or border <= 0 or finish > len(words):
                    continue
                exception_length = prefix[finish] - prefix[border]
                difference = total - exception_length
                possible = matches(prefix, border, total, 0)
                body_words = border - possible if possible is not None else 0
                hypotheses = (
                    ("fixed_138", 138, body_words == 138),
                    ("multiples_of_6", 36, body_words >= 36 and body_words % 6 == 0),
                    ("any_words", 1, possible is not None),
                )
                for regime, minimum, isolated in hypotheses:
                    if border < minimum:
                        continue
                    bounded = finish <= para_end and border - minimum >= para_start
                    conditional = (
                        ("work", isolated),
                        (
                            "paragraph",
                            isolated and possible is not None and possible >= para_start,
                        ),
                    )
                    for scope, match in conditional:
                        if scope == "paragraph" and not bounded:
                            continue
                        control = local[(collection, "any_word", scope, regime)]
                        control["eligible"] += 1
                        outcome(control, match, difference, third, constituents)
                        if k == SEED:
                            seed_control = seed_local[("any_word", scope, regime)]
                            seed_control["eligible"] += 1
                            outcome(seed_control, match, difference, third, constituents)
                        if name_letter:
                            named = local[(collection, "letter_name", scope, regime)]
                            named["eligible"] += 1
                            letter_value = ab[name_letter]
                            outcome(named, match, difference, letter_value, constituents)
                            if k == SEED:
                                seed_named = seed_local[("letter_name", scope, regime)]
                                seed_named["eligible"] += 1
                                outcome(seed_named, match, difference, letter_value, constituents)
                            if not match:
                                name_results[(collection, word, scope, regime)]["eligible"] += 1
                            else:
                                form_count = name_results[(collection, word, scope, regime)]
                                form_count["eligible"] += 1
                                outcome(form_count, True, difference, letter_value, constituents)
                                names_found.append(
                                    dict(
                                        scope=scope,
                                        regime=regime,
                                        value=total,
                                        body=total,
                                        exception_length=exception_length,
                                        letter_value=letter_value,
                                        joint=difference == letter_value,
                                        marker=words[i - 1] if marked else None,
                                        **sight(k, words, at, i, possible, border, finish),
                                    )
                                )
                        if match and difference in constituents:
                            examples = control_examples[(collection, scope, regime)]
                            if regime == "fixed_138" or len(examples) < 4:
                                examples.append(
                                    dict(
                                        value=total,
                                        exception_length=exception_length,
                                        third_letter_joint=difference == third,
                                        satisfying_letters=sorted(
                                            set(c for c in word if ab[c] == difference)
                                        ),
                                        **sight(k, words, at, i, possible, border, finish),
                                    )
                                )

    def table(mapping):
        return [dict(key=key, counts=value) for key, value in sorted(mapping.items())]

    return dict(
        tests=verify(),
        coverage=dict(coverage),
        local_counts=table(local),
        seed_local_counts=table(seed_local),
        local_letter_name_counts=table(name_results),
        name_frequencies=dict(frequency),
        local_letter_name_hits=names_found,
        control_examples=table(control_examples),
        replication_counts=table(replication),
        replication_matches=replication_matches,
        replication_one_letter_off=near,
        replication_closest=table(closest),
    )


def verify():
    rng = Random(245)
    for _ in range(300):
        lengths = [rng.randint(1, 8) for _ in range(rng.randint(1, 180))]
        prefix = list(accumulate(lengths, initial=0))
        border = rng.randint(1, len(lengths))
        lower = rng.randrange(border)
        total = rng.randint(1, prefix[border] + 12)
        brute = [i for i in range(lower, border) if sum(lengths[i:border]) == total]
        assert matches(prefix, border, total, lower) == (brute[0] if brute else None)
        assert len(brute) <= 1
        for n in (138, 36, 1):
            found = matches(prefix, border, total, 0)
            size = border - found if found is not None else 0
            if n == 138:
                test = size == 138
                starts = [border - n] if border >= n else []
            elif n == 36:
                test = size >= 36 and size % 6 == 0
                starts = [border - steps for steps in range(36, border + 1, 6)]
            else:
                test = size > 0
                starts = range(border)
            assert test == any(sum(lengths[i:border]) == total for i in starts)
    assert len(NAMES) == 28
    assert values("الثاء") == (533, 500, frozenset({1, 30, 500}))
    assert all(values(name)[1] == ab[letter] for name, letter in NAMES.items())
    return 300


if __name__ == "__main__":
    result = run(sys.argv[1:4])
    Path(sys.argv[4]).write_text(
        json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf8",
    )
