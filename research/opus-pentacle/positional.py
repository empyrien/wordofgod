"""Fixed tests for identical names appearing twice. See reverse-positions-plan.md."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import combinations,permutations
from math import comb
from pathlib import Path
from functools import lru_cache
import csv


def read(file):
    with Path(file).open(encoding="utf8")as f:
        return list(csv.DictReader(f))


def write(dest,name,values,fields=None):
    with (dest/(name+".csv")).open("x",encoding="utf8",newline="")as f:
        out=csv.DictWriter(f,fields or list(values[0]),lineterminator="\n")
        out.writeheader()
        out.writerows(values)


def reverse(i,b=10):
    """Nonzero final digit, at least two digits, so the reversal is involutive."""
    if i<b or i%b==0:
        return -1
    r=0
    while i:
        i,d=divmod(i,b)
        r=b*r+d
    return r


@lru_cache(None)
def edges(n,b=10,origin=1,back=False):
    assert b>1 and origin in (0,1)
    def ix(i):
        return (n-1-i if back else i)+origin
    nums={ix(i):i for i in range(n)}
    pairs=set()
    for x,i in nums.items():
        j=nums.get(reverse(x,b),-1)
        if i<j:
            pairs.add((i,j))
    assert len({i for p in pairs for i in p})==2*len(pairs)
    return frozenset(pairs)


def repeated(w):
    lookup=defaultdict(list)
    for i,a in enumerate(w):
        if a:lookup[a].append(i)
    return lookup,{tuple(v)for v in lookup.values()if len(v)==2}


def matchings(n,d,m):
    """Number of hits among d disjoint random word pairs and m fixed reversal edges.

    E[choose(X,j)] is choose(d,j) times the probability that j specified pairs
    land on different reversal edges. For each placement remove the used endpoints.
    Recover the probability mass by binomial inversion.
    """
    assert 0<=2*max(d,m)<=n and min(d,m)>=0
    moments=[F(1)]
    for j in range(min(d,m)):
        moments.append(moments[-1]*F((d-j)*2*(m-j),(j+1)*(n-2*j)*(n-2*j-1)))
    p=[sum((-1)**(j-k)*comb(j,k)*moments[j]for j in range(k,len(moments)))for k in range(len(moments))]
    assert sum(p)==1 and min(p)>=0
    return tuple(p)


def rotations(n,pairs,mask):
    """Histogram over all n origin choices, preserving every gap and all words."""
    # Use both directions of the edge. Each hit of a given (ordered) pair
    # yields one shift, even when the endpoints are half the list apart.
    shifts=[0]*n
    starts=defaultdict(list)
    for a,b in mask:
        starts[(b-a)%n].append(a)
        starts[(a-b)%n].append(b)
    for x,y in pairs:
        for i in starts[(y-x)%n]:
            shifts[(i-x)%n]+=1
    hist=Counter(shifts)
    return tuple(F(hist[i],n)for i in range(max(hist)+1)),shifts


def conv(left,right):
    out=[F(0)]*(len(left)+len(right)-1)
    for i,x in enumerate(left):
        for j,y in enumerate(right):
            out[i+j]+=x*y
    return out


def mean(p):
    return sum(k*val for k,val in enumerate(p))


def parts(w):
    n=len(w);M=edges(n)
    loc,d=repeated(w)
    hits=d&M
    a=matchings(n,len(d),len(M))
    b,shifts=rotations(n,d,M)
    assert shifts[0]==len(hits)
    return loc,d,M,hits,a,b,shifts


def assess(w):
    loc,d,M,hits,a,b,shifts=parts(w)
    k=len(hits)
    eq=sum(comb(len(v),2)for v in loc.values())
    kept=sum(bool(w[i])and w[i]==w[j]for i,j in M)
    return dict(n=len(w),known=sum(map(bool,w)),types=len(loc),all_equal=eq,all_reversed=kept,
                doubles=len(d),possible=len(M),successes=k,
                perm_mean=float(mean(a)),perm_tail=float(sum(a[k:])),
                turn_mean=float(mean(b)),turn_tail=float(sum(b[k:])),
                shifts=" ".join(str(i)for i,v in enumerate(shifts)if v>=k)if k else "all")


def selftest():
    assert reverse(57)==75 and reverse(69)==96 and reverse(35,6)==35
    assert all(reverse(z)==-1 for z in (0,1,9,10,100))
    assert len(edges(96))==34 and (56,74)in edges(96)
    assert edges(96,10,1,True)=={(95-j,95-i)for i,j in edges(96)}
    for n in range(2,9):
        for d in range(n//2+1):
            # Distinguish labels, quotient out the unused positions by construction.
            m=n//2
            masks=[{(2*i,2*i+1)for i in range(h)}for h in range(m+1)]
            hist=[Counter()for s in masks]
            for order in permutations(range(n),2*d):
                a={tuple(sorted(t))for t in zip(order[::2],order[1::2])}
                for s,c in zip(masks,hist):
                    c[len(a&s)]+=1
            for s,c in zip(masks,hist):
                assert matchings(n,d,len(s))==tuple(F(c[k],sum(c.values()))for k in range(max(c)+1))
    for n in (23,58,96,105,213):
        for step in (1,3,10,22):
            w=[str((i*step+7)%(n//2+1))for i in range(n)]
            loc,d,m,h,a,b,shifts=parts(w)
            for shift in range(n):
                v=w[-shift:]+w[:-shift]
                assert len(repeated(v)[1]&m)==shifts[shift]
    assert assess([""]*31)["doubles"]==0
    print("Exact matching probabilities, rotation histories and missing slots verified.")


if __name__=="__main__":
    selftest()
