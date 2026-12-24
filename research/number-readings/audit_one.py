"""Every source span one instruction short, one long or different at one site.

This does not supply a replacement spelling. Numbers greater than the budget
are distinct from all wanted values. A zero is unavailable and breaks a window.
"""
from itertools import product
from pathlib import Path
from collections import Counter, defaultdict
import sys

from reverse import DIRECT, PAIRFILE, coord, compile_streams, rawbook, picks, load, save, string, wanted, small

TYPES={-1:"short",0:"different",1:"extra"}


def sites(p,q):
    """All 0-based locations for the difference between desired p and observed q."""
    if len(p)==len(q):
        mismatches=[i for i,(x,y)in enumerate(zip(p,q)) if x!=y]
        return mismatches if len(mismatches)==1 else []
    a,b=(p,q)if len(p)>len(q) else (q,p)
    assert len(a)==len(b)+1
    # The one longer sequence can have several equivalent cuts in a run.
    lo=len(b)
    while lo>0 and a[lo]==b[lo-1]:lo-=1
    hi=0
    while hi<len(b)and a[hi]==b[hi]:hi+=1
    return list(range(lo,hi+1))


def scan(s,p):
    """One half must still be exact. If the first half changed, test the right offset."""
    k=len(p)//2
    assert k>=1
    a,b=p[:k],p[k:]
    left=set()
    right=set()
    for target,half in ((left,a),(right,b)):
        i=s.find(half)
        while i>=0:
            target.add(i)
            i=s.find(half,i+1)
    for d in TYPES:
        m=len(p)+d
        possible=left.union(i-k-d for i in right)
        for i in sorted(possible):
            if i<0 or i+m>len(s):continue
            q=s[i:i+m]
            if 0 in q:continue
            at=sites(p,q)
            if at:yield i,d,at


def test():
    tests=0
    def remove(p,i):return p[:i]+p[i+1:]
    for k in range(2,6):
        for pattern in product((1,2),repeat=k):
            p=bytes(pattern)
            for sample in product((0,1,2),repeat=6):
                s=bytes(sample)
                expect=[]
                for d in TYPES:
                    length=k+d
                    for i in range(7-length):
                        q=s[i:i+length]
                        if 0 in q:continue
                        if d==-1:
                            at=[j for j in range(k)if remove(p,j)==q]
                        elif d==1:
                            at=[j for j in range(k+1)if remove(q,j)==p]
                        else:
                            at=[j for j in range(k)if q[j]!=p[j]and remove(q,j)==remove(p,j)]
                        if at:expect.append((i,d,at))
                assert list(scan(s,p))==expect,(p,s,expect)
                tests+=1
    print(tests,"toy comparisons",flush=True)


def main(root,out):
    test()
    rows=[]
    keys=defaultdict(lambda:defaultdict(list))
    for lab,p in picks(load(PAIRFILE)):
        for m in DIRECT:keys[m][wanted(p,m)].append(lab)
    for k,f,ends,w,v in rawbook(root):
        for m,nums,s in compile_streams(w,v,DIRECT):
            for pat,labels in keys[m].items():
                for i,d,at in scan(s,pat):
                    a,b,c=coord(w,ends,i,m=="letter")
                    obs=nums[i:i+len(pat)+d]
                    if m=="sum19":obs=[small(x) for x in obs]
                    assert all(x>0 for x in obs) and sites(pat,obs)==at
                    for lab in labels:
                        rows.append(dict(method=m,label=lab,kind=TYPES[d],source=k,family=f,
                            start=i+1,paragraph=a,word=b,letter=c,sites=string(t+1 for t in at),
                            desired=string(pat),observed=string(obs)))
    order=sorted(rows,key=lambda r:(r["method"],r["label"],r["source"],r["start"],r["kind"]))
    save(out/"one.csv",order,"method label kind source family start paragraph word letter sites desired observed".split())
    counts=Counter((r["method"],r["label"][-1],r["kind"]) for r in rows)
    save(out/"one-counts.csv",[dict(method=m,arm=arm,kind=kind,spans=counts[m,arm,kind])
            for m in DIRECT for arm in ("e","c")for kind in TYPES.values()])
    print("Occurrences",dict(counts))


if __name__=="__main__":
    if len(sys.argv)>1:main(*map(Path,sys.argv[1:]))
    else:test()
