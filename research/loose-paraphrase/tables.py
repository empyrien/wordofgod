"""Write every looser paraphrase and its changed words as a table.

Usage: python3 tables.py <dev.json> <held.json> <changed-words.csv>
"""
import csv
import json
import sys

rows = []
for half, path in (('development', sys.argv[1]), ('held out', sys.argv[2])):
    for ch in json.load(open(path, encoding='utf-8'))['chapters']:
        for s in ch['segments']:
            for w in s['changed']:
                rows.append(dict(half=half, chapter=ch['chapter'], typed_verse=w['verse'], position=w['i'],
                                 quran='%d:%d-%d:%d' % (*s['first'], *s['last']), kind=w['kind'],
                                 commentary_word=w['commentary_spelling'], quran_word=w['quran_spelling'],
                                 set_aside=w['set_aside'], equal_words=s['equal'], substituted=s['substituted'],
                                 inserted=s['inserted'], dropped=s['dropped'],
                                 commentary_text=s['commentary_text'], quran_text=s['quran_text']))
with open(sys.argv[3], 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
print(len(rows), 'rows')
