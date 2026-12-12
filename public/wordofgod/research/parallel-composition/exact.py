"""Independent arithmetic from the saved test rows. All comparisons here are audits."""
import csv, json
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import permutations
from math import comb, factorial as fact
from pathlib import Path

D=Path(__file__).resolve().parent


def convolution(a,b):
    r=[0]*(len(a)+len(b)-1)
    for j,v in enumerate(a):
        for k,w in enumerate(b):
            r[j+k]+=v*w
    return r


def matches(a,b,exclude_shared=False):
    return a!=b and a[-2:]==b[-2:] and (not exclude_shared or
                not (set(a[:-2]) & set(b[:-2])))


def distribution(rows,strict=False):
    # Count placements of non-attacking rooks on allowed matches. Only rows
    # with the same ending share columns. Each local bit mask indexes columns.
    n=len(rows)
    coeff=[1]
    for ending in sorted({r["target"][-2:] for r in rows}):
        labels=[r["label"] for r in rows if r["label"][-2:]==ending]
        masks=Counter({0:1})
        for r in rows:
            if r["target"][-2:]!=ending:continue
            nxt=masks.copy()
            for j,a in enumerate(labels):
                if not matches(a,r["target"],strict):continue
                for mask,v in masks.items():
                    if not ((mask>>j)&1):nxt[mask|(1<<j)]+=v
            masks=nxt
        local=Counter()
        for mask,v in masks.items():local[bin(mask).count("1")]+=v
        coeff=convolution(coeff,[local[i] for i in range(max(local)+1)])
    # Choose j successes and use inclusion-exclusion for further successes.
    ways=[sum((-1)**(i-j)*comb(i,j)*coeff[i]*fact(n-i)
              for i in range(j,len(coeff))) for j in range(len(coeff))]
    assert min(ways)>=0 and sum(ways)==fact(n)
    if n<=8:
        direct=Counter(sum(matches(x["label"],y["target"],strict) for x,y in zip(rows,p))
                       for p in permutations(rows))
        assert ways==[direct[j] for j in range(max(direct)+1)]
    return ways


def compare(rows,keys=("frame",),strict=False):
    groups=defaultdict(list)
    for r in rows:groups[tuple(r[key] for key in keys)].append(r)
    dist=[1]
    for part in groups.values():
        dist=convolution(dist,distribution(part,strict))
    hits=sum(matches(r["label"],r["target"],strict) for r in rows)
    tail=Fraction(sum(dist[hits:]),sum(dist))
    return dict(n=len(rows),groups=len(groups),hits=hits,mean=sum(i*v for i,v in enumerate(dist))/sum(dist),
                probability=str(tail),p=float(tail))


def analyze():
    with (D/"test.csv").open(encoding="utf8") as f:rows=list(csv.DictReader(f))
    a=compare(rows)
    out=dict(primary=a,prefix=compare(rows,("prefix",)),disjoint=compare(rows,strict=True))
    unique={}
    for r in rows:unique.setdefault(r["label"],r)
    out["one_per_label"]=compare(list(unique.values()))
    # Compare the original full-word predictions on shared coverage.
    for method,other in [("name","formula"),("name","ending"),("within_name","within_ending")]:
        pairs=Counter((r[method]==r["target"],r[other]==r["target"]) for r in rows if r[method] and r[other])
        w,l=pairs[True,False],pairs[False,True]
        out[method+"_"+other]=dict(wins=w,losses=l,ties=sum(pairs.values())-w-l,
            paired_tail=sum(comb(w+l,i) for i in range(w,w+l+1))/2**(w+l))
    return out


if __name__=="__main__":
    print(json.dumps(analyze(),ensure_ascii=False,indent=2))
