"""Compare the frozen proposals to the same cells in BB00005."""
from pointing import *
sys.path.insert(0,str(HERE.parent/'partial-inventory'))
from inventory import records,paragraphs
import re

def compare(p,f):
    rows=read_entries(p,load(OLD/'table.json'))
    d=load(HERE/'pointings.json')
    k,m,b=next(records(f,'BB00005'))
    ps=paragraphs(b)[1508:1527]
    comp=[]
    for i,(row,t) in enumerate(zip(rows,ps),1):
        parts=re.split(r'(?:\d+\s*)+',t)
        heads=normalize(parts[0]).split()[2:]
        if i>10:assert heads.pop()=='والعشر'
        tail=normalize(parts[1]).split()
        if i==1:
            heads=[x[2:] if x.startswith('يا') else x for x in heads if x!='يا']
            tail=[x[2:] for x in tail]
        if i==19:
            assert tail[-2]=='هو'
            tail=tail[:-2]+[''.join(tail[-2:])]
        assert len(heads)==5 and len(tail)==(0 if i==10 else 6)
        forms=heads+tail+[None]*(6-len(tail))
        for j,((name,v),w) in enumerate(zip(row,forms),1):
            cell=d['cells'][len(comp)]
            assert (i,j)==(cell['row'],cell['col'])
            a=normalize(name)
            comp.append([i,j,w==a if w else None,cell['proposal']==w if w and cell['proposal'] else None])
            if w!=a or cell['proposal']:print(i,j,a,w,cell['proposal'])
    assert len(comp)==209
    print(Counter(row[2] for row in comp),Counter(row[3] for row in comp))
    return comp

if __name__=='__main__':export('inventory',compare(Path(sys.argv[1]),Path(sys.argv[2])))
