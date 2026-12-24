"""Build the reading kit for every Qur'anic run where the two typed texts of the commentary disagree.

Usage: python3 sample.py <inba3.txt> <PI collection folder> <partial-inventory folder> <out folder>

Reuses the collation of ../changed-word-reading/second_text.py, as ../restored-runs/sample.py does. Takes every run
where INBA 3 as typed repeats the Qur'an and the second text (BB00002) does not, keeps the 56 listed in ../changed-word-reading/second-text-runs.csv (the
others differ only in spelling or an ending), leaves out the fourteen already read
in ../changed-word-reading/manuscript-check, and adds six of those as controls (protocol.md).
"""
import csv
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'changed-word-reading'))
import text  # noqa: E402
import second_text as st  # noqa: E402
from collate import shaped  # noqa: E402

SEED, SIDE = 20261215, 4
READ_BEFORE = {(4, '22:17'), (40, '14:9'), (56, '2:165'), (70, '9:31'), (81, '2:104'), (84, '4:105'), (90, '6:108'),
               (92, '22:5'), (97, '9:5'), (97, '2:190'), (105, '4:94'), (107, '5:3'), (108, '41:37'), (110, '20:14')}
POSITIVE = {(56, '2:165'), (97, '9:5'), (97, '2:190'), (110, '20:14')}
NEGATIVE = {(84, '4:105'), (107, '5:3')}


def pages_for(paragraph, folios):
    return [r for r in folios if int(r['first_paragraph']) <= paragraph <= int(r['last_paragraph'])]


def main():
    inba, folder, inv_folder, out = sys.argv[1:5]
    sys.path.insert(0, inv_folder)
    import inventory
    out = Path(out)
    chapters = text.commentary(inba)
    second = st.second_text(Path(folder), inventory)
    mines = [shaped(zip(ch['toks'], ch['raws'])) for ch in chapters]
    folios = list(csv.DictReader(open(HERE.parent / 'text-families' / 'folios.csv', encoding='utf-8')))
    concordance = HERE.parent / 'changed-word-reading' / 'concordance.csv'

    listed = {(int(r['chapter']), r['typed_verse'], r['quran']) for r in
              csv.DictReader(open(HERE.parent / 'changed-word-reading' / 'second-text-runs.csv', encoding='utf-8'))}
    places, kinds = [], {}
    for row in csv.DictReader(open(concordance, encoding='utf-8')):
        if row['different_words'] != '0':
            continue
        n = int(row['chapter'])
        ch, mine, theirs = chapters[n - 1], mines[n - 1], second[n - 1]
        start, size = st.find(ch['raws'], row['commentary'], int(row['typed_verse']), ch['verse'])
        got = st.look_up(mine, theirs, start, start + size)
        second_reads = ''
        if got is None:
            kind = 'surroundings not found'
        else:
            before, here, after, words = got
            same = (st.joined(before + here + after) == st.joined(t[2] for t in words)
                    or st.joined(here) in st.joined(t[2] for t in words))
            kind = 'same wording' if same else 'differs'
            second_reads = ' '.join(t[2] for t in words)
        if (n, row['typed_verse'], row['quran_from']) not in listed:
            continue  # same wording, or a difference of spelling or ending only
        if kind == 'same wording':
            continue  # another run of the same verse, which the second text repeats
        kinds[kind] = kinds.get(kind, 0) + 1
        key = (n, row['quran_from'])
        role = 'positive control' if key in POSITIVE else 'negative control' if key in NEGATIVE else (
            'read before' if key in READ_BEFORE else 'unread')
        if role == 'read before':
            continue
        places.append(dict(chapter=n, typed_verse=row['typed_verse'],
                           quran=row['quran_from'] + ('' if row['quran_to'] == row['quran_from'] else '–' + row['quran_to']),
                           words=size, typed_run=row['commentary'], quran_text=row['quran'], second_text_reads=second_reads,
                           before=' '.join(ch['raws'][max(0, start - SIDE):start]),
                           after=' '.join(ch['raws'][start + size:start + size + SIDE]),
                           paragraph=words[0][3] if got and words else None, role=role, kind=kind))

    # A run without a paragraph takes the paragraph of the nearest run of the same chapter (protocol.md).
    for p in places:
        if p['paragraph'] is None:
            same = [q for q in places if q['chapter'] == p['chapter'] and q['paragraph'] is not None]
            if same:
                q = min(same, key=lambda q: abs(int(q['typed_verse']) - int(p['typed_verse'])))
                p['paragraph'], p['paragraph_from'] = q['paragraph'], 'nearest run of the same chapter'
    unplaced = [p for p in places if p['paragraph'] is None or not pages_for(p['paragraph'], folios)]
    places = [p for p in places if p not in unplaced]

    rng = random.Random(SEED)
    rng.shuffle(places)
    for k, place in enumerate(places, 1):
        pages = pages_for(place['paragraph'], folios)
        place['id'] = 'D%02d' % k
        place['written_pages'] = ' '.join(r['page'] for r in pages)
        place['images'] = ' '.join(r['standard_pdf'] for r in pages)
    roles = {}
    for p in places:
        roles[p['role']] = roles.get(p['role'], 0) + 1
    key = dict(seed=SEED, classes=kinds, roles=roles, unplaced=unplaced, places=places)
    (out / 'key.json').write_text(json.dumps(key, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    kit = [dict(id=p['id'], images=p['images'], written_pages=p['written_pages'], before=p['before'],
                after=p['after'], expected_words=p['words']) for p in places]
    (out / 'kit.json').write_text(json.dumps(kit, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(kinds, roles, 'unplaced', len(unplaced))


if __name__ == '__main__':
    main()
