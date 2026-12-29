"""Tabulate the blind readings of the two photographed copies.

Usage: python3 compare.py <key.json> <readings.json> <out.csv> <out.json>

I = INBA 3 as typed, S = second text, Q = quotation. A reading is settled when both readers of a copy chose the
same wording, or both chose "neither".
"""
import csv
import json
import sys
from collections import Counter, defaultdict

COPIES = ('Princeton 41', 'Bayanic scan')


def main():
    key = json.load(open(sys.argv[1], encoding='utf-8'))
    answers = defaultdict(list)
    for sheet in json.load(open(sys.argv[2], encoding='utf-8')):
        assert {p['id'] for p in sheet['places']} == set(key), sheet['reader']
        for p in sheet['places']:
            answers[sheet['manuscript'], p['id']].append(p)
    rows, counts = [], {c: dict(eleven=Counter(), quotation_alone=Counter(), class_b=Counter(), both_chose_the_same=0) for c in COPIES}
    for pid, k in key.items():
        found = {src: k[label]['wording'] for label in 'ABC' if label in k for src in k[label]['found_in']}
        row = dict(id=pid, chapter=k['chapter'], place_class=k['place_class'], inba3_as_typed=found['I'], second_text=found['S'], quotation=found['Q'])
        for copy in COPIES:
            one, two = answers[copy, pid]
            said = [k[p['reading']]['found_in'] if p['reading'] in 'ABC' else p['reading'] for p in (one, two)]
            agree = said[0] == said[1]
            settled = 'not settled' if not agree or said[0] == 'unclear' else said[0]
            counts[copy]['both_chose_the_same'] += agree
            side = settled if settled in ('not settled', 'neither') else 'as the quotation' if 'Q' in settled else 'another wording'
            # The eleven places of Frontier 5: the quotation and the second text agree against INBA 3 as typed.
            if found['Q'] == found['S']:
                counts[copy]['eleven'][side] += 1
            elif found['Q'] == found['I']:
                counts[copy]['class_b']['as the second text' if settled == 'S' else side] += 1
            else:
                counts[copy]['quotation_alone'][side] += 1
            row[copy] = {'not settled': 'not settled', 'neither': 'neither'}.get(settled) or next(w for s, w in found.items() if s in settled)
            row[copy + ', agrees with'] = settled
            for n, p in enumerate((one, two), 1):
                row[f'{copy}, reader {n}'] = f"{p['reading']}: {p['as_read']} ({p['confidence']}; {p['where']})"
        rows.append(row)
    with open(sys.argv[3], 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    both = [r['id'] for r in rows if r['place_class'] == 'b' and all(r[c + ', agrees with'] == 'S' for c in COPIES)]
    result = dict(places=len(key), by_copy=counts, class_b_places_where_both_copies_have_the_second_text=both,
                  chapters_of_those=sorted({key[p]['chapter'] for p in both}))
    with open(sys.argv[4], 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print(json.dumps(result, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
