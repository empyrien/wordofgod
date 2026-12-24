"""Compare repeated judgments and link each long path to its six-step beginning."""
from pathlib import Path
from collections import Counter
import sys
from after import HERE, save, savezip, readzip, listnums
from first_grade import graded

PAIR=("actual","rival")


def combine(out):
    coverage=[];controls=[];items=[]
    for name in ("next","more"):
        cov,again=graded("repeat-"+name)
        coverage.extend(cov)
        base=graded(name)[1]
        repeats={(r["path"],r["arm"]):r for r in again if r["arm"] in PAIR}
        chosen={r["path"]for r in base if r["arm"]in PAIR and r["whole1"]!="N"}
        assert set(repeats)=={(i,a)for i in chosen for a in PAIR}
        for r in base:
            if r["arm"]not in PAIR:continue
            a=repeats.get((r["path"],r["arm"]))
            if a:
                assert r["digest"]==a["digest"] and r["positions"]==a["positions"]
            for k in ("whole","tail","reader","item","account"):
                r[k+"2"]=a[k+"1"]if a else ""
            r["votes"]=2 if a else 1
            items.append(r)
        controls.extend(r for r in again if r["arm"]not in PAIR)
    items.extend(r for r in graded("six")[1]if r["arm"]in PAIR)
    save(out/"coverage.csv",coverage);save(out/"repeated-controls.csv",controls)
    paths={r["path"]:r for r in readzip(HERE/"first-lookup/paths.csv.gz")if r["arm"]=="actual"}
    short={(r["seed"],paths[r["path"]]["steps"],r["arm"]):r for r in items if r["more"]=="6"}
    assert len(paths)*2==len(items)
    for r in items:
        a=paths[r["path"]]
        prior=short[r["seed"]," ".join(a["steps"].split()[:6]),r["arm"]]
        assert listnums(r["positions"])[:6+int(r["n"])]==listnums(prior["positions"])
        r.update(prior=prior["path"],earlier=prior["whole1"]+prior["whole2"],origins=a["total"],bab=a["bb"])
    savezip(out/"items.csv.gz",items)
    focus=[r for r in items if r["whole1"]!="N" or r["whole2"]not in ("N","")]
    save(out/"flagged.csv",focus)
    return items


def count(items):
    rows=[]
    for scope in ("all","ar","fa","ar1","ar2","ar3","fa1","fa2","fa3","4","5","6","except51-62"):
        for more in ("6","12"):
            sel=[x for x in items if x["more"]==more and (scope=="all"or x["code"].startswith(scope)or
                     x["n"]==scope or scope=="except51-62" and x["seed"]not in ("51","62"))]
            if not sel:continue
            groups={(x["path"],x["arm"]):x for x in sel}
            pairs=[(a,groups[a["path"],"rival"])for a in sel if a["arm"]=="actual"]
            assert all(a["votes"]==b["votes"]for a,b in pairs)
            for rule in ("Y","YU"):
                def ok(a):return a["whole1"]in rule and a["whole2"]!="" and a["whole2"]in rule
                def earlier(a):return len(a["earlier"])==2 and all(i in rule for i in a["earlier"])
                c=Counter((ok(a),ok(b))for a,b in pairs)
                summary=dict(scope=scope,more=more,threshold=rule,paths=len(pairs),
                            paired=sum(a["votes"]==2 for a,b in pairs),
                            unchanged=sum(a["digest"]==b["digest"]for a,b in pairs),
                            actual=sum(ok(a)for a,b in pairs),rival=sum(ok(b)for a,b in pairs),
                            actual_only=c[True,False],rival_only=c[False,True],both=c[True,True],
                            neither=c[False,False],earlier_actual=sum(earlier(a)for a,b in pairs),
                            earlier_rival=sum(earlier(b)for a,b in pairs),both_lengths_actual=sum(ok(a)and earlier(a)for a,b in pairs),
                            both_lengths_rival=sum(ok(b)and earlier(b)for a,b in pairs),
                            seeds=len({a["seed"]for a,b in pairs if ok(a)}),other_seeds=len({b["seed"]for a,b in pairs if ok(b)}))
                if scope=="all":print(*summary.values())
                rows.append(summary)
    return rows


if __name__=="__main__":
    root=Path(sys.argv[1]);root.mkdir()
    records=combine(root)
    save(root/"summary.csv",count(records))
