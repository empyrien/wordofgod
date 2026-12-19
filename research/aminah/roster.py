"""Compare the two transcribed lists against the order in roster-plan.md.

The witnesses in the report were read by eye. This script checks the PI
transcriptions only. No fuzzy matching or inferred names.
"""
import csv
import re
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
from check import HERE, inv, NAMES, abjad

EXPECTED = (
    'محمد', 'علي', 'فاطمة', 'حسن', 'حسين',
    'علي ابن حسين', 'محمد ابن علي', 'جعفر ابن محمد', 'موسي ابن جعفر',
    'علي ابن موسي', 'محمد ابن علي', 'علي ابن محمد', 'حسن ابن علي', 'محمد ابن حسن',
)
BOUNDARIES = {
    'BB00011': (16, 'قد رضيت بان تجعلني ', ' في اربعة عشر احرف'),
    'BB00171': (13, 'ان تصلي علي ', ' و ظهورات تلك القصبات'),
}


def parse(pin, normalized):
    _, start, stop = BOUNDARIES[pin]
    if normalized.count(start) != 1 or normalized.count(stop) != 1:
        raise ValueError('Uncertain list boundary')
    listing = normalized.split(start)[1].split(stop)[0]
    parts = re.split(' و *', listing)
    # No name in these lists starts with waw. Treat the first two
    # accusatives explicitly and ignore the article only on the two brothers.
    forms = {'محمدا': 'محمد', 'عليا': 'علي', 'الحسن': 'حسن', 'الحسين': 'حسين'}
    plain = tuple(' '.join(forms.get(w, w) for w in item.split()) for item in parts)
    return parts, plain


def main(folder):
    sources = {}
    for pin, _, raw in inv.records(folder, 'BB'):
        if pin not in BOUNDARIES:
            continue
        num = BOUNDARIES[pin][0]
        line = inv.normalize(inv.paragraphs(raw)[num - 1])
        original, people = parse(pin, line)
        assert people == EXPECTED, (pin, people)
        assert 'اربعة عشر احرف' in line
        sources[pin] = original
    counts = Counter(s.split()[0] for s in EXPECTED)
    assert set(counts) == set(NAMES) and sum(counts.values()) == 14
    with (HERE / 'roster.csv').open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['position', 'BB00011_p16', 'BB00171_p13', 'given', 'value', 'occurrences'])
        for i, person in enumerate(EXPECTED):
            given = person.split()[0]
            w.writerow([i + 1, *(sources[k][i] for k in BOUNDARIES), given,
                        abjad(given), counts[given]])
    print(dict(counts))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
