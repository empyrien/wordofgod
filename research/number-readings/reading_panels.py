"""Measure shared spans before interpreting their proposed sense."""
from pathlib import Path
from collections import Counter
from positions import HERE,h,save,load
import sys,re,json

# No replacement for a reader who returned only a stop notice.
EXCLUDE={("whole","reed","reader-bough"),("extra","xenon","reader-palm"),("reduced","flax","reader-palm"),("phrase","gorse","reader-bough"),
         ("adjacent","willow","reader-lake")}


def ratings(kind,n):
    src=HERE/(kind+"-cards")
    out=HERE/(kind+"cards-answers")
    for row in load(src/"assignment.csv"):
        batch,role=row["batch"],row["role"]
        seal=json.loads((out/(batch+".json")).read_text())[role]
        assert seal["card"]==row["hash"] and not seal["additional_tools"]
        labels=row["labels"].split()
        answer=out/(batch+"-"+role+".txt")
        if seal["status"]!="sealed" or (kind,batch,role) in EXCLUDE:
            assert not answer.exists()
            if (kind,batch,role) in EXCLUDE:assert len(seal["reply"])==64
            else:assert seal["status"]=="provider stopped" and seal["reply"]is None
            lines=[None]*len(labels)
        else:
            body=answer.read_text(encoding="utf8")
            assert h(body)==seal["reply"]
            lines=[r.strip()for r in body.splitlines() if r.strip()]
            assert len(lines)==len(labels),(answer,len(lines),len(labels))
        for i,(label,line) in enumerate(zip(labels,lines),1):
            status,start,end="missing",0,0
            if line:
                fields=[x.strip(" \t*")for x in line.strip("|").split("|")]
                assert len(fields)>=5 and fields[0].strip(".* ")==str(i),(answer,i,fields[:2])
                status=fields[1].upper()
                assert status in {"WHOLE","PART","NONE"}
                start,end=map(int,re.split("[-–—]",fields[2]))
                assert 0<=start<=end<=n and ((start==0 and end==0)==(status=="NONE")),(answer,i,start,end)
                assert start>0 or end==0
            yield dict(label=label,rep=row["rep"],batch=batch,role=role,item=i,
                status=status,start=start,end=end)


def main(kind,dest):
    n={"whole":38,"extra":22,"reduced":38,"transfer":38,"phrase":19,"section":15}[kind]
    z=list(ratings(kind,n))
    rows=load(HERE/(kind+"-cards/arms.csv"))
    assert len(z)==len(rows)*2
    summary=[]
    for a in rows:
        x,y=[r for r in z if r["label"]==a["label"]]
        assert (x["rep"],y["rep"])==("1","2")
        pair="missing"not in(x["status"],y["status"])
        start=max(x["start"],y["start"])
        end=min(x["end"],y["end"])
        if not start or end<start:start=end=0
        common=end-start+1 if start else 0
        idx=list(map(int,a["positions"].split()))
        first=max(4,start)if kind=="extra"else start
        fresh=idx[first-1:end]if start else []
        joins=sum(right!=left+1 for left,right in zip(fresh,fresh[1:]))
        bridge=int((start<=3<end if kind=="extra" else start<=19<end)and start>0)
        if kind=="extra":
            check=len(fresh)>=12 and joins>=2
        elif kind=="section":
            bridge=0
            assert all(int(z["end"])<=len(idx) for z in (x,y))
            check=common>=8 and joins>=2
        elif kind=="phrase":
            bridge=0  # no second cycle shown here
            check=common>=12 and joins>=2
        else:
            check=common>=19 and start<=14 and end>=25
        summary.append(dict(label=a["label"],arm=a["arm"],rank=a["rank"],first=x["status"],
            second=y["status"],pair=int(pair),start=start or "",end=end or "",common=common if pair else "",
            measured=len(fresh)if pair else "",jumps=joins if pair else "",
            across_boundary=bridge if pair else "",inspect=int(check)if pair else ""))
    for arm in dict.fromkeys(t["arm"]for t in rows):
        q=[r for r in summary if r["arm"]==arm]
        print(arm,Counter(k for r in q for k in(r["first"],r["second"])),
              "paired",sum(x["pair"]for x in q),"longest",max((x["common"]for x in q if x["pair"]),default=0),
              "read",[x["label"]for x in q if x["inspect"]])
    dest.mkdir()
    save(dest/"ratings.csv",z)
    save(dest/"spans.csv",summary)


if __name__=="__main__":main(sys.argv[1],Path(sys.argv[2]))
