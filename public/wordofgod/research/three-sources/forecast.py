"""Rank every legal triple without comparing the changed words between copies."""
from collections import defaultdict
from pathlib import Path
from hashlib import sha256
import json,sys
sys.dont_write_bytecode=True
from keys import HERE,train,encode,initial,abjad


def load_keys():
    d=json.loads((HERE/"keys.json").read_bytes())
    return {**d["book"],**{label:dict(value=d[label]["value"],cue=d[label]["letters"])
                            for label in ("circle","table")}}


def triples(w,total):
    values=list(map(abjad,w))
    index=defaultdict(list)
    for j,v in enumerate(values):
        if v:index[v].append(j)
    for a,x in enumerate(values):
        if not x or x>=total:continue
        for b in range(a+2,len(w)-2):
            if not values[b]:continue
            for c in index.get(total-x-values[b],()):
                if c>=b+2:
                    yield (a,b,c)


def find(w,k,lm):
    cue=set(k["cue"])
    pool=[]
    for a,b,c in triples(w,k["value"]):
        x,y,z=w[a],w[b],w[c]
        flat=x+y+z
        if not 8<=len(flat)<=12 or len(flat)!=len(set(flat)):continue
        s,t=lm.weight(x,y),lm.weight(y,z)
        pool.append((-(s+t),(a,b,c),cue<=set(flat),min(s,t)>0,
                     "".join(map(initial,(x,y,z)))==k["cue"]))
    return pool


def best(rows):
    if not rows:return dict(paths=0,path=None,score=None)
    score,p,_,_,_=min(rows)
    return dict(paths=len(rows),path=p,score=-score)


def choose(cases,models):
    key=load_keys()
    output={}
    for i,d in sorted(cases.items()):
        guesses={}
        for side in "AB":
            rows=find(d[side],key[d["label"]],models[d["lang"]])
            guesses[side]=dict(total=best(rows),cue=best([r for r in rows if r[2]]))
        output[i]=dict(guesses=guesses,decisions={})
        for condition in ("total","cue"):
            score=[guesses[side][condition]["score"] for side in "AB"]
            a,b=[x if x is not None else -10**10 for x in score]
            output[i]["decisions"][condition]="A" if a>=b else "B"
    return output


def committed(raw):
    assert sha256(raw).hexdigest() in (HERE/"protocol.md").read_text()


if __name__=="__main__":
    raw=Path(sys.argv[2]).read_bytes()
    committed(raw)
    output=choose(json.loads(raw),train(Path(sys.argv[1])))
    with (HERE/"predictions.json").open("xb") as f:f.write(encode(output))
    print(len(output),"pairs")
