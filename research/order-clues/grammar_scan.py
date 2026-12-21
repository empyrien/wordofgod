"""Scan normalized BB, BH, AB and prayer/prose units for grammar and name language."""

import argparse
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import permutations, product
import json
from pathlib import Path

from verbs import rows

PAIRS = {
    "agent": ("فاعل", "مرفوع"),
    "object": ("مفعول", "منصوب"),
    "genitive": ("مضاف", "اليه", "مجرور"),
}
NAMES = {
    "Qabid": ("القابض",),
    "Muhyi": ("المحي", "المحيي"),
    "Hayy": ("الحي",),
    "Mumit": ("المميت",),
}
ELEMENTS = {
    "fire": ("النار", "نار"),
    "water": ("الماء", "ماء"),
    "air": ("الهواء", "هواء"),
    "earth": ("الارض", "ارض", "التراب", "تراب"),
}
CUES = {
    "origin_of_action": ("اصل الفعل", "اصل فعل"),
    "hidden_name": (
        "اسم المكنون",
        "الاسم المكنون",
        "الاسم المخزون",
        "اسم المخزون",
        "اسم مستتر",
        "الاسم المستتر",
        "اسم مكتوم",
        "الاسم المكتوم",
        "اسم محجوب",
        "سر مستسر",
        "السر المستسر",
        "الاسم المحجوب",
    ),
    "quiescent_creation": ("خلق ساكن", "الخلق الساكن", "خلق سكن"),
    "three_plus_one": (
        "الاسماء الثلثه",
        "الاسماء الثلاثه",
        "ثلثه اسماء",
        "ثلاثه اسماء",
        "ثلثه منها",
        "ثلاثه منها",
        "ثلاثه ظاهره",
        "ثلثه ظاهره",
        "واحد مكنون",
    ),
    "action_itself": ("نفس الفعل", "نفس فعل"),
    "verbal_noun": ("مصدر", "المصدر"),
    "action": ("فعل", "الفعل", "عمل", "العمل"),
    "four_letter_word": (
        "كلمه اربعه حروف",
        "كلمه من اربعه حروف",
        "كلمه ذات اربعه حروف",
        "الكلمه ذات اربعه حروف",
        "اربعه احرف",
        "اربعه حروف",
        "حروف اربعه",
        "احرف اربعه",
        "رباعي",
        "الرباعي",
        "كلمه علي اربعه احرف",
        "الكلمه علي اربعه احرف",
    ),
}
CASE_WORDS = {
    "case_adjectives": ("مرفوع", "منصوب", "مجرور"),
    "case_nouns": ("رفع", "نصب", "جر"),
    "grammatical_terms": ("فاعل", "مفعول", "مضاف", "نحو", "اعراب", "مبتدا", "مصدر"),
}
FOCUS = {"BB00186", "BB00239"}
RESTRICTED = "BB00677"


def forms(word):
    # Pairs allow the article and single attached conjunction. Name forms
    # require the written article so words such as حي do not become names.
    yield word
    yield "و" + word
    yield "ف" + word


def variants(word):
    word = word.translate(str.maketrans("أإآٱىية", "ااااييه"))
    return tuple(dict.fromkeys(forms(word)))


@lru_cache(maxsize=None)
def lookup(words, article=False):
    return {
        form
        for word in words
        for base in (word, "ال" + word)[: 1 + article]
        for form in variants(base)
    }


def compile_patterns(patterns):
    return [
        (label, [lookup((piece,)) for piece in term.split()])
        for label, terms in patterns.items()
        for term in terms
    ]


def scan_patterns(words, positions, patterns):
    for label, parts in patterns:
        starts = sorted(i for form in parts[0] for i in positions.get(form, ()))
        for j in starts:
            if all(
                j + k < len(words) and words[j + k] in pool for k, pool in enumerate(parts[1:], 1)
            ):
                yield label, j, j + len(parts) - 1


def pair_matches(positions):
    for role, terms in PAIRS.items():
        pools = [
            sorted(
                i
                for form in lookup((term,), article=term != "اليه")
                for i in positions.get(form, ())
            )
            for term in terms
        ]
        for start in pools[0]:
            limits = [
                [i for i in pool if start < i <= start + len(terms) + 3] for pool in pools[1:]
            ]
            for tail in product(*limits):
                if tuple(sorted(set(tail))) == tail and tail[-1] - start <= len(terms) + 3:
                    yield role, start, tail[-1], (start, *tail)


def separation(a, b):
    return max(a[1] - b[2], b[1] - a[2], 0)


def record(source, words, feature, terms=None):
    label, start, end = feature
    out = [source[1], source[2], start + 1, end + 1, label]
    if source[1] != RESTRICTED:
        out.append(
            " ".join(words[start : end + 1] if terms is None else (words[i] for i in terms))
        )
    return out


def enrich(source, words, values):
    return [record(source, words, feature) for feature in values]


def run(cache, extra, folder):
    totals = defaultdict(Counter)
    assignments = defaultdict(Counter)
    element_counts = defaultdict(Counter)
    records = defaultdict(list)
    order_counts = defaultdict(Counter)
    name_patterns, element_patterns, cue_patterns = map(compile_patterns, (NAMES, ELEMENTS, CUES))
    focus = defaultdict(list)
    normalization = str.maketrans("أإآٱىیةک", "ااااييهك")
    for group, work, unit, original in rows(cache, extra, folder):
        group = work[:2]
        source = group, work, unit
        words = tuple(word.translate(normalization) for word in original)
        totals[group].update({"units": 1, "words": len(words)})
        positions = defaultdict(list)
        for i, word in enumerate(words):
            positions[word].append(i)
        pairs = list(pair_matches(positions))
        names = list(scan_patterns(words, positions, name_patterns))
        elements = (
            list(scan_patterns(words, positions, element_patterns))
            if pairs or work in FOCUS
            else []
        )
        for role, start, end, terms in pairs:
            feature = role, start, end
            exact = end - start == len(terms) - 1
            totals[group][f"{role}:broad"] += 1
            totals[group][f"{role}:exact"] += exact
            close_names = [name for name in names if separation(feature, name) <= 12]
            close_elements = [item for item in elements if separation(feature, item) <= 12]
            for pool, counter in ((close_names, assignments), (close_elements, element_counts)):
                for label in sorted({hit[0] for hit in pool}):
                    counter[group][f"{role}:{label}:broad"] += 1
                    counter[group][f"{role}:{label}:exact"] += exact
            following = [name for name in close_names if name[1] > end]
            if following:
                closest = min(following, key=lambda name: name[1])
                assignments[group][f"{role}:{closest[0]}:nearest_following"] += 1
            records["pairs"].append(
                {
                    "pair": record(source, original, feature, terms),
                    "exact": exact,
                    "nearest_following_name": record(source, original, closest)
                    if following
                    else None,
                    "name_within_12": enrich(source, original, close_names),
                    "element_within_12": enrich(source, original, close_elements),
                }
            )
        if len({pair[0] for pair in pairs}) == 3:
            totals[group]["all_three_pairs"] += 1
            for names_order in permutations(NAMES, 3):
                for mode in ("exact", "broad"):
                    if all(
                        any(
                            p[0] == role
                            and (mode == "broad" or p[2] - p[1] == len(p[3]) - 1)
                            and any(n[0] == name and separation(p, n) <= 12 for n in names)
                            for p in pairs
                        )
                        for role, name in zip(PAIRS, names_order)
                    ):
                        order_counts[group][":".join((*names_order, mode))] += 1
                        if names_order == ("Qabid", "Muhyi", "Hayy") and mode == "broad":
                            totals[group]["all_three_expected_nearby"] += 1
                            records["all_three_expected_nearby"].append([work, unit])
            records["all_three_pairs"].append([work, unit])

        cues = list(scan_patterns(words, positions, cue_patterns))
        relevant_cues = [cue for cue in cues if cue[0] not in {"action", "verbal_noun"}]
        for cue in cues:
            totals[group][cue[0]] += 1
        for cue in relevant_cues:
            records[cue[0]].append(record(source, original, cue))
        for name in (name for name in names if name[0] == "Mumit"):
            for cue in relevant_cues:
                if (
                    cue[0] in {"hidden_name", "origin_of_action"}
                    and max(name[2], cue[2]) - min(name[1], cue[1]) < 60
                ):
                    totals[group]["Mumit_plus_origin_or_hidden"] += 1
                    records["Mumit_plus_origin_or_hidden"].append(
                        enrich(source, original, (name, cue))
                    )
        for origin in (cue for cue in cues if cue[0] == "origin_of_action"):
            for cue in cues:
                if (
                    cue[0] in {"action_itself", "verbal_noun"}
                    and max(origin[2], cue[2]) - min(origin[1], cue[1]) < 60
                ):
                    records["origin_plus_action_itself_or_verbal_noun"].append(
                        enrich(source, original, (origin, cue))
                    )

        if names or work in FOCUS:
            case = {}
            for label, terms in CASE_WORDS.items():
                case[label] = sorted(
                    [
                        (term, i, i)
                        for term in terms
                        for form in lookup((term,), article=True)
                        for i in positions.get(form, ())
                    ],
                    key=lambda x: x[1],
                )
            for name in names:
                for kind, hits in case.items():
                    nearby = [feature for feature in hits if separation(name, feature) < 60]
                    if nearby:
                        totals[group][f"{name[0]}:{kind}:any_within_60"] += 1
                    if len({x[0] for x in nearby}) >= (2 if kind == "grammatical_terms" else 3):
                        records[f"individual_names_and_{kind}"].append(
                            enrich(source, original, (name, *sorted(nearby, key=lambda x: x[1])))
                        )
            if len({x[0] for x in names}) == 4:
                records["four_names_in_paragraph"].append(enrich(source, original, names))
                for start in sorted({x[1] for x in names}):
                    nearby = [x for x in names if start <= x[1] < start + 60]
                    if len({x[0] for x in nearby}) == 4:
                        records["four_names_within_60"].append(enrich(source, original, nearby))
                        break
                for kind, hits in case.items():
                    for start in sorted({x[1] for x in names + hits}):
                        near_names = [x for x in names if start <= x[1] < start + 60]
                        near_terms = [x for x in hits if start <= x[1] < start + 60]
                        threshold = 2 if kind == "grammatical_terms" else 3
                        if (
                            len({x[0] for x in near_names}) == 4
                            and len({x[0] for x in near_terms}) >= threshold
                        ):
                            records[f"four_names_and_{kind}"].append(
                                enrich(source, original, (*near_names, *near_terms))
                            )
                            break
            if work in FOCUS:
                snippets = sorted(
                    set(names + elements + cues + [x for hits in case.values() for x in hits]),
                    key=lambda x: (x[1], x[2], x[0]),
                )
                focus[work].append(
                    {
                        "unit": unit,
                        "words": len(words),
                        "matches": enrich(source, original, snippets),
                    }
                )
    return {
        "coordinate_key": [
            "work",
            "paragraph",
            "first_joined_word_1_based",
            "last_joined_word_inclusive",
            "label",
            "written_short_phrase",
        ],
        "rules": {
            "pair_exact": "adjacent after joining standalone waw",
            "pair_broad": "same order with at most four intervening words in total, includes exact",
            "assignment": "counts a pair once per candidate within 12 positions of its span",
            "context_window": "60 joined words inclusive in the same paragraph",
            "names": NAMES,
            "elements": ELEMENTS,
            "cues": CUES,
            "case_words": CASE_WORDS,
            "warning": "Lexical proximity does not establish grammatical use, assignment or identity.",
        },
        "totals": totals,
        "assignment_comparisons": assignments,
        "element_comparisons": element_counts,
        "three_role_order_comparisons": order_counts,
        "focus": focus,
        "locations": records,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("cache", "extra", "prayers", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    result = run(args.cache, args.extra, args.prayers)
    args.output.write_text(
        json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf8"
    )


if __name__ == "__main__":
    main()
