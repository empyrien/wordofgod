"""Rank the held-back next twelve. No target words or judgments are printed."""
from pathlib import Path
from random import Random
from statistics import mean,median
from fractions import Fraction
from functools import lru_cache
from collections import Counter
import sys
from positions import (h, load, save, corpus, lex, names, score, HERE,
                        eligible, positions, edges, train, METHODS,SLOTS)

TYPES=("words","instructions")
B=4095


def alternatives(row,txt,seq,kind):
    path=[int(j)-1 for j in row["positions"].split()]
    used=list(map(int,row["consumed"].split()))
    assert eligible(path)
    start=used[11]
    rule=row["method"]
    if rule=="choice":
        seq=list(zip(seq[::2],seq[1::2]))
    a=path[:12]
    true=list(positions(rule,iter(seq),txt))
    assert [i for i,n in true]==path and [n for i,n in true]==used
    assert row["order"]=="0"
    if kind=="words":
        pool=path[12:]
    elif rule=="parallel":
        pool=seq[start:len(txt.v)]
    else:
        pool=seq[start:start+12]
    rng=Random(int(h("tail-v1/"+rule+"/"+row["slot"]+"/"+kind),16))
    for i in range(B):
        v=list(pool)
        rng.shuffle(v)
        if kind=="words":
            b=v
        else:
            b=[j for j,k in positions(rule,iter(v),txt,12,start,a[-1])]
            if not eligible(a+b):
                continue
        yield tuple(txt.words[j] for j in (a[-1],*b))


def priority(z):
    if z["tails_ok"]=="yes":
        return 0,Fraction(z["maximum_rank"]),-z["score"],SLOTS.index(z["slot"])
    return 1,0,-z["score"],SLOTS.index(z["slot"])


def run(root,out):
    rows=[c for c in load(HERE/"opening/choices.csv") if c["order"]=="0"]
    codes,values=lex(root)
    pins={r[k] for r in rows for k in ("source","destination")}
    docs={b.pin:b for b in corpus(root,values,pins.__contains__)}
    V={p:d.v for p,d in docs.items()}
    V["names"]=names(root)
    pairs=set()
    controls={}
    originals={}
    for i,r in enumerate(rows):
        dest=docs[r["destination"]]
        src=V[r["source"]]
        originals[i]=tuple(dest.words[int(j)-1] for j in r["positions"].split()[11:])
        pairs.update(edges(originals[i]))
        for kind in TYPES:
            controls[i,kind]=list(alternatives(r,dest,src,kind))
            for stream in controls[i,kind]:
                pairs.update(edges(stream))
    print("continuations",len(rows),"different joins",len(pairs),flush=True)
    link=lru_cache(None)(train(root,codes,values,pairs))
    saved=[]
    for i,r in enumerate(rows):
        x={k:r[k]for k in ("method","slot","source","destination")}
        actual=score(originals[i],link)
        x["score"]=actual
        worse=[]
        for kind in TYPES:
            v=[score(seq,link)for seq in controls[i,kind]]
            tied=sum(y==actual for y in v)
            better=sum(y>=actual for y in v)
            rank=Fraction(1+better,1+len(v))
            x[kind+"_usable"]=len(v)
            x[kind+"_mean"]=round(mean(v),2) if v else ""
            x[kind+"_ge"]=better
            x[kind+"_tie"]=tied
            x[kind+"_rank"]=str(rank)
            worse.append(rank)
        ok=x["instructions_usable"]>=999
        x["tails_ok"]="yes"if ok else "no"
        x["maximum_rank"]=str(max(worse))if ok else ""
        x["both_below_cutoff"]=int(ok and max(worse)<Fraction(1,640))
        saved.append(x)
    win={m:min((s for s in saved if s["method"]==m),key=priority)["slot"]for m in METHODS}
    for r in saved:
        r["inspect"]=int(win[r["method"]]==r["slot"])
    save(out/"tails.csv",saved)
    print(Counter((r["tails_ok"],r["both_below_cutoff"])for r in saved))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
