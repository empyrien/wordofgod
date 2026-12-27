"""Recheck three small displacements after inspection of the page images.

python3 -B moved_other.py RAW PREP DATA OUT
Writes OUT/moved-other.csv. No page search. The fixed rows reproduce the
original tests. Further cuts and permutations are descriptive comparisons.
All normalized letter ranges are zero-based and half-open. Inventory
paragraph.word labels are one-based and inclusive. A blank displacement
count means the comparison covers only part of a record.
"""
from bisect import bisect_right
import hashlib
from pathlib import Path
import sys

from heading_check import paras, read, stream, write
from heading_lock import cost
from moved_check import matches, paragraphs, score


def run(raw, prep, data, out):
    ids = {258, 273, 374, 388}
    refs = {int(r['id']): r for r in read(data / 'heading-check.csv') if int(r['id']) in ids}
    shifts = read(data / 'moved-shifts.csv')
    docs = paragraphs(raw, {r['pin'] for r in refs.values()} | {'BH00324'})
    texts, sites, pages = {}, {}, {}
    for pin, doc in docs.items():
        offsets = {}
        i = 0
        for p, words in doc:
            for k, word in enumerate(words, 1):
                offsets[i] = f'{p}.{k}'
                i += len(word)
        sites[pin] = offsets
        texts[pin] = ''.join(''.join(words) for _, words in doc)
    for r in read(prep / 'witness-manifest.tsv', '\t'):
        v = r['witness']
        if v in {'23', '27', '31', '51'}:
            path = Path(r['docx'])
            assert hashlib.sha256(path.read_bytes()).hexdigest() == r['sha256']
            texts[v], loc = stream(path)
            pages[v] = loc
            if v == '23':
                ps = paras(path)
                assert ps[1552].strip().startswith('2') and 'هاشم 2' in ps[1553]

    results = []

    def measure(case, label, left, right, *pieces, other=None):
        ref = refs[case]
        pin = ref['pin']
        other = other or ref['volume']
        x = texts[pin][left:right]
        y = ''.join(texts[other][a:b] for a, b in pieces)
        spans = sorted(pieces)
        start, stop = spans[0][0], spans[-1][1]
        assert all(a < b for a, b in spans) and len(y) == stop-start
        assert all(a[1] == b[0] for a, b in zip(spans, spans[1:]))
        edit = cost(x, y)
        where = list(sites[pin])
        assert right in where or right == len(texts[pin])
        row = dict(id=case, pin=pin, comparison=label, first=sites[pin][left],
                   last=sites[pin][where[bisect_right(where, right-1)-1]],
                   inv_start=left, inv_stop=right, other=other,
                   other_ranges=' '.join(f'{a}-{b}' for a, b in pieces),
                   n=len(x), m=len(y), edit=edit)
        if other in pages:
            loc = pages[other]
            ends = [p[0] for p in loc]
            row.update(first_page=loc[bisect_right(ends, start)][1],
                       last_page=loc[bisect_right(ends, stop-1)][1])
        if len(x) == len(texts[pin]):
            a, b, pos, _, _ = matches(docs[pin], 0, y, 'five')
            comp, joins = score(a, b)
            displaced = {(u, start+t, v-u) for t, _, u, v, name, _, _ in pos.values()
                         if comp['units'][name]['status'] == 'displaced'}
            row.update(displaced=len(displaced), best_joins=max((len(s)-1 for _, s in joins), default=0))
            if label == 'fixed':
                assert edit == int(ref['edit'])
                assert displaced == {(int(r['letter']), int(r['book_letter']), int(r['length']))
                                     for r in shifts if int(r['id']) == case and r['arm'] == 'five'
                                     and r['status'] == 'displaced'}
        if label in {'margin', 'dispatch'}:
            row['hits_in_volume'] = texts[other].count(x)
            row['hits_in_fixed'] = texts[other][int(ref['begin']):int(ref['end'])].count(x)
        results.append(row)

    for case, r in refs.items():
        measure(case, 'fixed', 0, int(r['n']), (int(r['begin']), int(r['end'])))

    # The two numerals in typed 23 link the marginal note to the first Hāshim.
    measure(273, 'margin', 2905, 2948, (226794, 226837))
    measure(273, 'inline', 0, 5849, (224331, 226794), (226837, 227282),
            (226794, 226837), (227282, 230185))

    # Hold the local endpoints fixed through the two alternative orders.
    middle, pool = (364311, 366555), (366555, 366773)
    measure(374, 'opening', 0, 1441, (362871, 364311))
    measure(374, 'middle', 2586, 4828, middle)
    measure(374, 'pool', 2406, 2586, pool)
    measure(374, 'window', 2406, 4828, middle, pool)
    measure(374, 'window_reordered', 2406, 4828, pool, middle)
    measure(374, 'engraver', 4828, 4891, (366773, 366834))
    measure(374, 'to_next_heading', 0, 8247, (362871, 367465))
    measure(374, 'shared_ending', 4882, 8247, (4087, 7452), other='BH00324')

    # Check both recipients and the previously located separate copy.
    measure(388, 'dispatch', 16320, 16347, (65448, 65475))
    measure(388, 'lutf_ali_notice', 13677, 13712, (65420, 65455))
    measure(388, 'lutf_ali_tablet', 13734, 14836, (107868, 108963), other='51')
    measure(388, 'shafi_notice', 16301, 16347, (66938, 66976))
    measure(388, 'shafi_ending', 16327, 16347, (66956, 66976))
    write(out / 'moved-other.csv', results)


if __name__ == '__main__':
    run(*map(Path, sys.argv[1:]))
