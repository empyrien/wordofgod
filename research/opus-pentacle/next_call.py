"""How often is an -īn word followed by a -āʾ form under the same heading?
See light-witness-plan.md. Uses the first works in the pinned registry only.
python3 -B next_call.py COLLECTION NEW_DIRECTORY
"""
from collections import defaultdict
from pathlib import Path
import sys
from root_forecast import read,put,inclusion,FOLD
from twenty_find import blocks
from evaluate_forms import surfaces


def next_dhi(w,i):
    return next((j for j in range(i+1,min(i+16,len(w)))if w[j]=="ذي"),None)


def score(c,d):
    index=defaultdict(dict)
    for r in read("invocation-comparisons/occurrences.csv"):
        if r["second"]!="1"and r["plain"]!="1":continue
        assert r["head"]=="ال"+r["root"]
        assert r["coord"]not in index[r["pin"]]
        index[r["pin"]][r["coord"]]=r
    assert sum(map(len,index.values()))==80
    rows=[]
    for pin,fam,ps in inclusion.readings(c):
        if pin not in index:continue
        section="prayer"if pin=="BB00116"else "modes"if pin=="BB00005"else "outside"
        for w,loc in blocks(ps):
            for i,p in enumerate(loc):
                if p not in index[pin]:continue
                known=index[pin].pop(p)
                h=known["head"]
                assert known["family"]==fam and w[i-1:i+2]==[h,"ذي",known["actual"]]
                j=next_dhi(w,i)
                k=w[j-1]if j else ""
                word=w[j+1]if j and j+1<len(w)else ""
                found=int(surfaces(k)==h)
                q=dict(group=section,pin=pin,family=fam,head=h,first=loc[i],initial=w[i+1],
                       next=loc[j]if j else "",distance=j-i if j else "",next_head=k,read=word,
                       eligible=found,expected=h+"اء")
                for tag,test in (("exact",h+"اء"),("feminine",h+"ات"),("dual",h+"ان"),("repeat",w[i+1])):
                    q[tag]=int(found and test==word)
                q["fold"]=int(found and word.translate(FOLD)==q["expected"].translate(FOLD))
                rows.append(q)
        assert not index.pop(pin)
    assert not index
    d.mkdir()
    put(d,"neighbors",rows)
    summary=[]
    for g in ("prayer","modes","outside"):
        t=[r for r in rows if r["group"]==g]
        summary.append(dict(group=g,n=len(t),families=len({q["family"]for q in t}),
                            returns=len({q["family"]for q in t if q["eligible"]}),
                            hits=len({q["family"]for q in t if q["exact"]}),
                            **{n:sum(k[n]for k in t)for n in "eligible exact feminine dual repeat fold".split()}))
    put(d,"counts",summary)


if __name__=="__main__":score(*map(Path,sys.argv[1:]))
