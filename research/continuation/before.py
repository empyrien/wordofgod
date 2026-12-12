"""Check written-word relationships between short opening paragraphs and forms of address."""
from collections import defaultdict, Counter
from pathlib import Path
from random import Random
import json,sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"nineteen"))
from prayers import records, normalize, paragraphs, abjad


def select(folder,dev):
    for pin,m,raw in records(folder,"BH"):
        if (pin[-1] in '0123456')!=dev: continue
        ps=list(paragraphs(raw))
        if len(ps)<2:continue
        h=normalize(ps[0]).split()
        t=normalize(ps[1]).split()
        if not 2<=len(h)<=16 or len(t)<2:continue
        if t[0] in ("يا","اي"):j=1
        elif t[:2]==["ان","يا"] and len(t)>=3:j=2
        else:continue
        if len(t[j])<3:continue
        words=[w[2:] for w in h if w.startswith("ال") and len(w)>=5]
        yield (m["Language"].strip()," ".join(t[:j])),(pin,t[j],words)


def matches(a,b):
    return (a==b,a!=b and a[-2:]==b[-2:],a!=b and a[:2]==b[:2],a!=b and abjad(a)==abjad(b))


def check(folder,dev):
    groups=defaultdict(list)
    for key,t in select(folder,dev):
        groups[key].append(t)
    rng=Random(76134)
    sims=np.zeros((20000,4),dtype=np.int64)
    examples=[[] for _ in range(4)]
    for key,group in sorted(groups.items()):
        n=len(group)
        A=np.zeros((n,n,4),dtype=bool)
        for i,(pin,x,words) in enumerate(group):
            for w in words:
                for k,f in enumerate(matches(x,w)):
                    if f: examples[k].append([pin,x,w])
                for j,(_,y,_) in enumerate(group):
                    A[i,j]|=matches(y,w)
        idx=np.arange(n)
        a=idx.tolist()
        for t in range(20000):
            if t:rng.shuffle(a)
            sims[t]+=A[idx,a].sum(axis=0)
    metrics={}
    for j,k in enumerate(("exact","ending","beginning","sum")):
        pairs=Counter((a,b) for pin,a,b in examples[j])
        metrics[k]=dict(observed=int(sims[0,j]),expected=round(float(sims[1:,j].mean()),4),
            p=float((sims[:,j]>=sims[0,j]).mean()),distinct=len(pairs),examples=examples[j])
        print(k,{l:v for l,v in metrics[k].items() if l!="examples"})
    return dict(n=sum(len(g) for g in groups.values()),metrics=metrics)


if __name__=="__main__":
    data={name:check(Path(sys.argv[1]),name=="dev") for name in ("dev","test")}
    buf=json.dumps(data,ensure_ascii=False,indent=2,sort_keys=True)+"\n"
    f=Path(__file__).with_suffix(".json")
    if "--create" in sys.argv:
        with f.open("x",encoding="utf8") as target:target.write(buf)
    else:assert f.read_text()==buf
