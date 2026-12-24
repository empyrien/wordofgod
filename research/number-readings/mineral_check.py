"""All within-block orderings for the 16-word Persian fragment, then its fixed extensions."""
from pathlib import Path
import sys
from after import HERE, load, readzip, listnums, string, shuffled, h
from first_cards import destinations, pack
from first_continue import extras
from join_second import orders

NOTE="""\nPlease provide a precise short explanation even when you reject the whole. Give the specific internal break for N. Account for any pronouns, governing verbs, changes of subject or ezāfe in a clear or tentatively connected example. A meaningful open edge is acceptable.\n"""


def case(path):
    p=next(x for x in readzip(HERE/"first-lookup/paths.csv.gz")if x["path"]==path)
    assert p["total"]=="1"
    site=readzip(HERE/"first-lookup/locations.csv.gz")[int(p["sites"])-1]
    b=listnums(load(HERE/"first-sample/frozen.csv")[int(p["id"])-1]["actual"])
    x=listnums(site["positions"])
    d=listnums(site["steps"])
    return p,b,x,d


def extend(path):
    p,b,x,d=case(path)
    for n in (6,12,18,24):
        for arm in ("actual","rival","mix"):
            u=listnums(p[arm])[:6]+x[6:n]
            assert len(u)==n
            yield dict(code=p["code"],seed=p["id"],n=4,more=n,path=path,method="continue",
                       arm=arm,positions=string(b+u))


def permute():
    p,b,x,d=case("2917")
    q=list(orders(d[:6],b[-1]));t=list(orders(d[6:12],x[5]))
    assert len(q)==24 and len(t)==6
    for i,k in enumerate(q,1):
        for j,l in enumerate(t,1):
            a=k==x[:6];c=l==x[6:12]
            tag="both"if a and c else "first"if a else "second"if c else "neither"
            yield dict(code=p["code"],seed=p["id"],n=4,more=12,path=f"{i}.{j}",method="orders",
                       arm=tag,positions=string(b+k+l))


def make(raw,root,private):
    words=destinations(raw)
    for name,names in (("mineral",("june","april")),("syntax",("special",))):
        data=list(extend("2917"))
        if name=="mineral":
            data+=list(permute())
            extras(data,words,4,"mineral-check-v1")
        else:
            data+=list(extend("311"))
            extras(data,words,1,"bilingual-syntax-v1")
        out=root/("first-"+name)
        hidden=private/(name+"36")
        pack(raw,data,len(names),names,out,hidden,"read-both-v1/"+name,True)
        for d in (out,hidden):
            f=d/"instructions.txt";f.write_text(f.read_text()+NOTE)


if __name__=="__main__":make(*map(Path,sys.argv[1:]))
