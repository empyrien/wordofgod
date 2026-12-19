"""Find runs of seven or more consecutive words shared by the commentary and other writings, leaving out Qur'anic wording.

Usage: python3 quotes.py <inba3.txt> <quran.json> <PI collection folder> <partial-inventory folder> <out.json>
"""
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import text
import transfer

RUN = 7


def main():
    inba, quran_path, folder, inv_folder, out = sys.argv[1:6]
    sys.path.insert(0, inv_folder)
    import inventory
    folder = Path(folder)
    qt, _, _ = text.quran(quran_path)
    qk = [text.key(t) for t in qt]
    quranic = {tuple(qk[i:i + RUN]) for i in range(len(qk) - RUN + 1)}
    quran_words = set(qk)
    chapters = text.commentary(inba)
    keys = {ch['n']: [text.key(t) for t in ch['toks']] for ch in chapters}
    index = defaultdict(list)
    for ch in chapters:
        k = keys[ch['n']]
        for i in range(len(k) - RUN + 1):
            index[tuple(k[i:i + RUN])].append((ch['n'], i))
    rows = transfer.eligible(inventory, folder)
    found, texts = [], Counter()
    for name in inventory.SNAPSHOT['sha256']:
        if not name.startswith('original-'):
            continue
        for filename, raw in inventory.contents(folder, name):
            pin = filename[:-4] if filename.endswith('.txt') else filename
            if pin not in rows or pin == transfer.COMMENTARY_PIN:
                continue
            texts[pin[:2]] += 1
            for number, para in enumerate(inventory.paragraphs(raw), 1):
                for run in transfer.streams(para):
                    i = 0
                    while i <= len(run) - RUN:
                        places = index.get(tuple(run[i:i + RUN]))
                        if not places:
                            i += 1
                            continue
                        best, where = 0, None
                        for n, p in places:
                            k, length = keys[n], RUN
                            while i + length < len(run) and p + length < len(k) and run[i + length] == k[p + length]:
                                length += 1
                            if length > best:
                                best, where = length, (n, p)
                        grams = [tuple(run[j:j + RUN]) for j in range(i, i + best - RUN + 1)]
                        if not all(g in quranic for g in grams):
                            ch = chapters[where[0] - 1]
                            found.append(dict(pin=pin, title=rows[pin].get('Title', ''), paragraph=number, chapter=where[0],
                                              typed_verse=ch['verse'][where[1]], words=best, places_in_commentary=len(places),
                                              words_not_in_quran=sum(1 for w in run[i:i + best] if w not in quran_words),
                                              commentary=' '.join(ch['raws'][where[1]:where[1] + best])))
                        i += best
    summary = {}
    for code, name in transfer.AUTHOR.items():
        mine = [f for f in found if f['pin'].startswith(code)]
        single = [f for f in mine if f['places_in_commentary'] == 1]
        summary[name] = dict(texts_searched=texts[code], runs=len(mine), texts_with_a_run=len({f['pin'] for f in mine}),
                             runs_from_one_place=len(single), texts_with_such_a_run=len({f['pin'] for f in single}),
                             chapters_quoted=len({f['chapter'] for f in single}), longest=max((f['words'] for f in mine), default=0))
    found.sort(key=lambda f: (f['pin'], f['paragraph']))
    json.dump(dict(run=RUN, authors=summary, runs=found), open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    with open(Path(out).with_suffix('.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['catalogue_id', 'title', 'paragraph', 'chapter', 'typed_verse', 'shared_words', 'word_forms_not_in_quran',
                    'places_in_commentary', 'commentary_wording'])
        for r in sorted(found, key=lambda r: (r['chapter'], r['typed_verse'], r['pin'])):
            if r['pin'][:2] in ('BH', 'AB'):
                w.writerow([r['pin'], r['title'], r['paragraph'], r['chapter'], r['typed_verse'], r['words'], r['words_not_in_quran'],
                            r['places_in_commentary'], r['commentary']])
    for name, s in summary.items():
        print(name, s)


if __name__ == '__main__':
    main()
