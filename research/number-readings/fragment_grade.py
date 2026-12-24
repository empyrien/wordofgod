"""Validate seals and count whole-sample ratings. Check grammatical agreement separately."""
from pathlib import Path
from collections import Counter
import json,sys
from positions import HERE,load,save,h

OMIT=set()


def main(dst):
    form=HERE/"fragment-cards"
    base=HERE/"fragmentcards-answers"
    states={}
    for row in load(form/"assignment.csv"):
        g,r=row["batch"],row["role"]
        seal=json.loads((base/(g+".json")).read_text())[r]
        assert seal["card"]==row["hash"]and seal["additional_tools"]==0
        f=base/(g+"-"+r+".txt")
        if seal["status"]!="sealed"or(g,r)in OMIT:
            assert not f.exists()
            if (g,r)in OMIT:assert len(seal["reply"])==64
            else:assert seal["status"]=="provider stopped"and seal["reply"]is None
            answers=[None]*4
        else:
            text=f.read_text(encoding="utf8")
            assert h(text)==seal["reply"]
            answers=[u.strip()for u in text.splitlines()if u.strip()]
        labels=row["labels"].split()
        assert len(answers)==len(labels)==4,(g,r)
        for i,(tag,x) in enumerate(zip(labels,answers),1):
            s="missing"
            if x:
                num,s,mean,note=map(str.strip,x.strip("|").split("|",3))
                s=s.strip("*").upper()
                assert num.strip(".* ")==str(i)and s in("YES","UNCLEAR","NO")and note,(f,i)
            states[tag,row["rep"]]=dict(label=tag,rep=row["rep"],batch=g,role=r,item=i,status=s)
    assert len(states)==96
    count=[]
    for row in load(form/"arms.csv"):
        q=[states[row["label"],str(i)]["status"]for i in(1,2,3)]
        count.append(dict(label=row["label"],arm=row["arm"],section=row["section"],
                 first=q[0],second=q[1],third=q[2],yes=q.count("YES"),missing=q.count("missing")))
    print(Counter((r["arm"],r["yes"])for r in count))
    print("Review",[r["label"]for r in count if r["arm"]!="prose" and r["yes"]>=2])
    dst.mkdir()
    save(dst/"ratings.csv",states.values())
    save(dst/"summary.csv",count)


if __name__=="__main__":main(Path(sys.argv[1]))
