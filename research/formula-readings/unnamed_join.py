"""Join hand review to compact search output.
Run: python3 -B unnamed_join.py unnamed-typed.csv unnamed-notes.csv unnamed-reviewed.csv
"""
import csv
import sys

def main(raw, reviewed, output):
    with open(raw, encoding='utf8') as f:
        rows = list(csv.DictReader(f))
    with open(reviewed, encoding='utf8') as f:
        notes = {(r['volume'], r['start']):r for r in csv.DictReader(f)}
    assert not set(notes) - {(r['volume'], r['start']) for r in rows}
    fields = ['classification', 'family', 'notes']
    with open(output, 'w', encoding='utf8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=[*rows[0], *fields], lineterminator="\n")
        writer.writeheader()
        for r in rows:
            note = notes.get((r['volume'], r['start']))
            if not note:
                assert r['category'] != 'primary'
                continue
            writer.writerow({**r, **{k:note[k] for k in fields}})

if __name__ == '__main__':
    main(*sys.argv[1:])
