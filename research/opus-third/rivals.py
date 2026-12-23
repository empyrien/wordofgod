"""Two contests per decision. See rivals-plan.md.
python3 -B rivals.py trial NEW.json
"""
from collections import defaultdict,Counter
from itertools import combinations, permutations
from pathlib import Path
import sys
from order_check import load,encoded,put

IDX=(0,1,2)


def decide(rows):
    all_rows=defaultdict(dict)
    concordant=Counter()
    for label,r in rows.items():
        a,b=r["votes"]
        i=r["start"]
        j,k=r["options"]
        assert j<k and (j,k) not in all_rows[i]
        ok=not(a["issues"] or b["issues"])
        agreed=a["literal"] if ok and a["literal"]==b["literal"] else None
        all_rows[i][j,k]=(agreed,label)
        if ok and agreed is not None:
            concordant[i,agreed]+=1
    assert len(all_rows)==3 and all(len(h)==3 for h in all_rows.values())
    won=[(i,j) for (i,j),n in sorted(concordant.items()) if n==2]
    assert len(set(i for i,j in won))==len(won)
    endings=Counter(j for i,j in won)
    unique=[(i,j) for i,j in won if endings[j]==1]
    return won,unique,all_rows


def explain(rows):
    out={}
    stats=Counter()
    local,unique,all_rows=decide(rows)
    for i,pairs in all_rows.items():
        for (j,k),(v,label) in pairs.items():
            if v is None or v==i:
                continue
            when="present" if i in (j,k) else "absent"
            tests=[(h,q) for arms,(h,q) in pairs.items() if arms!=(j,k) and v in arms]
            (again,second),=tests
            remains=again==v
            assert remains==((i,v) in local)
            stats[when+" mistakes"]+=1
            stats[when+" persist"]+=remains
            def sense(key):
                item=rows[key]
                # JSON serialization made keys in read strings
                return {s:[z["read"].get(str(s)) for z in item["votes"]] for s in item["options"]}
            chosen=sense(label)
            rival=(j+k)-v
            assert chosen[v]==["yes","yes"]
            stats[when+" rival yes twice"]+=chosen[rival]==["yes","yes"]
            stats[when+" rival disagreement"]+=chosen[rival][0]!=chosen[rival][1]
            out[label]=dict(start=i,wrong=v,status=when,rival=rival,read=chosen,
                            comparison=second,other=again,other_read=sense(second),persistent=remains)
    return dict(local=local,unique=unique,errors=out,events=stats)


def totals(entries):
    counts={}
    for key in ("local","unique"):
        d=Counter()
        for e in entries:
            got=e[key]
            right=sum(i==j for i,j in got)
            d["available"]+=3
            d["picked"]+=len(got)
            d["right"]+=right
            d["false"]+=len(got)-right
            d["correct choices "+str(right)]+=1
            d["any error"]+=int(len(got)>right)
            d["two without error"]+=len(got)==right==2
            d["any collision"]+=len(set(j for i,j in got))<len(got)
        counts[key]=d
    events=Counter()
    for e in entries:
        events.update(e["events"])
    return dict(triples=len(entries),errors=events,decisions=counts)


def test():
    for targets in (*permutations(IDX),(1,1,1),(1,1,2),(0,0,2)):
        rows={}
        for i in IDX:
            for pair in combinations(IDX,2):
                v=targets[i] if targets[i] in pair else None
                rating=dict(issues=[],literal=v,read={str(j):"yes" for j in pair})
                rows[str(len(rows))]=dict(votes=[rating,rating],options=pair,start=i)
        answers=explain(rows)
        assert answers["local"]==list(enumerate(targets))
        assert answers["unique"]==[(i,j) for i,j in enumerate(targets) if targets.count(j)==1]
        assert len(answers["errors"])==2*sum(i!=j for i,j in enumerate(targets))
        for row in rows.values():
            row["votes"][0].update(issues=["defect"])
        assert not explain(rows)["local"]


def run(trial,out):
    answers=load(trial/"offers-final.json")
    keys=load(trial/"three/cases.json")
    entries={}
    for q,e in answers["entries"].items():
        part=explain(e["trials"])
        entries[q]=dict(part,clean=e["literal"]["clean"],
                        flagged=e["recognized"] or e["recall"],
                        pins=[s["pin"] for s in keys[q]["sources"]])
    sets={}
    for name,strict,unseen in (("all",False,False),("clean",True,False),
                                ("no_report",False,True),("clean_no_report",True,True)):
        sets[name]=totals([e for e in entries.values() if (e["clean"] or not strict) and not(e["flagged"] and unseen)])
    for arm in ("present","absent"):
        assert sets["all"]["errors"][arm+" mistakes"]==answers["totals"]["all"]["literal"]["offers"].get(arm+" false",0)
    print(sets["all"])
    put(out,encoded(dict(entries=entries,totals=sets)))


if __name__=="__main__":
    test()
    if len(sys.argv)>1:
        run(*map(Path,sys.argv[1:]))
