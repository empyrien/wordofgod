"""Replay division-plan.md. Do not mix controls or source copies.
python3 -B division_score.py NEW_DIR
If supplied, allocations.csv is a hand audit of the reasons. The first
answer field is always scored mechanically irrespective of the reason.
"""
from pathlib import Path
from collections import Counter
from itertools import product
import json,csv,sys,re
from division_cards import h,tasks,GIVE,BATCHES,save,normalize

ROOT=Path("division-cards-answers")
def name(s):
    return normalize(s).removeprefix("ال")


def replies():
    cards=list(tasks())
    assert [{k:str(v)for k,v in q.items()}for q in cards]==list(csv.DictReader(open("division-cards/cards.csv",encoding="utf8")))
    assert Path("division-cards/prompt.txt").read_text()==GIVE
    other=Path("allocations.csv")
    reasons={s["tag"]:s["allocation"]for s in csv.DictReader(other.open())}if other.exists()else {}
    for a in cards:
        g=a["batch"];r=a["role"];t=g+"-"+r
        batch=json.loads((ROOT/(g+".json")).read_text())
        info=batch[r]
        assert len(batch)==8 and info["model"]=="claude-opus-5-6"
        assert info["additional_tools"]==0 and info["call"]=="Read your assigned extract as instructed."
        assert h(GIVE.format(quote=a["q"]))==a["hash"]==info["card"]
        src=ROOT/(t+".txt");present=info["status"]=="sealed"
        if present:
            data=src.read_text()
            assert info["reply"]==h(data)
            parts=data.splitlines()
            first=parts[0].strip()if parts else ""
            clean=bool(re.fullmatch(r"[\u0621-\u06ff]+",first))
            hit=int(clean and name(first)==name(a["withheld"]))
            confidence=parts[1].strip()if len(parts)>1 else ""
        else:
            assert info["status"]=="provider stopped" and info["reply"]is None and not src.exists()
            first="";hit=0;confidence=""
        ok=reasons.pop(t,"")
        if other.exists()and hit and a["long"]:assert ok in ("0","1")
        yield dict(tag=t,source=a["tag"],witness=a["witness"],side=a["side"],long=a["long"],
            key=name(a["withheld"]),answer=first,confidence=confidence,available=int(present),exact=hit,
            allocation=ok)
    assert not reasons


def main(d):
    d.mkdir()
    rows=list(replies())
    save(d,"raw",rows)
    totals=[]
    for w,s in product(("INBA","H-Net"),("total","share")):
        m=[z for z in rows if z["witness"]==w and z["side"]==s]
        r=[z for z in m if z["long"]]
        u=[z for z in m if not z["long"]]
        assert len(r)==len(u)==4
        t=sum(z["exact"]for z in r);c=sum(z["exact"]for z in u)
        why=sum(z["exact"] for z in r if z["allocation"]=="1")
        totals.append(dict(witness=w,side=s,full=t,short=c,full_available=sum(q["available"]for q in r),
                      short_available=sum(q["available"]for q in u),reason=why,pass_rule=int(t>=3 and t>=c+2 and why>=2)))
        print(w,s,t,c,why,"reasons")
    save(d,"score",totals)
    print("available",sum(z["available"]for z in rows),"unavailable",sum(not z["available"]for z in rows))


if __name__=="__main__":main(Path(sys.argv[1]))
