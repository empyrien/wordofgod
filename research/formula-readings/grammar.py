"""Retrieve lexical neighborhoods for grammar-plan.md. Python 3.
python3 -B grammar.py RAW OUT PRIVATE
"""
import sys,json
from pathlib import Path
from collections import Counter
from functools import cache
from food import norm,books,write

STAGES='مشية ارادة قدر قضاء اذن اجل كتاب'.split()
LABELS='مفرد مثنى اثنين تثنية جمع مذكر مؤنث تأنيث متكلم غائب مخاطب'.split()
def inventory(words):
    variants={}
    for n,s in enumerate(words,1):
        for con in ['','ف','و']:
            for art in ['','ال']:
                x=norm(con+art+s).replace('ة','ه')
                assert x not in variants
                variants[x]=(n,bool(art))
    return variants
S=inventory(STAGES)
L=inventory(LABELS)

@cache
def tag(x):
    x=x.replace('ة','ه')
    return S.get(x,(0,False))+L.get(x,(0,False))[:1]

def ranges(words):
    # Exact start intervals for windows of up to 100 ending when text runs out.
    # If word i is sought, the latest possible start is i, the earliest i-99.
    seen=[];labels=[]
    for i,x in enumerate(words):
        a,b,c=tag(x)
        if a:seen.append((i,a,b))
        if c:labels.append((i,c))
    if len({a for i,a,b in seen})<4:return
    limits=sorted({0,len(words)}|{j for i in [v[0] for v in seen+labels]
            for j in (max(0,i-99),i+1)})
    runs=[]
    for i,k in zip(limits,limits[1:]):
        cols={a for j,a,b in seen if i<=j<i+100}
        if len(cols)<4:continue
        defined={a for j,a,b in seen if i<=j<i+100 and b}
        lab={c for j,c in labels if i<=j<i+100}
        end=min(len(words),k+99)
        flags=(len(cols),len(defined),int(bool(lab)))
        if runs and i<runs[-1][1]:
            start,prev,best,gloss=runs[-1]
            runs[-1]=start,max(prev,end),tuple(map(max,zip(flags,best))),lab|gloss
        else:
            runs.append((i,end,flags,lab))
    for i,k,(mx,df,lb),lab in runs:
        chain=''.join(str(a)for j,a,b in seen if i<=j<k)
        yield i,k,mx,df,lb,' '.join(LABELS[x-1]for x in sorted(lab)),chain

def tests():
    sample=['مشيت','اراده','والقدر','اذن','الكتاب']
    assert list(ranges(sample))==[(0,5,4,2,0,'','2357')]
    assert list(ranges(['الاذن','والاجل','والكتاب']+['x']*96+['فالمشية','غايب']))==[(0,100,4,4,0,'','5671')]
    assert not list(ranges(sample[:4]+['x']*97+sample[-1:]))
    assert list(ranges('والاذن والاجل والكتاب والاراده فالقدر للمخاطب فالمونث مثني'.split()))[0][2:6]==(5,5,1,'مثنى مؤنث')
    assert len(list(ranges(sample+['x']*210+sample)))==2

def main(raw,out,tmp):
    tests()
    rows=[];details=[];tot=Counter()
    for pin,words,ptr in books(raw):
        if not words:continue
        tot[pin[:2]]+=1
        def label(i):return '.'.join(map(str,ptr[i]))
        for a,b,m,f,z,lab,ch in ranges(words):
            examine=int(f>=4 or z)
            rows.append(dict(work=pin,start=label(a),end=label(b-1),words=b-a,
                stages=m,definite=f,labels=lab,examine=examine,order=ch))
            details.append([pin,label(a),examine,lab,' '.join(words[a:b])])
    assert sum(tot.values())==12309
    write(out/'grammar-regions.csv',rows)
    stats=[]
    for p in ('BB','BH'):
        t=[r for r in rows if r['work'].startswith(p)]
        for name,test in [('four',lambda r:True),('definite',lambda r:r['definite']>=4),
                          ('label',lambda r:bool(r['labels'])),('either',lambda r:r['examine'])]:
            h=[r for r in t if test(r)]
            stats.append(dict(series=p,condition=name,screened=tot[p],works=len({r['work']for r in h}),regions=len(h)))
    write(out/'grammar-counts.csv',stats)
    (tmp/'grammar-look.json').write_text(json.dumps(details,ensure_ascii=False,indent=1))
    print(stats)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
