"""Derive two independent source roles before scanning the carrier passages."""
from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache
from hashlib import sha256
import json,sys
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"name-fragments"))
from model import names,abjad,train,records,normalize,paragraphs,encode,lang,split
from counts import ABC

OPENING="بسم الله الرحمن الرحيم"
SIX="فرد حي قيوم حكم عدل قدوس"
TABLE="المستغيث"
COLUMN="حق طرز شيدود"


def initial(w):
    return (w.removeprefix("ال") or w)[0]


@lru_cache(None)
def feasible(value,cue):
    # Count base-alphabet possibilities. Other orthographic variants are
    # still allowed by the text search and may count differently.
    if not set(cue)<=set(ABC) or value<abjad(cue):
        return 0
    room=value-abjad(cue)
    ways=[Counter({0:1})]+[Counter() for _ in range(9)]
    for c in ABC:
        if c in cue:continue
        for n in range(9,0,-1):
            for x,count in ways[n-1].items():
                if x+abjad(c)<=room:
                    ways[n][x+abjad(c)]+=count
    return sum(ways[n][room] for n in range(5,10))


def freeze(folder):
    ns=names(folder)
    byname=defaultdict(lambda:defaultdict(dict))
    sources={}
    for pin,_,raw in records(folder,"BB"):
        if pin=="BB00003":continue
        for n,para in enumerate(paragraphs(raw),1):
            t=normalize(para).split()
            if (pin,n) in [("BB00005",1527),("BB00032",67),("BB00067",25)]:
                sources[pin]=" ".join(t)
            for j,w in enumerate(t):
                if w not in ns:continue
                a=[]
                for z in range(j+1,len(t)):
                    if t[z]=="و":continue
                    a.append(z)
                    if len(a)==3:break
                if len(a)!=3:continue
                letters="".join(initial(t[k]) for k in a)
                if len(set(letters))!=3 or not set(letters)<=set(ABC):continue
                byname[w][letters].setdefault(pin,(n,j+1,[k+1 for k in a],[t[k] for k in a]))
    first="البر السلام المتكبر".split()
    assert "هو البر و هو السلام و هو المتكبر" in sources["BB00032"]
    assert SIX in sources["BB00067"] and sources["BB00005"].endswith("هو "+TABLE)
    p=next(paragraphs(raw) for k,_,raw in records(folder,"BH00132"))
    q=normalize(p[29]).split()
    labels=COLUMN.split()
    assert q.index(labels[0])<q.index(labels[1])<q.index(labels[2])
    out={}
    for name,group in ns.items():
        choices=byname[name]
        if not choices:continue
        best=min(choices,key=lambda s:(-len(choices[s]),s))
        pin=min(choices[best])
        n,i,pos,words=choices[best][pin]
        out[name]=dict(group,cue=best,supporting_records=len(choices[best]),available=len(choices),
                       source=pin,source_paragraph=n,anchor=i,positions=pos,words=words,
                       possible_sets=feasible(group["value"],best))
    return dict(book=out,missing=sorted(ns.keys()-out.keys()),
                table=dict(value=abjad(TABLE),letters="".join(w[0] for w in labels),labels=labels),
                circle=dict(value=abjad(SIX.replace(" ","")),letters="".join(initial(w) for w in first),labels=first))


if __name__=="__main__":
    out=freeze(Path(sys.argv[1]))
    dest=HERE/"keys.json"
    if sys.argv[2:]==["--create"]:
        with dest.open("xb") as f:f.write(encode(out))
    else:assert dest.read_bytes()==encode(out)
    print(len(out["book"]),"derived")
    print(" ".join(f"{x}={d['value']}/{d['cue']}/{d['supporting_records']}/{d['possible_sets']}" for x,d in out["book"].items()))
    print(out["table"],out["circle"])
