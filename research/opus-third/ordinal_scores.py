"""Diplomatic word checks. Use the first reading only. See ordinals-plan.md.
python3 -B ordinal_scores.py trial/ordinals NEW.json
"""
from collections import Counter
from pathlib import Path
from order_check import load,digest,put,encoded
from study import normalize
import csv
import re
import sys

TARGETS={
 **{"B"+str(i):("الثالث","الثاني") for i in range(1,7)},
 "A1":("الثاني","الثالث"),
 "A2":("الحادي","الثاني"),
 "A3":("الرابع","الثالث"),
 "A4":("الرابع","الثالث"),
 "A5":("الخامسة","الرابعة"),
 "A6":("الثالث","الثاني")}


def forms(text):
    out=set()
    for w in normalize(text).split():
        w=w.replace("ة","ه")
        if w.startswith("و"):
            w=w[1:]
        out.add(w)
    return out


def label(key,text):
    present=forms(text)
    hit,rival=[next(iter(forms(q))) in present for q in TARGETS[key]]
    return ("both" if rival else "target") if hit else ("rival" if rival else "other")


def summarize(folder,path):
    manifest=load(folder/"sheet.json")
    rows={}
    totals={k:{z:Counter() for z in ("narrow","wide")} for k in TARGETS}
    assert set(manifest["layout"])==set(TARGETS)
    for batch,roles in manifest["batches"].items():
        proof=load(folder/(batch+".json"))
        for role,request in roles.items():
            seen=proof[role]
            assert seen["prompt"]==request["prompt"]
            src=folder/(batch+"-"+role+".tsv")
            answers={}
            if seen["status"]=="sealed":
                assert seen["model"]=="claude-opus-5-6" and seen["images"]==2 and seen["reads"]==2
                assert digest(src.read_bytes())==seen["response"]
                with src.open() as f:
                    for response in csv.DictReader(f,delimiter="\t"):
                        assert response["id"] not in answers
                        answers[response["id"]]=response
                assert len(answers)==2 and set(answers)==set(request["items"])
            for code,view in request["items"].items():
                key=view["pin"]
                width="narrow" if view["narrow"] else "wide"
                ans=answers.get(code)
                x=label(key,ans["text"]) if ans else "missing"
                totals[key][width][x]+=1
                assert code not in rows
                rows[code]=dict(batch=batch,role=role,pin=key,width=width,answer=ans,first=x)
    assert len(rows)==96 and all(sum(v.values())==4 for u in totals.values() for v in u.values())
    strict=[k for k,v in totals.items() if all(x["target"]>=3 for x in v.values())]
    print("3 or 4 at both widths",strict)
    for k,v in totals.items():
        print(k,*(dict(r) for r in v.values()))
    put(path,encoded(dict(readings=rows,totals=totals,three_each=strict)))


if __name__=="__main__":
    assert label("B1","آية الثّالث")=="target"
    assert label("B1","الآية الثالثة")=="other"
    assert label("B1","الثّاني و الثالث")=="both"
    assert label("B6","الثاني")=="rival"
    assert label("A5","والخامسه")=="target"
    if len(sys.argv)>1:
        summarize(*map(Path,sys.argv[1:]))
