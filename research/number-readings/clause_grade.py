"""Collect the fixed ratings, including every failed or incomplete assignment."""
from pathlib import Path
from collections import Counter
import sys,json
from positions import h,load,save,HERE


NO_ASSESSMENT=set()


def read():
    out=HERE/"clausecards-answers"
    for r in load(HERE/"clause-cards/assignment.csv"):
        batch=r["batch"];role=r["role"]
        src=json.loads((out/(batch+".json")).read_text())[role]
        assert src["card"]==r["hash"] and not src["additional_tools"]
        file=out/(batch+"-"+role+".txt")
        if src["status"]=="sealed"and (batch,role)not in NO_ASSESSMENT:
            body=file.read_text(encoding="utf8")
            assert h(body)==src["reply"]
            lines=[l.strip()for l in body.splitlines()if l.strip()]
            assert len(lines)==4,file
        else:
            assert not file.exists()
            if (batch,role)in NO_ASSESSMENT:assert len(src["reply"])==64
            else:assert src["status"]=="provider stopped"and src["reply"]is None
            lines=[None]*4
        for item,(label,l) in enumerate(zip(r["labels"].split(),lines),1):
            status="missing"
            if l:
                fields=[t.strip(" *")for t in l.strip("|").split("|")]
                assert len(fields)>=4 and fields[0].strip(". ")==str(item),(file,item)
                status=fields[1].upper()
                assert status in ("SENTENCE","FRAGMENT","BROKEN"),(file,item,status)
            yield dict(label=label,batch=batch,role=role,rep=r["rep"],item=item,status=status)


def main(dest):
    ratings=list(read())
    assert len(ratings)==288
    rows=load(HERE/"clause-cards/arms.csv")
    combined=[]
    for a in rows:
        z=[r for r in ratings if r["label"]==a["label"]]
        assert tuple(m["rep"]for m in z)==("1","2","3")
        counts=Counter(m["status"]for m in z)
        full=counts["SENTENCE"]
        frag=counts["FRAGMENT"]
        combined.append(dict(**a,full=full,fragment=frag,connected=full+frag,broken=counts["BROKEN"],
                           missing=counts["missing"],ratings=" ".join(m["status"]for m in z)))
    summary=[]
    for arm in ("steps","blocks","plain"):
        group=[r for r in combined if r["arm"]==arm]
        target=next(a for a in combined if int(a["actual"]))
        for metric in ("full","connected"):
            def bounds(a):
                return a[metric],a[metric]+a["missing"]
            lo,hi=bounds(target)
            summary.append(dict(arm=arm,metric=metric,orders=len(group),wordings=len({r["label"]for r in group}),
               focal=lo,focal_max=hi,at_least_min=sum(int(a["actual"])or bounds(a)[0]>=hi for a in group),
               at_least_max=sum(int(a["actual"])or bounds(a)[1]>=lo for a in group),
               majority_min=sum(bounds(a)[0]>=2 for a in group),majority_max=sum(bounds(a)[1]>=2 for a in group),
               unanimous_min=sum(bounds(a)[0]==3 for a in group),unanimous_max=sum(bounds(a)[1]==3 for a in group)))
    dest.mkdir()
    save(dest/"items.csv",ratings)
    save(dest/"orders.csv",combined)
    save(dest/"summary.csv",summary)
    print(len(ratings),Counter(r["status"] for r in ratings))


if __name__=="__main__":main(Path(sys.argv[1]))
