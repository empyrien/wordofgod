"""One direction per occurrence in BB00005 ¶1024. See phrases-plan.md."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import accumulate
from hamza import PARTS
from positions import h,lex,save,load,corpus,train,score,edges
from reverse import picks,PAIRFILE,string,listnums
from audit_literal import total
from scales import root,middle
from whole import direct,make
import sys


def methods():
    assert total("كلشيء")==361
    for base,suffix in (("variable",""),("inclusive","كلشيء")):
        w=[x.replace(" ","")+suffix for x in PARTS]
        for count,fn in (("full",total),("middle",middle),("small",lambda t:root(total(t)))):
            v=tuple(map(fn,w))
            assert len(v)==19 and min(v)>0
            yield base+"-"+count,v


def orders():
    yield "real",0,tuple(range(19))
    for kind in ("singles","pairs","ones"):
        for j in range(1,1000):
            z=sorted(range(9 if kind=="pairs"else 19),key=lambda i:h(f"phrase-19-v1/{kind}/{j}/{i}"))
            if kind=="pairs":z=[0]+[2*x+i for x in z for i in(1,2)]
            yield kind,j,tuple(z)


def arrange(v,o):
    mode,_,p=o
    if mode=="ones":
        it=iter(x for x in p if v[x]!=1)
        p=tuple(j if a==1 else next(it)for j,a in enumerate(v))
    w=tuple(v[i]for i in p)
    assert sorted(w)==sorted(v)
    return w


def setup(raw,local):
    make(raw,local)
    with (local/"paths.tsv").open("w")as f:
        for label,v in methods():
            for o in orders():
                seq=arrange(v,o)
                print(label,*o[:2],*accumulate(seq),file=f)


def book(b):
    return b.words[8:]if b.pin=="BH00001"else b.words


def assess(raw,local,dest):
    tables=dict(methods())
    variants=list(orders())
    orderkeys=[(k,str(j))for k,j,_ in variants]
    m=list(tables)
    z=load(local/"leaders.csv")
    assert [(t["name"],t["kind"],t["trial"])for t in z]==[(k,*t)for k in m for t in orderkeys]
    sizes={a["pin"]:int(a["words"])-(8 if a["pin"]=="BH00001"else 0)
           for a in load(raw/"records.csv")if a["pin"].startswith("BH")and a["pin"]==a["family"]}
    assert len(sizes)==11417
    def best(k):
        return [max(rows,key=lambda x:int(x["score"])) for rows in zip(*k)]
    part={name:[a for a in z if a["name"]==name]for name in m}
    part["all"]=best(part.values())
    checks,paths,trace,terms=[],[],[],[]
    pair=list(picks(load(PAIRFILE)))
    for i,term in enumerate(PARTS):
        terms.append(dict(index=i+1,term=term,**{k:v[i]for k,v in tables.items()}))
    for name,rows in part.items():
        # Comparison is of maxima over identical searches.
        size=sum(int(x["size"])for x in (a[0] for a in list(part.values())[:-1])) if name=="all"else int(rows[0]["size"])
        top=int(rows[0]["score"])
        ranks={c:1+sum(int(a["score"])>=top for a in rows if a["kind"]==c)for c in("singles","pairs","ones")}
        print(name,size,top,rows[0]["target"],ranks)
        if name!="all":
            seq=tables[name]
            assert all(int(a["size"])==sum(l>=sum(seq)for l in sizes.values())for a in rows[:1])
            assert len({x["size"]for x in rows})==1
            p=direct(seq,52)
            trace.append(dict(name=name,steps=string(seq),end=sum(seq),at_52=string(p),
                      matches=string(k for k,v in pair if tuple(p)==tuple(v))))
        checks.append(dict(name=name,count=size,maximum=top,target=rows[0]["target"],method=rows[0]["name"],
            **ranks,denominator=1000,exceeded_by_prose=sum(int(v["score"])>top for v in load(local/"prose.csv"))))
    for a in load(local/"best3.csv"):
        p=arrange(tables[a["name"]],variants[0]if a["kind"]=="real"else variants[1])
        j=direct(p*2,sizes[a["target"]])
        assert len(j)>=19
        paths.append(dict(**a,steps=string(p),positions=string(j[:19]),tail=string(j[19:])))
    assert len(paths)==36
    # Replay all 17,988 winners against raw records with separate Python counts.
    codes,values=lex(raw)
    targets={a["target"]for a in z+paths}
    reserved=[t.split()for t in (local/"controls.tsv").read_text().splitlines()]
    want=targets|{r[0]for r in reserved}
    banks={b.pin:book(b)for b in corpus(raw,values,want.__contains__)}
    need=set()
    test=[]
    for name in m:
        for r,o in zip(part[name],variants):
            w=banks[r["target"]]
            p=direct(arrange(tables[name],o),len(w))
            assert len(p)==19
            test.append((tuple(w[i-1]for i in p),int(r["score"])))
    for r in paths:
        test.append((tuple(banks[r["target"]][i-1]for i in listnums(r["positions"])),int(r["score"])))
    prose=load(local/"prose.csv")
    assert len(prose)==len(reserved)==2160
    for r,y in zip(prose,reserved):
        k,_,q=y[:3]
        w=tuple(map(int,y[3:22]))
        assert r["text"]==k and banks[k][int(q)-1:int(q)+18]==w
        test.append((w,int(r["score"])))
    insert=load(local/"insertions.csv")
    assert len(insert)==120
    for r in insert:
        name=r["name"]
        pin=min(k for k,w in sizes.items() if w>=sum(tables[name]))
        assert pin==r["target"]
        sample=prose[int(r["item"])-1]
        assert sample["text"]==r["text"] and sample["score"]==r["score"]
        w=list(banks[pin])
        for p,x in zip(accumulate(tables[name]),reserved[int(r["item"])-1][3:22]):w[p-1]=int(x)
        for a,v in tables.items():
            if sum(v)>len(w):continue
            test.append((tuple(w[i-1]for i in accumulate(v)),int(r[a])))
        other=max([int(r[a])for a in m if a!=name]+[int(b["score"])for b in paths if b["kind"]=="real"and b["target"]!=pin])
        assert int(r["runner"])==other and int(r["strict"])==(int(r["score"])>other)
    for w,_ in test:need.update(edges(w))
    link=train(raw,codes,values,need)
    assert all(score(w,link)==a for w,a in test)
    print("Replayed",len(test),"scores. Recovered",Counter(r["name"]for r in insert if int(r["strict"])))
    dest.mkdir()
    for file,arr in (("totals",checks),("terms",terms),("exercises",trace),("fixed",paths),
                     ("leaders",z),("insertions",insert),("prose",prose)):
        save(dest/(file+".csv"),arr)


if __name__=="__main__":
    (setup if sys.argv[1]=="setup"else assess)(*map(Path,sys.argv[2:]))
