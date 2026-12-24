"""Fresh review of every original or reversed list with no outright initial rejection."""
from collections import Counter,defaultdict
from pathlib import Path
import sys
from after import HERE,readzip,load,save,savezip,h,string,listnums,shuffled,phrase
from lists import texts
from lists import inv
tnorm=inv.normalize
from whole_editions import library
from first_cards import pack
from first_grade import graded
from land_finish import ASK


def make(raw,volumes,root,out,hidden,asks):
    books=texts(raw)
    versions={c+"lib":w for c,w,_ in library(volumes) if c in books}
    books.update(versions)
    entries=readzip(root/"lists-lookup/sites.csv.gz")
    flags=readzip(root/"lists-review/decisions.csv.gz")
    rows=[];changes=[]
    for r in flags:
        if r["arm"]not in ("actual","rival") or "N"in r["decision"]:continue
        for t in entries:
            if t["path"]!=r["path"]:continue
            p=listnums(r["positions"])
            c=t["code"]
            plus=listnums(t["follow"])
            for size in (0,6):
                if size>len(plus):continue
                q=p+plus[:size]
                a,b=books[c],books[c+"lib"]
                changed=[j+1 for j,i in enumerate(q) if i>len(b) or
                         (i<=len(b) and tnorm(a[i-1])!=tnorm(b[i-1]))]
                changes.append(dict(site=t["site"],path=r["path"],more=size,order=r["arm"],
                                     original=r["decision"],length=len(q),changes=string(changed),
                                     retained=len(q)-len(changed)))
                for code in ([c,c+"lib"] if changed and q[-1]<=len(b) else [c]):
                    rows.append(dict(code=code,path=r["path"],site=t["site"],order=r["arm"],
                         method=t["method"],more=size,n=len(q),positions=string(q)))
    sizes=Counter((r["code"][:3],r["n"],r["more"])for r in rows if len(r["code"])==3)
    for c,n,m in sorted(sizes):
        salt=f"next-list-v1/{c}/{n}/{m}"
        start=1+int(h(salt)[:10],16)%(len(books[c])-n+1)
        p=tuple(range(start,start+n))
        for order,q in (("plain",p),("shuffle",shuffled(p,salt))):
            rows.append(dict(code=c,path="0",site="0",order=order,method="-",more=m,n=n,positions=string(q)))
    pack(raw,rows,3,("lemon","oak","hickory"),out,hidden,"lists-check-v1",False,books)
    for d in (out,hidden):
        file=d/"instructions.txt"
        file.write_text(file.read_text()+"\nExplain even the N cases. Identify the first failure, or the most strained transition for Y or U.\n")
    save(out/"unchanged.csv",changes)
    asks.mkdir()
    (asks/"instructions.txt").write_text(ASK)
    key=[];meta=[]
    md=hidden/"claude";md.mkdir(mode=0o700)
    for m,name in ((0,"river"),(6,"field")):
        s=ASK
        # The different-edition readings have their own three-reader panel.
        choices=sorted([r for r in rows if r["more"]==m and len(r["code"])==3],
                       key=lambda r:h("extra-grammar/"+r["digest"]))
        for j,r in enumerate(choices,1):
            z=phrase(books[r["code"]],listnums(r["positions"]))
            s+=f"\n{j}. {z}\n"
            key.append(dict(reader=name,item=j,path=r["path"],site=r["site"],arm=r["order"],digest=h(z)))
        (md/(name+".txt")).write_text(s)
        meta.append(dict(reader=name,items=len(choices),digest=h(s)))
    save(asks/"packets.csv",meta)
    save(asks/"key.csv",key)


def score(src,out):
    out.mkdir()
    cov,rows=graded("open","lists",src)
    for r in rows:
        assert r["votes"]==3
        r["decision"]="".join(r["whole"+str(j)]for j in (1,2,3))
    save(out/"coverage.csv",cov)
    save(out/"assessments.csv",rows)
    summary=[]
    for m,k,a in sorted({(t["more"],t["order"],len(t["code"])>3)for t in rows}):
        g=[r for r in rows if (r["more"],r["order"],len(r["code"])>3)==(m,k,a)]
        summary.append(dict(extra=m,order=k,edition="changed"if a else "PI",count=len(g),
                      clear=sum(r["decision"]=="YYY"for r in g),
                      possible=sum("N"not in r["decision"] for r in g)))
    save(out/"summary.csv",summary)


if __name__=="__main__":
    {"make":make,"score":score}[sys.argv[1]](*map(Path,sys.argv[2:]))
