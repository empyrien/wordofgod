"""Count nearby seven-stage sequences and the predicted final two actions."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from itertools import groupby, permutations
import json
from pathlib import Path
import sys
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "land-and-lord"))
from turns import normalized, q_records  # noqa: E402
from references import raw_rows  # noqa: E402

PANELS = ("BH", "BB", "AB", "SA", "SK", "QU")
STAGES = (
    ("1", ("مشية", "مشيه", "مشيت")),
    ("2", ("ارادة", "اراده", "ارادت")),
    ("3", ("قدر",)),
    ("4", ("قضاء", "قضا")),
    ("5", ("اذن", "اذنا")),
    ("6", ("اجل", "اجلا")),
    ("7", ("كتاب", "كتابا")),
)
OLD_HEADS = "سمع بصر كلمات ظهورات شئونات بينات مقامات".split()
PRIMARY = "1234567"
PREFIX = PRIMARY[:5]
DIRECTIONS = {"67": "ajal_then_kitab", "76": "kitab_then_ajal"}
SUFFIXES = ("ه", "ها", "هم", "هما", "هن", "ك", "كم", "كما", "كن", "ي", "نا")
CONJ = ("", "و", "ف")
PREP = ("", "ب", "ل")
CASE_ALIF = {"اذنا", "اجلا", "كتابا"}
BINDING = {
    "مشية": ("مشيت",),
    "مشيه": (),
    "مشيت": ("مشيت",),
    "ارادة": ("ارادت",),
    "اراده": (),
    "ارادت": ("ارادت",),
    "قضاء": ("قضائ", "قضاؤ", "قضاء"),
    "قضا": ("قضا",),
}
# Finite written forms. Unvocalized matching does not settle form I vs II,
# subject, transitivity, or the verbal reading of a nominal homograph.
PAST_ENDINGS = ("", "ت", "تا", "تما", "تم", "تن", "نا", "وا", "ن", "ا")
PRESENT_ENDINGS = ("", "ا", "ان", "وا", "ون", "ن", "ي", "ين")
OBJECTS = ("", *SUFFIXES, "ني")
AJAL_PAST_OR_COMMAND = {"اجل" + end for end in (*PAST_ENDINGS, "ي")}
AJAL_PRESENT = {
    person + stem + end
    for person in "ايتن"
    for stem in ("ؤجل", "اجل")
    for end in PRESENT_ENDINGS
}
SEND_PAST_OR_COMMAND = {
    stem + end for stem in ("نزل", "انزل") for end in (*PAST_ENDINGS, "ي")
}
SEND_PRESENT = {person + "نزل" + end for person in "ايتن" for end in PRESENT_ENDINGS}


def make_lexicon(entries):
    forms = {}
    for key, variants in entries:
        for stem in variants:
            for conj in CONJ:
                for prep in PREP:
                    forms[conj + prep + stem] = key
                    article = "لل" if prep == "ل" else prep + "ال"
                    forms[conj + article + stem] = key
                    if stem in CASE_ALIF:
                        continue
                    for bound in BINDING.get(stem, (stem,)):
                        for suffix in SUFFIXES:
                            forms[conj + prep + bound + suffix] = key
    return forms


def make_verb_lexicon(past_or_command, present):
    words = set()
    for form in past_or_command | present:
        for conj in CONJ:
            particles = ("", "ل", "س") if form in present else ("",)
            for obj in OBJECTS:
                stem = form[:-1] if obj and form.endswith("وا") else form
                for particle in particles:
                    words.add(conj + particle + stem + obj)
    return words


HEADS = make_lexicon(STAGES)
OLD_BARE = {head: j for j, head in enumerate(OLD_HEADS, 1)}
OLD_AFFIXED = make_lexicon([(j, (head,)) for head, j in OLD_BARE.items()])
VERBS = {
    "6": make_verb_lexicon(AJAL_PAST_OR_COMMAND, AJAL_PRESENT),
    "7": make_verb_lexicon(SEND_PAST_OR_COMMAND, SEND_PRESENT),
}
EXACT = {"6": "اجلت", "7": "نزلت"}


class Group(NamedTuple):
    label: str
    positions: tuple[int, ...]

    @property
    def start(self):
        return self.positions[0]

    @property
    def end(self):
        return self.positions[-1]


def paragraphs(base, school, qfile):
    for pin, rows in raw_rows(base, school):
        yield pin, [(p, normalized(s).split()) for p, s in rows]
    for pin, words, at in q_records(qfile):
        yield (
            pin,
            [
                (p, [words[i] for i, _ in g])
                for p, g in groupby(enumerate(at), key=lambda item: item[1][0])
            ],
        )


def stage_groups(words):
    currents = []
    for i, word in enumerate(words):
        label = HEADS.get(word)
        if label is None:
            continue
        if currents and label == currents[-1].label and i - currents[-1].end <= 8:
            last = currents.pop()
            currents.append(Group(label, (*last.positions, i)))
        else:
            currents.append(Group(label, (i,)))
    return currents


def close(groups):
    return all(
        0 < after.start - before.end <= 8 for before, after in zip(groups, groups[1:])
    )


def complete_windows(groups):
    for i in range(len(groups) - 6):
        span = groups[i : i + 7]
        order = "".join(g.label for g in span)
        if len(set(order)) == 7 and close(span):
            yield order, span


def positions(indices):
    return " ".join(str(i + 1) for i in indices)


def group_positions(groups):
    return " | ".join(positions(g.positions) for g in groups)


def context(words, first, last):
    return " ".join(words[max(0, first - 8) : last + 9])


def previous_headwords(words, start, heads):
    relevant = [
        (i, heads[words[i]])
        for i in range(max(0, start - 48), start)
        if words[i] in heads
    ]
    by_label = defaultdict(list)
    for i, label in relevant:
        by_label[label].append(i)
    if len(by_label) != 7:
        return None
    earliest = -1
    chosen = []
    for label in range(1, 8):
        found = next((i for i in by_label[label] if i > earliest), None)
        if found is None:
            break
        chosen.append(found)
        earliest = found
    return by_label, chosen if len(chosen) == 7 else []


def formula_intro(words, start, at):
    if at - 2 >= start and words[at - 2 : at] == ["الا", "ما"]:
        return "الا ما"
    if at - 3 >= start and words[at - 3 : at] == ["الا", "ما", "قد"]:
        return "الا ما قد"
    return ""


def measure_slot(words, label, start, stop):
    span = range(start, min(stop, len(words)))
    literal = [i for i in span if words[i] == EXACT[label]]
    repeat = [i for i in span if HEADS.get(words[i]) == label]
    overt = [
        i
        for i in span
        if words[i] in VERBS[label] and words[i] != EXACT[label] and i not in repeat
    ]
    return {
        "exact": literal,
        "introductions": [
            (i, intro) for i in literal if (intro := formula_intro(words, start, i))
        ],
        "other_verb_form": overt,
        "repeated_noun_form": repeat,
        # Some possible verbs have the same spelling as the noun. Keep them visible.
        "noun_verb_collision": [i for i in repeat if words[i] in VERBS[label]],
    }


def prefix_positions(groups, starting_group):
    if starting_group < 5:
        return ()
    span = groups[starting_group - 5 : starting_group + 1]
    if "".join(g.label for g in span[:5]) == PREFIX and close(span):
        return tuple(g.start for g in span[:5])
    return ()


def opportunities(words, groups):
    by_pos = {i: j for j, g in enumerate(groups) for i in g.positions}
    hits = sorted(i for i, j in by_pos.items() if groups[j].label in "67")
    for first_at, first in enumerate(hits):
        first_code = groups[by_pos[first]].label
        for second_at in range(first_at + 1, len(hits)):
            second = hits[second_at]
            if second - first > 8:
                break
            second_code = groups[by_pos[second]].label
            if first_code == second_code:
                continue
            first_end = second
            second_end = second + 9
            before = prefix_positions(groups, by_pos[first])
            # Last mention of the first noun and first mention of the second
            # yield the uninterrupted stage-group opportunity.
            stage_tail = (
                len(before) == 5
                and by_pos[second] - by_pos[first] == 1
                and groups[by_pos[first]].end == first
                and groups[by_pos[second]].start == second
            )
            yield (
                first_code + second_code,
                first,
                second,
                before,
                stage_tail,
                {
                    first_code: measure_slot(words, first_code, first + 1, first_end),
                    second_code: measure_slot(
                        words, second_code, second + 1, second_end
                    ),
                },
            )


def ledger_row(pin, paragraph, words, result):
    direction, first, second, before, stage_tail, slots = result
    row = {
        "pin": pin,
        "paragraph": paragraph,
        "paragraph_tokens": len(words),
        "direction": direction,
        "first_at": first + 1,
        "second_at": second + 1,
        "distance": second - first,
        "first_form": words[first],
        "second_form": words[second],
        "preceding_five_at": positions(before),
        "complete_stage_tail": int(stage_tail),
        "context": context(words, first, second),
    }
    for name, code in (("ajal", "6"), ("kitab", "7")):
        for field, indices in slots[code].items():
            if field == "introductions":
                row[name + "_" + field] = " | ".join(
                    f"{i + 1}:{tag}" for i, tag in indices
                )
            else:
                row[name + "_" + field] = " | ".join(
                    f"{i + 1}:{words[i]}" for i in indices
                )
    return row


def order_label(order):
    if order == PRIMARY:
        return "primary"
    if order == "1234657":
        return "fifth_sixth_swapped"
    if order.startswith(PREFIX[:4]):
        return "other_last_three"
    return "other"


def write_csv(out, name, fields, rows):
    with (out / name).open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fields.split(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def length_band(n):
    if n <= 100:
        return "up_to_100"
    if n <= 300:
        return "101_to_300"
    if n <= 1000:
        return "301_to_1000"
    return "over_1000"


def identifier(row):
    return (
        row["pin"],
        int(row["paragraph"]),
        int(row["first_at"]),
        int(row["second_at"]),
    )


def tally_rates(rows, eligible=None):
    counts = defaultdict(Counter)
    seen = set()
    for row in rows:
        if eligible is not None and identifier(row) not in eligible:
            continue
        key = (row["pin"], row["paragraph"], row["direction"])
        if key in seen:
            continue
        seen.add(key)
        direction = row["direction"]
        prefix = "with_five" if row["preceding_five_at"] else "without_five"
        flags = {
            "earliest_opportunities": True,
            "ajal_exact_form": bool(row["ajal_exact"]),
            "kitab_exact_form": bool(row["kitab_exact"]),
            "both_exact_forms": bool(row["ajal_exact"] and row["kitab_exact"]),
            "both_alla_ma_optional_qad": bool(
                row["ajal_introductions"] and row["kitab_introductions"]
            ),
            "ajal_other_verb_form": bool(row["ajal_other_verb_form"]),
            "kitab_other_verb_form": bool(row["kitab_other_verb_form"]),
            "ajal_repeated_noun_form": bool(row["ajal_repeated_noun_form"]),
            "kitab_repeated_noun_form": bool(row["kitab_repeated_noun_form"]),
        }
        counts[direction, prefix].update({k: int(v) for k, v in flags.items()})
        counts[direction, "all"].update({k: int(v) for k, v in flags.items()})
    return {
        name: {
            stratum: dict(counts[d, stratum])
            for stratum in ("all", "with_five", "without_five")
        }
        for d, name in DIRECTIONS.items()
    }


def accepted_reviews(path, rows):
    if path is None or not path.exists():
        return None
    with path.open(encoding="utf-8", newline="") as f:
        reviewed = list(csv.DictReader(f))
    reviews = {identifier(row): row for row in reviewed}
    assert len(reviews) == len(reviewed)
    assert reviews.keys() == {identifier(row) for row in rows}
    accepted = {key for key, row in reviews.items() if row["pair_status"] == "nouns"}
    return reviews, accepted


def reviewed_rates(rows, reviews, eligible):
    counts = defaultdict(Counter)
    seen = set()
    for row in rows:
        key = identifier(row)
        if (
            key not in eligible
            or (panel_key := (key[0], key[1], row["direction"])) in seen
        ):
            continue
        seen.add(panel_key)
        reading = reviews[key]
        group = "with_five" if row["preceding_five_at"] else "without_five"
        flags = {
            "opportunities": 1,
            **{
                f"{slot}_{status}": int(reading[slot + "_reading"] == status)
                for slot in ("ajal", "kitab")
                for status in ("exact_person", "other_action", "uncertain", "none")
            },
            "both_exact_person": int(
                reading["ajal_reading"] == reading["kitab_reading"] == "exact_person"
            ),
            "both_exact_person_and_alla_ma": int(
                reading["ajal_reading"] == reading["kitab_reading"] == "exact_person"
                and bool(row["ajal_introductions"] and row["kitab_introductions"])
            ),
            "attributed_or_identified_quote": int(reading["quotation"] == "quotation"),
        }
        counts[row["direction"], group].update(flags)
        counts[row["direction"], "all"].update(flags)
    return {
        name: {
            stratum: dict(counts[d, stratum])
            for stratum in ("all", "with_five", "without_five")
        }
        for d, name in DIRECTIONS.items()
    }


def scan(base, school, qfile, out, review=None):
    seen_counts = defaultdict(Counter)
    length_counts = defaultdict(Counter)
    order_counts = Counter()
    stages = []
    old_heads = []
    pairs = []
    controls = []
    for pin, paras in paragraphs(base, school, qfile):
        panel = pin[:2]
        seen_counts[panel]["records"] += 1
        for p, words in paras:
            if not words:
                continue
            seen_counts[panel].update(tokens=len(words), paragraphs=1)
            length_counts[panel, length_band(len(words))]["paragraphs"] += 1
            groups = stage_groups(words)
            complete = list(complete_windows(groups))
            for order, span in complete:
                order_counts[panel, order] += 1
                length_counts[panel, length_band(len(words))]["complete_windows"] += 1
                if order == PRIMARY:
                    length_counts[panel, length_band(len(words))][
                        "primary_windows"
                    ] += 1
                stages.append(
                    {
                        "pin": pin,
                        "paragraph": p,
                        "paragraph_tokens": len(words),
                        "order": order,
                        "category": order_label(order),
                        "group_positions": group_positions(span),
                        "first_to_first_gaps": " ".join(
                            str(b.start - a.start) for a, b in zip(span, span[1:])
                        ),
                        "last_to_first_gaps": " ".join(
                            str(b.start - a.end) for a, b in zip(span, span[1:])
                        ),
                        "headword_forms": " | ".join(
                            " ".join(words[i] for i in g.positions) for g in span
                        ),
                        "text": " ".join(words[span[0].start : span[-1].end + 1]),
                        "right_context": " ".join(
                            words[span[-1].end + 1 : span[-1].end + 9]
                        ),
                    }
                )
            starts = defaultdict(set)
            for order, span in complete:
                if span[0].label == "1":
                    starts[span[0].start].add(order)
            for group in groups:
                if group.label != "1":
                    continue
                seen_counts[panel]["will_groups"] += 1
                for scope, heads in (("bare", OLD_BARE), ("affixed", OLD_AFFIXED)):
                    result = previous_headwords(words, group.start, heads)
                    if result is None:
                        continue
                    seen_counts[panel][f"antecedent_unordered_{scope}"] += 1
                    by_label, chosen = result
                    if chosen:
                        seen_counts[panel][f"antecedent_ordered_{scope}"] += 1
                    old_heads.append(
                        {
                            "pin": pin,
                            "paragraph": p,
                            "will_at": group.start + 1,
                            "scope": scope,
                            "stage_orders": " ".join(sorted(starts[group.start])),
                            "matching_headword_positions": " | ".join(
                                positions(by_label[j]) for j in range(1, 8)
                            ),
                            "ordered_positions": positions(chosen),
                            "antecedent_text": " ".join(
                                words[max(0, group.start - 48) : group.start]
                            ),
                        }
                    )
            if panel == "BH" or (pin == "BB00082" and p == 3):
                for found in opportunities(words, groups):
                    row = ledger_row(pin, p, words, found)
                    if panel == "BH":
                        pairs.append(row)
                    else:
                        controls.append(row)
    out.mkdir(parents=True, exist_ok=True)
    order_rows = [
        {
            "order": order,
            "category": order_label(order),
            **{p: order_counts[p, order] for p in PANELS},
        }
        for values in permutations(PRIMARY)
        if (order := "".join(values))
    ]
    pair_fields = (
        "pin paragraph paragraph_tokens direction first_at second_at distance first_form second_form "
        "preceding_five_at complete_stage_tail context "
        + " ".join(
            f"{head}_{flag}"
            for head in ("ajal", "kitab")
            for flag in (
                "exact",
                "introductions",
                "other_verb_form",
                "repeated_noun_form",
                "noun_verb_collision",
            )
        )
    )
    for name, fields, rows in (
        (
            "stages.csv",
            "pin paragraph paragraph_tokens order category group_positions first_to_first_gaps last_to_first_gaps headword_forms text right_context",
            stages,
        ),
        ("permutations.csv", "order category " + " ".join(PANELS), order_rows),
        (
            "antecedents.csv",
            "pin paragraph will_at scope stage_orders matching_headword_positions ordered_positions antecedent_text",
            old_heads,
        ),
        ("opportunities.csv", pair_fields, sorted(pairs, key=identifier)),
        ("source-control.csv", pair_fields, controls),
    ):
        write_csv(out, name, fields, rows)
    pairs.sort(key=identifier)
    report = {
        "coverage": seen_counts,
        "length_bands": {
            p: {b: d for (q, b), d in length_counts.items() if p == q} for p in PANELS
        },
        "stage_order_counts": {
            p: {
                order: count
                for (q, order), count in sorted(order_counts.items())
                if p == q
            }
            for p in PANELS
        },
        "all_pair_windows": dict(Counter(row["direction"] for row in pairs)),
        "pair_windows_by_prefix": {
            direction: dict(
                Counter(
                    "with_five" if row["preceding_five_at"] else "without_five"
                    for row in pairs
                    if row["direction"] == direction
                )
            )
            for direction in DIRECTIONS
        },
        "stage_windows_with_first_to_first_gaps_at_most_eight": {
            panel: sum(
                row["pin"].startswith(panel)
                and max(map(int, row["first_to_first_gaps"].split())) <= 8
                for row in stages
            )
            for panel in PANELS
        },
        "earliest_surface_forms": tally_rates(pairs),
    }
    checked = accepted_reviews(review, pairs)
    if checked is not None:
        reviews, eligible = checked
        report["reviewed_pair_windows"] = dict(
            Counter(row["pair_status"] for row in reviews.values())
        )
        report["earliest_reviewed_noun_pairs"] = tally_rates(pairs, eligible)
        report["earliest_reviewed_actions"] = reviewed_rates(pairs, reviews, eligible)
    (out / "summary.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return report


def arguments():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("collection", type=Path)
    parser.add_argument("school_docx", type=Path)
    parser.add_argument("quran_json", type=Path)
    return parser.parse_args()


if __name__ == "__main__":
    args = arguments()
    scan(
        args.collection, args.school_docx, args.quran_json, HERE, HERE / "readings.csv"
    )
