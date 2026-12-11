"""Test initials of consecutive vocatives against visible words outside the run."""
import argparse
from collections import Counter, defaultdict
from itertools import permutations
import json
from pathlib import Path
import sys

sys.dont_write_bytecode=True
from context import records, normalize, paragraphs, SNAPSHOT


def runs(words, marker):
    i=0
    step=len(marker)+1
    while i+step<=len(words):
        start=i
        slots=[]
        while (i+step<=len(words) and words[i:i+step-1]==marker and
               words[i+step-1] not in ("يا","بك")):
            slots.append(words[i+step-1])
            i+=step
        if len(slots)>=3:
            yield start,i,slots
        if start==i:
            i+=1


def study(folder):
    vocab=set()
    examples=[]
    rows=[]
    for pin,m,raw in records(folder):
        for n,p in enumerate(paragraphs(raw),1):
            w=normalize(p).split()
            if pin.startswith("BB"):
                vocab.update(w)
                for i,x in enumerate(w):
                    if x=="قلم":
                        a=max(0,i-6)
                        b=min(len(w),i+7)
                        if {"قدير","لطيف"}.issubset(w[a:b]):
                            examples.append(dict(pin=pin,para=n,pen=i+1,context=w[a:b+2]))
            for marker in (["يا"],["بك","يا"]):
                for a,b,words in runs(w,marker):
                    formed="".join(t[0] for t in words)
                    hits=[j+1 for j in [*range(max(0,a-10),a),*range(b,min(len(w),b+10))]
                          if w[j] in (formed,"ال"+formed)]
                    rows.append(dict(pin=pin,para=n,at=a+1,unit=" ".join(marker),n=len(words),
                                     initials=formed,previous=a in hits,near=hits))
    scores=Counter()
    summary=defaultdict(Counter)
    for row in rows:
        item=summary[row["pin"][:2]]
        item["runs"]+=1
        item["previous"]+=row["previous"]
        item["near"]+=bool(row["near"])
        row["BB_word"]=row["initials"] in vocab
        if row["pin"]=="BH00870" and row["n"]==3:
            for order in permutations(range(3)):
                key="".join(str(i+1) for i in order)
                scores[key]+="".join(row["initials"][i] for i in order) in vocab
    return dict(commit=SNAPSHOT["commit"],summary=summary,parallels=sorted(examples,key=lambda r:r["pin"]),
                healing=scores,rows=sorted(rows,key=lambda r:(r["pin"],r["para"],r["at"])))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection",type=Path)
    parser.add_argument("out",type=Path)
    a=parser.parse_args()
    a.out.write_text(json.dumps(study(a.collection),ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf8")
