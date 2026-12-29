"""Reconstruct only the two screens in the reader protocol. Local output contains text."""
import csv
import re
import sys
from pathlib import Path


def main(raw, run, out):
    out.mkdir()
    with (run/'packet.csv').open() as f:
        rows=list(csv.DictReader(f))
    texts={r['pin']:({}, []) for r in rows}
    with (raw/'forms.tsv').open(encoding='utf8') as f:
        for s in f:
            if s.split('\t',1)[0] in texts:
                pin,n,*words=s.split()
                loc,w=texts[pin]
                assert int(n) not in loc
                loc[int(n)]=(len(w),len(words))
                w.extend(words)
    with (out/'first.tsv').open('w',encoding='utf8') as one, (out/'choices.tsv').open('w',encoding='utf8') as two:
        print('item','opening',sep='\t',file=one)
        print('item','X','Y',sep='\t',file=two)
        for r in rows:
            assert r['paragraph_numbers']=='forms.tsv'
            loc,w=texts[r['pin']]
            def spot(label):
                n,i=map(int,re.fullmatch(r'p(\d+)w(\d+)',r[label]).groups())
                base,length=loc[n]
                assert 1<=i<=length
                return base+i-1
            def section(part):
                a=spot(part+'_from')
                b=spot(part+'_to')
                assert b>a
                if part in ('X','Y'):
                    assert b-a==19
                return ' '.join(w[a:b+1])
            print(r['item'],section('opening'),sep='\t',file=one)
            print(r['item'],section('X'),section('Y'),sep='\t',file=two)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
