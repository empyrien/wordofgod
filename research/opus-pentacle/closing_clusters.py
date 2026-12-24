"""Registered external clusters and independent family prevalence.
python3 -B closing_clusters.py WORK_DIRECTORY NEW_OUTPUT
"""
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import combinations
import sys
from closing_names import read,labels,serial,order,inclusion,put
from twenty_find import stream,blocks,writed

KNOWN={inclusion.GROUPS[p]["main"] for p in ("BB00005","BB00016","BB00116")}


def fixed():
    base=next(r for r in read("closing-names/order.csv")if r["source"]=="PI"and
              r["group"]=="restricted"and r["column"]=="closing_1")
    w={k["item"]:k["head"]for k in labels("PI")}
    a=[int(i)for i in base["positions"].split()]
    b=[int(i)for i in base["book"].split()]
    assert len(a)==len(b)==len(set(b))==24
    assert all(w[i].startswith("ال")for i in a) and len({w[i]for i in a})==24
    return {w[i]:(i,j)for i,j in zip(a,b)}


def split_run(matches):
    run=[]
    for u in matches:
        if run and u[0]-run[-1][0]>16:
            yield run
            run=[]
        run.append(u)
    if run:yield run


def eligible(vocab,w,loc):
    yield from split_run((j,vocab[q],loc[j])for j,q in enumerate(w)if q in vocab)


def tally(terms,common):
    for i in range(2):
        r=order([u[i]for u in terms])
        aligned=sum(t[i]<z[i] and t[1-i]>z[1-i] for t,z in combinations(terms,2))
        yield dict(**common,reference=("prayer","index")[i],preference=aligned,
                   same=r["good"],pairs=r["pairs"],adjacent=r["consecutive"],
                   tail=r["tail"],denominator=r["permutations"],p=r["p"],holm="")


def holm(rows):
    levels=sorted((F(k["tail"],k["denominator"]),i)for i,k in enumerate(rows)if k["panel"]in ("BB","BH"))
    largest=F(0)
    for pos,(p,i) in enumerate(levels):
        largest=max(largest,min(F(1),(len(levels)-pos)*p))
        rows[i]["holm"]=round(float(largest),10)


def main(base,d):
    d.mkdir()
    spec=fixed()
    vocab={p+w:w for w in spec for p in ("","و","ف")}
    freq=defaultdict(set)
    totals=defaultdict(Counter)
    trials=[]
    short=Counter()
    for panel,pin,family,paras in stream(base):
        g=panel if family not in KNOWN else "known"
        a=totals[g]
        a["records"]+=1
        for w,loc in blocks(paras):
            a.update(dict(blocks=1,words=len(w)))
            for run in eligible(vocab,w,loc):
                seen={}
                for _,term,z in run:
                    if g in ("BB","BH"):freq[g,term].add(family)
                    if term not in seen:seen[term]=z
                n=len(seen)
                short[g,n]+=1
                a["starts"]+=len(run)
                a["max"]=max(a["max"],n)
                if n<8:continue
                a["tested"]+=1
                common=dict(panel=g,pin=pin,family=family,start=run[0][2],end=run[-1][2],n=n,total=len(run),
                            heads=serial(seen),positions=serial(seen.values()))
                trials.extend(tally([spec[q]for q in seen],common))
    holm(trials)
    writed(d,"tests","panel pin family start end n total heads positions reference preference same pairs adjacent tail denominator p holm".split(),trials)
    put(d,"popularity",[dict(head=w,prayer=i,index=j,BB=len(freq["BB",w]),BH=len(freq["BH",w]))for w,(i,j)in spec.items()])
    put(d,"sizes",[dict(panel=k,n=n,groups=short[k,n])for k in sorted(totals)for n in range(1,25)])
    fields="records blocks words starts tested max".split()
    put(d,"coverage",[dict(panel=k,**{f:v[f]for f in fields})for k,v in sorted(totals.items())])


if __name__=="__main__":
    assert list(map(len,split_run((j,"","")for j in [1,17,34,35,52])))==[2,2,1]
    main(*map(Path,sys.argv[1:]))
