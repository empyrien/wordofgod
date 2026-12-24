"""Why might a full-value instruction search never be able to ask for these words?

Diagnostic after the observed miss. There is no search for text in the null.
"""
from pathlib import Path
from collections import Counter
from itertools import groupby
from math import prod
import sys
from reverse import (PAIRFILE,picks,load,HERE,N,wanted,rawbook,string,save)

STEPS=(4,5,6,7,8,9,10,12,16,19,24,32,36,38,48,57)
BUDGETS=(52,10307)


def ways(k,n):
    if k>n:return 0
    return prod(range(n-k+1,n+1))


def expectation(hist,frequencies,n):
    """Expected starts of a fixed ordered word-value prefix in a shuffled work."""
    m=sum(frequencies.values())
    if n<m:return 0.
    val=1
    for v,c in frequencies.items():
        if hist[v]<c:return 0.
        val*=ways(c,hist[v])
    return val*(n-m+1)/ways(m,n)


def runs(seq):
    return max((sum(1 for _ in items) for v,items in groupby(seq) if v==1),default=0)


def capacity(v,room):
    """For each zero-based start, maximum number of consecutive instructions fitting."""
    j=0
    total=0
    for i,x in enumerate(v):
        while j<len(v) and v[j]>0 and total+v[j]<=room:
            total+=v[j]
            j+=1
        yield i,j-i,total
        if j==i:j+=1
        else:total-=x


def tests():
    from random import Random
    from itertools import permutations
    rng=Random(111)
    for n in range(68):
        nums=rng.choices(range(13),k=n)
        for i,b,w in capacity(nums,11):
            v=nums[i:]
            j=0
            while j<len(v) and v[j]>0 and sum(v[:j+1])<=11:j+=1
            assert (b,w)==(j,sum(v[:j]))
    for p in ((1,1),(1,3,1),(2,1,3),(4,5)):
        z=(1,1,2,3,4)
        cand=list(permutations(z))
        allhits=sum(a[i:i+len(p)]==p for a in cand for i in range(6-len(p)))
        assert abs(expectation(Counter(z),Counter(p),5)-allhits/len(cand))<1e-12


def main(root,out):
    tests()
    measures=[]
    for lab,p in picks(load(PAIRFILE)):
        ins=list(wanted(p,"sum"))
        longest=max(len(list(items))for val,items in groupby(enumerate(p),key=lambda pair:pair[1]-pair[0]))
        measures.append((lab,ins,longest,Counter(ins)))
    chances={lab:[0,0.,0.]for lab,ins,run,freq in measures}
    freq_by_room=Counter()
    bins=Counter()
    rare=[]
    stretches=[]
    min_for={}
    extent=Counter()
    best=Counter()
    for k,f,ends,w,v in rawbook(root):
        panel=k[:2]; n=len(v)
        counts=Counter(v)
        extent[panel,"positions"]+=n
        extent[panel,"records"]+=1
        extent[panel,"unavailable"]+=counts[0]
        extent[panel,"ones"]+=counts[1]
        best[panel]=max(best[panel],runs(v))
        for i,x in enumerate(v):
            if x==1 and i>0 and v[i-1]==1:
                rare.append(dict(source=k,start=i,values=string(v[i-1:i+2])))
        for lab,ins,run,freq in measures:
            q=expectation(counts,freq,n)
            chances[lab][0]+=int(q>0)
            chances[lab][1]+=q
            chances[lab][2]=max(chances[lab][2],q)
        for limit in BUDGETS:
            for i,b,total in capacity(v,limit):
                freq_by_room[panel,limit,b]+=1
                if limit==52 and b>=5:
                    path=[];a=0
                    for x in v[i:i+b]:
                        a+=x;path.append(a)
                    stretches.append(dict(source=k,family=f,word=i+1,length=b,span=total,
                                         values=string(v[i:i+b]),positions=string(path)))
        # Minimum total among every valid window, not just the best known cases.
        c=[0];last=-1
        for i,x in enumerate(v):
            if x==0:last=i
            c.append(c[-1]+x)
            for length in STEPS:
                if length>i-last:break
                t=i+1-length
                size=c[-1]-c[t]
                prior=min_for.get((panel,length))
                if prior is None or size<=prior[0]:
                    min_for[panel,length]=min(prior or (size,k,t+1),(size,k,t+1))
    rows=[]
    for lab,ins,run,freq in measures:
        poss,ex,mx=chances[lab]
        rows.append(dict(label=lab,required=len(ins),adjacent_words=run,steps_of_one=freq[1],
                    longest_ones=runs(ins),works_with_inventory=poss,
                    expected_prefixes=f"{ex:.10g}",maximum_single_work=f"{mx:.10g}"))
    out.mkdir()
    save(out/"opportunity.csv",rows)
    save(out/"only-ones.csv",rare)
    save(out/"five-or-more.csv",sorted(stretches,key=lambda r:(-r["length"],r["source"],r["word"])))
    save(out/"room.csv",[dict(author=a,room=s,length=t,starts=n)for (a,s,t),n in sorted(freq_by_room.items())])
    save(out/"minimum.csv",[dict(author=a,length=n,words=measure,source=k,start=p)
                             for (a,n),(measure,k,p) in sorted(min_for.items())])
    save(out/"sources.csv",[dict(author=a,**{k:n for (b,k),n in extent.items()if b==a},longest_ones=best[a])for a in ("BB","BH")])
    for end in ("e","c"):
        z=[r for r in rows if r["label"].endswith(end)]
        print(end,min(r['adjacent_words']for r in z),min(r['longest_ones']for r in z),
              sum(float(r["expected_prefixes"])for r in z))
    for s in BUDGETS:
        print(s,"raw reaches",[(l,sum(n for (a,r,t),n in freq_by_room.items()if r==s and t>=l))for l in (5,8,9,24,36,38,48)])


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
