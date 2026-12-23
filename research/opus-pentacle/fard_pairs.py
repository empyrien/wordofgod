"""Exact panel of all ordered same-line pairs, share opportunities and controls.

Reproduce input series from fard.py. With no arguments, run the toy assertions.
The permutations depend on figure labels only. No information about a subject,
a manuscript correction or an external sample enters primary inference.
"""
from collections import defaultdict,Counter
from itertools import permutations,product
from pathlib import Path
from random import Random
import argparse
import csv
import json

from fard import ARTICLE,FIG,LINE,OLD,NEW,GRID,tables,save

SEED=5101080
DRAWS=99999
LABELS=("old","new","total","reduction")
TARGETS=(OLD,NEW,(2520,),(90,))
STEPS=tuple(q for q in product((-1,0,1),repeat=2) if q!=(0,0))


def csvrows(root,f):
    with (root/f).open() as fh:
        yield from csv.DictReader(fh)


def arrangements(grid,amounts,kind):
    size=len(amounts)
    for f,l in GRID:
        for x,y in STEPS:
            path=[(f+k*x,l+k*y) for k in range(size)]
            if all(p in grid for p in path):
                actual=tuple(grid[p][kind] for p in path)
                score=sum(v==t for v,t in zip(actual,amounts))
                yield (score,tuple(path),actual)


def indicators(grid,base):
    for (f,l),(w,v,s) in sorted(grid.items()):
        for label,amounts in zip(LABELS,TARGETS):
            for rank,target in enumerate(amounts,1):
                if v==target or s==target:
                    yield [f,l,w,v,s,base[l-1]*f,label,rank,target,int(v==target),int(s==target)]


def options(gs,base,out):
    marked=[]
    matches=[]
    high=[]
    for release,grid in gs.items():
        for f,l in GRID:
            w,v,s=grid.get((f,l),("","",""))
            b=base[l-1]*f
            marked.append([release,f,l,w,v,s,b,int(v==s) if w else "",
                           int(v==b) if w else "",int(s==b) if w else ""])
        matches.extend([[release,*row] for row in indicators(grid,base)])
        for label,amounts in zip(LABELS,TARGETS):
            if len(amounts)==1:
                continue
            for kind in (1,2):
                rows=list(arrangements(grid,amounts,kind))
                best=max(i for i,p,q in rows)
                for score,path,actual in rows:
                    if score==best:
                        high.append([release,label,"number" if kind==1 else "word",len(rows),
                                     best," ".join(str(f)+"."+str(l) for f,l in path),
                                     " ".join(map(str,actual))])
    save(out,"fard-cells.csv","release figure line name number value product same number_product "
         "value_product",marked)
    save(out,"fard-amounts.csv","release figure line word number value product scheme rank "
         "target number_match word_match",matches)
    save(out,"fard-best.csv","release scheme type opportunities best path actual",high)


def record_sets(root):
    raw=defaultdict(set)
    anyword=defaultdict(set)
    for r in csvrows(root,"fard-numbered.csv"):
        if r["pin"].startswith("BH"):
            raw[r["policy"],r["name"]].add((r["pin"],r["family"]))
    for r in csvrows(root,"fard-present.csv"):
        anyword[r["policy"],r["name"]].add((r["pin"],r["family"]))
    tagged={r["pin"] for r in csvrows(root,"fard-signals.csv") if r["pin"].startswith("BH")}
    known={"BH00001","BH01964"}
    local={k:{v for v in vs if v[0] in tagged} for k,vs in anyword.items()}
    verified={k:{v for v in vs if v[0] in known} for k,vs in anyword.items()}
    return {"number":raw, "same_docs":verified,"topic_anywhere":local,"anywhere":anyword}


def separate(a,b):
    return bool(a and b and (len(a)>1 or len(b)>1 or a!=b))


def eligible(grid,db,policy):
    for line in LINE:
        for a,b in permutations(FIG,2):
            if (a,line) in grid and (b,line) in grid:
                w,x,m=grid[a,line]
                q,y,n=grid[b,line]
                a1,a2=db.get((policy,w),set()),db.get((policy,q),set())
                paired=separate(a1,a2)
                grouped=separate({f for k,f in a1},{f for k,f in a2})
                yield (a,b,line,w,q,x,y,m,n,len(a1),len(a2),
                       int(bool(a1 and a2)),int(paired),int(grouped))


def panel(sets,gs,out):
    """Every ordered pair counts as one opportunity per line with both entries."""
    tags=set()
    coded=defaultdict(set)
    size=[]
    detail=[]
    echoes=[]
    for release,grid in gs.items():
        for panelname,db in sets.items():
            for policy in ARTICLE:
                spans=defaultdict(Counter)
                for r in eligible(grid,db,policy):
                    a,b,l,w,q,x,y,m,n,n1,n2,both,pair,group=r
                    doubled=b==2*a
                    numeric=n==2*m and y==2*x and x==m and y==n
                    prefix=release,panelname,policy
                    for bucket,rule in (("all",True),("double",doubled),("5_to_10",(a,b)==(5,10))):
                        if rule:
                            c=spans[bucket]
                            c["available"]+=1
                            c["both"]+=both
                            c["separate"]+=pair
                            c["families"]+=group
                            c["numeric"]+=int(numeric and pair)
                            c["literal"]+=int(pair and w=="مقت" and q=="فرض")
                    if (a,b)==(5,10):
                        echoes.append([*prefix,*r])
                    if both and (panelname=="number" or doubled):
                        detail.append([*prefix,*r])
                    if panelname=="number" and pair:
                        code=(a,b)
                        coded[release+"_"+policy].add(code)
                        coded["combined"].add(code)
                        if numeric:
                            coded["matching_numbers"].add(code)
                        if numeric and (x,y)==(540,1080):
                            coded["amounts"].add(code)
                        if group:
                            coded["distinct_families"].add(code)
                        if (w,q)==("مقت","فرض"):
                            coded["named"].add(code)
                        tags.add((a,b,l,w,q))
                for bucket,c in spans.items():
                    size.append([*prefix,bucket,c["available"],c["both"],c["separate"],
                                 c["families"],c["numeric"],c["literal"]])
                if panelname=="number":
                    coded[release+"_"+policy]
    for k in ("combined","matching_numbers","amounts","distinct_families","named"):
        coded[k]
    cols=("release panel policy first second line a b printed_a printed_b value_a value_b "
          "works_a works_b present distinct_works distinct_families")
    save(out,"fard-compare.csv",cols,detail)
    save(out,"fard-5to10.csv",cols,echoes)
    save(out,"fard-pair-counts.csv","release panel policy range available both distinct_works "
         "distinct_families matching_numbers named",size)
    save(out,"fard-positions.csv","first second line a b",sorted(tags))
    return coded


def sim(edges,draws=DRAWS):
    freq={k:Counter() for k in edges}
    rng=Random(SEED)
    def label(sample):
        return {(sample[j-1],sample[j*2-1]) for j in range(1,10)}
    prior=label(list(FIG))
    for _ in range(draws):
        possible=label(rng.sample(FIG,len(FIG)))
        for k,pairs in edges.items():
            freq[k][len(possible & pairs)]+=1
    summary={"seed":SEED,"shuffles":draws,"specified_pair":9/(19*18),"results":{}}
    for k,pairs in edges.items():
        count=len(pairs & prior)
        hits=draws-freq[k][0]
        ge=sum(b for a,b in freq[k].items() if a>=count)
        summary["results"][k]=dict(pairs=sorted(pairs),observed=count,
                observed_pairs=sorted(pairs & prior),histogram=dict(sorted(freq[k].items())),
                any_count=hits,any_rate=(hits+1)/(draws+1) if pairs else 0,
                at_least_observed=ge,at_least_rate=(ge+1)/(draws+1))
    return summary


def check():
    assert separate({"a","b"},{"b"})
    assert not separate({"a"},{"a"})
    assert not separate(set(),{"a","b"})
    demo={(5,11):("a",540,540),(10,11):("b",1080,1080)}
    hits=list(eligible(demo,{("bare","a"):{("BH001","f")},("bare","b"):{("BH002","f")}},"bare"))
    assert len(hits)==2 and hits[0][-3:]==(1,1,0)
    probe={(5,i):("c",t,t)for i,t in zip(range(11,4,-1),OLD)}
    assert [p for v,p,n in arrangements(probe,OLD,1) if v==7]==[tuple(probe)]
    assert not [p for v,p,n in arrangements(probe,NEW,2) if v==7]
    x=sim({"one":{(5,10)},"rev":{(10,5)},"both":{(5,10),(10,5)}},1000)["results"]
    assert x["both"]["any_count"]==x["one"]["any_count"]+x["rev"]["any_count"]
    assert x["one"]["observed"]==1 and x["rev"]["observed"]==0


def run(root,out):
    raw,base=tables(root/"plates/japa16.html")
    options(raw,base,out)
    edges=panel(record_sets(out),raw,out)
    res=sim(edges)
    (out/"fard-permute.json").write_text(json.dumps(res,ensure_ascii=False,indent=2)+"\n")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path,nargs="?")
    parser.add_argument("out",type=Path,nargs="?")
    args=parser.parse_args()
    check()
    if args.root:
        if not args.out:
            parser.error("Please supply the results directory.")
        run(args.root,args.out)
