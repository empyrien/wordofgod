"""Run the earlier scope screen with the four exclusions it requested.

Use on the preprocessed folder, never on a set of independently renumbered paragraphs.
The two private outputs remain private. No scoring of readers or manuscript differences.
"""
from pathlib import Path
import sys
import csv
import json

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'stated-lists'))
import scope


def run(raw, scratch, out):
    extras = (
        ('BH00001', 30, 30),    # Aqdas §29, "hidden knowledge"
        ('BB00014', 190, 191),  # series 158
        ('BB00038', 76, 77),    # series 249
        ('BB00012', 186, 187),  # series 272
    )
    if len(scope.UNPLACED) != len(extras):
        raise ValueError('Check source mapping against the new version of scope.py')
    scope.NAMED = scope.NAMED + extras
    scope.UNPLACED = ()
    scope.main([str(raw), str(scratch)])
    out.mkdir(parents=True, exist_ok=True)
    summary = json.loads((scratch / 'summary.json').read_text())
    for k in ['input_notes', 'layout_check', 'excluded_passages_not_found_in_raw']:
        print(k, summary[k])
    (out / 'scope.json').write_text(json.dumps(summary, indent=2, ensure_ascii=False) + '\n')
    with (scratch / 'funnel.csv').open(newline='') as src, (out / 'scope.csv').open('w', newline='') as dest:
        csv.writer(dest, lineterminator='\n').writerows(csv.reader(src))


if __name__ == '__main__':
    run(*map(Path, sys.argv[1:]))
