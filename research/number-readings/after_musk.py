"""Check a late six-word clause, keeping the earlier offset explicit."""
from itertools import accumulate, permutations
from pathlib import Path
import sys
from after import (HERE, FOCUS, inv, h, SEARCH, listnums, phrase, string, targets, competitor, shuffled, save, readzip)
from after_prefix import packets, LONG
from first_scan import inputs, at, find
START=415
UNIT=(1,1,8,4,1,90)
SIX=tuple(START+x for x in accumulate(UNIT))
assert SIX==(416,417,425,429,430,520)


def search(raw):
    site=readzip(HERE/"after/sites.csv.gz")[3423]
    assert site["source"]=="BB00651"
    full=SEARCH+listnums(site["steps"])[:18]
    assert full[-6:]==UNIT and tuple(accumulate(full))[-6:]==SIX
    counts=[];hits=[];lookups=[]
    for name,pattern in (("with_prefix",full),("late",UNIT),("from_zero",(416,)+UNIT[1:])):
        for method in ("letter","word"):
            counts.append(dict(test=name,method=method,hits=0,bb=0))
            lookups.append((counts[-1],bytes(251 if x==416 else x for x in pattern)))
    for pin,fam,ends,stops,data in inputs(raw):
        if fam==FOCUS:continue
        for m,v in data.items():
            s=bytes(251 if x==416 else x if 0<x<=240 else 0 for x in v)
            for r,query in lookups:
                if m!=r["method"]:continue
                for j in find(s,query):
                    r["hits"]+=1;r["bb"]+=pin.startswith("BB")
                    par,wi,ci=at(m,j,ends,stops)
                    a=j+len(query)
                    steps=[];p=[];last=520
                    while a<len(v)and v[a]>0 and last+v[a]<=5779:
                        steps.append(v[a]);last+=v[a];p.append(last);a+=1
                    hits.append(dict(site=len(hits)+1,test=r["test"],method=m,source=pin,family=fam,
                                     start=j+1,paragraph=par,word=wi,letter=ci,end=at(m,j+len(query)-1,ends,stops)[0],
                                     jump_count=len(p),steps=string(steps),positions=string(p),
                                     stop="end"if a==len(v)else "unknown"if v[a]<=0 else "past"))
    return counts,hits


def intact(raw,s):
    norm=tuple(inv.normalize(x) for x in s.split())
    results=[]
    with (raw/"forms.tsv").open()as handle:
        for row in handle:
            if not row.startswith(("BB","BH"))or "نفح"not in inv.normalize(row):continue
            t,n,*w=row.rstrip().split("\t")
            z=tuple(inv.normalize(x)for x in w)
            for i in range(len(z)-5):
                if z[i:i+6]==norm:results.append(dict(source=t,paragraph=n,word=i+1))
    return results


def main(raw,vol,out,private):
    counts,hits=search(raw)
    books=targets(raw,vol)
    found=intact(raw,phrase(books["lib"],SIX))
    print("Intact",len(found),counts)
    orders=[];judgments=[]
    def add(e,arm,src,p):
        judgments.append(dict(edition=e,arm=arm,source=src,length=len(p),positions=string(p)))
    for i,dx in enumerate(sorted(set(permutations(UNIT))),1):
        pos=tuple(START+x for x in accumulate(dx))
        fixed=tuple(t==1 for t in dx)==tuple(t==1 for t in UNIT)
        orders.append(dict(order=i,steps=string(dx),positions=string(pos),fixed=int(fixed),actual=int(dx==UNIT)))
        if fixed:add("lib","original"if dx==UNIT else "order",str(i),pos)
    for e in books:add(e,"zero","-",tuple(accumulate(UNIT)))
    for r in hits:
        if r["test"]=="with_prefix":continue
        dx=listnums(r["steps"]);p=listnums(r["positions"])
        if len(dx)<6:continue
        for e in books:
            for n in (6,12):
                if len(dx)<n:continue
                for arm,z in (("actual",p[:6]),("rival",tuple(i-97+520 for i in competitor(dx[:6]))),
                              ("mix",shuffled(p[:6],"late-letter/"+string(dx[:6])))):
                    add(e,arm,str(r["site"]),SIX+z+p[6:n])
    for n in (6,12,18):
        base=sorted(range(1,5779-n,n),key=lambda t:h(f"late-control-v1/{n}/{t}"))
        for i in range(10):
            p=tuple(range(base[i],base[i]+n))
            if i%2:p=shuffled(p,"third/"+str(n)+"/"+str(i))
            add("lib","shuffle"if i%2 else "plain","-",p)
    packets(judgments,books,("breeze","water"),out,private,LONG,2)
    save(out/"counts.csv",counts);save(out/"locations.csv",hits);save(out/"orders.csv",orders)
    save(out/"intact.csv",found,["source","paragraph","word"])


if __name__=="__main__":main(*map(Path,sys.argv[1:]))
