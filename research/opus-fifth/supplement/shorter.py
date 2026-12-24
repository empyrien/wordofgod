"""Partial order follow-up. See shorter-plan.md. No access to the original passages.
python3 -B shorter.py SETS_CSV NEW_DIRECTORY
"""
from collections import Counter,defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import permutations,combinations,groupby
from math import comb,factorial,lcm
from pathlib import Path
from random import Random
from csv import DictReader,DictWriter
import sys

METRICS=("one_drop","in_order","five")
DRAWS=99999
SCALE=840


def put(d,name,rows):
    assert rows
    with (d/(name+".csv")).open("x",encoding="utf8",newline="") as f:
        wr=DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        wr.writeheader()
        wr.writerows(rows)


def longest(p):
    # All solutions by position. A record may have a single maximum or several.
    a=[]
    for i,x in enumerate(p):
        paths=[s+(i,)for j,y in enumerate(p[:i]) if y<x for s in a[j]] or [(i,)]
        high=max(map(len,paths))
        a.append([s for s in paths if len(s)==high])
    high=max(len(paths[0])for paths in a)
    return [s for paths in a for s in paths if len(s)==high]


def enumeration(p):
    for n in range(len(p),0,-1):
        valid=[]
        for m in combinations(range(len(p)),n):
            elts=[p[j]for j in m]
            if elts==sorted(elts):valid.append(m)
        if valid:return valid


def getorder(a,b):
    assert len(set(a))==len(set(b))==len(a)==len(b)
    rev={w:i+1 for i,w in enumerate(sorted(b))}
    return [rev[y]for x,y in sorted(zip(a,b))]


def describe(seq):
    n=len(seq)
    ans=sorted(longest(seq))
    assert ans==enumeration(seq)
    inv=sum(x>y for x,y in combinations(seq,2))
    length=len(ans[0])
    desc=len(longest([-x for x in seq])[0])
    return dict(n=n,pattern="".join(map(str,seq)),length=length,backwards=desc,solutions=len(ans),
                subsets=" ".join("".join(str(i+1)for i in t)for t in ans),inversions=inv,
                one_drop=int(length>=n-1),one_back=int(desc>=n-1),
                in_order=1-F(inv,comb(n,2)),five=int(length>=5),
                packet=int(len(ans)==1 and length>=max(n-1,5)))


def base():
    for n in range(5,9):
        counts=Counter()
        for p in permutations(range(1,n+1)):
            roots=longest(p)
            k=len(roots[0])
            counts[k,len(roots)==1]+=1
        assert sum(counts.values())==factorial(n)
        assert sum(v for (k,_),v in counts.items() if k>=n-1)==(n-1)**2+1
        for (k,u),v in sorted(counts.items()):
            yield dict(n=n,length=k,unique=int(u),permutations=v,total=factorial(n),chance=str(F(v,factorial(n))))


def panels(path):
    keys=("record","window","other record","other window")
    with path.open(encoding="utf8")as f:
        for i,d in enumerate(DictReader(f),1):
            raw=":".join(d[k]for k in keys)
            rank=sha256(raw.encode()).hexdigest()
            a,b=[list(map(int,d[name].split()))for name in ("places","other places")]
            s=describe(getorder(a,b))
            assert int(d["words"])==s["n"]
            assert d["order"]==("in step" if s["length"]==s["n"] else "mirrored"if s["backwards"]==s["n"]else "neither")
            yield dict(row=i,kind=d["kind"],work=d["work"],other=d["other work"],id=raw,rank=rank,**s)


def subsample(rows):
    used=set()
    for x in sorted(rows,key=lambda d:d["rank"]):
        pair={x["work"],x["other"]}
        assert len(pair)==2
        x["disjoint"]=int(not used.intersection(pair))
        if x["disjoint"]:used.update(pair)
    assert len(used)==2*sum(x["disjoint"]for x in rows)


def histogram(rows,name):
    for kind in ("explained","plain"):
        for n in range(5,9):
            z=[r for r in rows if r["n"]==n and r["kind"]==kind]
            yield dict(sample=name,kind=kind,size=n,sets=len(z),one_drop=sum(r["one_drop"]for r in z),
                       one_back=sum(r["one_back"]for r in z),five=sum(r["five"]for r in z),
                       eligible=sum(r["packet"]for r in z),
                       in_order=float(sum(r["in_order"]for r in z)/len(z)) if z else "",
                       **{"length"+str(i):sum(r["length"]==i for r in z)for i in range(1,9)})


def exact(pairs):
    pm={0:F(1)};h=0
    for a,b in pairs:
        s=len(a);n=len(a)+len(b);m=sum(x["one_drop"]for x in a+b)
        h+=sum(x["one_drop"]for x in a)
        out=defaultdict(F)
        law={j:F(comb(m,j)*comb(n-m,s-j),comb(n,s))for j in range(max(0,s-(n-m)),min(m,s)+1)}
        assert sum(law.values())==1
        for i,p in pm.items():
            for j,q in law.items():out[i+j]+=p*q
        pm=out
    assert sum(pm.values())==1
    return sum(p for k,p in pm.items()if k>=h)


def score(rows,name):
    pools=defaultdict(list)
    for z in rows:pools[z["n"],z["kind"]].append(z)
    matched=[(pools[n,"explained"],pools[n,"plain"])for n in range(5,9)if pools[n,"explained"] and pools[n,"plain"]]
    assert matched
    explained=sum(len(a)for a,b in matched)
    ordinary=sum(len(b)for a,b in matched)
    # With fixed sample sizes the null varies only in which rows are explained.
    common=lcm(*(len(b)for a,b in matched))
    deck=[]
    observed=[0,0,0];expect=[0,0,0]
    for a,b in matched:
        def unit(r):
            return tuple(int(r[k]*SCALE)for k in METRICS)
        scale=common//len(b)
        vals=[unit(x)for x in a+b]
        for j in range(len(METRICS)):
            observed[j]+=sum(x[j]for x in vals[:len(a)])*len(vals)*scale
            expect[j]+=sum(x[j]for x in vals)*len(a)*scale
        deck.append((len(a),vals,scale*len(vals)))
    cuts=[F(x-y,common*explained*SCALE)for x,y in zip(observed,expect)]
    assert cuts==[sum(sum(x[k]for x in a)-F(len(a),len(b))*sum(x[k]for x in b)for a,b in matched)/explained for k in METRICS]
    rng=Random(10822247);hit=[0,0,0]
    for _ in range(DRAWS):
        v=[0,0,0]
        for s,vals,fac in deck:
            rng.shuffle(vals)
            for t in vals[:s]:
                for k in range(3):v[k]+=fac*t[k]
        for k in range(3):hit[k]+=v[k]>=observed[k]
    p=exact(matched)
    for j,k in enumerate(METRICS):
        raw=F(1+hit[j],1+DRAWS)
        yield dict(sample=name,metric=k,explained=explained,ordinary=ordinary,
                   explained_only_or_ordinary_only=len(rows)-explained-ordinary,difference=float(cuts[j]),
                   exact_first=float(p)if j==0 else "",exact_first_corrected=float(min(3*p,1))if j==0 else "",
                   exceed=hit[j],draws=DRAWS,raw=float(raw),corrected=float(min(3*raw,1)))


def run(src,out):
    out.mkdir()
    cases=list(panels(src));subsample(cases)
    assert Counter(r["kind"]for r in cases)=={"explained":108,"plain":222}
    put(out,"subsequences",cases)
    groups=[(cases,"all"),([r for r in cases if r["disjoint"]],"disjoint")]
    put(out,"baseline",list(base()))
    put(out,"sizes",[x for panel,n in groups for x in histogram(panel,n)])
    put(out,"comparison",[x for panel,n in groups for x in score(panel,n)])
    for g in ("explained","plain"):
        z=[r for r in cases if r["kind"]==g]
        print(g,len(z),{k:sum(r[k]for r in z)for k in ("one_drop","one_back","five","packet","disjoint")})


if __name__=="__main__":
    run(*(Path(p)for p in sys.argv[1:]))
