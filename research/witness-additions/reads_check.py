"""Rerender totals and validate the manual classification of overlapping contexts."""
import csv
import sys
import gzip
from collections import Counter
from pathlib import Path
from gather_sites import HERE, read, write


def check(out):
    def rows(n):
        with gzip.open(out/f'{n}.csv.gz','rt',encoding='utf-8') as f:
            return list(csv.DictReader(f))

    drinks,guesses = rows('liquids'),rows('nearest')
    notes = read(HERE/'river-readings.csv')
    cases = read(out/'review.csv')
    assert [r['id'] for r in notes] == [r['id'] for r in cases]
    assert len(cases) == len({r['id'] for r in cases})
    assert all(None not in r and r['reason'] for r in notes)
    result=[]
    for author in ['BB','BH']:
        dd=[r for r in drinks if r['pin'].startswith(author)]
        near=[g for g in guesses if g['pin'].startswith(author)]
        assert all(len(g['closest'])==1 for g in near)
        for t in 'WMHV':
            ds=[d for d in dd if d['drink']==t]
            ps=[d for d in ds if d['pair80']=='1']
            result.append(dict(author=author,drink=t,forms=len(ds),pair80=len(ps),
                            signal=sum(int(r['primary'])>0 for r in ds),
                            pair_signal=sum(int(r['primary'])>0 for r in ps),
                            nearest=sum(r['closest']==t for r in near)))
    write(out/'liquid-counts.csv','author drink forms pair80 signal pair_signal nearest',result)
    print('River contexts',Counter(r['interpretation'] for r in notes))


if __name__=='__main__':
    check(Path(sys.argv[1]))
