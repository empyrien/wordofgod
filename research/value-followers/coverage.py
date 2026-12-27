"""Find eligible markers without evaluating the order of a single pair of followers.
python3 -B coverage.py RAW OUT PRIVATE
"""
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from functools import lru_cache
from itertools import pairwise
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'after-nineteen'))
from stream import alphabet, records

GROUPS=('BB-ar','BH-ar','BH-fa-0','BH-fa-1')

def digest(s):
    return sha256(s.encode()).hexdigest()

def save(path,rows):
    with path.open('w',newline='') as f:
        q=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        q.writeheader()
        q.writerows(rows)

def corpus(raw):
    assert sha256((raw/'records.tsv').read_bytes()).hexdigest()=='e1141bb374f0a9eb302bfa351c832d3c75b15e62f1cddd8c172ecc3289d5ffc0'
    assert sha256((raw/'forms-index.tsv').read_bytes()).hexdigest()=='d478db1865cf2487ab338ea490c4dc0f12c21919a032b38d723e7366c51e46bb'
    allowed=('BB','BH','AB')
    win={}
    authors=defaultdict(set)
    for pin,family,lang,b,w in records(raw,allowed):
        authors[family].add(pin[:2])
        win[family]=min(win.get(family,(1,'')),(-len(w),pin))
    allw=[];allb=[];info=[]
    n=0
    for pin,family,lang,b,w in records(raw,allowed):
        if len(authors[family])>1 or pin!=win[family][1] or lang not in ('ar','fa'):
            continue
        tag=pin[:2]+'-'+lang
        if tag=='BH-fa':
            tag+='-'+str(int(digest(family)[-1],16)%2)
        if tag=='BB-fa':
            continue
        if not len(w):continue
        assert b[-1]==len(w)
        allw.append(np.array(w,dtype=np.int32))
        allb.append(np.array(b,dtype=np.int32)+n)
        info.append((tag,pin,family,n,n+len(w)))
        n+=len(w)
    ends=np.concatenate(allb)
    assert np.all(np.diff(ends)>=0)
    # The inventory contains empty paragraphs. Repeated endpoints mark the same cut.
    return np.concatenate(allw),ends[np.r_[ends[0]>0,np.diff(ends)>0]],info

def mask(w,b):
    """Exact duplicate 4-grams. Avoid hashes by sorting on all four integer IDs."""
    n=len(w)
    assert b[-1]==n and min(b)>0 and np.all(np.diff(b)>0)
    valid=np.ones(n,dtype=bool)
    valid[b-1]=False
    starts=np.nonzero(valid[:-3]&valid[1:-2]&valid[2:-1])[0].astype(np.int32)
    if len(starts)==0:
        return valid,np.ones(n,bool)
    ix=starts[np.lexsort([w[starts+j] for j in (3,2,1,0)])]
    equal=np.ones(len(ix)-1,dtype=bool)
    for j in range(4):
        vals=w[ix+j]
        equal&=vals[:-1]==vals[1:]
    dup=ix[np.r_[False,equal]|np.r_[equal,False]]
    okay=np.ones(n,bool)
    for j in range(4):okay[dup+j]=False
    valid[:-1]&=okay[:-1]&okay[1:]
    return valid,okay

def sites(w,info,valid):
    # At least two distinct works with otherwise eligible sites of this spelling.
    z=np.zeros(len(w),dtype=bool)
    for group in GROUPS:
        docs=[(pin,s,t) for g,pin,f,s,t in info if g==group]
        seen=np.zeros(int(w.max())+1,np.int32)
        for _,s,t in docs:
            seen[np.unique(w[s:t][valid[s:t]])]+=1
        for _,s,t in docs:
            z[s:t]=valid[s:t]&(seen[w[s:t]]>=2)
    return z

def accept(forms):
    bags=list(map(sorted,forms))
    @lru_cache(500000)
    def eligible(a,b):
        if a==b or bags[a]==bags[b]:return False
        i=j=k=0
        x,y=bags[a],bags[b]
        while i<len(x) and j<len(y):
            if x[i]==y[j]:
                i+=1;j+=1;k+=1
                if k>=3:return False
            elif x[i]<y[j]:i+=1
            else:j+=1
        return True
    return eligible

def eligible_links(vals,forms,w,info,site):
    different=accept(forms)
    for g,pin,_,s,t in info:
        if g not in GROUPS:continue
        last=[-1]*362
        for i in range(s,t):
            a=int(w[i])
            n=vals[a]
            if not 1<=n<=361:continue
            j=last[n]
            last[n]=i  # every occurrence resets this value, even if ineligible
            if j<0 or i-j<10 or not (site[j] and site[i]):continue
            b=int(w[j])
            if different(b,a):
                yield g,pin,n,b,a,j-s,i-s

def coverage(vals,forms,w,info,site):
    pairs=defaultdict(Counter)
    ids=defaultdict(set)
    for g,pin,n,b,a,j,i in eligible_links(vals,forms,w,info,site):
        pairs[g,n][b,a]+=1
        ids[g,n].add(pin)
    for g in GROUPS:
        for n in range(1,362):
            c=pairs[g,n]
            count=Counter(k for p in c for k in p)
            distinct=len(c)
            works=len(ids[g,n])
            top=max(count.values(),default=0)
            yield dict(side=g,value=n,links=sum(c.values()),works=works,
                       forms=len(count),pairs=distinct,max_pairs_one_form=top,
                       eligible=int(distinct>=20 and works>=5 and 2*top<=distinct))

def tests():
    w=np.asarray([1,2,3,4,5,6,7,1,2,3,4,7,1,2],np.int32)
    a,z=mask(w,np.array([7,12,14]))
    assert list(np.flatnonzero(z))==[4,5,6,11,12,13]
    assert list(np.flatnonzero(a))==[4,5,12]
    diff=accept(['','كسر','سكر','كسران','كن'])
    assert not diff(1,2) and not diff(1,3) and diff(1,4)
    # Skipping one masked appearance would create an illegal link.
    w=np.array([1]+[0]*11+[2]+[0]*11+[3]+[0]*2)
    docs=[(GROUPS[0],'x','y',0,len(w))]
    site=w!=2
    v=[0,5,5,5]
    f=['','ه','اد','بااا']
    assert not list(eligible_links(v,f,w,docs,site))
    assert len(list(eligible_links(v,f,w,docs,np.ones(len(w),bool))))==2

def main(raw,out,tmp):
    tests()
    vals,forms=alphabet(raw)
    w,b,info=corpus(raw)
    valid,unique=mask(w,b)
    z=sites(w,info,valid)
    np.savez(tmp/'sites.npz',w=w,b=b,valid=valid,unique=unique,site=z)
    save(tmp/'works.csv',[dict(side=g,pin=h,family=k,start=a,end=b) for g,h,k,a,b in info])
    rows=list(coverage(vals,forms,w,info,z))
    summary=[]
    for group in GROUPS+('AB-ar','AB-fa'):
        sub=[(s,t)for g,_,_,s,t in info if g==group]
        summary.append(dict(side=group,works=len(sub),positions=sum(t-s for s,t in sub),
               outside_repeats=sum(int(unique[s:t].sum()) for s,t in sub),
               with_next=sum(int(valid[s:t].sum()) for s,t in sub),
               matched_site=sum(int(z[s:t].sum()) for s,t in sub)))
    save(out/'coverage.csv',rows)
    save(out/'sides.csv',summary)
    print(summary)
    for g,h in zip(GROUPS[::2],GROUPS[1::2]):
        a,b=[{r['value'] for r in rows if r['side']==k and r['eligible']} for k in (g,h)]
        print(g,h,len(a),len(b),len(a&b),sorted(a&b)[:22])
    print([(r['side'],r['value'],r['pairs']) for r in rows if r['value'] in (5,9,19,95,361)])

if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
