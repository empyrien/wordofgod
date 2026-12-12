"""Compare written clauses, exact spacing and the two endings of nineteen prayers."""
from bisect import bisect_right
from collections import Counter
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'partial-inventory'))
from inventory import records,paragraphs,normalize

def pairs(w,i):
    return [w[j+3:j+5] for j in range(i,i+95,5)]
def signature(row):
    return all(len(a)==2 for a in row) and all(row[j][0]==row[j][1] for j in [1,*range(4,12)]) and len({r[-1] for r in row[13:]})==1
def spans(starts,step):
    starts=set(starts)
    for j in sorted(starts):
        if j-step in starts:continue
        e=j
        while e+step in starts:e+=step
        yield j,(e-j)//step+1
def scores(w,i,target):
    row=pairs(w,i)
    def hits(guess):return [r==g for r,g in zip(row,guess)]
    actual=hits(target)
    same=[w[j:j+3]==['قل','تحصنت','بالله'] for j in range(i,i+95,5)]
    return dict(prefix=same,names=actual,both=[x and y for x,y in zip(same,actual)],
        rotations=[sum(hits(target[k:]+target[:k])) for k in range(19)],
        reversed=sum(hits(target[::-1])),later=sum(actual[1:]),copy=sum(hits(row[:1]*19)[1:]))
def analyze(f):
    key='BB00003'
    _,_,body=next(records(f,key))
    text=normalize(paragraphs(body)[5360]).split()
    assert len(text)==95
    target=pairs(text,0)
    assert signature(target) and target[-1]==['الباهي','البهيان']
    out={'runs':[],'windows':[],'unrestricted':[],'series':[]}
    stats={'BB':Counter(),'BH':Counter()}
    for k,m,raw in records(f):
        s=stats[k[:2]]
        s['records']+=1
        w=[];off=[]
        for p in paragraphs(raw):
            off.append(len(w))
            w.extend(normalize(p).split())
        def loc(j):
            n=bisect_right(off,j)
            return [k,n,j-off[n-1]+1]
        def overlap(j):return k==key and j<off[5361] and j+95>off[5360]
        if k==key:
            pos=[i for i in range(off[5029],off[5030]) if w[i:i+3]==['قل','تحصنت','بالله']]
            assert pos
            out['fixed']={'at':loc(pos[0]),'starts':len(pos),**scores(w,pos[0],target)}
        s['words']+=len(w)
        start=[]
        for j in range(len(w)-4):
            if w[j]=='قل' and w[j+2]=='بالله' and w[j+3].startswith('ال') and w[j+4].startswith('ال'):
                start.append(j)
            if w[j+3]=='الواحد' and w[j+4]=='البهاء' and j+95<=len(w) and not overlap(j):
                s['unrestricted_starts']+=1
                if pairs(w,j)==target:out['unrestricted'].append(loc(j))
        for j,n in spans(start,5):
            s['all_starts']+=n
            if n>=4:out['runs'].append(loc(j)+[n,loc(j+5*(n-1))[1:]])
            if n>=361:out['series'].append(loc(j)+[n])
            for u in range(j,j+5*n,5):
                if not (k==key and off[5360]<=u<off[5361]):s['outside_starts']+=1
                if u+95>j+5*n or overlap(u):continue
                v=w[u+1:u+95:5]
                r=pairs(w,u)
                out['windows'].append(loc(u)+[len(set(v)),signature(r),r==target])
        # Boundaries qualified by this record only.
    for key in ('runs','windows','unrestricted','series'):out[key].sort()
    out['stats']=stats
    return out
if __name__=='__main__':
    assert list(spans([1,6,3,11,9],5))==[(1,3),(3,1),(9,1)]
    d=analyze(Path(sys.argv[1]))
    p=HERE/'matrix.json'
    if '--create' in sys.argv:
        with p.open('x') as out:out.write(json.dumps(d,separators=(',',':'))+'\n')
    else:assert d==json.loads(p.read_text())
    print(d['fixed'],d['stats'])
    print(len(d['runs']),d['runs'][:20])
    print(len(d['windows']),d['windows'][:12],d['series'],d['unrestricted'][:8])
