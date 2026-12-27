"""Post hoc comparisons of two displacements, with fixed endpoints.

python3 -B moved_pages.py RAW PREP DATA OUT
Read the prepared inventory, witness manifest and existing measurement tables.
Only OUT/moved-pages.csv is written. No image processing or page search.

Letter ranges are zero-based and half-open after heading_check normalization.
The inventory sites are one-based paragraph.word, both endpoints inclusive.
Book ranges are absolute and listed in the order read. Page numbers and
zero-based DOCX paragraph numbers describe the enclosing source interval.
Edits are global Levenshtein distances with unit costs. The ratio is one
minus edits divided by the inventory length. Every permutation preserves
all the letters of the corresponding fixed interval, including repetitions.
"""
from bisect import bisect_right
import hashlib
from pathlib import Path
import sys

from heading_check import read, stream, write
from heading_lock import cost
from moved_check import matches, paragraphs, score


def run(raw, prep, data, out):
    refs = {int(r['id']): r for r in read(data / 'heading-check.csv')}
    shifts = read(data / 'moved-shifts.csv')
    docs = paragraphs(raw, {'BH00163', 'BH00166'})
    books = {}
    for m in read(prep / 'witness-manifest.tsv', '\t'):
        vol = int(m['witness'])
        if vol in (7, 28, 41, 77):
            path = Path(m['docx'])
            assert hashlib.sha256(path.read_bytes()).hexdigest() == m['sha256']
            books[vol] = stream(path)
    results = []

    def measure(vol, label, left, right, *pieces, case=None):
        pin = 'BH00163' if vol == 41 else 'BH00166'
        offsets = {}
        words = []
        pos = 0
        for p, row in docs[pin]:
            for k, word in enumerate(row, 1):
                offsets[pos] = (f'{p}.{k}', len(words))
                words.append(word)
                pos += len(word)
        starts = list(offsets)
        first, i = offsets[left]
        j = offsets[right][1] if right < pos else len(words)
        last = offsets[starts[j - 1]][0]
        inventory = ''.join(words[i:j])
        assert len(inventory) == right - left
        full, loc = books[vol]
        begin, end = min(pieces)[0], max(pieces)[1]
        assert all(a < b for a, b in pieces)
        assert all(u[1] == v[0] for u, v in zip(sorted(pieces), sorted(pieces)[1:]))
        book = ''.join(full[a:b] for a, b in pieces)
        assert len(book) == end - begin
        ends = [l[0] for l in loc]
        _, p, h = loc[bisect_right(ends, begin)]
        _, q, k = loc[bisect_right(ends, end - 1)]
        edit = cost(inventory, book)
        result = dict(pin=pin, volume=vol, comparison=label, start=first, stop=last,
                      inv_start=left, inv_stop=right, inv_words=j-i,
                      book_ranges=' '.join(f'{a}-{b}' for a, b in pieces),
                      first=p, last=q, docx_first=h, docx_last=k,
                      n=len(inventory), other=len(book), edit=edit,
                      ratio=round(1 - edit / len(inventory), 6))
        if case is not None:
            ref = refs[case]
            assert (pin, vol, begin, end, left, right) == (
                ref['pin'], int(ref['volume']), int(ref['begin']), int(ref['end']), 0, int(ref['n']))
            a, b, positions, _, _ = matches(docs[pin], 0, book, 'five')
            comp, joins = score(a, b)
            displaced = {t for t in positions if comp['units'][t]['status'] == 'displaced'}
            result.update(id=case, displaced=len(displaced),
                          displaced_words=sum(comp['units'][t]['words'] for t in displaced),
                          best_joins=max((len(s)-1 for _, s in joins), default=0))
            if label == 'fixed':
                assert edit == int(ref['edit'])
                saved = {(int(r['letter']), int(r['book_letter']), int(r['length']))
                         for r in shifts if int(r['id']) == case and r['arm'] == 'five'
                         and r['status'] == 'displaced'}
                assert saved == {(u, x + begin, v - u) for x, _, u, v, t, _, _ in positions.values()
                                 if t in displaced}
        results.append(result)

    # INBA 77. Page 10 to page 13 precedes pages 14 and 15 in the scan.
    # The competing reading swaps only these blocks. The separately clipped
    # check ends after the shared delivery instruction, before a new opening.
    a, b = (7314, 8473), (5147, 7314)
    measure(77, 'fixed', 0, 12144, (22, 12065), case=905)
    measure(77, 'reordered', 0, 12144, (22, 5147), a, b, (8473, 12065), case=905)
    measure(77, 'window', 5125, 8438, b, a)
    measure(77, 'window_reordered', 5125, 8438, a, b)
    measure(77, 'pages_14_15', 5125, 6278, a)
    measure(77, 'pages_10_13', 6278, 8438, b)
    measure(77, 'clipped_reordered', 0, 11848, (22, 5147), a, b, (8473, 11834))
    for v, x, y, z in [(7, 21578, 22686, 24842), (28, 130224, 131382, 133542)]:
        measure(v, 'window', 5125, 8438, (x, y), (y, z))
        measure(v, 'parallel_14_15', 5125, 6278, (x, y))
        measure(v, 'parallel_10_13', 6278, 8438, (y, z))

    # INBA 41. Paragraph 30 in the inventory has three parts. The first
    # and third precede the address to the friends. The middle follows it.
    rose, blessing = (121390, 121674), (121674, 121788)
    friends, counsel = (121788, 121989), (121989, 122605)
    verses, closing = (122605, 122730), (122730, 122821)
    original = rose, blessing, friends, counsel, verses, closing
    proposed = friends, counsel, rose, verses, blessing, closing
    measure(41, 'fixed', 0, 12354, (110476, 122821), case=622)
    measure(41, 'reordered', 0, 12354, (110476, 121390), *proposed, case=622)
    measure(41, 'window', 10936, 12354, *original)
    measure(41, 'window_reordered', 10936, 12354, *proposed)
    cuts = 10936, 11131, 11743, 12026, 12133, 12263, 12354
    labels = 'friends', 'counsel', 'rose', 'verses', 'blessing', 'closing'
    for label, start, stop, piece in zip(labels, cuts[:-1], cuts[1:], proposed):
        measure(41, label, start, stop, piece)
    write(out / 'moved-pages.csv', results)


if __name__ == '__main__':
    run(*map(Path, sys.argv[1:]))
