"""Count the typed transcription's own verse marks in every chapter of the commentary on Joseph.

Usage: python3 census.py <typed transcription> <out.csv> <out.json>
"""
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
import qa_parse as q

STATED = 'اثنتان و اربعون ايه'
LETTERS = re.compile(r'^[ء-ي]{2,8}~?( \([ء-ي]{2,8}\))?$')


def plain(text):
    return re.sub(r'\s+', ' ', q.strip_marks(text)).replace('أ', 'ا').replace('إ', 'ا').replace('ة', 'ه').strip()


def census(path):
    q.SRC = Path(path)
    rows = []
    for ch in q.load():
        segs, marks = q.segments(ch)
        texts = [plain(s['text']) for s in segs]
        filled = [t for t in texts if t]
        # The detached letters stand alone between two marks, after the invocation and the verse of the Sura of Joseph.
        letters = next((i for i, t in enumerate(filled[:6]) if i and LETTERS.match(t) and not t.startswith('بسم')), None)
        rhymed = [t for t in filled if q.TANWIN in t or t.endswith(('ا', 'ي', 'ء'))]
        rows.append(dict(
            chapter=ch['n'], title=plain(ch['title']), written_pages=' '.join(map(str, ch['pages'])),
            heading_states_forty_two=int(STATED in plain(ch['heading'])),
            typed_marks=marks, typed_units=len(filled), text_after_last_mark=int(bool(segs and not segs[-1]['closed'])),
            detached_letters=filled[letters] if letters is not None else '',
            units_before_letters=letters if letters is not None else '',
            units_after_letters=len(filled) - letters - 1 if letters is not None else ''))
    return rows


if __name__ == '__main__':
    rows = census(sys.argv[1])
    with open(sys.argv[2], 'w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    regular = [r for r in rows if r['chapter'] != 111]
    summary = dict(
        chapters=len(rows),
        headings_stating_forty_two=sum(r['heading_states_forty_two'] for r in rows),
        chapters_with_forty_two_typed_marks=sum(r['typed_marks'] == 42 for r in rows),
        chapters_with_forty_two_typed_units=sum(r['typed_units'] == 42 for r in rows),
        typed_marks=dict(sorted(Counter(r['typed_marks'] for r in rows).items())),
        typed_units=dict(sorted(Counter(r['typed_units'] for r in rows).items())),
        chapters_with_letters_found=sum(r['detached_letters'] != '' for r in rows),
        units_after_letters=dict(sorted(Counter(r['units_after_letters'] for r in rows if r['units_after_letters'] != '').items())),
        fewest_and_most_marks_before_last_chapter=[min(r['typed_marks'] for r in regular), max(r['typed_marks'] for r in regular)])
    Path(sys.argv[3]).write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False))
