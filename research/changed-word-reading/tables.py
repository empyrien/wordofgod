"""Write the concordance and changed-word tables from an alignment of all chapters.

Usage: python3 tables.py <inba3.txt> <all-chapters alignment.json> <out folder>
"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

import align
import extract
import text


def main():
    inba, alignment, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    data = json.load(open(alignment, encoding='utf-8'))
    counts = extract.phrase_counts(text.commentary(inba))
    with open(out / 'concordance.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['chapter', 'typed_verse', 'quran_from', 'quran_to', 'equal_words', 'different_words',
                    'places_this_wording_stands_in_quran', 'commentary', 'quran'])
        for ch in data['chapters']:
            for s in ch['segments']:
                w.writerow([s['chapter'], s['verse'], '%d:%d' % tuple(s['first']), '%d:%d' % tuple(s['last']), s['equal'],
                            len(s['differences']), s['source_occurrences'], s['commentary_text'], s['quran_text']])
    rows = extract.run(inba, alignment)
    with open(out / 'changed-words.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['chapter', 'typed_verse', 'sample', 'quran', 'quran_word', 'replacement', 'qualifies', 'set_aside_because',
                    'times_phrase_stands_in_commentary', 'commentary', 'quran_text'])
        for r in rows:
            w.writerow([r['chapter'], r['verse'], 'development' if align.development(r['chapter']) else 'held out', r['quran_ref'],
                        r['quran_word'], r['replacement'], 'yes' if not r['set_aside'] else 'no', r['set_aside'],
                        r['commentary_count'], r['commentary_text'], r['quran_text']])
    chapters = []
    for ch in data['chapters']:
        weight = Counter()
        for s in ch['segments']:
            if s['source_occurrences'] == 1 and s['first'][0] != 12:
                weight[s['first'][0]] += s['equal']
        top = weight.most_common(1)
        chapters.append(dict(chapter=ch['chapter'], words=ch['words'], aligned_words=ch['aligned_words'], segments=len(ch['segments']),
                             leading_sura=top[0][0] if top else None,
                             leading_share=round(top[0][1] / sum(weight.values()), 3) if top else None))
    segs = [s for ch in data['chapters'] for s in ch['segments']]
    summary = dict(chapters=len(data['chapters']), words=sum(c['words'] for c in chapters),
                   aligned_words=sum(c['aligned_words'] for c in chapters), segments=len(segs),
                   by_differences={str(k): sum(1 for s in segs if len(s['differences']) == k) for k in range(4)},
                   one_difference=dict(Counter(r['set_aside'] or 'qualifies' for r in rows)),
                   qualifying=dict(development=sum(1 for r in rows if not r['set_aside'] and align.development(r['chapter'])),
                                   held_out=sum(1 for r in rows if not r['set_aside'] and not align.development(r['chapter']))),
                   per_chapter=chapters)
    json.dump(summary, open(out / 'summary.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print({k: v for k, v in summary.items() if k != 'per_chapter'})


if __name__ == '__main__':
    main()
