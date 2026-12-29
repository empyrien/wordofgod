"""Run the manuscript-order test. Never export the proposed readings automatically.
python3 -B audit.py RAW OUT [first|last|strict]
"""
import json,csv,gzip,sys
from collections import Counter
from itertools import groupby
from pathlib import Path
import numpy as np
import thread as t
RESEARCH=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(RESEARCH/'nineteen-rivers'))
from test_roles import primary
from equals import value


def inputs(raw,backward):
    ref=json.load(gzip.open(RESEARCH/'tablet-order/sequence/sequence-positions.json.gz'))['books']
    meta={r['PIN']:r['Language'] for r in csv.DictReader((raw/'catalog.csv').open(encoding='utf-8-sig'))}
    names=sorted((n for n in ref if n.startswith('INBA')),reverse=backward)
    assert len(names)==39
    works={h for b in names for _,h in ref[b] if h}
    stats=Counter(volumes=len(names),indexed=len(works))
    test={}
    omit=set()
    train=[]
    for h,f,lang,ps in primary(raw):
        if h in works:omit.add(f)
        if lang not in ('ar','fa') or meta[h]!={'ar':'Ara','fa':'Per'}[lang]:continue
        if h in works:
            assert h.startswith('BH')
            if f=='BH07617':
                if h!=f:continue
                ps=[(p,w) for p,w in ps if p<=3]
            test[h]=h,f,lang,ps
        else:
            train.append((h,f,lang,ps))
    books=[];seen=set()
    for n in names:
        row=[]
        last=None
        for (page,a,sub),h in ref[n]:
            if last is not None and page-last>4:
                row.append(None);stats['page_breaks']+=1
            last=page
            item=test.get(h)
            if not item:
                stats['unknown' if not h else 'excluded']+=1
            elif item[1] in seen:
                item=None;stats['family_repeats']+=1
            elif item:
                seen.add(item[1]);stats[item[2]]+=1
            row.append(item)
        books.append(row)
    train=[x for x in train if x[1] not in omit]
    stats.update(training_records=len(train),excluded_families=len(omit))
    print(stats,flush=True)
    return names,books,train,stats


def longest(L):
    return max((1+sum(1 for _ in r) for _,r in groupby(enumerate(L),
                    key=lambda x:int(x[1])-x[0])),default=0)


def save(p,d):
    def default(x):
        if isinstance(x,np.generic):return x.item()
        raise TypeError(str(type(x)))
    p.write_text(json.dumps(d,sort_keys=True,indent=2,default=default,allow_nan=False)+'\n')


class Audit:
    def __init__(self,books,stats,kind):
        self.books=books
        self.kind=kind
        self.report=dict(kind=kind,input=stats,design=[],train={},controls=[])

    def design(self,lang,v,k,H,parts,fs,n,feas,real):
        r=self.report
        r['train'][lang]=dict(learn=len(fs)-n,held=n,mean=real,feasible=feas)
        active=[len(h) for row in H for h in row if h is not None]
        r['design'].append(dict(lang=lang,V=v,k=k,works=len(active),
             slots=sum(x>=k for x in active),multiple=sum(x>=max(k,2) for x in active),
             books=len(parts),links=sum(len(l) for c,l in parts),
             longest=max((longest(l) for c,l in parts),default=0)))
        if lang=='ar' and v==90 and k==1:
            freq=Counter();by_volume=[]
            for name,book,row in zip(self.books[0],self.books[1],H):
                include=0
                for text,h in zip(book,row):
                    if not h:continue
                    g=[t.fold(w) for _,p in text[-1] for w in p if w]
                    f,i,j=h[0]
                    assert g[i]==f and i+1+j==len(g) and g[i-1] in t.PREP
                    freq[g[i-1]]+=1;include+=1
                by_volume.append((name,include))
            r['by_volume']=by_volume
            r['marker_forms']=freq

    def inspect(self,jobs,m,B):
        r=self.report
        r.update(m=m,draws=B)
        if self.kind!='first':return
        for row,parts,lm,real,flat in jobs:
            if row['V']!=90 or row['k']!=1:continue
            rng=np.random.default_rng(91227)
            for rep in range(50):
                # Record the actual replaced positions, including coincidental hits.
                filled=0;total=0;pos=[];neg=[]
                for C,L in parts:
                    s=rng.integers(len(flat))
                    keep=np.flatnonzero(rng.random(len(C))<.8)
                    v=[flat[(s+i)%len(flat)] for i in keep]
                    one=list(C);other=list(C)
                    for i,x,y in zip(keep,v,rng.permutation(v)):
                        one[i]=[x]+C[i][1:]
                        other[i]=[str(y)]+C[i][1:]
                    assert sorted(x[0] for x in one)==sorted(x[0] for x in other)
                    filled+=len(v);total+=len(C)
                    pos.append((one,L));neg.append((other,L))
                seed=int(rng.integers(1<<40))
                ev=lambda p:t.evaluate(p,lm,real,np.random.default_rng(seed),m,B)
                r['controls'].append(dict(round=rep+1,n=total,filled=filled,intact=ev(pos),scrambled=ev(neg)))
                if rep%10==0:print('Controls',rep+1,flush=True)


def run(raw,out,kind='first'):
    assert longest([0,1,3,4,5])==4
    assert longest([1])==2 and longest([])==0
    assert kind in ('first','last','strict')
    names,books,train,stats=inputs(raw,kind=='last')
    a=Audit((names,books),stats,kind)
    rows=t.run(books,train,value,strict=kind=='strict',audit=a)
    for row in rows:
        row.pop('words',None)
        print(row['lang'],row['V'],row['k'],row['links'],row['q'],row['verdict'])
    a.report.update(pilot=rows)
    out.mkdir(parents=True,exist_ok=True)
    save(out/(kind+'.json'),a.report)


if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]),*sys.argv[3:])
