"""Compare the seven pairs with all 9^4 nearby starts, keeping their order."""
from collections import Counter
from itertools import product
from math import log2
from pathlib import Path
import argparse
import json
import sys

sys.dont_write_bytecode=True
from addresses import records, normalize, paragraphs, ADDRESSES, SNAPSHOT

def compute(folder):
    reference=Counter()
    targets=[]
    for pin,meta,raw in records(folder,"BH"):
        rows=[normalize(p).split() for p in paragraphs(raw)]
        words=[w for row in rows for w in row]
        if len(words)<1111:
            for row in rows:
                reference.update(zip(row,row[1:]))
        elif len(words)>=1115:
            targets.append((pin,words[:1115]))
    # The corpus score is a sum of six bridge scores, each using at most two shifts.
    groups=[0,1,1,2,2,3,3]
    shifts=range(-4,5)
    sums=[]
    for j in range(6):
        left,right=ADDRESSES[2*j+1]-1,ADDRESSES[2*j+2]-1
        sums.append({(a,b):sum(round(1e6*log2(1+reference[w[left+a],w[right+b]]))
                               for _,w in targets)
                     for a,b in product(shifts,repeat=2)
                     if groups[j]!=groups[j+1] or a==b})
    def score(d):
        return sum(sums[j][d[groups[j]],d[groups[j+1]]] for j in range(6))
    cases=[score(d) for d in product(shifts,repeat=4)]
    observed=score((0,0,0,0))
    return dict(commit=SNAPSHOT["commit"],records=len(targets),min_words=1115,
                observed=observed,ge=sum(v>=observed for v in cases),ties=cases.count(observed),
                total=len(cases),min_score=min(cases),median_score=sorted(cases)[len(cases)//2],
                max_score=max(cases),rigid_shifts={str(d):score([d]*4) for d in shifts},
                groups_by_pair=groups,bridge_totals=[[[a,b,v] for (a,b),v in table.items()] for table in sums])

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("collection",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    a.out.write_text(json.dumps(compute(a.collection),ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
