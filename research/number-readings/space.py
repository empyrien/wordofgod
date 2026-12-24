"""Separate the geometry of having room for another six from the content of the words."""
from collections import defaultdict,Counter
from pathlib import Path
from itertools import accumulate
from bisect import bisect_left
import sys
from paragraphs import get,readzip,save,savezip,HERE,listnums,apply,string,complete,h,N
from reverse import rawbook
from witness import variant,total

def required(v,start):
    steps=v[start:start+6]
    return sum(steps) if len(steps)==6 and min(steps)>0 else None

def courses(v,i,n):
    path,cut,why=apply(v,i,n,"sum")
    q=required(v,cut) if complete(why) else None
    return path,cut,why,q

def variants(src,sizes,folder,original):
    coverage=[];results=[]
    # Exclude related destinations, as in the primary test.
    openings=sorted((size,k,j+1,s[j+1])for k,s in sizes.items()for j,size in enumerate(s[:-1])if size>=N)
    room=[t[0]for t in openings]
    for pin,f,ends,w,v in rawbook(src):
        if pin!="BB00381":continue
        for kind,ws in variant(pin,ends,w):
            values=list(map(total,ws));sealed=set()
            z=[0,*accumulate(n or 100000 for n in values)]
            for i in range(len(values)-N+1):
                cost=z[i+N]-z[i]
                if cost>436:continue
                first=0;extended=0
                for n,k,j,later in openings[bisect_left(room,cost):]:
                    if k==f:continue
                    p,c,why,q=courses(values,i,n)
                    assert len(p)>=N
                    first+=1
                    if q is not None and q<=later:
                        nxt,unused,reason=apply(values,c,later,"sum")
                        assert len(nxt)>=6
                        sealed.add((i+1,k,j))
                        results.append(dict(kind=kind,start=i+1,target=k,paragraph=j,positions=string(p),
                                      stop=why,resume=c+1,next_positions=string(nxt),next_stop=reason))
                        extended+=1
                coverage.append(dict(kind=kind,start=i+1,cost=cost,eligible_with_next=first,extensions=extended))
            if kind=="inventory":assert sealed==original
    save(folder/"band-coverage.csv",coverage)
    save(folder/"band-results.csv",results)

def main(raw,out):
    out.mkdir()
    data=readzip(HERE/"paragraphs/sites.csv.gz")
    _,_,d=get(raw,data)
    location=defaultdict(list)
    for a in data:
        location[a["source"],int(a["start"])].append(a)
    assert len(location)==208
    sizes={k:tuple(y-x for x,y in zip((0,*b.ends),b.ends))for k,b in d.items()
           if k.startswith("BH") and b.fam==k and b.fam!="BH00001"}
    actual=defaultdict(list);sites=[];original=set()
    for (src,i),rows in sorted(location.items()):
        b=d[src];v=b.v
        openings=Counter();at=Counter();works=set()
        for n in range(sum(v[i-1:i-1+12]),437):
            p,c,why,q=courses(v,i-1,n)
            assert len(p)>=12
            if q is not None:openings[n,q]+=1
        for a in rows:
            k=a["target"];j=int(a["paragraph"])
            p,c,why,q=courses(v,i-1,int(a["size"]))
            assert p==listnums(a["positions"]) and why==a["stop"] and c+1==int(a["following_start"])
            if q is None or q>436:
                assert len(listnums(a["following"]))<6
                continue
            at["enough"]+=1
            if j==len(sizes[k]):continue
            at["nonfinal"]+=1
            actual[k].append((src,j,q))
            assert (q<=sizes[k][j])==(len(listnums(a["following"]))>=6)
            if q<=sizes[k][j]:
                at["both"]+=1;works.add(k)
                if src=="BB00381":original.add((i,k,j))
        good=[(n,q)for n,q in openings if q<=436]
        sites.append(dict(source=src,start=i,first_cost=sum(v[i-1:i-1+12]),
                       first_sites=len(rows),ideal_sizes=len(good),lowest_next=min((q for n,q in openings),default=""),
                       next_436=at["enough"],next_436_nonfinal=at["nonfinal"],
                       actual=at["both"],actual_destinations=len(works)))
    save(out/"space.csv",sites)
    def counts(idx):
        z=Counter()
        for k,events in actual.items():
            s=sizes[k]
            if idx<0:order=list(range(len(s)-1,0,-1))
            elif idx==0:order=list(range(1,len(s)))
            else:order=sorted(range(1,len(s)),key=lambda j:h(f"following-room-v1/{k}/{idx}/{j+1}"))
            for src,paragraph,need in events:
                if need<=s[order[paragraph-1]]:z[src]+=1
        return dict(trial=idx,hits=sum(z.values()),distinct=len(z),bb=z["BB00381"],bh=z["BH00132"])
    z=[counts(i)for i in range(-1,1000)]
    assert z[1]["hits"]==12 and z[1]["distinct"]==2
    save(out/"alternatives.csv",z)
    # Need all destinations in which a change could introduce new sites.
    from positions import lex,corpus
    sizes={b.pin:tuple(y-x for x,y in zip((0,*b.ends),b.ends))for b in corpus(raw,lex(raw)[1],
           lambda k:k.startswith("BH"))if b.fam==b.pin and b.fam!="BH00001"}
    assert sum(map(len,sizes.values()))==75541
    variants(raw,sizes,out,original)

if __name__=="__main__":main(*map(Path,sys.argv[1:]))
