"""Show the glosses in a fresh order without verdicts, codes or author labels."""
from pathlib import Path
import csv,sys,hashlib
from collections import defaultdict
HERE=Path(__file__).resolve().parent

def read(path):
    return list(csv.DictReader(path.open()))

def votes(path):
    rows=defaultdict(dict)
    for r in read(path/'ids.csv'):
        deck=r['deck']
        lines=(path/(deck+'.psv')).read_text().splitlines()
        fields=[x.strip() for x in lines[int(r['id'])-1].split('|')]
        assert fields[0]==r['id'] and len(fields)==12
        c=r['card']
        assert deck[-1] not in rows[c]
        rows[c][deck[-1]]=fields
    assert len(rows)==96 and all(set(d)=={'a','b'} for d in rows.values())
    return rows

def h(s):
    return hashlib.sha256(s.encode()).hexdigest()

def deal(src,out):
    out.mkdir()
    for stage,name in (('open','pvopen'),('later','pvcont')):
        vers=votes(HERE/stage)
        cards={}
        for r in read(HERE/stage/'ids.csv'):
            p=src/name/r['deck']/'cards.txt'
            n,t=p.read_text().splitlines()[int(r['id'])-1].split(' ',1)
            assert n==r['id'] and h(t)==r['sha256']
            c=r['card']
            assert cards.setdefault(c,t)==t
        for side in ('one','two'):
            key=stage+side
            root=out/key
            root.mkdir()
            (root/'read.txt').write_bytes((HERE/'sort.txt').read_bytes())
            with (root/'cards.txt').open('x') as f,(out/(key+'.csv')).open('x') as g:
                print('id,card,sequence',file=g)
                for i,c in enumerate(sorted(cards,key=lambda c:h(key+'/'+c)),1):
                    seq='ab' if h('coin/'+key+'/'+c)[0]<'8' else 'ba'
                    print(i,c,seq,sep=',',file=g)
                    print(i,cards[c],file=f)
                    for a,r in zip('XY',seq):
                        print(a,vers[c][r][10],file=f)
                    print(file=f)

if __name__=='__main__':
    deal(*map(Path,sys.argv[1:]))
