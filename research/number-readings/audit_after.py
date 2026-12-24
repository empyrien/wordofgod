#!/usr/bin/env python3
"""Scan the pinned Arabic/Persian originals for overlapping numeric matches.

Run: python3 -B audit_after.py /path/to/wordofgod
Only aggregated counts are printed. Unknown values occupy positions and block
exact matching. Each original record is a separate stream.
"""
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
import argparse
import sys
from bisect import bisect_right
import json

ANCHOR = (30, 30, 5, 1, 30, 1)
CUTOFFS = (318, 802, 5779)
BASE = sum(ANCHOR)


def scan(stream, stops, groups, single_letter=None):
    start = 0
    size = len(stream)
    while True:
        try:
            i = stream.index(ANCHOR[0], start)
        except ValueError:
            break
        start = i + 1
        end = i + len(ANCHOR)
        if tuple(stream[i:end]) != ANCHOR:
            continue
        p = bisect_right(stops, i)
        anchor_cross = p != bisect_right(stops, end - 1)
        window = tuple(stream[end:end + 6])
        available = len(window) == 6
        known = available and min(window) > 0
        next_cross = available and p != bisect_right(stops, end + 5)
        continuation_cross = available and bisect_right(stops, end) != bisect_right(stops, end + 5)
        separated = single_letter is not None and all(single_letter[i:end])
        longer = tuple(stream[end:end + 12])
        known_longer = len(longer) == 12 and min(longer) > 0
        for counts, distinct in groups:
            counts['hits'] += 1
            counts['anchor_cross'] += anchor_cross
            if single_letter is not None:
                counts['all_separated_single_letters'] += separated
            if not available:
                counts['no_six'] += 1
                continue
            counts['anchor_or_next_cross'] += next_cross
            counts['next_six_internally_cross'] += continuation_cross
            counts['next_cross_but_anchor_in_one'] += next_cross and not anchor_cross
            if not known:
                counts['unknown_in_six'] += 1
                continue
            counts['valid_six'] += 1
            distinct['all'].add(window)
            if known_longer:
                counts['valid_twelve'] += 1
                distinct['all12'].add(longer)
            for cutoff in CUTOFFS:
                if BASE + sum(window) <= cutoff:
                    counts[str(cutoff)] += 1
                    counts[f'{cutoff}_cross'] += next_cross
                    distinct[str(cutoff)].add(window)
                    if known_longer:
                        counts[f'{cutoff}_first6_has_12'] += 1
                        distinct[f'{cutoff}_first6_has_12'].add(longer)
                if known_longer and BASE + sum(longer) <= cutoff:
                    counts[f'{cutoff}_12'] += 1
                    distinct[f'{cutoff}_12'].add(longer)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repo', type=Path)
    parser.add_argument('--collection',type=Path)
    args = parser.parse_args()
    repo = args.repo.resolve()
    sys.path.insert(0, str(repo / 'research' / 'number-readings'))
    import prepare

    @lru_cache(maxsize=None)
    def letter_values(word):
        return tuple(prepare.ab.get(c, -1) for c in word)

    @lru_cache(maxsize=None)
    def word_value(word):
        values = letter_values(word)
        return sum(values) if min(values) > 0 else -1

    groups = defaultdict(lambda: (Counter(), defaultdict(set)))
    records = Counter()
    for pin, paragraphs in prepare.get(args.collection or repo / '.work' / 'collection'):
        if pin[:2] not in ('BB', 'BH'):
            continue
        names = ['BH00031', 'BH_all', 'all_incl_BH00031'] if pin == 'BH00031' else [pin[:2], 'main', 'all_incl_BH00031']
        if pin.startswith('BH') and pin != 'BH00031':
            names.append('BH_all')
        records.update(names)
        words, letters, word_stops, letter_stops, single_letter = [], [], [], [], []
        for paragraph in paragraphs:
            for word in prepare.inv.normalize(paragraph).split():
                words.append(word_value(word))
                letters.extend(letter_values(word))
                single_letter.append(len(word) == 1)
            word_stops.append(len(words))
            letter_stops.append(len(letters))
        scan(words, word_stops, [groups['words', name] for name in names], single_letter)
        scan(letters, letter_stops, [groups['letters', name] for name in names])

    result = {'records': dict(records), 'anchor_total': BASE, 'streams': {}}
    for (mode, name), (counts, distinct) in sorted(groups.items()):
        result['streams'].setdefault(mode, {})[name] = {
            'occurrences': dict(counts),
            'distinct': {key: len(items) for key, items in sorted(distinct.items())},
        }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
