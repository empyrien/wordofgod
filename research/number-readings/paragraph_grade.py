"""Compare the two readers' spans, the break and the new joins in each part."""
from collections import Counter
from pathlib import Path
from reading_panels import HERE,ratings,load,save
import sys


def jumps(a):
    return sum(y!=x+1 for x,y in zip(a,a[1:]))


def main(kind,out):
    assert kind in ("adjacent","ranked")
    a=load(HERE/(kind+"-cards")/"arms.csv")
    n=max(int(row["n"]) for row in a)
    replies=list(ratings(kind,n))
    assert len(replies)==2*len(a)==96
    res=[]
    for r in a:
        p=tuple(map(int,r["positions"].split()))
        x,y=[t for t in replies if t["label"]==r["label"]]
        assert [t["rep"]for t in (x,y)]==["1","2"]
        assert all(t["end"]<=len(p)==int(r["n"]) for t in (x,y))
        paired=all(t["status"]!="missing"for t in(x,y))
        first=max(t["start"] for t in (x,y))
        last=min(t["end"] for t in (x,y))
        if last<first or not first:first=last=0
        span=p[first-1:last] if first else ()
        b=int(r["split"])
        if b:
            assert kind=="adjacent" and b>=12
            prefix=p[first-1:min(last,b)]if first else ()
            added=p[max(first-1,b):last]if last>b else ()
            assert prefix+added==span
            across=bool(prefix and added)
            long_enough=len(prefix)>=8 and len(added)>=6
            candidate=long_enough and jumps(prefix)>=2 and jumps(added)>=2
        else:
            assert kind=="ranked" and len(p)==12
            prefix=span
            added=()
            across=False
            long_enough=len(span)>=8
            candidate=long_enough and jumps(span)>=2
        # Always keep long spans, even when the joins already existed in prose.
        def observed(v):
            return int(v)if paired else ""
        res.append(dict(label=r["label"],arm=r["arm"],id=r["id"],first=x["status"],
            second=y["status"],paired=int(paired),begin=first or "",end=last or "",
            common=observed(len(span)),across=observed(across),before=observed(len(prefix)),
            after=observed(len(added)),jumps_before=observed(jumps(prefix)),
            jumps_after=observed(jumps(added)),length_pass=observed(long_enough),inspect=observed(candidate)))
    out.mkdir()
    save(out/"ratings.csv",replies)
    save(out/"spans.csv",res)
    counts=[]
    for arm in dict.fromkeys(r["arm"]for r in a):
        z=[x for x in res if x["arm"]==arm]
        complete=[x for x in z if x["paired"]]
        tally=Counter(s for x in z for s in (x["first"],x["second"]))
        counts.append(dict(arm=arm,items=len(z),whole=tally["WHOLE"],part=tally["PART"],
            none=tally["NONE"],missing=tally["missing"],paired=len(complete),
            longest=max((q["common"]for q in complete),default=0),
            across=sum(q["across"] for q in complete),
            length_pass=sum(q["length_pass"] for q in complete),
            inspect=sum(q["inspect"] for q in complete)))
    save(out/"summary.csv",counts)
    print(kind,"inspect",[r["label"]for r in res if r["inspect"]])


if __name__=="__main__":main(sys.argv[1],Path(sys.argv[2]))
