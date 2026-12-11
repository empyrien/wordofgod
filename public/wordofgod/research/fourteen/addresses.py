"""Test seven fixed two-word addresses using every order, with a prose control."""
import argparse
from collections import Counter
from itertools import permutations
import json
from math import log2
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(HERE.parent/"partial-inventory"))
from inventory import SNAPSHOT, records, paragraphs, normalize

ADDRESSES=sorted(sum(v for i,v in enumerate([1,10,100,1000]) if mask>>i & 1)
                 for mask in range(2,16))
ORDERS=list(permutations(range(7)))
EDGES=[tuple(7*a+b for a,b in zip(order,order[1:])) for order in ORDERS]
assert ADDRESSES==[10,11,100,101,110,111,1000,1001,1010,1011,1100,1101,1110,1111]

def scores(seq,reference,totals):
    # Entry 7*i+j is the bridge from the end of pair i to the start of j.
    counts=[reference[x,y] for x in seq[1::2] for y in seq[::2]]
    weights=[round(1_000_000*log2(1+c)) for c in counts]
    actual=sum(weights[e] for e in EDGES[0])
    ge=ties=0
    for i,(a,b,c,d,e,f) in enumerate(EDGES):
        value=weights[a]+weights[b]+weights[c]+weights[d]+weights[e]+weights[f]
        totals[i]+=value
        ge+=value>=actual
        ties+=value==actual
    return dict(score=actual,ge=ge,ties=ties,joins=[counts[e] for e in EDGES[0]])

def overall(totals):
    return dict(score=totals[0],ge=sum(v>=totals[0] for v in totals),
                ties=totals.count(totals[0]),reference_min=min(totals),
                reference_max=max(totals),mean=sum(totals)/len(totals))

def build(folder):
    reference=Counter()
    ref_records=0
    targets={}
    for pin,meta,raw in records(folder,"BH"):
        rows=[normalize(p).split() for p in paragraphs(raw)]
        n=sum(map(len,rows))
        if n<ADDRESSES[-1]:
            ref_records+=1
            for row in rows:
                reference.update(zip(row,row[1:]))
            continue
        locations=[]
        chosen=[]
        cursor=0
        control=None
        for p,row in enumerate(rows,1):
            if control is None and len(row)>=14:
                control=(p,row[:14])
            while len(chosen)<14 and ADDRESSES[len(chosen)]<=cursor+len(row):
                word=ADDRESSES[len(chosen)]-cursor
                locations.append([p,word])
                chosen.append(row[word-1])
            cursor+=len(row)
        assert len(chosen)==14
        targets[pin]=dict(language=meta["Language"].strip(),n=n,words=chosen,locations=locations,control=control)
    totals=[0]*len(ORDERS)
    controls=[0]*len(ORDERS)
    for row in targets.values():
        row.update(scores(row["words"],reference,totals))
        if row["control"]:
            para,text=row["control"]
            row["control"]=dict(paragraph=para,**scores(text,reference,controls))
    total=overall(totals)
    family=sorted([total,*targets.values()],key=lambda row:row["ge"])
    adjusted=0
    for rank,test in enumerate(family):
        adjusted=max(adjusted,min(len(ORDERS),test["ge"]*(len(family)-rank)))
        test["holm"]=adjusted/len(ORDERS)
    return dict(commit=SNAPSHOT["commit"],addresses=ADDRESSES,orders=len(ORDERS),
                reference_records_including_empty=ref_records,reference_joins=sum(reference.values()),
                target_count=len(targets),family_size=len(family),overall=total,
                control_count=sum(t["control"] is not None for t in targets.values()),
                control_overall=overall(controls),targets=targets)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("collection",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    a.out.write_text(json.dumps(build(a.collection),ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n",encoding="utf-8")
