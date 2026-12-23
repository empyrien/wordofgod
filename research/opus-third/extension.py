"""Follow-up with frozen group-level decisions. See extension-plan.md.
From this directory set W=../../.work and D=trial/again, with a fresh D.
python3 -B extension.py
python3 -B extension.py make $W/collection $W/quran.json trial $D
python3 -B three.py check $W/collection $D/three $D/three-attested.json
python3 -B verify_offers.py origins $W/collection $D $D/origins-second.json
# Collect and seal responses from isolated panels, or use those archived.
python3 -B choices.py score $D/three $D/three-attested.json $D/offers $D/offer-reads $D/offers-final.json
python3 -B verify_offers.py decisions $D $D/offers-second.json
python3 -B rivals.py $D $D/rivals.json
python3 -B extension.py report $D $D/decisions.json
"""
from collections import Counter
from fractions import Fraction as F
from itertools import permutations, combinations, product
from pathlib import Path
import sys

from order_check import put,load,encoded,digest
import three as t
import offers
import rivals

IDX=tuple(range(3))
LABELINGS=tuple(permutations(IDX))
NAMES=("baseline","filtered")


def make(collection,quran,trial,dest):
    old=load(trial/"three/cases.json")
    assert len(old)==24 and all(v["author"]=="BH" for v in old.values())
    assert digest(quran.read_bytes())==load(trial/"verse/counts.json")["quran"]
    ref=t.Reference(load(quran),"literal")
    exclude,seen=t.previous(trial)
    tape=t.b.Tape()
    for pin,f,pars in sorted(t.inclusion.readings(collection),key=lambda r:r[0]):
        if f not in exclude:
            tape.append(pin,f,pars)
    t.b.shapes.cache_clear()
    cat=t.inventory.catalog(collection)
    counts=Counter()
    queue=t.candidates(tape,cat,seen,ref,counts)
    first=load(trial/"three/selection.json")
    assert list(queue)==sorted(queue)
    assert [(k,[tape.pins[tape.record(j)] for j in pts]) for k,pts in queue]==[
        (k,pins) for k,pins,why in first["decisions"]]
    all_cases,log=t.sample(tape,cat,queue,counts,cap=72)
    assert encoded(dict(list(all_cases.items())[:24]))==(trial/"three/cases.json").read_bytes()
    assert all(a==b or a[2]=="full BH" and a[:2]==b[:2] for a,b in zip(first["decisions"],log))
    new={k:r for k,r in all_cases.items() if k not in old}
    assert len(new)<=48 and all(v["author"]=="BH" for v in new.values())
    desc=dict(counts=counts,excluded=sorted(exclude),prior=len(seen),records=len(tape.pins),
              decisions=log,n=len(new),authors=Counter(v["author"] for v in new.values()),
              inherited=sorted(old),by_language=Counter(v["language"] for v in new.values()))
    folder=dest/"three"
    dest.mkdir(exist_ok=False)
    folder.mkdir()
    put(folder/"cases.json",encoded(new))
    put(folder/"selection.json",encoded(desc))
    print(len(new),desc["by_language"],{k:v for k,v in counts.items() if not k.startswith("skip ")})
    offers.FAMOUS=tuple(range(3,11))
    offers.make(folder,quran,dest/"offers")


def classify(entry):
    rows=entry["trials"]
    local,selected,_=rivals.decide(rows)
    collision=[(i,j) for i,j in local if (i,j) not in selected]
    baseline=[] if entry["reattested"] else selected
    kept=[]
    labels={}
    for i,j in baseline:
        votes=[r for row in rows.values() if row["start"]==i and j in row["options"] for r in row["votes"]]
        assert len(votes)==4 and all(v["literal"]==j and not v["issues"] for v in votes)
        why=[v["relation"] for v in votes]
        assert set(why)<={"agreement","meaning","reference","dependency"}
        labels[str(i)]=why
        if any(s!="agreement" for s in why):
            kept.append((i,j))
    return dict(local=local,collision=collision,baseline=baseline,filtered=kept,labels=labels,
                complete=entry["literal"]["clean"],unfamiliar=not(entry["recognized"] or entry["recall"]),
                reattested=entry["reattested"])


def histogram(groups):
    hist=Counter({0:1})
    for picks in groups:
        increments=Counter(sum(label[i]==j for i,j in picks) for label in LABELINGS)
        next_hist=Counter()
        for i,m in hist.items():
            for j,n in increments.items():
                next_hist[i+j]+=m*n
        hist=next_hist
    assert sum(hist.values())==6**len(groups)
    return hist


def fraction(a,b):
    return dict(numerator=a,denominator=b,decimal=float(F(a,b)) if b else None)


def summarize(groups):
    count=len(groups)
    used=sum(bool(z) for z in groups)
    n=sum(map(len,groups))
    h=sum(i==j for z in groups for i,j in z)
    hist=histogram(groups)
    success=n>=12 and used>=8 and n*4>=3*count and 10*h>=9*n
    return dict(groups_used=used,choices=n,hits=h,false=n-h,open=3*count-n,practical=success,
                coverage=fraction(n,3*count),precision=fraction(h,n),
                label_tail=fraction(sum(v for k,v in hist.items() if k>=h),sum(hist.values())),
                distribution=hist)


def aggregate(entries):
    stats={k:summarize([v[k] for v in entries]) for k in NAMES}
    b,f=[stats[k] for k in NAMES]
    left=b["hits"]*f["choices"]
    right=f["hits"]*b["choices"]
    changes=dict(hits_lost=b["hits"]-f["hits"],errors_removed=b["false"]-f["false"],
                 delta=fraction(right-left,b["choices"]*f["choices"]))
    return dict(rules=stats,changes=changes,n=len(entries))


def holm(p):
    floor=F(0)
    out={}
    for i,(name,value) in enumerate(sorted(p.items(),key=lambda a:a[1])):
        floor=max(floor,min(F(1),value*(len(p)-i)))
        out[name]=dict(**fraction(floor.numerator,floor.denominator),below_or_equal_05=floor<=F(1,20))
    return out

def report(dest,out):
    x=load(dest/"offers-final.json")
    audit=load(dest/"offers-second.json")
    sources=load(dest/"three/cases.json")
    entries={}
    for key,item in x["entries"].items():
        result=classify(item)
        votes=Counter(tuple(i) for i in audit["decisions"][key]["agreements"])
        assert all(c in (1,2) for c in votes.values())
        local=sorted(x for x,n in votes.items() if n==2)
        assert local==result["local"]
        missing=sum(r["missing"] for r in x["recall"][key])
        entries[key]=dict(result,pins=[s["pin"] for s in sources[key]["sources"]],missing_memory=missing)
    all_groups=aggregate(list(entries.values()))
    clean=aggregate([v for v in entries.values() if v["complete"] and v["unfamiliar"] and not v["missing_memory"]])
    p={k:F(row["label_tail"]["numerator"],row["label_tail"]["denominator"])
        for k,row in all_groups["rules"].items()}
    print("all",all_groups["n"],"complete without flags",clean["n"])
    for name in NAMES:
        r=all_groups["rules"][name]
        print(name,r["groups_used"],r["hits"],r["choices"],r["open"],r["practical"],holm(p)[name]["decimal"])
    put(out,encoded(dict(entries=entries,all=all_groups,unflagged=clean,adjusted=holm(p))))


def test():
    for v in product(IDX,repeat=3):
        rows={}
        for i in IDX:
            for j,k in combinations(IDX,2):
                win=v[i] if v[i] in (j,k) else None
                ballots=[dict(literal=win,relation="agreement" if win is not None else "none",issues=[])
                         for _ in range(2)]
                rows[len(rows)]=dict(votes=ballots,start=i,options=(j,k))
        x=dict(trials=rows,recognized=False,recall=False,literal={"clean":True},reattested=False)
        sel=[(i,j) for i,j in enumerate(v) if v.count(j)==1]
        y=classify(x)
        assert y["baseline"]==sel and y["filtered"]==[]
        for i in IDX:
            change=next(r["votes"][1] for r in rows.values() if r["start"]==i and v[i] in r["options"])
            change.update(relation="meaning")
            assert classify(x)["filtered"]==[(a,b) for a,b in sel if a<=i]
        assert not classify(dict(x,reattested=True))["baseline"]
    assert not summarize([])["practical"]
    assert summarize([[(1,1)]]*12)["practical"]
    assert not summarize([[(1,1)]]*12+[[]]*5)["practical"]
    assert not summarize([[(1,1)]]*12+[[(0,2)]]*2)["practical"]
    assert holm({"a":F(1,40),"b":F(1,31)})["b"]["decimal"]==.05
    for groups in ([[(1,2)]], [[(0,0),(1,1)],[],[(1,0),(2,2),(0,1)]], [[]]):
        brute=Counter(sum(k[i]==j for k,g in zip(keys,groups) for i,j in g)
                      for keys in product(LABELINGS,repeat=len(groups)))
        assert brute==histogram(groups)
    print("selection, collisions, cutoffs, arithmetic checked")


if __name__=="__main__":
    test()
    if len(sys.argv)>1:
        {"make":make,"report":report}[sys.argv[1]](*map(Path,sys.argv[2:]))
