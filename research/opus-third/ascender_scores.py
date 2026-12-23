"""Diplomatic word checks. Use the first reading only. See ascenders-plan.md.
python3 -B ascender_scores.py trial/ascenders NEW.json
"""
from collections import Counter
from pathlib import Path
from order_check import load,digest,put,encoded
from study import normalize
import csv
import re
import sys

TARGETS={
 "B1":("احياهم","احيهم"),
 "B2":("اماتهم","امتهم"),
 "B3":("ابعثهم","بعثهم"),
 "B4":("دنياهم","دنيهم"),
 "B5":("الذيهم","الذينهم"),
 "B6":("عليهم","علياهم"),
 "A1":("فم مشيت","نزد حق"),
 "A2":("فم مشيت","نزد حق"),
 "A3":("غافلند","رضيعند"),
 "A4":("رضيعند","غافلند"),
 "A5":("رضيعند","غافلند"),
 "A6":("باعلي","يا علي")}


def fits(phrase,text):
    expected=normalize(phrase)
    choices=[expected]
    if phrase in ("فم مشيت","نزد حق","يا علي"):
        choices.append("".join(expected.split()))
    for block in re.split(r"…|—|\.\.\.|\?|؟|\[|\]",text):
        seq=" "+normalize(block)+" "
        for q in choices:
            if " "+q+" " in seq or " و"+q+" " in seq:
                return True
    return False


def label(key,text):
    hit,rival=[fits(q,text) for q in TARGETS[key]]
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
    assert label("B1","وأحياهم")=="target"
    assert label("B1","و احيهم")=="rival"
    assert label("B1","— واحياهم وابعثهم …")=="target"
    assert label("B1","لياحياهم")=="other"
    assert label("B1","… واحي—اهم وابعثهم")=="other"
    assert label("B1","احياهم و احيهم")=="both"
    assert label("A2","از فممشيت الهى")=="target"
    assert label("A6","يا علي")=="rival"
    assert label("B5","الذينهم")=="rival"
    if len(sys.argv)>1:
        summarize(*map(Path,sys.argv[1:]))
