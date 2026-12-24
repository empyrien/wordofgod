"""Record ties at each threshold for both starting points, with matched ending checks."""
from pathlib import Path
from collections import Counter
import sys
from after import load, save, HERE
from after_prefix_grade import assess


def yes(x,f="whole",cut="Y"):
    return x[f]in cut and x["other_"+f]in cut


def count(out):
    rows=assess("offset",out)
    keep={};orders={}
    for r in rows:
        if r["arm"]=="order":
            orders[r["source"],r["base"]]=r
        else:
            key=r["edition"],r["arm"],r["path"],r["length"]
            if r["path"]=="-":key+=r["positions"],
            if key in keep:assert keep[key]["digest"]==r["digest"]
            else:keep[key]=r
    lookup=load(HERE/"after-musk/orders.csv")
    assert len(orders)==240 and len(lookup)==120
    for a in lookup:
        for base in ("0","415"):
            x=orders[a["order"],base]
            for field in ("whole","tail"):
                a[field+base]=x[field]+x["other_"+field]
    save(out/"orders.csv",lookup)
    scores=[]
    for pair in ("all","fixed"):
        group=[r for r in lookup if pair=="all"or r["fixed"]=="1"]
        for label,field,cut in [("complete","whole","Y"),("clear","tail","Y"),("plausible","whole","YU")]:
            for base in ("0","415","both"):
                which=["0","415"]if base=="both"else [base]
                def score(a):
                    return sum(v in cut for b in which for v in a[field+b])
                vals=Counter(score(r)for r in group)
                actual=next(score(r)for r in group if r["actual"]=="1")
                m=2*len(which)
                row=dict(scope=pair,reading=label,start=base,orders=len(group),all_readers=vals[m],
                         actual_votes=actual,possible=m,greater=sum(vals[i]for i in range(actual+1,m+1)),
                         tied=vals[actual],fewer=sum(vals[i]for i in range(actual)))
                print(*row.values())
                scores.append(row)
    save(out/"summary.csv",scores)
    save(out/"review.csv",list(keep.values()))
    table=[]
    for e,n,a in sorted({(x["edition"],x["length"],x["arm"])for x in keep.values()}):
        g=[x for x in keep.values()if (x["edition"],x["length"],x["arm"])==(e,n,a)]
        row=dict(edition=e,length=n,arm=a,paths=len(g),texts=len({x["digest"]for x in g}),
                 whole=sum(yes(x)for x in g),possible=sum(yes(x,cut="YU")for x in g),tail=sum(yes(x,"tail")for x in g))
        table.append(row)
    save(out/"continued.csv",table)


if __name__=="__main__":count(Path(sys.argv[1]))
