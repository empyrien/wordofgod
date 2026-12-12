"""Exploratory check averaging every one-, two- and three-letter subset per case."""
from itertools import combinations
from pathlib import Path
from collections import Counter
import sys,json
sys.dont_write_bytecode=True
import model,wide_generator
from wide_score import SEED
from wide import committed
from model import HERE,abjad,train,encode


def eligible(w,v,model):
    candidates=[]
    vals=[abjad(x) for x in w]
    for i,j,z in wide_generator.SLOTS:
        if not vals[i] or not vals[j] or not vals[z] or vals[i]+vals[j]+vals[z]!=v:continue
        x,y,r=w[i],w[j],w[z]
        letters=x+y+r
        if 8<=len(letters)<=12 and len(set(letters))==len(letters):
            candidates.append((-model.weight(x,y)-model.weight(y,r),(i,j,z),set(letters),(x,y,r)))
    return sorted(candidates)


def audit(folder):
    models=train(folder)
    cases,answers=wide_generator.generate(model,folder,SEED)
    for d in (cases,answers):committed(wide_generator.encode(d))
    frozen=json.loads((HERE/"wide-predictions.json").read_bytes())
    out={}
    for pin,d in cases.items():
        gold=answers["keys"][pin]
        words=d["words"]
        target=tuple(words[i] for i in gold["positions"])
        v=abjad(d["name"])
        lm=models[d["lang"]]
        rows=eligible(words,v,lm)
        controls=eligible(gold["clean"],v,lm)
        assert list(rows[0][1])==frozen[pin]["distinct"]["path"]
        chosen=next(y for y in rows if set(d["partial"])<=y[2])
        assert list(chosen[1])==frozen[pin]["three_letters"]["path"]
        out[pin]={}
        for n in (1,2,3):
            counts=Counter()
            for subset in combinations(d["full"],n):
                cue=set(subset)
                hit=next(row for row in rows if cue<=row[2])
                counts["subsets"]+=1
                counts["correct"]+=hit[3]==target
                counts["background"]+=any(cue<=row[2] for row in controls)
            out[pin][str(n)]=counts
    summary={}
    for size in ("1","2","3"):
        a=[r[size] for r in out.values()]
        summary[size]=dict(subsets=sum(x["subsets"] for x in a),
                           mean_success=sum(x["correct"]/x["subsets"] for x in a)/len(a),
                           mean_background=sum(x["background"]/x["subsets"] for x in a)/len(a),
                           always=sum(x["correct"]==x["subsets"] for x in a))
    return dict(summary=summary,counts=out)


if __name__=="__main__":
    report=audit(Path(sys.argv[1]))
    dest=HERE/"subsets.json"
    if sys.argv[2:]==["--create"]:
        with dest.open("xb") as f:f.write(encode(report))
    else:
        assert dest.read_bytes()==encode(report)
    print(report["summary"])
