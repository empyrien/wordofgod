"""Apply two written-form screens to all eligible PI paragraphs."""
from collections import Counter
from pathlib import Path
import argparse
import json
import sys

sys.dont_write_bytecode=True
from addresses import SNAPSHOT, records, paragraphs, normalize

def positions(words):
    run=[]
    best=[]
    b=[]
    extended=[]
    for i,w in enumerate(words,1):
        if w.endswith("يتك"):
            run.append(i)
            if len(run)>len(best):
                best=run
        else:
            run=[]
        if len(w)==6 and w[0]=="ا" and w[-2:]=="ها":
            b.append(i)
            extended.append(i)
        elif w=="اتمها":
            extended.append(i)
    return {"A":best,"B":b,"Bplus":extended}

def build(folder):
    totals={k:Counter() for k in ("BB","BH")}
    rows=[]
    pairs=[]
    anchors={}
    for pin,meta,raw in records(folder):
        body=paragraphs(raw)
        if not body:
            continue
        info=totals[pin[:2]]
        info["records"]+=1
        previous=0
        for n,t in enumerate(body,1):
            info["paragraphs"]+=1
            words=normalize(t).split()
            locs=positions(words)
            sizes={key:len(v) for key,v in locs.items()}
            if pin=="BB00011" and n in (43,44):
                anchors[n]={k:[words[i-1] for i in v] for k,v in locs.items()}
            if max(sizes.values())>=14:
                rows.append(dict(pin=pin,paragraph=n,positions=locs))
            for k,v in sizes.items():
                info[k+"_at_least_14"]+=v>=14
                info[k+"_exactly_14"]+=v==14
            if previous>=14 and sizes["Bplus"]>=14:
                pairs.append([pin,n-1,n,previous,sizes["B"],sizes["Bplus"]])
            previous=sizes["A"]
    return dict(commit=SNAPSHOT["commit"],counts=totals,anchors=anchors,pairs=sorted(pairs),
                hits=sorted(rows,key=lambda r:(r["pin"],r["paragraph"])))

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("collection",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    a.out.write_text(json.dumps(build(a.collection),ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf-8")
