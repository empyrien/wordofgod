"""Replace the designated 24 words in separate local copies only.
Masks are fixed by numeric feasibility, never by the word content to be placed.
"""
from positions import *
from pathlib import Path
import sys

FIXED=METHODS[:4]


def main(root,out):
    codes,values=lex(root)
    rivals=[r for r in load(HERE/"opening/opening-ranks.csv") if r["slot"]=="all"]
    sources={};dest={};held=[]
    for b in corpus(root,values):
        if b.pin.startswith("AB"):
            if not b.split and len(b.v)>=24:
                start=int(h("plain-control-24/"+b.pin),16)%(len(b.v)-23)
                held.append((b.pin,b.lang,start,b.words[start:start+24]))
        elif b.pin==b.fam:
            (sources if b.pin.startswith("BB")else dest)[b.pin]=b
    paths={}
    pins=[]
    for m,rival in zip(FIXED,rivals):
        assert m==rival["method"]
        def choices():
            for k in sorted(sources):
                for t in sorted(dest):
                    if t==rival["destination"]:continue
                    p=[i for i,j in positions(m,sources[k].v,dest[t])]
                    if len(set(p))==24 and eligible(p):
                        yield k,t,p
        k,t,p=next(choices())
        pins.append(dict(method=m,source=k,destination=t,positions=" ".join(str(x+1)for x in p),
                         rival=rival["source"],rival_destination=rival["destination"],
                         rival_score=rival["opening_score"]))
        for other in sorted(sources):
            v=[j for j,n in positions(m,sources[other].v,dest[t])]
            if eligible(v):
                paths[m,other]=v
    out.mkdir()
    save(out/"anchors.csv",pins)
    with (out/"local.tsv").open("w") as f:
        print(len(held),file=f)
        for k,language,start,words in sorted(held):
            print(k,language,start+1,*words,file=f)
        for p in pins:
            m=p["method"]
            b=dest[p["destination"]]
            print(m,p["source"],b.pin,p["rival"],p["rival_destination"],p["rival_score"],file=f)
            print(len(b.words),*b.words,file=f)
            z=[(q,a)for (tag,q),a in paths.items()if tag==m]
            print(len(z),file=f)
            for q,a in z:print(q,*a,file=f)
    print("One independent copy per record in each test",len(held),"eligible competing routes",len(paths))


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
