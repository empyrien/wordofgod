"""Find all fifteen post-hoc starts and follow them without further choices.

python3 -B continue_mass.py /path/to/raw NEW_OUTPUT
"""
from pathlib import Path
from itertools import accumulate
from bisect import bisect_left
from random import Random
from fractions import Fraction
from statistics import median
from collections import Counter
from functools import lru_cache
from mass import walk,scales,aq_text,WAYS
from reverse import (rawbook,picks,PAIRFILE,load,save,string,listnums,HERE,h,coord)
from positions import lex,corpus,score,edges,train
import sys


def bank(root):
    codes,values=lex(root)
    b,=list(corpus(root,values,lambda p:p=="BH00001"))
    assert b.ends[3]-b.ends[2]==52
    mass=b.v[b.ends[2]:]
    ids=b.words[b.ends[2]:]
    assert min(mass)>0
    return mass,ids,codes,values


def after(cost,prev,nums):
    """End coordinates in a sequence of positive costs. cost includes a leading zero."""
    for x in nums:
        if x<=0 or cost[prev]+x>cost[-1]:return
        prev=bisect_left(cost,cost[prev]+x)
        yield prev


def identify(root,weights):
    masks=dict(picks(load(PAIRFILE)))
    frozen={r["label"]:int(r["prefixes"])for r in load(HERE/"mass-results/mass-counts.csv")
            if r["spelling"]=="inventory" and r["method"]=="fresh"and int(r["prefixes"])}
    cost=[0,*accumulate(weights)]
    tests={}
    for name in frozen:
        z=masks[name]
        # Directly solve for the interval of whole-word values that must land at q.
        bounds=[(cost[q-1]-cost[p],cost[q]-cost[p])for p,q in zip((0,*z),z)]
        tests[name]=bounds
    entries=[]
    for k,f,ends,w,v in rawbook(root):
        for label,bounds in tests.items():
            p=masks[label]
            a,b=bounds[0]
            for i in range(len(v)-len(p)+1):
                if not a<v[i]<=b: continue
                if not all(lo<v[i+j]<=hi for j,(lo,hi) in enumerate(bounds)):continue
                section,j,why=walk(v,i,weights[:52],"fresh")
                full=tuple(after(cost,0,v[i:i+len(p)+38]))
                assert section[:len(p)]==full[:len(p)]==p
                para,offset,_=coord(w,ends,i,False)
                base=i+len(p)
                entries.append(dict(label=label,source=k,family=f,start=i+1,
                    paragraph=para,word=offset,following=base+1,
                    given=string(p),given_values=string(v[i:base]),s3=string(section),
                    s3_stop=why,s3_new=len(section)-len(p),
                    more=len(full)-len(p),positions=string(full[len(p):]),
                    values=string(v[base:i+len(full)])))
    assert Counter(r["label"]for r in entries)==frozen
    return sorted(entries,key=lambda x:(x["label"],x["source"],x["start"]))


def draw(row,kind,cost):
    rng=Random(int(h("extra-19-v1/{label}/{source}/{start}/".format(**row)+kind),16))
    prior=listnums(row["given"])[-1]
    base=listnums(row["positions"]if kind=="words"else row["values"])[:19]
    assert len(base)==19
    for _ in range(4095):
        a=list(base)
        rng.shuffle(a)
        q=tuple(a) if kind=="words" else tuple(after(cost,prior,a))
        if len(q)==19:yield q


def evaluate(root,out):
    mass,words,codes,values=bank(root)
    cost=[0,*accumulate(mass)]
    rows=identify(root,mass)
    out.mkdir()
    save(out/"prefixes.csv",rows)
    print("complete panels",Counter((r["label"][-1],r["more"]>=19)for r in rows),flush=True)
    observed={};variants={}
    need=set()
    for i,r in enumerate(rows):
        if r["more"]<19:continue
        prev=listnums(r["given"])[-1]
        def ids(pos):
            return (words[prev-1],*(words[j-1]for j in pos))
        observed[i]=ids(listnums(r["positions"])[:19])
        need.update(edges(observed[i]))
        if r["label"].endswith("e"):
            for kind in ("words","instructions"):
                variants[i,kind]=[ids(p)for p in draw(r,kind,cost)]
                for option in variants[i,kind]:need.update(edges(option))
    link=lru_cache(None)(train(root,codes,values,need))
    tests=[]
    for i,r in enumerate(rows):
        if i not in observed:continue
        z={k:r[k]for k in ("label","source","start","following","family")}
        actual=score(observed[i],link)
        z["score"]=actual
        if r["label"].endswith("e"):
            worse=[]
            for kind in ("words","instructions"):
                scores=[score(seq,link)for seq in variants[i,kind]]
                above=sum(q>=actual for q in scores)
                z[kind+"_total"]=len(scores)
                z[kind+"_at_least"]=above
                worse.append(Fraction(1+above,1+len(scores)))
            z["max_rank"]=str(max(worse))
            z["low"]=int(max(worse)<Fraction(1,300))
        tests.append(z)
    save(out/"scores.csv",tests,["label","source","start","following","family","score",
         "words_total","words_at_least","instructions_total","instructions_at_least","max_rank","low"])
    for arm in ("e","c"):
        chosen=[r["score"]for r in tests if r["label"].endswith(arm)]
        if chosen:print(arm,len(chosen),min(chosen),median(chosen),max(chosen))


if __name__=="__main__":evaluate(*map(Path,sys.argv[1:]))
