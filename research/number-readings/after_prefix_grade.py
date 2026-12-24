"""Assess matched endings without treating multiple uses of a prefix as independent."""
from pathlib import Path
from collections import Counter,defaultdict
from statistics import mean
import sys
from after import HERE, string, load, readzip, listnums, save, savezip
from after_review import responses
from after_agree import joined


def assess(label,out):
    src=HERE/("after-"+label)
    raw=readzip(src/"items.csv.gz")
    cov,answers=responses(load(src/"packets.csv"),HERE/"after-answers")
    who=defaultdict(list)
    for q in load(src/"key.csv"):
        who[q["digest"]].append((q["reader"],q["item"]))
    assert len(answers)==sum(map(len,who.values()))
    assert set(who)=={r["digest"]for r in raw}
    copies=2 if label in ("extend","musk","offset")else 1
    for r in raw:
        a=who[r["digest"]]
        assert len(a)==copies
        for k,(reader,item) in enumerate(a):
            add="other_" if k else ""
            res=answers[reader,item]
            r.update({add+"reader":reader,add+"item":item})
            r.update({add+f:v for f,v in res.items()})
    out.mkdir()
    save(out/"coverage.csv",cov)
    savezip(out/"items.csv.gz",raw)
    return raw


def groups(pairs):
    d=defaultdict(list)
    for a,b in pairs:
        d[a["prefix"]].append((a,b))
    return d


def compare(rows,label,key,field,accept,kind):
    def rates(ps):
        yes=lambda r:all(r[s+field]in accept for s in kind)
        return Counter((yes(a),yes(b))for a,b in ps)
    diff=[(rates(u)[True,False]-rates(u)[False,True])/len(u)for u in groups(rows).values()]
    counts=rates(rows)
    return dict(panel=label,scope=key,reading=field,accept=accept,
          paths=len(rows),actual_only=counts[True,False],other_only=counts[False,True],
          both=counts[True,True],neither=counts[False,False],prefixes=len(diff),
          more=sum(x>0 for x in diff),same=sum(x==0 for x in diff),fewer=sum(x<0 for x in diff),
          equal_weight_difference=f"{mean(diff):.6f}"if diff else "")


def original():
    p,g,_=joined(12)
    lookup={(r["path"],r["arm"]):r for r in g if r["edition"]=="lib"}
    res=[]
    for x in p:
        a,b=(lookup[x["id"],k]for k in ("actual","rival"))
        a["prefix"]=" ".join(x["steps"].split()[:3])
        res.append((a,b))
    return res


def prefix(root):
    out=root/"after-prefix-review"
    z=assess("prefix",out)
    forward={x["path"]:x for x in z if x["arm"]=="actual"}
    words={x["digest"]for x in forward.values()}
    other={x["path"]:x for x in z if x["arm"]=="other"}
    assert len(forward)==len(other)==1285
    pairs=[];info=[];counts=Counter()
    for i,a in forward.items():
        b=other[i]
        counts["same_positions"]+=a["positions"]==b["positions"]
        counts["same_text"]+=a["digest"]==b["digest"]
        if a["digest"]!=b["digest"]:
            pairs.append((a,b))
            if b["digest"]in words:counts["other_found"]+=1
        info.append(dict(path=i,prefix=a["prefix"],same_positions=int(a["positions"]==b["positions"]),
                    same_text=int(a["digest"]==b["digest"]),other_found=int(b["digest"]in words),
                    actual=a["whole"],other=b["whole"],last_actual=a["tail"],last_other=b["tail"]))
    save(out/"comparison.csv",info)
    print("Identical or shared",dict(counts))
    data=[]
    strata=[]
    for label,q,kind in (("both_first",original(),("","new_")),("fixed_nine",pairs,("",))):
        for field in ("whole","tail"):
            for cut in ("Y","YU"):
                focus=["2 5 10","20 2 200"]
                for key in ["all",*focus,"others"]:
                    subset=[(a,b)for a,b in q if key=="all" or a["prefix"]==key
                            or key=="others"and a["prefix"]not in focus]
                    t=compare(subset,label,key,field,cut,kind)
                    data.append(t)
                    if cut=="Y"and field=="whole":print(*t.values())
                for code,ps in sorted(groups(q).items()):
                    strata.append(compare(ps,label,code,field,cut,kind))
    save(out/"summary.csv",data);save(out/"groups.csv",strata)
    controls=[]
    for arm in ("actual","other","plain","shuffle"):
        for field in ("whole","tail"):
            n=Counter(a[field]for a in z if a["arm"]==arm)
            controls.append(dict(arm=arm,reading=field,clear=n["Y"],uncertain=n["U"],broken=n["N"]))
    save(out/"controls.csv",controls)
    keep=[x for x in z if x["arm"]in ("actual","other")and x["whole"]!="N"]
    save(out/"review.csv",keep,list(z[0]))


def extend(root):
    out=root/"after-extend-review"
    rows=assess("extend",out)
    save(out/"review.csv",rows)
    for pair in ("actual","alternate","rival","plain","shuffle"):
        print(pair,Counter((x["whole"],x["other_whole"])for x in rows if x["arm"]==pair))
    for n in (18,24):
        a=[x for x in rows if x["source"]=="1362" and len(listnums(x["positions"]))==n]
        assert len(a)==2 and a[0]["digest"]==a[1]["digest"]


def musk(root):
    out=root/"after-musk-review"
    rows=assess("musk",out)
    # Preserve the votes once per written string and separately by numerical path.
    sites={x["site"]:x for x in load(HERE/"after-musk/locations.csv")}
    for x in rows:
        if x["arm"] in ("actual","rival","mix"):
            x["path"]=string(listnums(sites[x["source"]]["steps"])[:int(x["length"])-6])
        else:x["path"]=x["positions"]
    seen=set();distinct=[]
    for x in rows:
        key=x["edition"],x["arm"],x["path"]
        if key in seen:continue
        seen.add(key);distinct.append(x)
    save(out/"review.csv",distinct)
    table=[]
    for kind,base in (("origins",rows),("paths",distinct)):
        for e,n,a in sorted({(x["edition"],x["length"],x["arm"]) for x in base}):
            group=[x for x in base if (x["edition"],x["length"],x["arm"])==(e,n,a)]
            z=dict(unit=kind,edition=e,n=n,arm=a,count=len(group),different=len({r["digest"]for r in group}))
            for field in ("whole","tail"):
                z[field+"_YY"]=sum(x[field]==x["other_"+field]=="Y" for x in group)
                z[field+"_both_YU"]=sum("N" not in (x[field],x["other_"+field])for x in group)
            table.append(z)
            if kind=="paths" and e=="lib":print(*z.values())
    save(out/"summary.csv",table)


if __name__=="__main__":
    root=Path(sys.argv[1])
    prefix(root);extend(root);musk(root)
