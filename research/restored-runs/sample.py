"""Draw the sample of Qur'anic runs where the two typed texts of the commentary agree, and build the reading kit.

Usage: python3 sample.py <inba3.txt> <PI collection folder> <partial-inventory folder> <out folder>

Reuses the collation of ../changed-word-reading/second_text.py. For every run where INBA 3 as typed repeats the
Qur'an word for word, the second text (BB00002) is read at the same place. Runs where it has the same wording form
the population. 36 are drawn with a fixed seed, and the three positive controls named in protocol.md are added.
Each place gets its written page(s) from ../text-families/folios.csv and four typed words on each side.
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

SEED, SIZE, SIDE = 20261215, 36, 4
CONTROLS = [(97, '9:5'), (97, '2:190'), (110, '20:14')]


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

    population, controls, kinds = [], [], {}
    for row in csv.DictReader(open(concordance, encoding='utf-8')):
        if row['different_words'] != '0':
            continue
        n = int(row['chapter'])
        ch, mine, theirs = chapters[n - 1], mines[n - 1], second[n - 1]
        start, size = st.find(ch['raws'], row['commentary'], int(row['typed_verse']), ch['verse'])
        got = st.look_up(mine, theirs, start, start + size)
        if got is None:
            kind = 'surroundings not found'
        else:
            before, here, after, words = got
            same = (st.joined(before + here + after) == st.joined(t[2] for t in words)
                    or st.joined(here) in st.joined(t[2] for t in words))
            kind = 'same wording' if same else 'differs'
        kinds[kind] = kinds.get(kind, 0) + 1
        place = dict(chapter=n, typed_verse=row['typed_verse'], quran=row['quran_from'] + ('' if row['quran_to'] == row['quran_from'] else '–' + row['quran_to']),
                     words=size, typed_run=row['commentary'], quran_text=row['quran'],
                     before=' '.join(ch['raws'][max(0, start - SIDE):start]),
                     after=' '.join(ch['raws'][start + size:start + size + SIDE]),
                     paragraph=words[0][3] if got and words else None)
        if kind == 'same wording':
            population.append(place)
        if (n, row['quran_from']) in CONTROLS:
            controls.append(dict(place, role='positive control'))

    rng = random.Random(SEED)
    order = rng.sample(range(len(population)), len(population))
    drawn, skipped = [], []
    for i in order:
        place = population[i]
        pages = pages_for(place['paragraph'], folios) if place['paragraph'] else []
        if not pages:
            skipped.append(place)
            continue
        drawn.append(dict(place, role='sample', population_index=i))
        if len(drawn) == SIZE:
            break
    assert len(controls) == 3, controls
    places = drawn + controls
    rng.shuffle(places)
    for k, place in enumerate(places, 1):
        pages = pages_for(place['paragraph'], folios)
        place['id'] = 'P%02d' % k
        place['written_pages'] = ' '.join(r['page'] for r in pages)
        place['images'] = ' '.join(r['standard_pdf'] for r in pages)
    key = dict(seed=SEED, population=len(population), classes=kinds, skipped_without_page=len(skipped), places=places)
    (out / 'key.json').write_text(json.dumps(key, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    # What the readers may see: no run, no Qur'an text, no role.
    kit = [dict(id=p['id'], images=p['images'], written_pages=p['written_pages'], before=p['before'],
                after=p['after'], expected_words=p['words']) for p in places]
    (out / 'kit.json').write_text(json.dumps(kit, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(kinds, len(population), 'skipped', len(skipped), 'places', len(places))


if __name__ == '__main__':
    main()
