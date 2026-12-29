"""Denominators for a proposed thematic tie. python3 -B mail_echo.py RAW OUT PRIVATE"""
import sys,json
from pathlib import Path
from itertools import combinations
from functools import cache
from collections import Counter
from food import books,write
from hashlib import sha256

WORDS={'T':('لوح','الواح'),'S':('ارسل','ارسال'),'D':('علق',),'W':('مشيه','مشية','مشيت')}
NEAR=100
@cache
def labels(w):
    return ''.join(c for c,forms in WORDS.items()if any(v in w for v in forms))
SUB=[''.join(q)for n in range(2,5)for q in combinations(WORDS,n)]
def find(t):
    tagged=[(i,l)for i,w in enumerate(t)if(l:=labels(w))]
    # At step i, keep the combination for each subset that has the latest start.
    # A token can only be used once. Discard supersets of shorter valid intervals.
    last={};spans=[]
    for i,l in tagged:
        add={}
        for a in l:
            add[a]=(i,)
            for seq,p in last.items():
                if a in seq or i-p[0]>=NEAR:continue
                key=''.join(c for c in WORDS if c in seq or c==a)
                q=p+(i,)
                if q>add.get(key,()):add[key]=q
        for k,p in add.items():
            if p>last.get(k,()):
                if len(k)>1 and (k not in last or p[0]>last[k][0]):spans.append((k,p))
                last[k]=p
    return spans

def tests():
    assert ('TSDW',(0,1,2,3))in find('الواح ارسلنا معلق مشيت'.split())
    assert ('TSDW',(0,1,2,3))in find('المشية ارسل علق لوحارسل'.split())
    assert ('TSDW',(0,1,2,99))in find('ارسلنا لوحا تعلق'.split()+['ع']*96+['مشيه'])
    assert not any(k=='TSDW'for k,_ in find('ارسلنا لوحا تعلق'.split()+['ع']*97+['مشيه']))
    assert not any(k=='TSDW'for k,_ in find('الواحمشية علق ارسل'.split()))

def main(raw,out,tmp):
    tests()
    seen=Counter();nr=Counter();sites=[];look=[];best=[]
    for pin,t,ptr in books(raw,('BB','BH','AB')):
        if not t:continue
        z=pin[:2];seen[z]+=1
        def loc(i):return '.'.join(map(str,ptr[i]))
        spans=find(t)
        for c in SUB:
            q=[(p[-1]-p[0]+1,p)for label,p in spans if label==c]
            if not q:continue
            n,p=min(q);nr[z,c]+=1
            best.append(dict(series=z,query=c,work=pin,start=loc(p[0]),stop=loc(p[-1]),span=n,
                      matches=len(q),order='.'.join(labels(t[j])for j in p)))
        for c,p in spans:
            if len(c)<4:continue
            doc=' '.join(t[max(0,p[0]-30):p[-1]+31])
            key=sha256(doc.encode()).hexdigest()
            sites.append(dict(work=pin,positions=' '.join(loc(i)for i in p),
                order='.'.join(labels(t[j])for j in p),span=p[-1]-p[0]+1,excerpt_sha256=key))
            look.append([pin,loc(p[0]),doc])
    counts=[dict(series=k,query=c,works=nr[k,c],all_texts=seen[k]) for k in ('BB','BH','AB')for c in SUB]
    assert sum(seen.values())==23211
    write(out/'mail-dependence.csv',sites)
    write(out/'mail-dependence-best.csv',best)
    write(out/'mail-dependence-counts.csv',counts)
    (tmp/'mail-dependence.json').write_text(json.dumps(look,ensure_ascii=False,indent=1))
    print(seen,[(r['work'],r['span'])for r in sites])
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
