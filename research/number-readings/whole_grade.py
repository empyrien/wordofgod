"""Identify the joined readings without counting copied source phrases as new votes."""
from collections import Counter
from pathlib import Path
import sys
from after import HERE, load, save, savezip, readzip, listnums
from first_grade import graded, apply_grade


def yes(r,cut="Y",field="whole"):return apply_grade(r,field,cut)


def run(kind,out):
    cov,rows=graded("read",kind)
    out.mkdir()
    save(out/"coverage.csv",cov)
    assert all(r["votes"]==2 for r in rows)
    for r in rows:
        if int(r["more"])==0 and int(r["n"])<=6:
            assert all(r["whole"+j]==r["tail"+j]for j in ("1","2")),(r["reader1"],r["item1"])
    savezip(out/"items.csv.gz",rows)
    op=[r for r in rows if r["more"]=="0"]
    save(out/"openings.csv",op)
    key={(r["seed"],r["arm"]):r for r in op}
    summary=[]
    counts=load(HERE/(kind+"-lookup")/"counts.csv")
    for n,method,arm in sorted({(x["n"],x["method"],x["arm"])for x in counts}):
        subset=[x for x in counts if (x["n"],x["method"],x["arm"])==(n,method,arm)]
        def ok(x):return yes(key[x["id"],"opening"if arm=="actual"else "other"])
        summary.append(dict(n=n,arm=arm,method=method,total=len(subset),clear=sum(map(ok,subset)),
            hits=sum(int(r["hits"])>0 for r in subset),matched_clear=sum(int(r["hits"])>0 and ok(r)for r in subset),
            with_bab=sum(int(r["bb"])>0 for r in subset),sites=sum(int(r["hits"])for r in subset),
            next6=sum(int(r["distinct6"])for r in subset),next12=sum(int(r["distinct12"])for r in subset)))
    save(out/"starts.csv",summary)
    table=[]
    for n,a in sorted({(r["more"],r["arm"])for r in rows}):
        kindrows=[r for r in rows if r["more"]==n and r["arm"]==a]
        for how in ["all",*sorted({r["n"]for r in kindrows})]:
            z=[r for r in kindrows if how=="all" or r["n"]==how]
            rec=dict(more=n,arm=a,n=how,paths=len(z),texts=len({x["digest"]for x in z}),
                clear=sum(map(yes,z)),possible=sum(yes(x,"YU")for x in z),
                tail_clear=sum(yes(x,field="tail")for x in z),
                either_clear=sum("Y"in (x["whole1"],x["whole2"])for x in z))
            table.append(rec)
            if how=="all":print(*rec.values())
    save(out/"summary.csv",table)
    paths={r["path"]:r for r in readzip(HERE/(kind+"-lookup")/"paths.csv.gz")if r["arm"]=="actual"}
    main=[x for x in rows if x["arm"]in ("actual","rival","mix")]
    by={(r["path"],r["arm"]):r for r in main}
    assert len(main)==3*len(paths)
    short={(r["id"],r["method"],r["steps"]):r["path"]for r in paths.values()if r["more"]=="6"}
    for r in main:
        p=paths[r["path"]]
        prior=short[r["seed"],p["method"]," ".join(p["steps"].split()[:6])]
        base=by[prior,r["arm"]]
        assert listnums(r["positions"])[:int(r["n"])+6]==listnums(base["positions"])
        r.update(prior=prior,earlier=base["whole1"]+base["whole2"],total=p["total"],bb=p["bb"])
    flagged=[r for r in main if yes(r,"YU")]
    save(out/"flagged.csv",flagged,list(main[0]))
    paired=[]
    for more in ("6","12"):
        for arm in ("rival","mix"):
            for cut in ("Y","YU"):
                def counts(prefix):
                    ps=[(r,by[r["path"],arm])for r in main if r["more"]==more and r["arm"]=="actual"and
                        (prefix=="all"or r["seed"]==prefix)]
                    t=Counter((yes(a,cut),yes(b,cut))for a,b in ps)
                    return dict(more=more,arm=arm,cut=cut,seed=prefix,count=len(ps),
                                identical=sum(x["digest"]==y["digest"]for x,y in ps),
                                actual_only=t[True,False],other_only=t[False,True],
                                both=t[True,True],neither=t[False,False],
                                clear_at_both_lengths=sum(yes(a,cut)and all(i in cut for i in a["earlier"])for a,b in ps))
                paired.extend(counts(k)for k in ["all",*sorted({r["seed"]for r in main},key=int)])
    save(out/"pairs.csv",paired)


if __name__=="__main__":run(sys.argv[1],Path(sys.argv[2]))
