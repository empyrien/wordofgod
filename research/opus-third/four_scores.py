"""First answers only. See four-plan.md.
python3 -B four_scores.py trial/quartets/seven NEW.json
Repeat for trial/quartets/six. No decision changes if a new copy is found.
"""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, permutations, product
from math import comb
from pathlib import Path
import sys

import four
import choices
import offers as g
from order_check import digest,encoded,put,load

ALL=tuple(range(4))
MAPS=list(permutations(ALL))


def memory(obj,sources,controls,answer):
    flagged=bool(answer and answer.get("recognition")=="yes")
    fill=(answer.get("eight") or "").strip() if answer else ""
    supplied=choices.words(fill.split()) if fill and fill!="NONE" else ()
    missing=not fill or None in answer or answer.get("recognition") not in ("yes","no")
    if "control" in obj:
        hit=0
        vectors=[controls[obj["control"]]["answer"]]
    else:
        hit=obj["start"]
        vectors=sources[obj["case"]]["right"]
    found=[[j for j,t in enumerate(vectors) if supplied[:n]==choices.words(t[:n])] for n in (4,8)]
    return dict(recognized=flagged,missing=missing,length=len(supplied),start=hit,
                four=found[0],eight=found[1])


def read(folder,cases):
    panels=folder/"offers"
    sources=folder/"offer-reads"
    assignment=load(panels/"assignment.json")
    assert assignment["keys"]==digest((folder/"cases.json").read_bytes())
    keys=assignment["panels"]
    controls=assignment["controls"]
    assert set(controls)=={"C"+str(i) for i in four.FAMILIAR}
    ratings=defaultdict(lambda:defaultdict(list))
    seen=defaultdict(list)
    files={}
    built=four.design(cases,controls)
    assert set(keys)==set(built)
    for name,hand in built.items():
        panel=keys[name]
        assert hand==panel["items"]
        data=four.give(cases,controls,name,hand,assignment["width"])
        assert data==(panels/(name+".txt")).read_bytes() and digest(data)==panel["sha256"]
        test=panel["kind"]=="comparison"
        filename=sources/(name+".csv")
        answers=g.rows(filename,g.FIELDS if test else g.RECALL,hand)
        if filename.exists():
            files[name]=digest(filename.read_bytes())
        for tag,q in hand.items():
            a=answers.get(tag)
            key=q.get("case",q.get("control"))
            info=dict(panel=name,row=tag,rep=q["rep"])
            if test:
                rec=choices.classify(cases[key],q,a)
                p=tuple(sorted(q["options"]))
                ratings[key][(q["start"],*p)].append(dict(rec,**info,order=q["options"]))
            else:
                seen[key].append(dict(memory(q,cases,controls,a),**info))
    assert set(ratings)==set(cases)
    return ratings,seen,files


def outcome(votes):
    pairs={}
    for (i,a,b),(x,y) in sorted(votes.items()):
        assert x["order"]==y["order"][::-1] and x["rep"]==0 and y["rep"]==1
        valid=not(x["issues"] or y["issues"])
        pick=choices.certify([x,y],"literal") if valid else None
        assert pick is None or pick in (a,b)
        pairs[i,a,b]=dict(start=i,options=[a,b],votes=[x,y],valid=valid,pick=pick)
    assert len(pairs)==24
    return pairs


def menus(pairs):
    # Define every decision before joining to any answer.
    table={}
    for i,d in product(ALL,repeat=2):
        sub=[q for (h,a,b),q in pairs.items() if i==h and d not in (a,b)]
        assert len(sub)==3
        wins=Counter(q["pick"] for q in sub if q["pick"] is not None)
        best=[n for n,v in wins.items() if v==2]
        assert len(best)<=1
        table[i,d]=dict(start=i,dropped=d,pick=best[0] if best else None,
                        incomplete=any(not q["valid"] for q in sub))
    return table


def concurrent(table):
    grouped={}
    for skip,d in product(ALL,repeat=2):
        data=[t for (i,j),t in table.items() if i!=skip and d==j]
        assert len(data)==3
        tally=Counter(t["pick"] for t in data if t["pick"] is not None)
        resolved=[]
        for r in data:
            w=r["pick"]
            resolved.append(dict(r,collision=tally[w]>1,kept=None if tally[w]>1 else w))
        grouped[skip,d]=resolved
    return grouped


def pressure(table):
    """How many other openings support that same winner against both of the same rivals?"""
    findings=[]
    for i in ALL:
        w=table[i,i]["pick"]
        if w is not None:
            matches=[j for j in ALL if j!=i and table[j,i]["pick"]==w]
            findings.append(dict(start=i,wrong=w,other=matches,includes_own=w in matches))
    return findings


def allkeys(table):
    return [sum(table[i,d]["pick"] is not None for i,d in enumerate(m)) for m in MAPS]


def exact(samples):
    counts=Counter({0:1})
    observed=0
    for values in samples:
        assert len(values)==24
        observed+=values[0]
        after=Counter()
        for i,p in counts.items():
            for j,q in Counter(values).items():
                after[i+j]+=p*q
        counts=after
    size=24**len(samples)
    assert sum(counts.values())==size
    lower=sum(v for k,v in counts.items() if k<=observed)
    return dict(observed=observed,ways=size,at_most=lower,tail=lower/size,
                mean=sum(k*n for k,n in counts.items())/size,counts=counts)


def safety(errors,n):
    if n==0 or errors>=n:
        return dict(errors=errors,n=n,upper95=1 if n else None,below=False)
    def cdf(p):
        return sum(comb(n,k)*p**k*(1-p)**(n-k) for k in range(errors+1))
    lo,hi=0.,1.
    for _ in range(65):
        mid=(lo+hi)/2
        if cdf(mid)>0.05:
            lo=mid
        else:
            hi=mid
    return dict(errors=errors,n=n,upper95=hi,below=cdf(Fraction(1,5))<Fraction(1,20))


def add(c,r,select):
    i,d,w=r["start"],r["dropped"],r[select]
    if i==d:
        c["absent"]+=1
        c["false"]+=w is not None
    else:
        c["present"]+=1
        c["wrong"]+=w is not None and i!=w
        c["correct"]+=w==i
    c["incomplete"]+=int(r["incomplete"])


def trial_stats(pairs):
    c=Counter()
    for (i,a,b),row in pairs.items():
        got=row["pick"]
        side="present" if i in (a,b) else "absent"
        c[side]+=1
        c[side+" wrong"]+=got is not None and got!=i
        c[side+" correct"]+=got==i
        c[side+" open"]+=got is None
        c[side+" bad"]+=not row["valid"]
        for j in (a,b):
            code="genuine" if i==j else "borrowed"
            c[code+" offered"]+=1
            c[code+" read"]+=all(v["read"].get(j)=="yes" for v in row["votes"])
    return c

def each(x,answers,memory,reused):
    assert sorted(v["start"] for v in memory)==sorted(ALL*2)
    pairs=outcome(answers)
    tab=menus(pairs)
    joined=concurrent(tab)
    flags=Counter()
    flags["recognition"]=sum(y["recognition"]=="yes" for v in pairs.values() for y in v["votes"])
    flags["recognition"]+=sum(v["recognized"] for v in memory)
    for size in ("four","eight"):
        flags["true "+size]=sum(v["start"] in v[size] for v in memory)
        flags["other "+size]=sum(any(y!=v["start"] for y in v[size]) for v in memory)
    flags["memory missing"]=sum(v["missing"] for v in memory)
    clean=not reused and all(z["valid"] for z in pairs.values())
    admit=clean and not(flags["recognition"] or flags["true four"] or flags["memory missing"])
    stats={k:Counter() for k in ("before","complete","mixed","collisions")}
    lost=stats["collisions"]
    for r in tab.values():
        add(stats["before"],r,"pick")
    for i in ALL:
        true_count=sum(tab[i,d]["pick"]==i for d in ALL if d!=i)
        assert true_count in (0,1,3)
    for (omit,d),rows in joined.items():
        c=stats["complete" if omit==d else "mixed"]
        for r in rows:
            add(c,r,"kept")
            if r["collision"]:
                if r["start"]==d:
                    lost["false removed"]+=1
                else:
                    lost["correct removed" if r["pick"]==r["start"] else "wrong removed"]+=1
            if r["start"]==d and r["pick"] is not None:
                a="owner omitted" if omit==r["pick"] else "owner retained"
                lost[a]+=1
                lost[a+" kept"]+=r["kept"] is not None
    def adverse(i):
        r=tab[i,i]
        return bool(reused or r["incomplete"] or r["pick"] is not None)
    bad=[i for i in ALL if adverse(i)]
    sentinel=x["sentinel"]
    return dict(pairs=list(pairs.values()),decisions=list(tab.values()),control=list(joined.values()),
                clean=clean,without_flags=admit,flag_counts=flags,recall=memory,reused=reused,
                statistics=stats,comparisons=trial_stats(pairs),sentinel=sentinel,
                adverse=bad,sentinel_error=adverse(sentinel),all_keys=allkeys(tab),pressure=pressure(tab))


def summary(entries,control):
    n=len(entries)
    z=defaultdict(Counter)
    for v in entries:
        for label,c in v["statistics"].items():
            z[label].update(c)
        z["offers"].update(v["comparisons"])
        z["flags"].update(v["flag_counts"])
    b,c,m=z["before"],z["complete"],z["mixed"]
    assert b["absent"]==4*n and b["present"]==12*n
    assert c["absent"]==0 and c["present"]==12*n
    assert m["absent"]==12*n and m["present"]==24*n
    label=exact([v["all_keys"] for v in entries])
    assert label["observed"]==b["false"]
    fail=sum(len(v["adverse"]) for v in entries)
    touched=sum(bool(v["pressure"]) for v in entries)
    protect=safety(sum(v["sentinel_error"] for v in entries),n)
    # For an incomplete group, correct decisions cannot support passing.
    good=sum(v["statistics"]["complete"]["correct"] for v in entries if v["clean"])
    effective=sum(v["clean"] for v in entries)
    criteria=dict(enough=effective>=14,small=bool(n and 10*fail<=4*n),
                  coverage=bool(n and good*10>=3*12*n),
                  precision=bool(good and good*10>=9*(c["correct"]+c["wrong"])),
                  controls=control>=6,bound=protect["below"])
    more=Counter()
    for e in entries:
        for event in e["pressure"]:
            more["errors"]+=1
            more["own"]+=event["includes_own"]
            more["other"]+=bool(event["other"])
    return dict(n=n,verified=effective,measurements=z,reference=label,adverse=fail,
                groups_with_false=touched,pressure=more,sentinel=protect,criteria=criteria,
                clears_all=all(criteria.values()))


def run(d,out):
    cases=load(d/"cases.json")
    records=load(d/"positions.json")["sets"]
    assert set(records)==set(cases)
    ratings,mem,files=read(d,cases)
    checks={k:v for k,v in mem.items() if k not in cases}
    assert len(checks)==(8 if cases else 0) and all(len(x)==2 for x in checks.values())
    controls=sum(any(r["four"] and not r["missing"] for r in t) for t in checks.values())
    details={}
    for k,x in cases.items():
        reused=any(y["found"] and y["left"]!=y["right"] for y in records[k])
        details[k]=each(x,ratings[k],mem[k],reused)
    groups={"all":list(details.values()),"unflagged":[v for v in details.values() if v["without_flags"]]}
    for author in ("BB","BH"):
        groups[author]=[v for k,v in details.items() if cases[k]["author"]==author]
    tabs={k:summary(v,controls) for k,v in groups.items()}
    result=tabs["all"]
    for k in ("before","complete","mixed"):
        print(k,dict(result["measurements"][k]))
    print("checks",dict(result["criteria"]),controls,result["sentinel"],result["reference"]["tail"])
    put(out,encoded(dict(entries=details,controls=checks,recalled=controls,files=files,scores=tabs)))


def invented():
    def test(pick):
        fake={(i,*p):[dict(order=list(p)[::1-2*r],rep=r,issues=[],literal=pick(i,p),
                           recognition="no",read={a:"yes" for a in p}) for r in (0,1)]
              for i,p in four.TEST}
        memory=[dict(start=i,recognized=False,missing=False,four=[],eight=[]) for i in ALL*2]
        return each({"sentinel":1},fake,memory,False)
    a=test(lambda i,p:i if i in p else None)
    assert Counter(a["all_keys"])=={0:1,2:6,3:8,4:9}
    r=summary([a],8)
    assert r["reference"]["tail"]==1/24
    assert r["measurements"]["complete"]["correct"]==12
    b=test(lambda i,p:i if i in p else 0 if i==3 and 0 in p else None)
    assert b["statistics"]["before"]["false"]==1
    assert b["statistics"]["collisions"]["false removed"]==2
    assert b["statistics"]["collisions"]["correct removed"]==2
    assert b["statistics"]["collisions"]["owner omitted kept"]==1
    assert b["statistics"]["mixed"]["false"]==1
    c=test(lambda i,p:None)
    assert not summary([c]*24,8)["clears_all"]
    assert summary([a]*14,8)["clears_all"]
    assert not summary([a]*13,8)["clears_all"]
    assert safety(1,22)["below"] and not safety(1,21)["below"]
    assert not summary([],8)["clears_all"]
    print("invented menu, collisions and reference checks passed")


if __name__=="__main__":
    invented()
    if len(sys.argv)>1:
        run(*map(Path,sys.argv[1:]))
