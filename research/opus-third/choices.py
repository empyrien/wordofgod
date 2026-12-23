"""Score the offers after sealing every reply. See absent-plan.md.
python3 -B choices.py
python3 -B choices.py score CASE_DIR ATTESTATIONS PANELS REPLIES NEW.json
python3 -B choices.py comments PANEL_DIR REPLY_DIR NEW.json
"""
import csv
import sys
from pathlib import Path
from itertools import combinations,permutations
from collections import Counter,defaultdict

from order_check import load,encoded,put,digest
import offers as g
from study import normalize

TRUE=(0,1,2)
PERMS=tuple(permutations(TRUE))
KINDS=("literal","relaxed","structural")
RELATIONS={"agreement","dependency","reference","meaning"}


def words(sequence):
    return tuple(normalize(x) for x in sequence)


def classify(case,obj,row):
    why=set()
    ok=row and not (None in row or None in row.values())
    choice=(row.get("pick") or "").strip() if row else ""
    digit=choice in ("1","2")
    which=obj["options"][int(choice)-1] if digit else None
    v=dict(choice=choice,relaxed=which,recognition=(row or {}).get("recognition","missing"),
           relation=(row or {}).get("relation","missing"),read={},evidence={},literal=None,structural=None)
    if not ok:
        return dict(v,issues=["absent or damaged row"])
    if row["recognition"] not in ("yes","no"):
        why.add("recognition")
    if choice!=row["pick"] or choice not in ("1","2","neither","uncertain"):
        why.add("choice")
    if (digit and row["relation"] not in RELATIONS) or (not digit and row["relation"]!="none"):
        why.add("relation")
    outer=case["left"][obj["start"]]
    for j in ("1","2"):
        end=obj["options"][int(j)-1]
        tail=case["right"][end]
        kind=row["evidence"+j]
        possible=row["readable"+j]
        v["read"][end]=possible
        v["evidence"][end]=kind
        if kind not in ("none","link","conflict") or possible not in ("yes","no","uncertain"):
            why.add("option labels")
        if not row["explanation"+j].strip():
            why.add("explanation")
        for label,side in (("A",outer),("end",tail)):
            num=row["number_in_"+label+j]
            word=row["word_in_"+label+j]
            if kind=="none":
                if num or word:
                    why.add("extraneous fields")
            elif not (num.isdecimal() and 1<=int(num)<=32 and side[int(num)-1]==word):
                why.add("word or number mismatch")
        if choice==j and (kind!="link" or possible!="yes"):
            why.add("link not demonstrated")
        if choice=="neither" and kind!="conflict":
            why.add("neither without conflicts")
    if not why:
        v["literal"]=which
        if row["relation"] in ("agreement","dependency","reference"):
            v["structural"]=which
    return dict(v,issues=sorted(why))


def certify(votes,policy):
    a,b=[x[policy] for x in votes]
    return a if a is not None and a==b else None


def joint(trials,policy,key=TRUE,reused=False):
    """One whole-triple decision, based on the nine offers made twice each."""
    counts=Counter()
    correct=[0]*3
    false=False
    missing=False
    taken=Counter()
    for row in trials:
        i=row["start"]
        ends=row["options"]
        offered=key[i] in ends
        arm="present" if offered else "absent"
        counts[arm]+=1
        vv=row["votes"]
        invalid=any(x["issues"] for x in vv)
        rejected=invalid
        if policy=="relaxed":
            rejected=any(x["choice"] not in ("1","2","neither","uncertain") for x in vv)
        missing|=rejected
        outcome=certify(vv,policy)
        if outcome is not None:
            assert outcome in ends
            taken[outcome]+=1
            if outcome==key[i]:
                decision="correct"
                correct[i]+=1
            else:
                decision="false"
                false=True
        elif rejected:
            decision="invalid"
        elif vv[0]["choice"]==vv[1]["choice"] and vv[0]["choice"] in ("neither","uncertain"):
            decision=vv[0]["choice"]
        elif any(x[policy] is not None for x in vv):
            decision="split"
        else:
            decision="other abstention"
        counts[arm+" "+decision]+=1
    assert counts["absent"]==3 and counts["present"]==6
    pairs=correct.count(2)
    status="false" if false else ("incomplete" if (missing or reused) else ("recovered" if pairs>=2 else "open"))
    return dict(status=status,score=int(status=="recovered")-int(status=="false"),
                clean=not (missing or reused),all_three=pairs==3 and status=="recovered",
                covered=correct,by_end=[taken[j] for j in range(3)],offers=counts)


def exact(distributions,obs):
    counts=Counter({0:1})
    for row in distributions:
        assert len(row)==6 and set(row)<={-1,0,1}
        new=Counter()
        for a,n in counts.items():
            for b in row:
                new[a+b]+=n
        counts=new
    ways=6**len(distributions)
    assert sum(counts.values())==ways
    numerator=sum(v for k,v in counts.items() if k>=obs)
    return dict(possibilities=ways,at_least=numerator,p=numerator/ways,score=obs,
                distribution={str(i):f for i,f in sorted(counts.items())})


def aggregate(results,policy):
    labels=Counter()
    author=Counter()
    offers=Counter()
    complete=0
    scores=[]
    observed=0
    for entry in results:
        stat=entry[policy]
        labels[stat["status"]]+=1
        if stat["clean"]:
            author[entry["author"]]+=1
        complete+=stat["all_three"]
        offers.update(stat["offers"])
        scores.append(stat["reference"])
        observed+=stat["score"]
    n=len(results)
    assert n==sum(labels.values())
    enough=sum(author.values())>=12 and min(author[k] for k in ("BB","BH"))>=4
    passes=enough and 2*labels["recovered"]>=n and 10*(labels["false"]+labels["incomplete"])<=n
    return dict(n=n,complete_by_author=author,status=labels,all_three=complete,enough=enough,
                passes=passes,offers=offers,reference=exact(scores,observed))


def recall(cases,controls,sheets,folder,answers,hashes):
    audit=defaultdict(list)
    for name,hand in g.memory_groups(cases,controls).items():
        if not hand:
            continue
        panel=sheets[name]
        raw=g.memory(cases,controls,hand)
        assert raw==(folder/(name+".txt")).read_bytes()
        assert digest(raw)==panel["sha256"] and hand==panel["items"]
        file=answers/(name+".csv")
        rows=g.rows(file,g.RECALL,hand)
        if file.exists():
            hashes[file.name]=digest(file.read_bytes())
        for label,obj in hand.items():
            row=rows.get(label,{})
            txt=(row.get("eight") or "").strip()
            supplied=words(txt.split()) if txt and txt!="NONE" else ()
            if "control" in obj:
                key=obj["control"]
                ends=[words(controls[key]["answer"])]
                actual=0
            else:
                key=obj["case"]
                ends=[words(right[:8]) for right in cases[key]["right"]]
                actual=obj["start"]
            assert all(len(y)==8 for y in ends)
            four=[j for j,e in enumerate(ends) if e[:4]==supplied[:4]]
            eight=[j for j,e in enumerate(ends) if e==supplied[:8]]
            audit[key].append(dict(start=actual,panel=name,item=label,
                                   different_length=bool(supplied and len(supplied)!=8),
                                   missing=not txt or None in row,recognition=row.get("recognition","missing"),
                                   four=four,eight=eight))
    summary={}
    for group,keys in (("controls",controls if cases else []),("study",cases)):
        stats=Counter()
        for key in keys:
            assert len(audit[key])==(2 if group=="controls" else 6)
            for k in ("four","eight"):
                stats["openings_"+k]+=len({v["start"] for v in audit[key] if v["start"] in v[k]})
                stats["individual_"+k]+=sum(v["start"] in v[k] for v in audit[key])
                stats["rival_"+k]+=sum(any(x!=v["start"] for x in v[k]) for v in audit[key])
            stats["missing"]+=sum(v["missing"] for v in audit[key])
            stats["length"]+=sum(v["different_length"] for v in audit[key])
            stats["read"]+=len(audit[key])
        summary[group]=dict(stats)
    summary["sensitive"]=summary["controls"].get("openings_four",0)>=6
    return summary,audit


def score(folder,hits,panels,answers,dest):
    file=folder/"cases.json"
    cases=load(file)
    seen=load(hits)["attested"]
    assignment=load(panels/"assignment.json")
    assert digest(file.read_bytes())==assignment["keys"]
    sheets=assignment["panels"]
    hashes={}
    memory,rec=recall(cases,assignment["controls"],sheets,panels,answers,hashes)
    trials=defaultdict(dict)
    failures=Counter()
    for name,hand in g.design(cases).items():
        raw=g.page(g.QUESTION,cases,hand)
        panel=sheets[name]
        assert raw==(panels/(name+".txt")).read_bytes()
        assert hand==panel["items"] and digest(raw)==panel["sha256"]
        source=answers/(name+".csv")
        rows=g.rows(source,g.FIELDS,hand)
        if source.exists():
            hashes[source.name]=digest(source.read_bytes())
        for label,obj in hand.items():
            q=obj["case"]
            votes=trials[q].setdefault(obj["id"],dict(start=obj["start"],options=sorted(obj["options"]),votes=[]))
            val=classify(cases[q],obj,rows.get(label))
            failures.update(val["issues"])
            votes["votes"].append(dict(val,panel=name,item=label,rep=obj["rep"],ordered=obj["options"]))
    entries={}
    for q,x in cases.items():
        reattested=any(seen[q]["ABC"[i]+"XYZ"[j]] for i in TRUE for j in TRUE if i!=j)
        rows=list(trials[q].values())
        assert sorted((v["start"],tuple(v["options"])) for v in rows)==list(g.TEST)
        recall4=any(row["start"] in row["four"] for row in rec[q])
        recognized=any(v["recognition"]=="yes" for r in rows for v in r["votes"])
        recognized|=any(row["recognition"]=="yes" for row in rec[q])
        entries[q]=dict(author=x["author"],language=x["language"],trials=trials[q],
                        recognized=recognized,recall=recall4,reattested=reattested)
        for policy in KINDS:
            choices=[joint(rows,policy,key,reattested) for key in PERMS]
            entries[q][policy]=dict(choices[0],reference=[k["score"] for k in choices])
        for trial in rows:
            v1,v2=trial["votes"]
            assert v1["ordered"]==v2["ordered"][::-1] and v1["rep"]==0 and v2["rep"]==1
            assert v1["panel"]!=v2["panel"]
    groups={"all":list(entries.values())}
    for auth in ("BB","BH"):
        groups[auth]=[x for x in groups["all"] if x["author"]==auth]
    for attr in ("recognized","recall"):
        groups["without_"+attr]=[x for x in groups["all"] if not x[attr]]
    groups["neither_flag"]=[x for x in groups["all"] if not (x["recall"] or x["recognized"])]
    totals={k:{p:aggregate(gp,p) for p in KINDS} for k,gp in groups.items()}
    calibration=baselines(entries.values())
    summary=totals["all"]["literal"]
    print("strict",summary["status"],summary["offers"],"enough",summary["enough"],"pass",summary["passes"])
    print("issue types",failures,"retention",memory)
    put(dest,encoded(dict(entries=entries,files=hashes,errors=failures,recall=rec,memory=memory,
                          totals=totals,calibration=calibration)))


def baselines(entries):
    calibration=defaultdict(Counter)
    readable=Counter()
    attention=Counter()
    for e in entries:
        rows=list(e["trials"].values())
        for name in ("abstain","pick first"):
            fake=[]
            for row in rows:
                vv=[dict(literal=None if name=="abstain" else v["ordered"][0],
                         choice="uncertain" if name=="abstain" else "1",issues=[]) for v in row["votes"]]
                fake.append(dict(row,votes=vv))
            m=joint(fake,"literal",reused=e["reattested"])
            assert not m["all_three"] and not sum(m["by_end"]) and m["status"] in ("open","incomplete")
            calibration[name][m["status"]]+=1
        from_openings=defaultdict(set)
        options=defaultdict(list)
        for row in rows:
            i=row["start"]
            choice=certify(row["votes"],"literal")
            if choice is not None:
                from_openings[choice].add(i)
            for j in row["options"]:
                label="recorded" if i==j else "switched"
                votes=row["votes"]
                readable[label+" offered"]+=1
                readable[label+" yes twice"]+=int(all(v["read"].get(j)=="yes" for v in votes))
                readable[label+" strict twice"]+=int(all(not v["issues"] and v["read"].get(j)=="yes" for v in votes))
                options[i,j].extend((not v["issues"] and v["read"].get(j)=="yes") for v in votes)
        assert len(options)==9 and all(len(v)==4 for v in options.values())
        for (i,j),votes in options.items():
            label="recorded" if i==j else "switched"
            readable[label+" distinct"]+=1
            readable[label+" strict four"]+=int(all(votes))
        for j in TRUE:
            attention["openings "+str(len(from_openings[j]))]+=1
        attention["triples with a shared decision"]+=int(any(len(v)>1 for v in from_openings.values()))
    return dict(choices=calibration,readable=readable,attention=attention)


def comments(folder,answers,dest):
    archive=load(folder/"assignment.json")
    totals=Counter()
    claims=defaultdict(Counter)
    links={}
    hashes={}
    for name,obj in archive["panels"].items():
        raw=(folder/(name+".txt")).read_bytes()
        assert digest(raw)==obj["sha256"]
        source=answers/(name+".csv")
        rows=g.rows(source,g.OPINIONS,obj["items"])
        if source.exists():
            hashes[source.name]=digest(source.read_bytes())
        for identifier,desc in obj["items"].items():
            entry=rows.get(identifier,{})
            part=raw.decode().split(identifier+"\n",1)[1]
            q=desc["case"]
            assert q not in links
            links[q]=dict(panel=name,item=identifier,source=desc,ratings=[])
            for k in ("1","2"):
                answer=entry.get("judgment"+k)
                claim=part.split("Comment on "+k+" (",1)[1].split(")",1)[0]
                if answer not in ("specific","both","wrong","indeterminate") or not (entry.get("reason"+k) or "").strip():
                    answer="missing"
                claims[claim][answer]+=1
                totals[answer]+=1
                links[q]["ratings"].append(dict(label=claim,judgment=answer))
    print("not shown",len(archive["missing"]),"opinion",totals,"by claim",dict(claims))
    put(dest,encoded(dict(unshown=archive["missing"],decisions=links,totals=totals,by_claim=claims,files=hashes)))


def test():
    case=dict(left=[[c]*32 for c in "اجث"],right=[[c]*32 for c in "ذرز"])
    offer=dict(start=0,options=[0,1])
    row=dict(zip(g.FIELDS,["D001","yes","link","1","ا","32","ذ","specific",
                           "yes","none","","","","","open","1","reference","no"]))
    perfect=classify(case,offer,row)
    assert not perfect["issues"] and perfect["literal"]==0 and perfect["structural"]==0
    assert classify(case,offer,dict(row,relation="meaning"))["structural"] is None
    for change in (dict(number_in_A1="33"),dict(word_in_end1="ج"),dict(number_in_end1="0"),
                   dict(word_in_A2="ا"),dict(recognition=""),dict(pick="2"),dict(readable1="no"),
                   dict(relation="none"),dict(explanation2=" ")):
        bad=classify(case,offer,dict(row,**change))
        assert bad["literal"] is None and bad["relaxed"] is not None and bad["issues"]
    assert classify(case,offer,None)["issues"]
    def vote(o,k=None):
        return dict(ordered=o,literal=k,choice="uncertain" if k is None else str(o.index(k)+1),
                    issues=[],read={i:"yes" for i in o})
    rows=[]
    for i,pair in g.TEST:
        vv=[vote(o,i if i in pair else None) for o in (pair,pair[::-1])]
        rows.append(dict(start=i,options=pair,votes=vv))
    q=joint(rows,"literal")
    assert q["status"]=="recovered" and q["all_three"] and q["clean"]
    assert joint(rows,"literal",reused=True)["status"]=="incomplete"
    scores=[joint(rows,"literal",k)["score"] for k in PERMS]
    assert scores==[1]+[-1]*5 and exact([scores],1)["at_least"]==1
    assert exact([scores,scores],0)["at_least"]==11 and exact([],0)["p"]==1
    c=baselines([dict(trials=dict(enumerate(rows)),reattested=False)])
    assert c["readable"]["switched strict four"]==6 and c["attention"]["openings 1"]==3
    bad=rows[2]
    assert bad["start"]==0 and bad["options"]==(1,2)
    rows[0]["votes"][0].update(issues=["err"],literal=None)
    assert joint(rows,"literal")["status"]=="incomplete"
    bad["votes"]=[vote(o,1) for o in ((1,2),(2,1))]
    summary=joint(rows,"literal")
    assert summary["status"]=="false" and summary["offers"]["absent false"]==1 and not summary["clean"]
    for x in rows:
        x["votes"]=[vote(v["ordered"]) for v in x["votes"]]
    assert joint(rows,"literal")["status"]=="open"


if __name__=="__main__":
    test()
    if len(sys.argv)>1:
        {"score":score,"comments":comments}[sys.argv[1]](*map(Path,sys.argv[2:]))
