"""Join a second panel to its first assessment by the exact displayed text."""
import sys
from pathlib import Path
from collections import Counter
from after import HERE, h, load, readzip, save, savezip, listnums, LIMITS
from after_review import responses, get
from after_again import select


def summary(arm,labels,items,field,scope,cut,edition):
    def base(z):
        a=Counter((r[field],r["new_"+field])for r in z)
        return [len(z),sum(r["new_"+field]=="Y"for r in z),
                sum(r["new_"+field]=="U" for r in z),a["Y","Y"],
                sum(i for (x,y),i in a.items()if x!="N"and y!="N")]
    nums=base(items)
    uniq=base(list({r["digest"]:r for r in items}.values()))
    return dict(edition=edition,source=scope,cut=cut,arm=arm,field=field,
                **dict(zip(labels,nums)),**dict(zip(["distinct_"+i for i in labels],uniq)))


def joined(n):
    d=HERE/f"after-again{n}"
    paths,_,_=get(n)
    old=readzip(HERE/f"after-review{n}/items.csv.gz")
    group=select(n,old)
    key={a["digest"]:(a["reader"],a["item"]) for a in load(d/"key.csv")}
    cov,results=responses(load(d/"packets.csv"),HERE/"after-answers")
    assert set(key.values())==set(results) and set(key)=={r["digest"]for r in group}
    for r in group:
        rid,i=key[r["digest"]]
        r.update(new_reader=rid,new_item=i)
        r.update({"new_"+k:v for k,v in results[rid,i].items()})
    return paths,group,cov


def main(n,out):
    out.mkdir()
    paths,group,cov=joined(n)
    save(out/"coverage.csv",cov)
    savezip(out/"items.csv.gz",group)
    save(out/"review.csv",[r for r in group if
         (r["arm"]in ("actual","rival","mix")and (r["new_whole"]!="N"or n==18))or r["arm"]=="neighbor"],list(group[0]))
    lookup={(r["edition"],r["path"],r["arm"]):r for r in group}
    labels=["rows","second_Y","second_U","both_Y","both_YU"]
    agg=[];pairs=[]
    for edition in ("lib","pi"):
        for cut in LIMITS:
            for origin in ("all","BB","BH","one_paragraph","new_first_six"):
                def within(x):
                    if int(x["last"])>cut:return False
                    if origin=="BB":return int(x["bb"])>0
                    if origin=="BH":return int(x["cases"])>int(x["bb"])
                    if origin=="one_paragraph":return int(x["same_para"])>0
                    if origin=="new_first_six":return x["previous"]=="0"
                    return True
                ids=[r["id"]for r in paths if within(r)]
                chosen=[j for j in ids if (edition,j,"actual")in lookup]
                if n==12:assert ids==chosen
                arms=("actual","rival","mix")if n==12 else ("actual","rival")
                for field in ("whole","tail"):
                    for arm in arms:
                        items=[lookup[edition,j,arm] for j in chosen]
                        agg.append(summary(arm,labels,items,field,origin,cut,edition))
                    for alt in arms[1:]:
                        for req in ("Y","YU"):
                            for panel in ("second","both"):
                                def ok(j,arm):
                                    r=lookup[edition,j,arm]
                                    return r["new_"+field]in req and(panel=="second"or r[field]in req)
                                c=Counter((ok(j,"actual"),ok(j,alt))for j in chosen)
                                pairs.append(dict(edition=edition,source=origin,cut=cut,field=field,
                                     other=alt,accept=req,panel=panel,available=len(ids),reviewed=len(chosen),
                                     actual_only=c[True,False],other_only=c[False,True],
                                     both=c[True,True],neither=c[False,False]))
        for arm in ("plain","shuffle","neighbor"):
            a=[r for r in group if r["arm"]==arm and r["edition"]==edition]
            if not a:continue
            for field in ("whole","tail"):
                agg.append(summary(arm,labels,a,field,"checks","",edition))
    save(out/"summary.csv",agg)
    save(out/"pairs.csv",pairs)
    for a in agg:
        if a["source"]in ("checks","all")and a["edition"]=="lib" and a["field"]=="whole":
            print(n,a["cut"],a["arm"],*(a[k] for k in labels))


def chain(out):
    """Connect each 18-word continuation to the corresponding 12-word prefix."""
    start,first,_=joined(12)
    end,second,_=joined(18)
    earlier={listnums(a["steps"]):a["id"]for a in start}
    lookup={(r["edition"],r["path"],r["arm"]):r for r in first}
    paths={p["id"]:p for p in end}
    rows=[]
    for r in second:
        if r["arm"]not in ("actual","rival"):continue
        p=paths[r["path"]]
        earlier_id=earlier[listnums(p["steps"])[:6]]
        a=lookup[r["edition"],earlier_id,r["arm"]]
        assert listnums(r["positions"])[:12]==listnums(a["positions"])
        rows.append(dict(edition=r["edition"],arm=r["arm"],id12=earlier_id,id18=r["path"],
                         sources=p["source_ids"],first12=a["whole"],repeat12=a["new_whole"],
                         first18=r["whole"],repeat18=r["new_whole"],positions=r["positions"]))
    save(out/"chains.csv",rows)


if __name__=="__main__":
    root=Path(sys.argv[1])
    for n in (12,18):main(n,root/f"after-agree{n}")
    chain(root/"after-agree18")
