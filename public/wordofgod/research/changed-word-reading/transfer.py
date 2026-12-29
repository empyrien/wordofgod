"""Search other writings for the commentary's changed Qur'anic phrases and for the Qur'an's own wording.

Usage: python3 transfer.py <inba3.txt> <quran.json> <PI collection folder> <partial-inventory folder> <out.json> <alignment.json> [...]
"""
import csv
import io
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import extract
import text

PERSIAN_ONLY = re.compile('[پچژگ]')
AUTHOR = {'BH': "Bahá'u'lláh", 'BB': 'the Báb (other works)', 'AB': "'Abdu'l-Bahá"}
COMMENTARY_PIN = 'BB00002'


def eligible(inventory, folder):
    """Catalogue rows with a manuscript or publication, not withheld: the project's rule, extended to 'Abdu'l-Bahá."""
    files = dict(inventory.contents(folder, 'metadata.tar'))
    withheld = set(json.loads(files['withheld-original-ids.json']))
    data = next(v for k, v in files.items() if k.endswith('.csv'))
    rows = {}
    for row in csv.DictReader(io.StringIO(data.decode('utf-8-sig'), newline='')):
        pin = row['PIN'].strip()
        if re.fullmatch(r'(BB|BH|AB)[0-9]{5}', pin) and pin not in withheld and \
                any(row[k].replace(',', '').strip() for k in ('Manuscripts', 'Publications')):
            rows[pin] = row
    return rows


def streams(raw):
    """Runs of matching forms; a word with a Persian-only letter ends a run."""
    run = []
    for piece in raw.split():
        if PERSIAN_ONLY.search(piece):
            if run:
                yield run
            run = []
            continue
        run.extend(text.key(r) for r, _ in text.words(piece))
    if run:
        yield run


def main():
    inba, quran_path, folder, inv_folder, out = sys.argv[1:6]
    sys.path.insert(0, inv_folder)
    import inventory
    folder = Path(folder)
    qt, qref, qraw = text.quran(quran_path)
    qk = [text.key(t) for t in qt]
    chapters = text.commentary(inba)
    counts = extract.phrase_counts(chapters)
    spans, wanted = [], defaultdict(list)
    for path in sys.argv[6:]:
        for ch in json.load(open(path, encoding='utf-8'))['chapters']:
            for seg in ch['segments']:
                if len(seg['differences']) != 1 or extract.classify(seg, counts):
                    continue
                d = seg['differences'][0]
                j = d['i'] + seg['j0'] - seg['i0']
                span = dict(id=len(spans), chapter=seg['chapter'], verse=d['verse'], quran_ref='%d:%d' % tuple(qref[j]),
                            replacement=d['commentary_spelling'], quran_word=d['quran_spelling'],
                            changed=seg['window'], original=qk[j - 2:j + 3], commentary_text=seg['commentary_text'],
                            matches=dict(changed=defaultdict(list), original=defaultdict(list)))
                spans.append(span)
                wanted[tuple(span['changed'])].append((span['id'], 'changed'))
                wanted[tuple(span['original'])].append((span['id'], 'original'))
    spans.sort(key=lambda s: (s['chapter'], s['verse']))
    by_id = {s['id']: s for s in spans}
    first = {w[0] for w in wanted}
    rows = eligible(inventory, folder)
    texts = defaultdict(int)
    for name in inventory.SNAPSHOT['sha256']:
        if not name.startswith('original-'):
            continue
        for filename, raw in inventory.contents(folder, name):
            pin = filename[:-4] if filename.endswith('.txt') else filename
            if pin not in rows or pin == COMMENTARY_PIN:
                continue
            texts[pin[:2]] += 1
            for number, para in enumerate(inventory.paragraphs(raw), 1):
                for run in streams(para):
                    for i in range(len(run) - 4):
                        if run[i] in first:
                            for sid, kind in wanted.get(tuple(run[i:i + 5]), ()):
                                by_id[sid]['matches'][kind][pin[:2]].append('%s ¶%d' % (pin, number))
    summary = {}
    for code, name in AUTHOR.items():
        summary[name] = dict(texts=texts[code],
                             changed_phrases_found=sum(1 for s in spans if s['matches']['changed'].get(code)),
                             original_phrases_found=sum(1 for s in spans if s['matches']['original'].get(code)),
                             texts_with_changed=len({m.split()[0] for s in spans for m in s['matches']['changed'].get(code, [])}),
                             texts_with_original=len({m.split()[0] for s in spans for m in s['matches']['original'].get(code, [])}))
    json.dump(dict(spans=len(spans), authors=summary, rows=spans), open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(len(spans), 'qualifying spans searched')
    for name, s in summary.items():
        print(' ', name, s)
    for s in spans:
        if any(s['matches']['changed'].values()):
            print('  CHANGED PHRASE FOUND:', s['chapter'], s['verse'], 'Q' + s['quran_ref'], s['replacement'], dict(s['matches']['changed']))


if __name__ == '__main__':
    main()
