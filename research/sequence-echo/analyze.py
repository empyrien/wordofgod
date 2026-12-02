#!/usr/bin/env python3
"""Compare Arabic invocation order and orthographic changes in two prayers."""

from itertools import combinations
from pathlib import Path
from random import Random
import json


DIRECTORY = Path(__file__).resolve().parent
CALENDAR = (
    ('بهاء', 'بهي'),
    ('جلال', 'جليل'),
    ('جمال', 'جميل'),
    ('عظمة', 'عظيم', 'عظمان', 'عظوم'),
    ('نور',),
    ('رحمة', 'رحمن', 'رحمان', 'رحيم'),
    ('كلمات',),
    ('كمال',),
    ('أسماء', 'اسم', 'إسم'),
    ('عزة', 'عزيز'),
    ('مشيئة', 'مشية'),
    ('علم', 'عليم', 'عالم', 'علوم'),
    ('قدرة', 'قدران', 'قدير', 'قادر'),
    ('قول',),
    ('مسائل',),
    ('شرف',),
    ('سلطان',),
    ('ملك', 'مالك', 'مليك'),
    ('علاء', 'علي', 'عالي'),
)

# Lambden's prepublication Dawn Prayer text reads two documented swaps.
DAWN_VARIANT = (1, 3, 2, 4, 5, 6, 7, 8, 9, 10, 11, 13, 12, 14, 15, 16, 17, 18, 19)
SAMPLES = 49999
SEED = 4225


def single_change(first, second):
    """Identify one changed letter by its distance from the end, source letter and destination letter."""
    if ' ' in first or ' ' in second or len(first) != len(second):
        return None
    differences = [(i, a, b) for i, (a, b) in enumerate(zip(reversed(first), reversed(second)), 1) if a != b]
    return differences[0] if len(differences) == 1 else None


def parallels(rows):
    """Scan every row pair for three aligned one-letter substitutions."""
    matches = []
    for (first_id, first), (second_id, second) in combinations(rows, 2):
        changes = [single_change(a, b) for a, b in zip(first, second)]
        change = changes[0]
        if change is not None and changes.count(change) == 3:
            matches.append(dict(first=first_id, second=second_id, words=[first, second], change=change))
    return dict(rows=len(rows), pairs=len(rows) * (len(rows) - 1) // 2, matches=matches)


def first_occurrences(rows, key):
    seen = {}
    for row, triplet in enumerate(rows, 1):
        for slot, phrase in enumerate(triplet, 1):
            # Treat the head of a multiword title as the invocation's name.
            position = key.get(phrase.split()[0])
            if position is not None and position not in seen:
                seen[position] = dict(month=position, name=phrase, row=row, slot=slot)
    return list(seen.values())


def concordance(order, expected_order):
    return sum(expected_order[a] < expected_order[b] for a, b in combinations(order, 2))


def calendar_test(rows):
    key = {form: number for number, forms in enumerate(CALENDAR, 1) for form in forms}
    calendar_ranks = {month: month for month in range(1, 20)}
    dawn_ranks = {month: rank for rank, month in enumerate(DAWN_VARIANT, 1)}
    first = first_occurrences(rows, key)
    observed = [hit['month'] for hit in first]
    calendar_score = concordance(observed, calendar_ranks)
    dawn_score = concordance(observed, dawn_ranks)
    shuffled = list(rows)
    rng = Random(SEED)
    tail = advantage_tail = total = 0
    for _ in range(SAMPLES):
        rng.shuffle(shuffled)
        order = [hit['month'] for hit in first_occurrences(shuffled, key)]
        score = concordance(order, calendar_ranks)
        reference_score = concordance(order, dawn_ranks)
        total += score
        tail += score >= calendar_score
        advantage_tail += score - reference_score >= calendar_score - dawn_score
    return dict(
        names_matched=len(observed),
        pairs=len(observed) * (len(observed) - 1) // 2,
        first_occurrences=first,
        calendar_score=calendar_score,
        dawn_variant_score=dawn_score,
        mean_shuffles=total / SAMPLES,
        upper_tail=(tail + 1) / (SAMPLES + 1),
        badi_advantage_tail=(advantage_tail + 1) / (SAMPLES + 1),
    )


def numbered(rows):
    return list(enumerate(rows, 1))


def main():
    data = json.loads((DIRECTORY / 'invocations.json').read_text(encoding='utf-8'))
    assert len(data['tasbih']) == 39 and len(data['utterance']) == 38
    assert all(len(row) == 3 for key in ('tasbih', 'utterance') for row in data[key])
    assert len(data['jawshan']) == 24 and all(len(row['invocations']) == 10 for row in data['jawshan'])
    jawshan_rows = [
        (f"{row['section']}:{offset + 1}", row['invocations'][offset:offset + 3])
        for row in data['jawshan'] for offset in range(8)
    ]
    result = dict(
        structural_scan={
            'tasbih': parallels(numbered(data['tasbih'])),
            'utterance': parallels(numbered(data['utterance'])),
            'jawshan': parallels(jawshan_rows),
        },
        calendar_order={name: calendar_test(data[name]) for name in ('tasbih', 'utterance')},
        calendar_lexical_families=CALENDAR,
        dawn_variant_order=DAWN_VARIANT,
        permutations=SAMPLES,
        seed=SEED,
    )
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
