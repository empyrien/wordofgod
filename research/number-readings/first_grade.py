"""Aggregate the preselected readings and compare every continuation with both controls."""
from pathlib import Path
from collections import defaultdict,Counter
import sys
from after import HERE, load, save, readzip, savezip, string, listnums, h
from after_review import responses


def open_answers(src,kind='first'):
    d=HERE/(kind+"-answers");answers={};coverage=[]
    for r in load(src/"packets.csv"):
        reader=r["reader"]
        body=(d/(reader+".psv")).read_text()
        lines=[z.split("|")for z in body.splitlines()]
        assert [int(a[0])for a in lines]==list(range(1,int(r["items"])+1))
        assert all(len(a)==3 and a[1]in ("Y","U","N") and (a[2].strip()or a[1]=="N")for a in lines)
        for i,j,q in lines:answers[reader,i]=dict(whole=j,account=q)
        coverage.append(dict(reader=reader,items=len(lines),request=r["digest"],answer=h(body)))
    return coverage,answers


def graded(panel,kind="first",src=None):
    if src is None:src=HERE/(kind+"-"+panel)
    p=load(src/"packets.csv")
    cov,v=open_answers(src,kind)if panel=="open"else responses(p,HERE/(kind+"-answers"))
    base=readzip(src/"items.csv.gz")
    key=load(src/"key.csv")
    assert set(v)=={(t["reader"],t["item"])for t in key}
    by=defaultdict(list)
    for a in key:by[a["digest"]].append((a["reader"],a["item"]))
    assert set(by)=={t["digest"]for t in base}
    for r in base:
        for k,(reader,item)in enumerate(by[r["digest"]],1):
            for name,label in dict(reader=reader,item=item,**v[reader,item]).items():r[name+str(k)]=label
        r["votes"]=len(by[r["digest"]])
    return cov,base


def opening(dest):
    cov,items=graded("open")
    save(dest/"open-coverage.csv",cov)
    save(dest/"openings.csv",items)
    table=[]
    sums=load(HERE/"first-lookup/counts.csv")
    cross={(r["seed"],r["arm"]):r for r in items}
    assert load(HERE/"first-crosscheck.csv")==load(HERE/"first-lookup/expected.csv")
    for row in sums:
        t=cross[row["id"],row["arm"]]
        assert int(row["n"])==len(listnums(t["positions"]))
        row.update(first=t["whole1"],second=t["whole2"])
    save(dest/"source-counts.csv",sums)
    for code in ["all","ar","fa","ar1","fa1","ar2","fa2","ar3","fa3"]:
        for n in ("4","5","6","any"):
            for arm in ("actual","other"):
                for method in ("letter","word"):
                    z=[r for r in sums if (code=="all"or r["code"].startswith(code))and
                       (n=="any"or r["n"]==n)and arm==r["arm"]and method==r["method"]]
                    clear=[a for a in z if a["first"]==a["second"]=="Y"]
                    table.append(dict(code=code,n=n,arm=arm,method=method,total=len(z),
                              two_yes=len(clear),hits=sum(int(r["hits"])>0 for r in z),
                              yes_hits=sum(int(r["hits"])>0 for r in clear),
                              with_bab=sum(int(r["bb"])>0 for r in z),
                              occurrences=sum(int(r["hits"])for r in z),
                              starts6=sum(int(r["plus6"])for r in z),
                              paths6=sum(int(r["distinct6"])for r in z),
                              paths12=sum(int(r["distinct12"])for r in z)))
    save(dest/"starts.csv",table)


def apply_grade(a,f,cut):
    return all(a[f+str(i)]in cut for i in range(1,a["votes"]+1))


def continuation(which,dest):
    cov,items=graded(which)
    save(dest/(which+"-coverage.csv"),cov)
    savezip(dest/(which+".csv.gz"),items)
    collect=[]
    ranks=[]
    for code in ("all","ar","fa","ar1","ar2","ar3","fa1","fa2","fa3"):
        for k in ("6","12"):
            group=[r for r in items if (code=="all"or r["code"].startswith(code))and r["more"]==k]
            if not group:continue
            lookup={(r["path"],r["arm"]):r for r in group if r["arm"]in ("actual","rival","mix")}
            for field in ("whole","tail"):
                for arm in ("actual","rival","mix","plain","shuffle"):
                    z=[r for r in group if r["arm"]==arm]
                    u=list({r["digest"]:r for r in z}.values())
                    def yes(q,cut):return sum(apply_grade(r,field,cut)for r in q)
                    collect.append(dict(code=code,more=k,reading=field,arm=arm,rows=len(z),
                           clear=yes(z,"Y"),clear_or_unsure=yes(z,"YU"),
                           distinct=len(u),distinct_clear=yes(u,"Y"),distinct_clear_or_unsure=yes(u,"YU")))
                for arm in ("rival","mix"):
                    for threshold in ("Y","YU"):
                        a=[(r,lookup[r["path"],arm])for r in group if r["arm"]=="actual"]
                        c=Counter((apply_grade(t,field,threshold),apply_grade(u,field,threshold))for t,u in a)
                        ranks.append(dict(code=code,more=k,reading=field,control=arm,accept=threshold,paths=len(a),
                              same=sum(t["digest"]==u["digest"] for t,u in a),
                              actual_only=c[True,False],control_only=c[False,True],both=c[True,True],neither=c[False,False]))
    save(dest/(which+"-rates.csv"),collect)
    save(dest/(which+"-pairs.csv"),ranks)
    for a in collect:
        if a["code"]=="all" and a["reading"]=="whole":print(which,*a.values())
    if which=="six":save(dest/"six-reviewed.csv",items)


if __name__=="__main__":
    root=Path(sys.argv[1]);root.mkdir()
    opening(root)
    for panel in sys.argv[2:] or ("six","next","more"):continuation(panel,root)
