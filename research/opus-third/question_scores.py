"""Written forms, with space allowed in the question particle. Use the first reading only. See question-plan.md.
python3 -B question_scores.py trial/question NEW.json
"""
from collections import Counter
from pathlib import Path
from order_check import load,digest,put,encoded
from study import normalize
import csv
import sys

TARGETS={"A1","A2","A3","B1","B2","B3"}


def forms(text):
    words=[]
    for w in normalize(text).replace("ة","ه").split():
        if words and words[-1]=="و":
            words[-1]+=w
        else:
            words.append(w)
    return words


def label(key,text):
    v=forms(text)
    def has(phrase):
        w=forms(phrase)
        return any(v[i:i+len(w)] in (w,["و"+w[0]]+w[1:]) for i in range(len(v)))
    if key in ("A1","B1"):
        return {"target":has("افلا") or has("ا فلا"),
                "other":has("انا"),"after":has("توحدون" if key=="A1" else "تسبحون")}
    if key=="B2":
        return {"target":has("لتكبرون"),"plain":has("تكبرون"),
                "extra":has("لتكبرونه") or has("تكبرونه")}
    if key=="A2":
        return {"target":has("انا"),"other":has("افلا") or has("ا فلا")}
    return {"target":has("تعظمون" if key=="B3" else "يبعثكم")}


def summarize(folder,path):
    manifest=load(folder/"sheet.json")
    rows={}
    totals={k:{z:Counter() for z in ("narrow","wide")} for k in sorted(TARGETS)}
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
                x=label(key,ans["text"]) if ans else {"missing":True}
                totals[key][width]["n"]+=1
                for k,yes in x.items():
                    if k=="extended" and width=="narrow":
                        continue
                    totals[key][width][k]+=int(yes)
                assert code not in rows
                if width=="narrow":
                    x.pop("extended",None)
                rows[code]=dict(batch=batch,role=role,pin=key,width=width,answer=ans,first=x)
    assert len(rows)==48 and all(v["n"]==4 for u in totals.values() for v in u.values())
    strict=[k for k,v in totals.items() if all(x["target"]>=3 for x in v.values())]
    print("3 or 4 at both widths",strict)
    for k,v in totals.items():
        print(k,*(dict(r) for r in v.values()))
    put(path,encoded(dict(readings=rows,totals=totals,three_each=strict)))


if __name__=="__main__":
    assert label("B1","أَفَلَا تسبّحون")["target"]
    assert label("B1","ا فلا")["target"]
    assert not label("B1","أنّا تسبحون")["target"]
    assert label("B2","ثمّ لتکبّرون")["target"]
    assert not label("B2","تكبرون")["target"]
    assert not label("B2","لِتكبّرونه")["target"]
    assert label("B3","أفلا تعظمون")["target"]
    assert label("A2","إِنَّا")["target"]
    assert label("A3","يبعثكم")["target"]
    if len(sys.argv)>1:
        summarize(*map(Path,sys.argv[1:]))
