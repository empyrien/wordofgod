"""Apply the three frozen paragraph rules to written letter names."""

from collections import Counter
from itertools import accumulate
from pathlib import Path
import json
import sys

from nine_frame import ORDER
from partners import ab
from positions import val
from read_streams import family
from stage import normalize
from tha_windows import NAMES
from verbs import rows

RULES = ("eight_words", "paragraph_end", "prior_paragraph")
LITERAL = {"حرف", "حمامة"}
WIDE_MARKERS = {
    normalize(token)
    for token in "حرف حمامة اسم كلمة لفظ صورة هيكل نقطة حروف كلمات عدد حروفات حرفي كلمه نقطه صورت حروفِ".split()
}
EXTENDED = {
    form: letter
    for definite, letter in NAMES.items()
    for form in (definite[2:], "و" + definite, "و" + definite[2:])
}
GROUPS = ("definite", "literal_combined", "حرف", "حمامة", "extended_only")

# Readings are descriptive annotations and do not affect the census.
READINGS = {
    ("BB00002", 1315, 3): ("ordinary homograph", "قرة العين"),
    ("AB10201", 1, 28): ("ordinary homograph", "انسان العين"),
    ("IT02", 22, 29): ("ordinary homograph", "ازال العين"),
    ("BB00005", 53, 13): ("symbolic letter", "الباء واللام"),
    ("BB00005", 1419, 13): ("letter in a writing instruction", "واو ذلك الهاء"),
    ("BB00021", 4, 13): ("literal letter", "النقطة تحت الباء"),
    ("BB00067", 12, 45): ("literal letter", "الالف الظاهر بعد النقطة"),
    ("BH00631", 10, 40): ("symbolic letter", "ظهر الالف"),
    ("BH03994", 2, 14): ("letter as a name", "اسم الحاء"),
    ("BB00397", 17, 2): ("symbolic letter", "ذا حاء عظيما"),
    ("BH00987", 20, 34): ("symbolic letter", "الكاف بركنه النون"),
    ("BH00181", 22, 142): ("symbolic letter", "حمامة الثاء"),
    ("AB03939", 1, 15): ("Persian participle meaning indicating", "دال بر اشراق"),
    ("AB11125", 1, 11): ("symbolic letter", "النقطة البارزة عند الباء"),
    ("IT01", 5316, 14): ("literal pronunciation cue", "بضم الباء"),
    ("IT07", 356, 109): ("alphabetical rubric", "يا شاهد يا شهيد"),
}
FIELDS = (
    "names",
    "eligible_body",
    "eligible_joint",
    "body_exact",
    "body_exact_without_ending",
    "closing_exact",
    "difference_exact",
    "joint_exact",
    "joint_length_near",
    "joint_relation_near",
    "body_near_without_ending",
)


def measures(prefix, name_index, prior):
    """Return (body length, ending length) for the three rules."""
    border = name_index - 3
    body = prefix[border] if border > 0 else None
    if body is None:
        eight = ending = None
    else:
        ending = prefix[-1] - body
        eight = prefix[border + 8] - body if border + 8 < len(prefix) else None
    previous = prior if name_index < 8 else None
    return (
        (body, eight),
        (body, ending),
        (previous, prefix[-1] if previous is not None else None),
    )


def diagnostics(body, closing, value, letter):
    flags = {"names"}
    if body is None:
        return sorted(flags)
    flags.add("eligible_body")
    body_error = body - value
    if not body_error:
        flags.add("body_exact")
    if closing is None:
        if not body_error:
            flags.add("body_exact_without_ending")
        if abs(body_error) == 1:
            flags.add("body_near_without_ending")
        return sorted(flags)
    flags.add("eligible_joint")
    ending_error = closing - (value - letter)
    relation_error = body - closing - letter
    if not ending_error:
        flags.add("closing_exact")
    if not relation_error:
        flags.add("difference_exact")
    if not body_error and not ending_error:
        flags.add("joint_exact")
    if abs(body_error) + abs(ending_error) == 1:
        flags.add("joint_length_near")
    if abs(body_error) + abs(relation_error) == 1:
        flags.add("joint_relation_near")
    return sorted(flags)


def groups(word, marker):
    base_marker = marker[1:] if marker.startswith("و") else marker
    if word in NAMES:
        return (
            ("definite", "literal_combined", base_marker)
            if base_marker in LITERAL
            else ("definite",)
        )
    if word in EXTENDED and base_marker in WIDE_MARKERS:
        return ("extended_only",)
    return ()


def verify():
    # Enumerate cuts from token positions and sum the actual slices independently.
    checks = 0
    for size in range(1, 22):
        lengths = [1 + (i * 7) % 4 for i in range(size)]
        prefix = list(accumulate(lengths, initial=0))
        for p in range(size):
            for prior in (None, 20):
                expected = (None, None, None)
                for cut in range(1, size):
                    if cut + 3 == p:
                        body = sum(lengths[:cut])
                        expected = (
                            (body, sum(lengths[cut : cut + 8]) if size - cut >= 8 else None),
                            (body, sum(lengths[cut:])),
                            None,
                        )
                        break
                actual = measures(prefix, p, prior)
                assert actual[:2] == tuple(pair or (None, None) for pair in expected[:2])
                assert actual[2] == ((prior, sum(lengths)) if p < 8 and prior else (None, None))
                checks += 1
    assert val("الثاء") == 533 and val("والثاء") == 539 and ab["ث"] == 500
    assert groups("الثاء", "وحمامة") == ("definite", "literal_combined", "حمامة")
    assert groups("باء", "وحرف") == ("extended_only",)
    assert not groups("با", "حرف") and not groups("ووباء", "حرف")
    assert not groups("باء", "ووحرف") and "حروف" in WIDE_MARKERS
    return checks


def run(paths):
    coverage = {collection: Counter() for collection in ORDER}
    by_group = {
        (collection, group, rule): Counter(dict.fromkeys(FIELDS, 0))
        for collection in ORDER
        for group in GROUPS
        for rule in RULES
    }
    forms = {}
    occurrences = []
    cases = []
    prior_work = None
    prior_paragraph = None
    prior_length = prior_words = None
    for _, work, paragraph, words in rows(*paths):
        collection = work[:2]
        counters = coverage[collection]
        if work != prior_work:
            counters["works"] += 1
            prior_paragraph = prior_length = prior_words = None
        counters["paragraphs"] += 1
        counters["words"] += len(words)
        prefix = list(accumulate(map(len, words), initial=0))
        for i, word in enumerate(words):
            marker = words[i - 1] if i else ""
            memberships = groups(word, marker)
            if not memberships:
                continue
            letter = ab[(NAMES.get(word) or EXTENDED[word])]
            value = val(word)
            loc = [work, paragraph, i + 1]
            source = dict(loc=loc, word=word, groups=memberships)
            if len(memberships) > 1 or memberships == ("extended_only",):
                source["marker"] = marker
            occurrences.append(source)
            for group in memberships:
                form = forms.setdefault((collection, group, word), {"first": loc, "count": 0})
                form["count"] += 1
            for rule, (body, ending) in zip(RULES, measures(prefix, i, prior_length)):
                flags = diagnostics(body, ending, value, letter)
                for group in memberships:
                    by_group[collection, group, rule].update(flags)
                interesting = set(flags) - {"names", "eligible_body", "eligible_joint"}
                if interesting:
                    latter = i + 5 if rule == "eight_words" else len(words)
                    current_split = i - 3 if rule != "prior_paragraph" else 0
                    cases.append(
                        dict(
                            **source,
                            family=family(work),
                            rule=rule,
                            body=body,
                            ending=ending,
                            value=value,
                            letter_value=letter,
                            flags=sorted(interesting),
                            body_paragraph=prior_paragraph
                            if rule == "prior_paragraph"
                            else paragraph,
                            body_words=(i - 3 if rule != "prior_paragraph" else prior_words),
                            ending_words=(latter - current_split) if ending is not None else None,
                            ending_start=current_split + 1 if ending is not None else None,
                            length_errors=[
                                body - value,
                                ending - (value - letter) if ending is not None else None,
                            ],
                            relation_errors=[
                                body - value,
                                body - ending - letter if ending is not None else None,
                            ],
                            reading=READINGS.get(tuple(loc)),
                        )
                    )
        prior_work, prior_paragraph, prior_length, prior_words = (
            work,
            paragraph,
            prefix[-1],
            len(words),
        )
    return dict(
        slice_checks=verify(),
        coverage=coverage,
        counts=[
            dict(collection=c, group=g, rule=r, **stats) for (c, g, r), stats in by_group.items()
        ],
        forms=[
            dict(collection=c, group=g, word=w, **f) for (c, g, w), f in sorted(forms.items())
        ],
        occurrences=occurrences,
        cases=cases,
    )


if __name__ == "__main__":
    result = run(sys.argv[1:4])
    Path(sys.argv[4]).write_text(
        json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf8"
    )
