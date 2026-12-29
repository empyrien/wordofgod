"""Collapse intersecting 80-letter neighborhoods after the four-site selection.
Input: output directory from endings.py. No local source texts needed.
"""
from collections import Counter, defaultdict
from itertools import groupby
from pathlib import Path
import sys

from gather_sites import read, write
from endings import rank_key, FLANK


def group(records):
    pending = []
    right = 0
    for row in sorted(records, key=lambda q:q['cut']):
        if row['cut']-FLANK >= right and pending:
            yield pending
            pending = []
        pending.append(row)
        right = row['cut']+FLANK
    if pending:
        yield pending


def main(folder):
    rows = read(folder/'all.csv')
    picks = {r['case'] for r in read(folder/'chosen.csv')}
    loc = defaultdict(list)
    for r in read(folder/'places.csv'):
        loc[r['case']].append(r)
    for r in rows:
        for name in ['volumes','suffix','other_letters','cut']:
            r[name] = int(r[name])
    results = []
    for h,source in groupby(sorted(rows,key=lambda r:r['pin']), key=lambda r:r['pin']):
        for g in group(source):
            leading = min(g,key=rank_key)
            ids = sorted(r['case'] for r in g)
            places = [v for j in ids for v in loc[j]]
            vols = {r['volume'] for r in places}
            intervals = {(r['volume'],r['start'],r['end']) for r in places}
            assert not (picks & set(ids)) or (picks & set(ids))=={leading['case']}
            results.append(dict(pin=h,first=g[0]['cut'],last=g[-1]['cut'],cases='|'.join(ids),
                                leader=leading['case'],selected=int(leading['case'] in picks),
                                supporting='|'.join(sorted(vols,key=int)),intervals=len(intervals),
                                several_cuts=int(len(intervals)>len(vols)),suffix=leading['suffix'],
                                suffix_spans_flank=int(leading['suffix']>=FLANK)))
    assert len({x for r in results for x in r['cases'].split('|')})==len(rows)
    print('Neighborhoods',len(results),'by record type',Counter(x['pin'][:2] for x in results),
          'multiple cuts',sum(x['several_cuts'] for x in results),
          'multiple volumes',sum('|' in x['supporting'] for x in results))
    write(folder/'neighborhoods.csv',' '.join(results[0]),results)


if __name__=='__main__':
    main(Path(sys.argv[1]))
