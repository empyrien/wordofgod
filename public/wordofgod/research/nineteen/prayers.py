"""Suffixes of 19 prayers. Only markers locate the beginning of each suffix."""
from pathlib import Path
import sys, json
from collections import Counter
from random import Random
from itertools import combinations
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"order"))
from lists import records, paragraphs, normalize, LETTERS, FORMULA, marked
from counts import abjad


def save(name,out):
    dest=HERE/name
    buf=(json.dumps(out,ensure_ascii=False,indent=2,sort_keys=True)+"\n").encode()
    if "--create" in sys.argv:
        with dest.open("xb") as f:f.write(buf)
    else:
        assert dest.read_bytes()==buf, name


def read(folder):
    _,_,raw=next(records(folder,"BB00070"))
    rows=[]
    for line,c in zip(paragraphs(raw)[1:38:2],FORMULA):
        w=normalize(line).split()
        m=marked(w)
        assert m["letter"]==c
        rows.append([x for x in w[m["at"]+1:] if x not in LETTERS])
    assert len(rows)==19
    return rows


def cosine(vec):
    return np.array([[sum(n*b[k] for k,n in a.items())/
                      (sum(x*x for x in a.values())*sum(x*x for x in b.values()))**.5
                      for b in vec] for a in vec])


def shuffled(block):
    rng=Random(19261211)
    y=list(FORMULA)
    ans=[y]
    for _ in range(49999):
        s=[]
        for j in range(0,19,block):
            a=y[j:j+block]
            rng.shuffle(a)
            s.extend(a)
        ans.append(s)
    return np.array(ans)


def summarize(x):
    tail=int(np.sum(x>=x[0]-1e-11))
    return dict(observed=round(float(x[0]),8), shuffled_mean=round(float(x[1:].mean()),8),
                p=tail/len(x))


def scores(rows):
    letters=[Counter("".join(w)) for w in rows]
    matrices=dict(word=cosine([Counter(w) for w in rows]), character=cosine(letters),
                  ending=cosine([Counter(x[-2:] for x in w) for w in rows]),
                  residue=cosine([Counter(abjad(x)%19 for x in w if abjad(x)) for w in rows]))
    matrices["joint"]=np.mean(list(matrices.values()),axis=0)
    near=np.argmax(matrices["joint"]-2*np.eye(19),axis=1)
    valid=[j for j,c in enumerate(FORMULA) if FORMULA.count(c)>1]
    out=dict(lengths=list(map(len,rows)),nearest=[int(x)+1 for x in near],
             correct=[j+1 for j in valid if FORMULA[near[j]]==FORMULA[j]])
    assert len(valid)==13
    i,j=np.triu_indices(19,1)
    for name,size in (("blocks",5),("free",19)):
        labels=shuffled(size)
        mask=(labels[:,i]==labels[:,j]).astype(float)
        assert np.all(mask.sum(axis=1)==18)
        stats={}
        for k,A in matrices.items():
            x=A[i,j]
            same=mask@x
            stats[k]=summarize(same/18-(x.sum()-same)/153)
        frac=np.zeros(len(labels))
        for n,v in enumerate(letters):
            for c in sorted(set(FORMULA)):
                frac+=(labels[:,n]==c)*(v[c]/sum(v.values()))
        stats["own_letter"]=summarize(frac)
        out[name]=stats
    return out


if __name__=="__main__":
    rows=read(Path(sys.argv[1]))
    freq=Counter(w for r in rows for w in set(r))
    result=dict(primary=scores([[w for w in r if freq[w]<10] for r in rows]),untrimmed=scores(rows))
    save("prayers.json",result)
    for k,d in result.items(): print(k,d["blocks"],d["correct"])
