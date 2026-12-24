"""Create masked cards, then score both readers without identifying a favored order."""
from collections import Counter,defaultdict
from pathlib import Path
import sys
from after import HERE, load, save, readzip, savezip, h, string, phrase, listnums, shuffled
from first_cards import pack
from first_grade import graded
from lists import texts


NAMES=("adobe","birch","clouded","drift","elm","flax","ginkgo","hazel","indigo",
       "jade","kapok","lime","moss","nectar","olive")


def controls(group,books):
    sizes=Counter((r["code"],r["n"]) for r in group if r["arm"]=="actual")
    for (c,n),qty in sorted(sizes.items()):
        for j in range(max(1,(qty+11)//12)):
            salt=f"lists-prose-v1/{c}/{n}/{j}"
            s=1+int(h(salt)[:10],16)%(len(books[c])-n+1)
            p=tuple(range(s,s+n))
            for arm,q in (("plain",p),("shuffle",shuffled(p,salt))):
                yield dict(code=c,path=0,method="-",n=n,arm=arm,positions=string(q))


def make(raw,folder,audit,out,private):
    assert (folder/"expected.csv").read_bytes()==audit.read_bytes()
    books=texts(raw)
    rows=[]
    for r in load(folder/"cases.csv"):
        for arm,key in (("actual","positions"),("rival","reverse"),("mix","mix")):
            p=listnums(r[key])
            assert len(p)==2*int(r["terms"])-1
            rows.append(dict(code=r["code"],path=r["path"],method=r["method"],
                             n=len(p),arm=arm,positions=r[key]))
    rows.extend(list(controls(rows,books)))
    pack(raw,rows,2,NAMES,out,private,"lists-read-v1",False,books)
    print(len(rows),Counter(r["arm"]for r in rows))


def score(folder,out):
    out.mkdir()
    c,readings=graded("open","lists",folder)
    for r in readings:
        assert r["votes"]==2 and r["reader1"]!=r["reader2"]
        r["decision"]=r["whole1"]+r["whole2"]
    save(out/"coverage.csv",c)
    savezip(out/"decisions.csv.gz",readings)
    totals=[]
    for m,k,a in sorted({(t["method"],t["code"],t["arm"])for t in readings}):
        z=[t for t in readings if (t["method"],t["code"],t["arm"])==(m,k,a)]
        totals.append(dict(method=m,code=k,order=a,paths=len(z),texts=len({t["digest"]for t in z}),
                    clear=sum(t["decision"]=="YY"for t in z),possible=sum("N"not in t["decision"]for t in z),
                    one_clear=sum("Y"in t["decision"]for t in z)))
    save(out/"summary.csv",totals)
    pairs=[]
    for t in readings:
        if t["arm"]!="actual":continue
        u={z["arm"]:z for z in readings if z["path"]==t["path"]}
        same=u["actual"]["digest"]==u["rival"]["digest"]
        pairs.append(dict(path=t["path"],method=t["method"],code=t["code"],words=t["n"],
                    **{a:k["decision"]for a,k in u.items()},same=int(same)))
    save(out/"paired.csv",pairs)
    changes=[]
    for method,code in sorted({(r["method"],r["code"])for r in pairs}):
        a=[r for r in pairs if (r["method"],r["code"])==(method,code)]
        s=Counter((r["actual"]=="YY",r["rival"]=="YY")for r in a)
        changes.append(dict(method=method,code=code,pairs=len(a),same=sum(v["same"]for v in a),
                   only_original=s[True,False],only_reverse=s[False,True],both=s[True,True],neither=s[False,False]))
    save(out/"comparisons.csv",changes)


if __name__=="__main__":
    {"make":make,"score":score}[sys.argv[1]](*map(Path,sys.argv[2:]))
