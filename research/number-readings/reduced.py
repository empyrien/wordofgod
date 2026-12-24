"""Keep the same destination and ranking, change only the word value convention."""
from pathlib import Path
from functools import lru_cache
from itertools import accumulate
from collections import Counter
import shutil,sys
from positions import lex as lex_for_scores, HERE,h,load,save,edges,score,train
from whole import variants,records,direct,make,ROOM,WIDTH
from reverse import rawbook,string
from scales import middle,root,METHODS


def extra():
    for i in range(1,200):
        yield "keep",i,sorted(range(WIDTH),key=lambda j:h(f"keep-one-v1/{i}/{j}"))


def selected(v,how,perm):
    assert len(v)==38 and min(v)>0
    if how=="keep":
        remaining=iter(v[q]for q in perm if v[q]!=1)
        a=[1 if w==1 else next(remaining)for w in v]
        assert [x==1 for x in v]==[x==1 for x in a]
    else:a=[v[q]for q in perm]
    assert sorted(v)==sorted(a)
    return a


def setup(src,work):
    work.mkdir()
    base=work/"base"
    make(src,base)
    with (base/"orders.tsv").open("a") as f:
        for tag,j,perm in extra():print(tag,j,*perm,file=f)
    assert len({tuple(p)for tag,j,p in [*variants(),*extra()]})==598
    for m in METHODS:
        dst=work/m
        shutil.copytree(base,dst)
        with (dst/"steps.tsv").open("w")as out:
            for row in (src/"forms-index.tsv").open(encoding="utf8"):
                key,n,w=row.split()
                val=root(int(n))if m=="small"else middle(w)
                assert bool(val)==(int(n)>0)
                print(key,val,file=out)


def independent(src,dst,changed=None):
    rows=[]
    wins={}
    for m in METHODS:
        x=load(dst/m/"leaders.csv")
        rows.extend(dict(method=m,**r)for r in x)
        keep=load(dst/m/"books.csv")
        print(m,"eligible",sum(int(r["eligible"])for r in keep),"active records",len(keep))
        print(m,"planted",sum(r["won"]=="1"for r in load(dst/m/"sensitivity.csv")))
        wins[m]={(r["tag"],int(r["trial"])):int(r["score"])for r in x if int(r["rank"])==1}
        assert len(wins[m])==598
    wins["full"]={(r["tag"],int(r["trial"])):int(r["score"])for r in load(HERE/"whole/leaders.csv")if r["rank"]=="1"}
    scores=[]
    for group in (("middle",),("small",),METHODS,("full",*METHODS)):
        actual=max(wins[m]["real",0]for m in group)
        for how in ("singles","pairs","keep"):
            if how=="keep" and "full"in group:continue
            alt=[max(wins[m][how,i]for m in group) for i in range(1,200)]
            ge=sum(z>=actual for z in alt)
            scores.append(dict(methods="+".join(group),control=how,best=actual,alternatives=len(alt),
                  at_least=ge,tied=alt.count(actual),rank=ge+1,denominator=len(alt)+1,
                  held_above=sum(int(r["score"])>actual for r in load(HERE/"whole/sensitivity.csv"))))
    save(dst/"ranks.csv",scores)
    print("Ranks",[(r["methods"],r["control"],r["rank"])for r in scores],flush=True)

    codes,values=lex_for_scores(src)
    db,book=records(src,rows)
    order={(kind,str(j)):p for kind,j,p in [*variants(),*extra()]}
    # Compute reduced numbers from the normalized spelling without reading
    # the step files used by the C++ search.
    lookup={m:{}for m in METHODS}
    extent={}
    for k,f,ends,w,v in rawbook(src):
        for m in METHODS:
            if m=="middle":
                steps=[middle(t)for t in w]
            else:
                steps=[((q-1)%9)+1 if q>0 else 0 for q in v]
            if changed and k in changed[m]:steps=changed[m][k]
            if k in db:lookup[m][k]=steps
            span=bad=0;maximum=0;reachable=0
            for i,t in enumerate(steps):
                span+=t;bad+=int(not t)
                if i>=38:
                    span-=steps[i-38];bad-=int(not steps[i-38])
                if i>=37 and not bad and span<=ROOM:
                    reachable+=1
                    maximum=max(maximum,span)
            extent[m,k]=reachable,maximum
    evidence=[]
    for m in METHODS:
        perbook={q["source"]:int(q["eligible"])for q in load(dst/m/"books.csv")}
        assert {k:n for (a,k),(n,j) in extent.items()if a==m and n}==perbook
        evidence.append(dict(method=m,sources=len(perbook),starts=sum(perbook.values()),
            last=max(j for (a,k),(n,j)in extent.items()if a==m)))
    save(dst/"room.csv",evidence)

    need=set();readings=[]
    for r in rows:
        m=r["method"]
        v=lookup[m][r["source"]]
        i=int(r["start"])-1
        directions=selected(v[i:i+38],r["tag"],order[r["tag"],r["trial"]])
        a=direct(directions)
        assert a[-1]==int(r["last"]) and len(a)==38
        w=tuple(book[t-1]for t in a)
        need.update(edges(w))
        readings.append((r,a,w,directions,v[i+38:i+57]))
    link=lru_cache(None)(train(src,codes,values,need))
    choices=[]
    for r,a,w,directions,more in readings:
        assert int(r["score"])==score(w,link)
        if (r["tag"],r["trial"])in (("real","0"),("keep","1")):
            tail=[q+a[-1]for q in direct(more,ROOM-a[-1])]
            seed=f'short-plain-v1/{r["method"]}/{r["rank"]}'
            plain=1+int(h(seed),16)%(ROOM-37)
            why="complete"if len(tail)==19 else "source_end"if len(tail)==len(more)else "unknown"if more[len(tail)]==0 else "outside"
            choices.append(dict(**r,first=score(w[:19],link),second=score(w[19:],link),values=string(directions),
                positions=string(a),copied_joins=directions[1:].count(1),more=len(tail),following=string(tail),
                stop=why,plain=plain))
    assert len(choices)==32
    save(dst/"fixed.csv",choices)
    print("Verified",len(readings),"leaders",len(need),"ordered joins",evidence)


def results(src,work,dst,changed=None):
    dst.mkdir()
    for m in METHODS:
        (dst/m).mkdir()
        for path in ("leaders.csv","books.csv","sensitivity.csv"):
            shutil.copyfile(work/m/path,dst/m/path)
    independent(src,dst,changed)


if __name__=="__main__":
    {"setup":setup,"results":results}[sys.argv[1]](*map(Path,sys.argv[2:]))
