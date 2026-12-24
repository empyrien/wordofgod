"""Verify reader coverage and compare the three orders at each length."""
from collections import Counter
from pathlib import Path
import sys
from after import HERE, save, load, savezip
from first_grade import graded


def tally(cases):
    out = []
    for tag in ("new","known","ar1","fa1","ar2","fa2"):
        u = [r for r in cases if (r["code"]!="known" if tag=="new" else r["code"]==tag)]
        for method,m,a in sorted({(r["method"],int(r["more"]),r["arm"]) for r in u}):
            t = [r for r in u if (r["method"],int(r["more"]),r["arm"])==(method,m,a)]
            out.append(dict(scope=tag,method=method,extra=m,arm=a,count=len(t),
                            texts=len({r["digest"] for r in t}),clear=sum(r["decision"]=="YY" for r in t),
                            possible=sum("N" not in r["decision"] for r in t),
                            one_clear=sum("Y" in r["decision"] for r in t),
                            tail_clear=sum(r["tail1"]==r["tail2"]=="Y" for r in t) if m else ""))
    return out


def score(panels,out):
    out.mkdir()
    all_votes,all_items = [], []
    for k,folder in panels:
        coverage,items = graded(k,"land",folder)
        for a in items:
            assert a["votes"]==2 and a["reader1"]!=a["reader2"]
            a["decision"]=a["whole1"]+a["whole2"]
        all_votes += coverage
        all_items += items
        savezip(out/(k+".csv.gz"),items)
    save(out/"coverage.csv",all_votes)
    save(out/"summary.csv",tally(all_items))
    openings = {r["seed"]:r["decision"] for r in all_items if r["seed"]!="0" and r["more"]=="0"}
    paired = []
    for r in all_items:
        if r["arm"]!="actual" or r["more"]=="0":continue
        keys = ("code","seed","path","method","more","positions")
        a = {k:r[k] for k in keys}
        others = {t["arm"]:t for t in all_items if t["path"]==r["path"]}
        assert set(others)=={"actual","rival","mix"}
        a.update(opening=openings.get(r["seed"],""),actual=r["decision"],rival=others["rival"]["decision"],
                 mix=others["mix"]["decision"],same=r["digest"]==others["rival"]["digest"])
        paired.append(a)
    if paired:
        save(out/"paired.csv",paired)
        totals = []
        for scope in ("new","known"):
            t=[a for a in paired if (a["code"]=="known")== (scope=="known")]
            for k,m in sorted({(r["method"],int(r["more"])) for r in t}):
                u=[a for a in t if a["method"]==k and int(a["more"])==m]
                for comp in ("rival","mix"):
                    counts=Counter((a["actual"]=="YY",a[comp]=="YY") for a in u)
                    totals.append(dict(scope=scope,method=k,extra=m,compare=comp,total=len(u),
                            equal=sum(a["same"] for a in u) if comp=="rival" else "",
                            only_actual=counts[True,False],only_other=counts[False,True],
                            both=counts[True,True],neither=counts[False,False]))
        save(out/"discordance.csv",totals)
        flags=[r for r in all_items if r["more"]!="0" and r["arm"] in {"actual","mix","rival"}
               and ("Y" in r["decision"] or "N" not in r["decision"])]
        save(out/"flags.csv",flags,list(next(r for r in all_items if r["more"]!="0")))
    if openings:
        votes=[r for r in all_items if r["more"]=="0" and r["arm"]=="actual"]
        counts=load(HERE/"land-lookup/counts.csv")
        for r in votes:
            for z in counts:
                if z["group"]=="seed" and z["entry"]==r["seed"] and z["extra"]=="0":
                    r[z["method"]+"_sites"]=z["hits"]
        save(out/"openings.csv",votes)


if __name__=="__main__":
    dest=Path(sys.argv[1])
    if len(sys.argv)==2:
        score([(k,HERE/"land-reading"/k) for k in ("open","long")],dest)
    elif sys.argv[2] in ("left","mark","later","return","beyond"):
        k=sys.argv[2]
        score([(k,HERE/("land-"+k))],dest)
    else:
        k=sys.argv[2]
        assert k in ("next","second")
        dest.mkdir()
        cov,v=graded(k,"land",HERE/("land-"+k))
        for a in v:
            assert a["votes"]==3 and len({a[f"reader{j}"] for j in (1,2,3)})==3
            a["decision"]="".join(a[f"whole{j}"] for j in (1,2,3))
        save(dest/"coverage.csv",cov)
        save(dest/"items.csv",v)
        totals=[]
        for m,arm in sorted({(int(r["more"]),r["arm"]) for r in v}):
            g=[r for r in v if int(r["more"])==m and r["arm"]==arm]
            totals.append(dict(extra=m,arm=arm,count=len(g),
                               votes3=sum(r["decision"]=="YYY" for r in g),
                               votes2=sum(r["decision"].count("Y")>=2 for r in g),
                               possible3=sum("N" not in r["decision"] for r in g)))
        save(dest/"summary.csv",totals)
