"""Compare each reading panel. Show every possible next block for the one clear control."""
from bisect import bisect_left
from collections import Counter
from itertools import permutations,accumulate
from pathlib import Path
import sys
from after import HERE,save,readzip,listnums,string,load
from return_select import groups


def detail(raw,base,out):
    out.mkdir()
    books={r["code"]:b for r,b in groups(raw)}
    sites={r["site"]:r for r in readzip(base/"return-lookup/sites.csv.gz")}
    paths={r["path"]:r for r in readzip(base/"land-return/paths.csv.gz")}
    data=readzip(base/"land-return-review/return.csv.gz")
    s=[]
    for tag,arm in sorted({(r["method"],r["arm"])for r in data}):
        group=[r for r in data if (r["method"],r["arm"])==(tag,arm)]
        s.append(dict(group=tag,order=arm,count=len(group),two_clear=sum(r["decision"]=="YY" for r in group),
                      possible=sum("N" not in r["decision"] for r in group),
                      one_or_more_clear=sum("Y" in r["decision"] for r in group)))
    save(out/"summary.csv",s)
    follow=[];alt=[]
    for t in data:
        if t["arm"] not in ("actual","rival") or "Y" not in t["decision"]:continue
        path=paths[t["path"]]
        origin=sites[path["first"]]
        book=books[path["code"]]
        # Review the predetermined representative and show if another one exists.
        d=listnums(path["steps" if t["arm"]=="actual" else "rival_steps"])
        e=listnums(origin["next6"])
        n=len(d)
        p,_,j,stop=book.read("letter",d+e)
        allp=[1+bisect_left(book.b["letter"][0],x) for x in accumulate(d+e)][n:]
        assert tuple(p[:n])==listnums(t["positions"]) and j<n+6 and len(e)==6
        follow.append(dict(path=t["path"],order=t["arm"],votes=t["decision"],site=origin["site"],
                           origins=path["sites"],source=origin["source"],paragraph=origin["paragraph"],
                           start=origin["start"],last=sum(d),steps=string(e),positions=string(p[n:]),
                           stop=stop,including_repeats=string(allp)))
        if t["decision"]!="YY":continue
        for prev,name in (("steps","actual"),("rival_steps","rival")):
            dx=listnums(path[prev])
            assert sum(dx)==sum(d)
            for perm in sorted(set(permutations(e))):
                q,_,m,why=book.read("letter",dx+perm)
                alt.append(dict(path=t["path"],prefix=name,steps=string(perm),original=int(perm==e),
                                valid=m-n,positions=string(q[n:]),stop=why))
    save(out/"follow.csv",follow)
    save(out/"reorders.csv",alt)


if __name__=="__main__":
    detail(*map(Path,sys.argv[1:]))
