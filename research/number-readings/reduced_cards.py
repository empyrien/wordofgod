"""Reading sheets for the leading two openings under each shorter count."""
from pathlib import Path
from collections import Counter
from positions import HERE,load,h,save
from whole_cards import GIVE,DEFAULT,ROLES,aq_text
from reverse import listnums,string
import sys

BATCHES=["ecru","flax"]


def cases():
    a=load(HERE/"reduced/fixed.csv")
    for m in ("middle","small"):
        for r in (1,2):
            actual,other=[x for x in a if x["method"]==m and int(x["rank"])==r]
            assert actual["tag"]=="real"and other["tag"]=="keep"
            v=listnums(actual["positions"])
            j=int(actual["plain"])
            for arm,idx in (("direct",v),("other",listnums(other["positions"])),
                            ("blocks",v[19:]+v[:19]),("prose",range(j,j+38))):
                yield dict(label=m+"-"+arm+str(r),arm=arm,rank=r,method=m,positions=string(idx))


def tasks(root=DEFAULT):
    books=aq_text(root)
    dest=[w for z in range(1,191)for w in books[z]]
    rows=list(cases())
    for rep,batch in enumerate(BATCHES,1):
        for seed in range(10000):
            z=sorted(rows,key=lambda t:h(f"unseen-counts/{rep}/{seed}/"+t["label"]))
            if all((a["method"],a["rank"])!=(b["method"],b["rank"])
                   for a,b in zip(z[::2],z[1::2])):break
        else:raise ValueError("separation")
        for i,role in enumerate(ROLES):
            group=z[2*i:2*i+2]
            lines=[" ".join(dest[int(t)-1]for t in r["positions"].split())for r in group]
            assert all(len(t.split())==38 for t in lines)
            q="1. "+lines[0]+"\n2. "+lines[1]
            yield dict(batch=batch,role="reader-"+role,rep=rep,labels=" ".join(t["label"]for t in group),
                       q=q,hash=h(GIVE.format(quote=q)))


def make(root,dst,private):
    a=list(tasks(root))
    assert len(a)==16 and Counter(k for r in a for k in r["labels"].split())=={r["label"]:2 for r in cases()}
    dst.mkdir();private.mkdir()
    save(dst/"arms.csv",list(cases()))
    save(dst/"assignment.csv",[{k:v for k,v in t.items()if k!="q"}for t in a])
    save(private/"cards.csv",a)
    (dst/"prompt.txt").write_text(GIVE+"\n",encoding="utf8")
    print("Assigned",len(a),"masked sheets")


if __name__=="__main__":make(*map(Path,sys.argv[1:]))
