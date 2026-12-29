"""Count how often INBA 3, the second text and Princeton 41 differ from the quotations, over the same words.

Usage: python3 full_passages.py <inba3.txt> <PI collection folder> <passages.csv> <transcriptions.json> <out.csv> <out.json>

Princeton 41 is represented by two independent transcriptions. It differs from a quotation where both have the
same wording and that wording is not the quotation's. Where only one differs, or they differ in two ways, the
place is unsettled.

The counts are made twice. "as run" follows the protocol. "after checking" was added once the result was known: it
applies the two corrections in SETTLED, which rest on a further look at the photographs, and carries each
alignment over the one to three words that the first count dropped at the edge of a passage.
"""
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import three_texts as three
import inventory
import text
from collate import shaped, tokens

STRETCHES = {'s01': 4, 's02': 24, 's03': 28, 's04': 29, 's05': 29, 's06': 30, 's07': 54, 's08': 57, 's09': 58, 's10': 58, 's11': 93}

# The first pair of readers, reader 4 and the author all have the marginal sentence that reader 3 left out, and the
# first pair and the author see one letter ra, not two, in the words that readers 3 and 4 give as qadr rasm.
MARGIN = ('من السر سرا على', 'من السر وان لك الكرة بعد هذه الدورة بالحق الاكبر هنالك فاظهر من السر سرا على')
SETTLED = {0: [MARGIN, ('قدر رسم', 'قدر سم')], 1: [('قدر رسم', 'قدر سم')]}
EDGE = 3


def widen(side, e, lo, hi):
    a0, a1, b0, b1 = e
    if 0 < b0 - lo <= EDGE and a0 >= b0 - lo:
        a0, b0 = a0 - (b0 - lo), lo
    if 0 < hi - b1 <= EDGE and a1 + hi - b1 <= len(side):
        a1, b1 = a1 + hi - b1, hi
    return a0, a1, b0, b1


def count(first, second, readers, passages, paragraphs, checked):
    def written(k, s):
        words = s['text']
        for old, new in SETTLED[k] if checked and s['id'] == 's03' else ():
            assert words.count(old) == 1, (k, old)
            words = words.replace(old, new)
        return shaped(text.words(words.replace('[?]', ' ')))

    pages = [{s['id']: written(k, s) for s in r['stretches']} for k, r in enumerate(readers)]
    found, compared, skipped = defaultdict(list), [], []
    for p in passages:
        n = int(p['chapter'])
        q = tokens(paragraphs[p['catalogue_id']][int(p['paragraph']) - 1])
        sides = [shaped(zip(c['toks'], c['raws'])) for c in (first[n - 1], second[n - 1])]
        options = [(s, three.extent(pages[0][s], q), three.extent(pages[1][s], q)) for s, c in STRETCHES.items() if c == n]
        options = [o for o in options if o[1] and o[2]]
        if not options:
            skipped.append(p['catalogue_id'])
            continue
        s = max(options, key=lambda o: o[1][3] - o[1][2])[0]
        sides += [pages[0][s], pages[1][s]]
        exts = [three.extent(side, q) for side in sides]
        if checked:
            exts = [widen(side, e, exts[0][2], exts[0][3]) for side, e in zip(sides, exts)]
        lo, hi = max(e[2] for e in exts), min(e[3] for e in exts)
        compared.append(dict(catalogue_id=p['catalogue_id'], chapter=n, stretch=s, words_compared=hi - lo, words_in_passage=exts[0][3] - exts[0][2]))
        diffs = [three.differences(side, q, e) for side, e in zip(sides, exts)]
        spans = three.joined([(j1, j2) for d in diffs for *_, j1, j2 in d if lo <= j1 and j2 <= hi])
        for j1, j2 in spans:
            said = []
            for side, e, d in zip(sides, exts, diffs):
                a, b = three.across(d, e, j1, j2)
                words = side[a:b]
                said.append((not three.respaced(words, q[j1:j2]), three.said(words), ''.join(w[2] for w in words)))
            if checked and j1 == lo:
                # At the first word of a passage a side can bring in a word or a conjunction from before it.
                target = ''.join(w[2] for w in q[j1:j2])
                said = [(x[0] and not x[2].endswith(target), x[1], x[2]) if len(x[2]) > len(target) else
                        (x[0] and not target.endswith(x[2]), x[1], x[2]) for x in said]
            if not any(x[0] for x in said):
                continue
            at = three.across(diffs[0], exts[0], j1, j2)
            found[n].append(dict(pin=p['catalogue_id'], at=at, said=said, quotation=three.said(q[j1:j2]),
                                 before=three.said(q[max(lo, j1 - 4):j1]), after=three.said(q[j2:min(hi, j2 + 4)])))
    rows = []
    for n in sorted(found):
        for at in three.joined(sorted({f['at'] for f in found[n]})):
            here = [f for f in found[n] if three.touches(f['at'], at)]
            def verdict(k):
                kinds = {f['said'][k][0] for f in here}
                return 'divided' if len(kinds) == 2 else 'differs' if True in kinds else 'same'
            def page(f):
                a, b = f['said'][2], f['said'][3]
                return 'same' if not a[0] and not b[0] else 'differs' if a[0] and b[0] and a[2] == b[2] else 'unsettled'
            kinds = {page(f) for f in here}
            f = here[0]
            rows.append(dict(chapter=n, quoted_in=' '.join(sorted({g['pin'] for g in here})), words_before=f['before'],
                             quotation=' / '.join(sorted({g['quotation'] for g in here})), words_after=f['after'],
                             inba3=f['said'][0][1], second_text=f['said'][1][1], princeton_reader_3=f['said'][2][1], princeton_reader_4=f['said'][3][1],
                             inba3_verdict=verdict(0), second_text_verdict=verdict(1), princeton_verdict=kinds.pop() if len(kinds) == 1 else 'divided'))
    texts = ('inba3_verdict', 'second_text_verdict', 'princeton_verdict')
    return rows, dict(words_compared={c['catalogue_id'] + ' ' + c['stretch']: f"{c['words_compared']} of {c['words_in_passage']}" for c in compared},
                      passages_without_a_transcription=skipped,
                      totals={t: dict(Counter(r[t] for r in rows)) for t in texts},
                      differences_by_chapter={n: {t: sum(r['chapter'] == n and r[t] == 'differs' for r in rows) for t in texts} for n in sorted(found)})


def main():
    inba, folder, passages_csv, sheets, out_csv, out_json = sys.argv[1:7]
    folder = Path(folder)
    first = text.commentary(inba)
    three.correct(first)
    second = three.second_chapters(folder)
    readers = json.load(open(sheets, encoding='utf-8'))
    assert len(readers) == 2
    passages = [p for p in csv.DictReader(open(passages_csv, encoding='utf-8')) if p['primary'] == 'True']
    wanted = {p['catalogue_id'] for p in passages}
    paragraphs = {}
    for name in inventory.SNAPSHOT['sha256']:
        if name.startswith('original-'):
            for filename, raw in inventory.contents(folder, name):
                pin = filename[:-4] if filename.endswith('.txt') else filename
                if pin in wanted:
                    paragraphs[pin] = inventory.paragraphs(raw)
    rows, result = [], {}
    for label in ('as run', 'after checking'):
        mine, result[label] = count(first, second, readers, passages, paragraphs, label == 'after checking')
        rows += [dict(count=label, **r) for r in mine]
    with open(out_csv, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    Path(out_json).write_text(json.dumps(result, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
