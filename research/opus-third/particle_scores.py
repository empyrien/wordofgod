"""Written forms on either side of a possible omission. Use the first reading only. See particle-plan.md.
python3 -B particle_scores.py trial/particle NEW.json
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
    joined="".join(v).replace("ء","")
    phrase={"B1":"كلماوصفتك","B2":"كلماذكرتك","B3":"كلماعرفك",
            "A1":"كلعبادك","A2":"كلشي","A3":"كلشي"}[key]
    rival={"B1":"كلوصفتك","B2":"كلماذكرك","B3":"كلماعرفتك"}
    result={"target":phrase in joined,"particle":"كلما" in joined}
    if key in rival:
        result["rival"]=rival[key] in joined
        result["short"]={"B1":"وصفك","B2":"ذكرك","B3":"عرفك"}[key] in joined
        result["long"]={"B1":"وصفتك","B2":"ذكرتك","B3":"عرفتك"}[key] in joined
    return result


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
    assert label("B1","كلّ ما وصفتَك")["target"]
    assert label("B1","كلما و صفتك")["target"]
    assert not label("B1","كل وصفتك")["particle"]
    assert label("B2","کل ما ذکرتک")["target"]
    assert label("B2","کل ما ذکرک")["rival"]
    assert label("B3","کل ما عرفک")["short"]
    assert label("B3","کل ما عرفتک")["rival"]
    assert label("A2","من كلّ شيء")["target"]
    assert not label("A3","كل شئ")["particle"]
    if len(sys.argv)>1:
        summarize(*map(Path,sys.argv[1:]))
