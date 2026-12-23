"""Diplomatic word checks. Use the first reading only. See quality-plan.md.
python3 -B quality_scores.py trial/quality NEW.json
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
    if key.startswith("A"):
        return {"target":has("الا ذات جوهرة")}
    return {"target":has("ابعثه بمنه"),"verb":has("ابعثه"),
            "short":has("بعثه"),"extended":has("ابعثه بمنه منا منه عليه")}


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
    assert len(rows)==96 and all(v["n"]==4 for u in totals.values() for v in u.values())
    strict=[k for k,v in totals.items() if all(x["target"]>=3 for x in v.values())]
    print("3 or 4 at both widths",strict)
    for k,v in totals.items():
        print(k,*(dict(r) for r in v.values()))
    put(path,encoded(dict(readings=rows,totals=totals,three_each=strict)))


if __name__=="__main__":
    assert label("B1","و ابعثه بمنّه منّاً منه علیه")["extended"]
    assert label("B1","قال فابعثه بمنه")["target"] is False
    assert label("B2","وابعثه بمنه")["target"]
    assert label("B2","وابعثه منه")["verb"]
    assert not label("B3","وبعثه بمنه")["target"]
    assert label("B3","وبعثه بمنه")["short"]
    assert label("A1","الا ذات جوهره")["target"]
    if len(sys.argv)>1:
        summarize(*map(Path,sys.argv[1:]))
