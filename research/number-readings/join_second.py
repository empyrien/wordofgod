"""Revisit all earlier clear prefixes, preserving both orders and prior judgments."""
from pathlib import Path
from itertools import accumulate, permutations
import sys
from after import HERE, load, readzip, string, listnums, save, h, shuffled
from first_cards import pack, destinations
from first_continue import extras
from after_review import responses
from first_grade import graded

READERS=("north","south")


def pairs():
    g=readzip(HERE/"first-agreement/items.csv.gz")
    keys={x["path"]for x in g if x["more"]=="12" and x["earlier"]=="YY"}
    assert len(keys)==141
    return [dict(code=r["code"],seed=r["seed"],n=r["n"],more=12,path=r["path"],
                method="pair",arm=r["arm"],positions=r["positions"])for r in g if r["path"]in keys]


def orders(dx,start):
    for t in sorted(set(permutations(k for k in dx if k!=1))):
        alt=iter(t)
        yield tuple(accumulate((1 if d==1 else next(alt)for d in dx),initial=start))[1:]


def study():
    sites=readzip(HERE/"first-lookup/locations.csv.gz")
    q=load(HERE/"first-sample/frozen.csv")
    a=next(x for x in sites if x["id"]=="3"and x["arm"]=="actual"and x["source"]=="BH00236"and x["site"]=="125")
    b=listnums(q[2]["actual"])
    p=listnums(a["positions"]);dx=listnums(a["steps"])
    assert b==(40,49,50,52)and p[:6]==(152,212,612,614,615,616)
    base=dict(code="ar1",seed=3,n=4)
    for k in (0,6):
        for i,m in enumerate(orders(dx[k:k+6],(b+p)[3+k]),1):
            yield dict(**base,more=k+6,path=i,method=f"order{k}",arm="target"if m==p[k:k+6]else "order",
                       positions=string(b+p[:k]+m))
    for t in sites:
        if t["id"]!="3"or t["arm"]!="actual"or listnums(t["steps"])[:5]!=dx[:5]:continue
        u=listnums(t["positions"])
        for n in (6,12,18,24):
            if len(u)<n:continue
            yield dict(**base,more=n,path=t["site"],method="same9",arm="target",positions=string(b+u[:n]))
    v=next(x for x in readzip(HERE/"first-lookup/paths.csv.gz")if x["path"]=="2325")
    t=sites[int(v["sites"])-1]
    for n in (6,12,18):
        yield dict(code="fa2",seed=51,n=4,more=n,path=t["site"],method="persian",arm="target",
                   positions=string(listnums(q[50]["actual"])+listnums(t["positions"])[:n]))


def make(raw,out,private):
    w=destinations(raw)
    rows=pairs()+list(study())
    extras(rows,w,3,"inspect-joined-controls-v1")
    pack(raw,rows,2,READERS,out,private,"inspect-joined-v1",True,books=w)


if __name__=="__main__":make(*map(Path,sys.argv[1:]))
