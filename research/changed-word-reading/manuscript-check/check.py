"""Tabulate the blind readings of the manuscript against the key.

Usage: python3 check.py <key.json> <readings.json> <out.csv> <out.json>

Each place offered two readings, A and B, in random order: the typed transcription's and another text's. The key
says which was which. A place counts for one side only when every reader who read it chose that side.
"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True


def main():
    key_path, sheets, out_csv, out_json = sys.argv[1:5]
    key = json.loads(Path(key_path).read_text(encoding='utf-8'))
    answers = {}
    for sheet in json.loads(Path(sheets).read_text(encoding='utf-8')):
        for place in sheet['places']:
            answers.setdefault(place['id'], []).append((sheet['reader'], place))
    rows = []
    for pid, entry in key.items():
        got = answers.get(pid, [])
        chose = [entry[place['reading']] if place['reading'] in ('A', 'B') else place['reading'] for _, place in got]
        if entry.get('not_counted'):
            verdict = 'not counted'
        elif len(got) < 2:
            verdict = 'read by fewer than two readers'
        elif len(set(chose)) == 1:
            verdict = chose[0]
        else:
            verdict = 'readers differ'
        row = dict(id=pid, check=entry['check'], chapter=entry['chapter'], written_page=entry['written_page'],
                   typed_transcription_reads=entry['typed_transcription'], other_text_reads=entry['other_text'],
                   other_text=entry['other_text_is'], manuscript_has=verdict)
        for n in (1, 2):
            reader, place = got[n - 1] if len(got) >= n else ('', {})
            row[f'reader_{n}'] = reader
            row[f'reader_{n}_chose'] = chose[n - 1] if len(got) >= n else ''
            row[f'reader_{n}_read'] = place.get('as_read', place.get('letters', ''))
            row[f'reader_{n}_confidence'] = place.get('confidence', '')
        row['note'] = entry.get('not_counted', '')
        rows.append(row)
    with open(out_csv, 'w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    counted = [r for r in rows if r['manuscript_has'] != 'not counted']
    summary = {}
    for r in counted:
        group = summary.setdefault(f"{r['check']}: typed transcription against {r['other_text']}", Counter())
        group[r['manuscript_has']] += 1
    pairs = [r for r in counted if r['reader_2']]
    summary = dict(places=len(counted), places_where_two_readers_chose_the_same=sum(r['reader_1_chose'] == r['reader_2_chose'] for r in pairs),
                   places_read_by_two=len(pairs), manuscript_has={k: dict(sorted(v.items())) for k, v in summary.items()})
    Path(out_json).write_text(json.dumps(summary, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
