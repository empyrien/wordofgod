"""Recount the letter openings that sum to a multiple of 171 in a second text and in the manuscript readings.

Usage: python3 opening_letters.py <typed transcription> <second-text-letters.csv> <manuscript-check results.csv> <out.json>

The earlier count (header_review.py, one folder up) found three distinct letter strings divisible by 171 among the
openings of the typed transcription of INBA 3. This script applies the same normalisation, the same count and the
same two null models to three sets of openings:

1. the typed transcription, as a check that the earlier count is reproduced;
2. the second text of the commentary, read at the same places by second_text.py;
3. the typed transcription corrected wherever two blind readers of the photographs of INBA 3 both chose the
   second text's letters, with the places where the readers differed or chose neither left out.
"""
import csv
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import header_review as earlier


def count(openings):
    """openings: {chapter: raw string}. The earlier study's statistic and null models for one set of openings."""
    forms = sorted({earlier.letters(raw) for raw in openings.values()})
    suffixes = [form[len(earlier.PREFIX):] for form in forms if form.startswith(earlier.PREFIX) and form != earlier.PREFIX]
    result = dict(chapters_with_an_opening=len(openings), distinct_strings=len(forms),
                  distinct_strings_with_alm_and_a_suffix=len(suffixes),
                  chapters_divisible_by_19={str(n): [raw, earlier.score(earlier.letters(raw))] for n, raw in sorted(openings.items())
                                            if earlier.score(earlier.letters(raw)) % 19 == 0},
                  chapters_divisible_by_171=[n for n, raw in sorted(openings.items()) if earlier.score(earlier.letters(raw)) % earlier.MODULUS == 0],
                  distinct_strings_divisible_by_171=[form for form in forms if earlier.score(form) % earlier.MODULUS == 0])
    for name, parts, fixed in (('all_strings', forms, 0), ('alm_and_a_suffix', suffixes, earlier.score(earlier.PREFIX))):
        observed, mean, tail = earlier.exact_null(parts, fixed)
        result[name] = dict(divisible_by_171=observed, of=len(parts), expected=round(float(mean), 4), probability=round(float(tail), 5))
    return result


def main():
    typed_path, letters_csv, check_csv, out = sys.argv[1:5]
    typed, second = {}, {}
    for row in csv.DictReader(open(letters_csv, encoding='utf-8')):
        if row['inba3_reads']:
            typed[int(row['chapter'])] = row['inba3_reads']
            if row['second_text_reads']:
                second[int(row['chapter'])] = row['second_text_reads']
    # The earlier script's own extraction must give the same typed openings.
    again = {chapter: earlier.letters(raw) for chapter, _, raw, _ in earlier.extract(Path(typed_path).read_text(encoding='utf-8'))}
    assert again == {n: earlier.letters(raw) for n, raw in typed.items()}, 'the typed openings differ from the earlier extraction'
    photographs, left_out = dict(typed), []
    for row in csv.DictReader(open(check_csv, encoding='utf-8')):
        if row['check'] != 'letters':
            continue
        n = int(row['chapter'])
        if row['manuscript_has'] == 'second text':
            if second.get(n):
                photographs[n] = second[n]
            else:
                del photographs[n]
        elif row['manuscript_has'] != 'typed transcription':
            del photographs[n]
            left_out.append(n)
    summary = {'typed transcription of INBA 3': count(typed), 'second text': count(second),
               'INBA 3 as two readers read the photographs': dict(count(photographs), chapters_left_out_because_readers_differed_or_chose_neither=left_out)}
    Path(out).write_text(json.dumps(summary, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
