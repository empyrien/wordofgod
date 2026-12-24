"""Conditional comparisons, no new text required. See closing-order-plan.md.
python3 -B closing_checks.py NEW_OUTPUT
"""
from collections import Counter
from itertools import combinations,groupby
from pathlib import Path
import random,sys
from math import factorial
from closing_clusters import fixed
from closing_names import serial,order,inversions,put,read,labels,bare


def conditional(series,count):
    size,extra=divmod(len(series),count)
    blocks=[];p=0
    for j in range(count):
        q=p+size+int(j<extra)
        blocks.append(series[p:q]);p=q
    assert [x for r in blocks for x in r]==series
    total=[1];seen=pairs=0
    for r in blocks:
        z=inversions(len(r))
        q=[0]*(len(total)+len(z)-1)
        for a,i in enumerate(total):
            for b,j in enumerate(z):q[a+b]+=i*j
        total=q
        seen+=sum(x>y for x,y in combinations(r,2))
        pairs+=len(r)*(len(r)-1)//2
    num=sum(total[:seen+1]);den=sum(total)
    return dict(n=len(series),sections=count,lengths=serial(map(len,blocks)),
                ordered=pairs-seen,all_pairs=pairs,tail=num,denominator=den,
                p=round(num/den,10),qualifies=int(len(series)>=10 and num*100<=den))


def stats(v):
    steps=[abs(x-y)for x,y in zip(v,v[1:])]
    return (sum(x<y for x,y in combinations(v,2)),sum(steps),steps.count(1))


def summary(d,f):
    sequence=[int(k["index"])for k in f]
    parts=[];omit=[];steps=[]
    for i in range(1,5):parts.append(conditional(sequence,i))
    for label,r in [("drop first quarter",sequence[6:]),("middle half",sequence[6:-6])]+[
            ("drop "+k["head"],sequence[:j]+sequence[j+1:]) for j,k in enumerate(f)]:
        omit.append(dict(removal=label,**order(r)))
    for j in range(1,len(sequence)):
        x,y=sequence[j-1:j+1]
        steps.append(dict(left=f[j-1]["head"],right=f[j]["head"],a=x,b=y,jump=y-x,
                          distance=abs(y-x),neighbor=int(abs(y-x)==1)))
    put(d,"parts",parts);put(d,"deletions",omit);put(d,"steps",steps)


def frequencies(d,f,trials=99999):
    rows=[];labels=[];raw=[];rng=random.Random(241226)
    sequence=[int(k["index"])for k in f]
    actual=stats(sequence)
    for panel in ("BB","BH","none"):
        counts=[int(k[panel])if panel!="none"else 0 for k in f]
        strata=[]
        for j,n in enumerate(counts):
            better=sum(x>n for x in counts)
            ties=counts.count(n)
            z=(3*(2*better+ties-1))//(2*len(counts))
            strata.append(z)
            labels.append(dict(panel=panel,head=f[j]["head"],n=n,above=better,ties=ties,third=z+1))
        groups=[[j for j,g in enumerate(strata)if g==i]for i in sorted(set(strata))]
        for name,x in (("prayer",list(range(len(f)))),("index",sequence)):
            earlier=[(a,b)if x[a]<x[b]else(b,a)for a,b in combinations(range(len(f)),2)]
            raw.append(dict(panel=panel,reference=name,good=sum(counts[a]>counts[b]for a,b in earlier),
                            reverse=sum(counts[a]<counts[b]for a,b in earlier),
                            ties=sum(counts[a]==counts[b]for a,b in earlier)))
        tails=[0]*3
        sums=[0]*3
        for _ in range(trials):
            v=sequence[:]
            for group in groups:
                take=[sequence[i]for i in group]
                rng.shuffle(take)
                for j,r in zip(group,take):v[j]=r
            a=stats(v)
            for i,z in enumerate(a):
                sums[i]+=z
                tails[i]+=int(z<=actual[i]if i==1 else z>=actual[i])
        for j,measure in enumerate(("order","mean_step","neighbors")):
            scale=(len(f)-1)if j==1 else 1
            rows.append(dict(panel=panel,groups=serial(map(len,groups)),stat=measure,
                             observed=round(actual[j]/scale,6),mean=round(sums[j]/trials/scale,6),
                             extreme=tails[j],draws=trials,p=(tails[j]+1)/(trials+1)))
    put(d,"control",rows);put(d,"familiarity",raw);put(d,"strata",labels)


def subject(w):
    if w.startswith(("وال","فال")):w=w[1:]
    return bare(w)


def compare(d):
    retained={subject(w):(i,j)for w,(i,j)in fixed().items()}
    full={r["stem"]:r["item"]for r in labels("page")}
    assert len(full)==46
    for r in read("closing-names/lookup.csv"):
        if r["source"]=="page"and r["column"]=="closing_1":
            full[r["stem"]]=(int(r["item"]),int(r["inverse"])if len(r["inverse"].split())==1 else None)
    matches=[];scores=[]
    for edition,a in groupby(read("stems/long.csv"),key=lambda r:r["source"]):
        a=list(a)
        heads=[subject(q["head"])for q in a]
        counts=Counter(heads)
        for scope,ref in [("restricted",retained),("all",full)]:
            data=[]
            for j,h in enumerate(heads,1):
                if h not in ref:continue
                q,k=ref[h]
                data.append((h,j,q,k))
                matches.append(dict(edition=edition,scope=scope,stem=h,in96=j,multiplicity=counts[h],
                                    in46=q,in361=k))
            allpairs=[r for r in data if counts[r[0]]==1]
            common=[r for r in allpairs if r[-1]]
            for label,t,i,j in [("all46-96",allpairs,2,1),("46-361",common,2,3),("46-96",common,2,1),
                                ("96-361",common,1,3)]:
                subset=sorted(t,key=lambda z:z[i])
                series=[x[j]for x in subset]
                for n in (1,3):
                    scores.append(dict(edition=edition,scope=scope,comparison=label,
                                       items=serial(z[0]for z in subset),positions=serial(series),
                                       **conditional(series,n)))
    put(d,"parallel",matches)
    put(d,"ranking",scores)


def main(d):
    d.mkdir()
    f=read("closing-clusters/popularity.csv")
    assert {k["head"]:(int(k["prayer"]),int(k["index"]))for k in f}==fixed()
    assert list(fixed())==[k["head"]for k in f]
    summary(d,f)
    compare(d)
    frequencies(d,f)


if __name__=="__main__":
    assert conditional([3,1,2],1)["tail"]==5
    assert conditional([1,2,4,3],2)["tail"]==3
    main(Path(sys.argv[1]))
