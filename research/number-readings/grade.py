"""Verify the first assessments and tabulate the deletion exercises or forward readings."""
from pathlib import Path
from collections import Counter,defaultdict
from hashlib import sha256
import csv, json, re, sys
from positions import HERE, h, load, save


# Two sealed replies stated that no judgment was available. A third
# mentioned a prior stop. Retain the digests and leave that entire sheet
# unscored too. No replacements and no use of the acknowledged second reading.
OMITTED = {("hill","reader-lake"),("hill","reader-bough"),("meadow","reader-bough")}


def answers(folder, kind):
    tags=load(folder/"assignment.csv")
    dest=HERE/("aqcards-answers"if kind=="edit"else"fwdcards-answers")
    orders={}
    for t in tags:
        batch,role=t["batch"],t["role"]
        seal=json.loads((dest/(batch+".json")).read_text())[role]
        assert seal["card"]==t["hash"] and seal["additional_tools"]==0
        nums=t["labels"].split()
        if seal["status"]!="sealed":
            assert not seal["reply"]
            data=[None]*len(nums)
        elif kind=="forward" and (batch,role) in OMITTED:
            assert len(seal["reply"])==64
            data=[None]*len(nums)
        else:
            a=(dest/(batch+"-"+role+".txt")).read_text(encoding="utf8")
            assert h(a)==seal["reply"]
            data=[line.strip()for line in a.splitlines()if line.strip()]
            assert len(data)==len(nums),(batch,role,len(data),len(nums))
        for i,(label,line) in enumerate(zip(nums,data),1):
            row=dict(label=label,rep=t["rep"],batch=batch,role=role,item=i,status="missing",start=0,end=0)
            if line:
                fields=[p.strip()for p in line.strip("|").split("|")]
                assert fields[0].strip(".* ")==str(i),(batch,role,i,fields[:2])
                status=fields[1].strip("*").upper()
                if kind=="edit":
                    assert status in ("OK","NO") and fields[2],(batch,role,i,fields[:2])
                else:
                    assert status in ("WHOLE","PART","NONE") and len(fields)>=5,(batch,role,i,fields[:3])
                    a,b=map(int,re.split("[-–—]",fields[2].strip("*")))
                    assert 0<=a<=b<=24 and (a>0 or a==b==0),(batch,role,i,a,b)
                    row.update(start=a,end=b)
                row["status"]=status
            key=(label,int(t["rep"]))
            assert key not in orders
            orders[key]=row
    return [orders[k]for k in sorted(orders)]


def edit(out):
    src=HERE/"aqdas-forms"
    z=answers(src,"edit")
    assert len(z)==3*128
    masks=load(src/"masks.csv")
    data=[]
    for p in masks:
        lab=p["id"]+p["arm"][0]
        rows=[r for r in z if r["label"]==lab]
        classes=Counter(a["status"]for a in rows)
        assert len(rows)==3
        data.append(dict(**p,ok=classes["OK"],no=classes["NO"],missing=classes["missing"],
                         priority=h("aq3-select-v1/"+p["id"])))
    pool=sorted([a for a in data if a["arm"]=="exercise" and a["ok"]>=2],
                key=lambda r:(-r["ok"],r["priority"]))
    print("Complete grammar ratings",sorted(Counter((r["arm"],r["ok"])for r in data).items()))
    print("Missing",sum(r["missing"]for r in data))
    print("Eligible",len(pool))
    selected=[]
    for i,p in enumerate(pool[:50],1):
        a,b=[r for r in data if r["id"]==p["id"]]
        assert a==p
        for t in (a,b):
            selected.append(dict(rank=i,**t))
    out.mkdir()
    save(out/"ratings.csv",z)
    save(out/"grammar.csv",data)
    if len(pool)>=50:save(out/"fifty-pairs.csv",selected)


def forward(out):
    src=HERE/"forward-cards"
    z=answers(src,"forward")
    assert len(z)==2*124
    seen=load(src/"arms.csv")
    results=[]
    for a in seen:
        x,y=[r for r in z if r["label"]==a["key"]]
        start=max(x["start"],y["start"])
        end=min(x["end"],y["end"])
        full=int(x["status"]==y["status"]=="WHOLE"and start==1 and end==24)
        partial=int(end-start+1>=12 and start<=9 and end>=16)
        results.append(dict(**a,first=x["status"],second=y["status"],start=start if end>=start and start else "",
                            end=end if end>=start and start else "",common=max(0,end-start+1)if start else 0,
                            complete_span=full,check_meaning=partial))
    print("Full spans and spans to inspect before agreement check")
    print(Counter((v["arm"],v["complete_span"],v["check_meaning"])for v in results))
    print("Missing judgments",sum(r["status"]=="missing"for r in z))
    out.mkdir()
    save(out/"ratings.csv",z)
    save(out/"spans.csv",results)


if __name__=="__main__":
    {"edit":edit,"forward":forward}[sys.argv[1]](Path(sys.argv[2]))
