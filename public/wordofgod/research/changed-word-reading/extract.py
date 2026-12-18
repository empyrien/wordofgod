"""Apply the fixed changed-word rule to aligned segments and list the replacement words in manuscript order.

Usage: python3 extract.py <inba3.txt> <alignment.json> <out.json>
"""
import json
import sys
from collections import Counter

import text

STOCK = 3


def phrase_counts(chapters):
    counts = Counter()
    for ch in chapters:
        k = [text.key(t) for t in ch['toks']]
        for i in range(len(k) - 4):
            counts[tuple(k[i:i + 5])] += 1
    return counts


def classify(seg, counts):
    """Return the reason a one-difference segment is set aside, or '' when it qualifies."""
    d = seg['differences'][0]
    if seg['continues_nearby']:
        return 'alignment continues after a gap'
    if not seg['one_typed_verse']:
        return 'crosses a verse end in the commentary'
    if seg['changed_phrase_in_quran']:
        return 'changed phrase stands elsewhere in the Qur\'an'
    if text.spelling_only(d['quran'], d['commentary']):
        return 'spelling or ending only'
    if counts[tuple(seg['window'])] >= STOCK:
        return 'stock phrase of the commentary'
    return ''


def run(inba, alignment):
    chapters = text.commentary(inba)
    counts = phrase_counts(chapters)
    data = json.load(open(alignment, encoding='utf-8'))
    rows = []
    for ch in data['chapters']:
        for seg in ch['segments']:
            if len(seg['differences']) != 1:
                continue
            d = seg['differences'][0]
            rows.append(dict(chapter=seg['chapter'], verse=d['verse'], position=d['i'], quran_ref='%d:%d' % tuple(seg['first']),
                             quran_word=d['quran_spelling'], replacement=d['commentary_spelling'],
                             quran_form=d['quran'], replacement_form=d['commentary'],
                             commentary_text=seg['commentary_text'], quran_text=seg['quran_text'],
                             commentary_count=counts[tuple(seg['window'])], set_aside=classify(seg, counts)))
    rows.sort(key=lambda r: (r['chapter'], r['position']))
    return rows


if __name__ == '__main__':
    rows = run(sys.argv[1], sys.argv[2])
    json.dump(rows, open(sys.argv[3], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(len(rows), 'one-difference segments;', sum(1 for r in rows if not r['set_aside']), 'qualify')
    for reason, n in Counter(r['set_aside'] or 'QUALIFIES' for r in rows).most_common():
        print('  %3d  %s' % (n, reason))
