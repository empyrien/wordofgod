"""Read each marked word once. Exploratory follow-up to landing twice inside a word."""
from bisect import bisect_left
from collections import Counter, defaultdict
from itertools import accumulate, chain, permutations
from pathlib import Path
import sys
from after import HERE, save, savezip, readzip, listnums, string, h, load, phrase, shuffled
from first_scan import inputs
from land_scan import catalogue
from land_read import near, samples
from first_cards import pack

LIMIT=30


def walk(book,n,values,limit=LIMIT):
    """Each group includes every step up to the next word's first mark."""
    pi,lib=book.b["letter"]
    pos=at=last=0
    p=[]
    q=[]
    steps=[]
    spans=[]
    group=[]
    stop="end"
    for x in values:
        if x<=0:
            stop="unknown"
            break
        pos+=x
        group.append(x)
        i,j=bisect_left(pi,pos),bisect_left(lib,pos)
        if i==len(pi) or j==len(lib):
            stop="past"
            break
        if book.v[0][i]!=book.v[1][j] or (i+1==at)!=(j+1==last):
            stop="edition"
            break
        steps.append(x)
        if i+1==at:continue
        at=i+1
        last=j+1
        p.append(at)
        q.append(last)
        spans.append(tuple(group))
        group=[]
        if len(p)>=n+limit:
            stop="limit"
            break
    return p,q,steps,spans,stop


def extend(raw,books,hits):
    grouped=defaultdict(list)
    for a in hits:
        if a["code"]!="known" and a["method"]=="letter":
            grouped[a["source"]].append(a)
    rows=[]
    sensitivity=[]
    for pin,_,_,_,data in inputs(raw):
        if pin not in grouped:continue
        vals=data["letter"]
        for a in grouped[pin]:
            b=books[a["code"]]
            k=int(a["start"])-1
            n=int(a["n"])
            p,q,steps,spans,stop=walk(b,n,vals[k:k+3001])
            v=listnums(a["pi"])
            assert tuple(p[:len(v)])==v
            rows.append(dict(code=a["code"],seed=a["seed"],site=a["site"],n=n,
                         old_extra=a["extra"],new_extra=len(p)-n,pi=string(p),lib=string(q),
                         steps=string(steps),marks_used=string(accumulate(map(len,spans))),stop=stop))
            if a["site"]=="2124":
                assert vals[k+8:k+11]==vals[k+11:k+14]==[600,6,4]
                for name,dx in (("as_written",vals[k:k+23]),("omit_second",vals[k:k+11]+vals[k+14:k+26])):
                    v,_,_,reason=b.read("letter",dx)
                    sensitivity.append(dict(spelling=name,steps=string(dx),positions=string(v),
                                            failure=reason,first17=phrase(b.w[0],v[:17])))
    assert len(rows)==1966 and len(sensitivity)==2
    return sorted(rows,key=lambda r:int(r["site"])),sensitivity


def segments(t):
    ends=(0,)+listnums(t["marks_used"])
    s=listnums(t["steps"])
    return tuple(s[a:b] for a,b in zip(ends,ends[1:]))


def comparison(book,t,m):
    """Reorder whole groups. Keep group boundaries, final address and adjacency count."""
    n=int(t["n"])
    p=listnums(t["pi"])
    bursts=segments(t)
    prior=bursts[:n]
    initial=book.b["letter"][0]
    # All four selected windows agree token by token.
    assert book.v[0]==book.v[1]
    addrs=[]
    for j in range(n,n+m,6):
        start=sum(map(sum,prior))
        required=near(p[j-1],p[j:j+6])
        candidates=[]
        for block in set(permutations(bursts[j:j+6])):
            x=start
            q=[p[j-1]]
            for one in block:
                x+=sum(one)
                w=bisect_left(initial,x)+1
                if (w<=q[-1] or len(one)>1 and bisect_left(initial,x-one[-1])+1!=q[-1]):
                    break
                q.append(w)
            else:
                if near(q[0],tuple(q[1:]))!=required:continue
                assert q[-1]==p[j+5]
                candidates.append((sum(a==b for a,b in zip(q[1:],p[j:j+6])),
                                   tuple(chain.from_iterable(block)),block))
        k,dx,block=min(candidates)
        if k==6:block=bursts[j:j+6]
        prior+=block
        addrs.append(len(candidates))
    fake=tuple(chain.from_iterable(prior))
    other,_,_,groups,_=walk(book,n,fake,m)
    assert tuple(groups)==prior and len(other)==n+m and other[-1]==p[n+m-1]
    return tuple(other),fake,addrs


def getsets(sites,pairs):
    # Select only versions not previously reviewed through twelve additional words.
    already={(r["seed"],r["positions"]) for r in pairs if r["more"]=="12" and r["method"]=="letter" and r["code"]!="known"}
    good=[r for r in pairs if r["actual"]=="YY" and r["method"]=="letter" and r["code"]!="known"]
    assert len(good)==4
    buckets=defaultdict(dict)
    full={}
    groups=[]
    for a in sites:
        n=int(a["n"])
        p=listnums(a["pi"])
        if len(p)<n+12:continue
        key=(a["seed"],string(p[:n+12]))
        full.setdefault(key,a)
        if key in already:continue
        code=a["code"]
        step=string(p[n:n+12])
        rank=h("land-marks1/"+a["seed"]+"/"+step)
        buckets[code].setdefault(rank,a)
    assert len(already)==158 and already.issubset(full)
    for code,group in sorted(buckets.items()):
        for i,(rank,a) in enumerate(sorted(group.items()),1):
            groups.append((a,12,"additional",0,rank,i<=24))
    for r in good:
        v=listnums(r["positions"])
        n0=len(v)
        found=[a for a in sites if a["seed"]==r["seed"] and listnums(a["pi"])[:n0]==v
               and int(a["old_extra"])>=int(r["more"])]
        assert found
        for m in (int(r["more"])+6,int(r["more"])+12):
            ok=[a for a in found if int(a["new_extra"])>=m]
            groups.append(((ok or found)[0],m,"follow",r["path"],"",bool(ok)))
    return groups,full


def emit(case,book,t,m,id,category):
    n=int(t["n"])
    p=listnums(t["pi"])[:n+m]
    v=listnums(t["steps"])[:listnums(t["marks_used"])[n+m-1]]
    q,r,counts=comparison(book,t,m)
    mix=p[:n]+shuffled(p[n:],f"touched/{id}")
    assert tuple(accumulate(v))[-1]==sum(r)
    for a,u,d in (("actual",p,v),("rival",q,r),("mix",mix,())):
        case.append(dict(code=t["code"],path=id,seed=t["seed"],n=n,method=category,
                         more=m,arm=a,positions=string(u),site=t["site"],steps=string(d),
                         unchanged=int(q==p),permutations=string(counts)))


def controls(data,books,tag):
    frequency=Counter((r["code"],r["n"],r["more"]) for r in data if r["arm"]=="actual")
    for (code,n,m),num in sorted(frequency.items()):
        for r in samples(books[code],code,n,m,max(1,(num+7)//8),tag):
            data.append(dict(**r,site="",steps="",unchanged="",permutations=""))


def make(raw,volume,out,private):
    books=catalogue(raw,volume)
    hits=readzip(HERE/"land-lookup/sites.csv.gz")
    sites,sensitivity=extend(raw,books,hits)
    pairs=load(HERE/"land-review/paired.csv")+load(HERE/"land-left-review/paired.csv")
    groups,all12=getsets(sites,pairs)
    todo=[]
    table=[]
    for i,(t,m,kind,prev,rank,take) in enumerate(groups,1):
        table.append(dict(path=i,site=t["site"],code=t["code"],seed=t["seed"],more=m,
                          kind=kind,previous=prev,rank=rank,review=int(take)))
        if take:emit(todo,books[t["code"]],t,m,i,kind)
    controls(todo,books,"marked-words")
    pack(raw,todo,2,("ivy","lilac","onyx","thistle"),out,private,"marked-words1",True,
         {k:b.w[0] for k,b in books.items()})
    savezip(out/"sites.csv.gz",sites)
    save(out/"selection.csv",table)
    save(out/"spelling.csv",sensitivity)
    counts=[]
    for scope in ("all","ar1","ar2","fa1","fa2"):
        z=[t for t in sites if scope=="all" or t["code"]==scope]
        for m in (6,12,18,24,30):
            ok=[t for t in z if t["new_extra"]>=m]
            counts.append(dict(scope=scope,extra=m,original=len(z),reached=len(ok),
                           distinct=len({(t["seed"],listnums(t["pi"])[:t["n"]+m]) for t in ok}),
                           prior=sum(int(t["old_extra"])>=m for t in z) if m<=18 else ""))
    save(out/"counts.csv",counts)
    assert counts[1]["distinct"]==len(all12)


if __name__=="__main__":
    make(*map(Path,sys.argv[1:]))
