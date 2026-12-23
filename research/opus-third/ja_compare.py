"""Maximal stretches shared by two inventory records. No translation is used.
See earlier-boundary-plan.md. No arguments runs invented checks.
"""
import argparse
from collections import defaultdict
from pathlib import Path
import sys

import study as s
from span import segments


def make(raw,view):
    streams=[]
    for a in segments(raw):
        units=[]
        for n,i,v,q in a:
            if view=="words":
                if q:
                    units.append((q,n,i))
            else:
                units.extend((c,n,i) for c in v)
        if units:
            streams.append(units)
    return streams


def runs(first,second,k):
    """Every maximal shared interval with at least k units, including ties."""
    ix=defaultdict(list)
    x=[[item[0] for item in a] for a in first]
    for r,a in enumerate(x):
        for i in range(len(a)-k+1):
            ix[tuple(a[i:i+k])].append((r,i))
    for t,arr in enumerate(second):
        b=[item[0] for item in arr]
        for j in range(len(b)-k+1):
            for r,i in ix.get(tuple(b[j:j+k]),()):
                a=x[r]
                if i and j and a[i-1]==b[j-1]:
                    continue
                size=k
                while i+size<len(a) and j+size<len(b) and a[i+size]==b[j+size]:
                    size+=1
                yield r,i,t,j,size


def endpoints(a,i,m):
    return [list(a[i][1:]),list(a[i+m-1][1:])]


def compare(works):
    rows={}
    for v,k in (("words",7),("letters",28)):
        a,b=[make(raw,v) for raw in works]
        found=sorted(runs(a,b,k),key=lambda r:(-r[-1],r[:4]))
        threshold=found[min(9,len(found)-1)][-1] if found else k
        best=[]
        for p,i,q,j,size in found:
            if size<threshold:
                continue
            text=(" " if v=="words" else "").join(z[0] for z in a[p][i:i+size])
            best.append({"size":size,"BB00012":endpoints(a[p],i,size),
                        "BB00045":endpoints(b[q],j,size),"match":text})
        cross=[]
        for p,i,q,j,size in found:
            start,end=endpoints(a[p],i,size)
            if start[0]<=40 and end[0]>=43:
                cross.append([start,end,*endpoints(b[q],j,size)])
        rows[v]={"n":len(found),"printed_through":threshold,"crosses":cross,"best":best}
    return rows


def frame(work):
    for run in make(work,"words"):
        for j,(w,n,i) in enumerate(run):
            if (n,i)!=(40,104):
                continue
            assert w=="لو" and i==104
            print("anchor",run[j],run[j+16:j+19])
            assert run[j+17][1:]==(40,122)
            assert run[j+18][1]==41
            return run[j-5:j+23]
    raise ValueError("quotation missing")


def extended(a,work):
    return {v:[
        endpoints(arr,j,size)
        for i,arr in enumerate(make(work,v))
        for _,_,_,j,size in runs([a[v]],[arr],len(a[v]))
    ] for v in ("words","letters")}


def test():
    a=[[(z,1,i) for i,z in enumerate("المعلم")]]
    b=[[(z,2,i) for i,z in enumerate("عالمعلمعلم")]]
    assert (0,0,0,1,6) in list(runs(a,b,3))
    assert all(i==0 or j==0 or a[p][i-1][0]!=b[q][j-1][0] for p,i,q,j,L in runs(a,b,2))
    x=compare([[(1,"الكل من الله وله الحمد في السموات وما في الارض")],
               [(1,"الكل من الله وله الحمد في السموات وما في الارض")]])
    assert x["words"]["n"]==x["letters"]["n"]==1
    y=compare([[(1,"الكل من الله وله الحمد في السموات")],
               [(1,"الكل من ... الله وله الحمد في السموات")]])
    assert not y["words"]["best"] and not y["letters"]["best"]


def run(root,out):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"all-records"))
    import inclusion
    works={key:list(p) for key,f,p in inclusion.readings(root) if key in ("BB00012","BB00045")}
    a,b=works["BB00012"],works["BB00045"]
    rows=compare([a,b])
    fw=frame(a)
    lo,hi=endpoints(fw,0,len(fw))
    fl=[t for part in make(a,"letters") for t in part if lo<=list(t[1:])<=hi]
    rows.update(frame=[lo,hi],full=extended({"words":fw,"letters":fl},b))
    s.save_json(out,rows)
    print({v:rows[v]["n"] for v in ("letters","words")})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths",type=Path,nargs="*")
    args=parser.parse_args()
    test()
    if args.paths:
        run(*args.paths)
