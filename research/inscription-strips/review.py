"""Blind review of all doubts plus 48 randomly ordered unanimous negatives."""
from collections import Counter, defaultdict
import csv, hashlib, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent


def h(x):
    return hashlib.sha256(x.encode()).hexdigest()


def load(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def read(path,ids):
    votes=[x.strip().split('|') for x in path.read_text().splitlines() if x.strip()]
    assert [v[0].strip() for v in votes]==ids,path
    for t in votes:
        assert len(t)==4 and t[1].strip() in ('Y','U','N') and t[3].strip(),(path,t[:3])
        assert int(t[2]) in (range(1,6) if t[1].strip()!='N' else [0]),(path,t[:3])
    return [list(map(str.strip,v)) for v in votes]


def resolve(src,second,dest):
    paths=[src,second]
    real={(r['deck'],r['local']):r for r in load(second/'key.csv')}
    values=defaultdict(list)
    source={}
    dest.mkdir()
    with (dest/'judgments.psv').open('w') as f:
        for i,root in enumerate(paths):
            for d in sorted(root.glob('d???')):
                cards=[s.split(' ',1) for s in (d/'cards.txt').read_text().splitlines()]
                runs=list(d.glob('*.psv'))
                assert len(runs)==1
                ballots=read(runs[0],[r[0] for r in cards])
                for (j,s),(_,v,start,why) in zip(cards,ballots):
                    if i==0:
                        k=j
                        assert k not in source and len(s.split())==18
                        source[k]=s
                    else:
                        row=real[d.name,j]
                        k=row['card']
                        assert source[k]==s and row['sha256']==h(s)
                    values[k].append(v)
                    print(k,i+1,d.name,j,runs[0].stem,v,start,why,sep='|',file=f)
    assert len(source)==len(values)==10510 and all(len(x)==2 for x in values.values())
    for r in load(src/'lookup.csv'):
        assert h(source[r['card']])==r['sha256']
    add=sorted([k for k,v in values.items() if v==['N','N']],key=lambda k:h('negative/'+k))[:48]
    other=sorted(add+[k for k,v in values.items() if v!=['N','N']],key=lambda k:h('recheck/'+k))
    with (dest/'resolve.csv').open('w') as f:
        print('deck,local,card,sha256',file=f)
        for j in range(4):
            folder=dest/('d'+str(j+1))
            folder.mkdir()
            (folder/'read.txt').write_bytes((HERE/'read.txt').read_bytes())
            with (folder/'cards.txt').open('w') as g:
                for num,k in enumerate(other[j::4],1):
                    print(num,source[k],file=g)
                    print(folder.name,num,k,h(source[k]),sep=',',file=f)
    print('Recheck',len(other),'with',len(add),'unanimous negatives')


if __name__=='__main__':
    resolve(*map(Path,sys.argv[1:]))
