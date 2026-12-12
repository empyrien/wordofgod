"""Fit a forward-only extraction rule on discovery records. No sentence index."""
import json
from collections import Counter
from hashlib import sha256
from math import log2
from pathlib import Path
import sys
sys.dont_write_bytecode=True
from sample import HERE, records, normalize, split, lang, paragraphs, cases, SNAPSHOT


def encode(data):
    return (json.dumps(data,sort_keys=True,ensure_ascii=False,indent=2)+"\n").encode()


class Pairs:
    def __init__(self):
        self.first=Counter()
        self.second=Counter()
        self.pairs=Counter()
        self.total=0
        self.cache={}

    def add(self,t):
        self.first.update(t[:-1])
        self.second.update(t[1:])
        self.pairs.update(zip(t,t[1:]))
        self.total+=len(t)-1

    def weight(self,x,y):
        k=(x,y)
        if k not in self.cache:
            a,b=self.first[x],self.second[y]
            if a<5 or b<5:
                return 0
            relative=(self.pairs[k]*self.total+20*b)/((a+20)*b)
            self.cache[k]=round(1000000*max(-6,min(6,log2(relative))))
        return self.cache[k]


def train(folder):
    out={c:Pairs() for c in ("ar","fa")}
    seen=set()
    for pin,_,raw in records(folder):
        if split(pin)!=0:
            continue
        for p in paragraphs(raw):
            t=normalize(p).split()
            if len(t)<12:
                continue
            label=lang(t)
            if label=="-":
                continue
            digest=sha256(" ".join(t).encode()).digest()
            if digest in seen:
                continue
            seen.add(digest)
            out[label].add(t)
    return out


def extract(words,offsets,shift=0):
    return [[words[shift+95*j+19*i+d] for i,d in enumerate(offsets)] for j in range(5)]


def matrix(words,model):
    edges=[]
    for j in range(4):
        m=j*19
        edges.append([[model.weight(words[m+a],words[m+19+b]) if b>=a-9 else None
                       for b in range(19)] for a in range(19)])
    return edges


def best(edges):
    # State is first offset and current offset. Smaller tuple wins a tie.
    def better(x,y):
        return x[0]>y[0] or (x[0]==y[0] and x[1]<y[1])
    full=(-10**25,())
    for start in range(19):
        prev={start:(0,(start,))}
        for i,table in enumerate(edges):
            nxt={}
            for a,(v,path) in prev.items():
                for b in range(max(0,a-9),min(19,start+10 if i==3 else 19)):
                    z=(v+table[a][b],path+(b,))
                    if b not in nxt or better(z,nxt[b]):
                        nxt[b]=z
            prev=nxt
        for z in prev.values():
            if better(z,full):
                full=z
    return full


def fit(rows,model):
    totals=[[[0]*19 for i in range(19)] for j in range(4)]
    for row in rows:
        for fragment in range(5):
            edges=matrix(row[95*fragment:95*fragment+95],model)
            for j,t in enumerate(edges):
                for a,values in enumerate(t):
                    for b,v in enumerate(values):
                        if v is not None:
                            totals[j][a][b]+=v
    val,path=best(totals)
    return dict(offsets=path, discovery=len(rows), mean=val/(1e6*20*len(rows)))


def design(folder,challenge):
    model=train(folder)
    pool={pin:(i,c,w) for pin,i,c,w in cases(folder)}
    assert set(pool)==set(challenge)
    result={"commit":SNAPSHOT["commit"]}
    for c in model:
        result[c]={"training_transitions":model[c].total}
        for stage in ("original","planted"):
            rows=[(w if stage=="original" else challenge[pin]) for pin,(i,label,w) in pool.items()
                  if i==1 and label==c]
            result[c][stage]=fit(rows,model[c])
            model[c].cache.clear()
    return result,pool,model


if __name__=="__main__":
    f=Path(sys.argv[2])
    assert sha256(f.read_bytes()).hexdigest() in (HERE/"protocol.md").read_text()
    result,_,_=design(Path(sys.argv[1]),json.loads(f.read_bytes()))
    with (HERE/"forecast.json").open("xb") as dest:
        dest.write(encode(result))
    print(result)
