"""Describe the initial sighting. No probability computed here is confirmatory.
python3 -B position_checks.py COLLECTION OCEAN_PDF OUTPUT
"""
from pathlib import Path
from collections import Counter,defaultdict
from tempfile import TemporaryDirectory
from fractions import Fraction as F
import random,sys
from positional import read,write,edges,matchings,assess,parts
import stem_crossing
import ink_manuscript as ms
from same_leaf import clean
from pen_review import places

def raw_positions():
    with TemporaryDirectory()as wd:
        pages=ms.load(Path(wd))
    copies=[]
    for k in range(4):
        body=[w.text for i in range(509,515)for w in ms.lines(i,sorted(pages[i])[k][1])[0]]
        spots=places(body,ms.MID)
        first=max(i for i in range(spots[0])if body[i]=="قل")
        calls=[i for i in range(first,spots[-1]+5)if body[i]=="قل"]
        indices=[i for i in spots if body[i+2]!="قل"and body[i+2:i+4]!=ms.MID]
        places1=[sum(j<i for j in calls)for i in indices]
        places2=[spots.index(i)+1 for i in indices]
        assert len(indices)==96 and len(spots)==len(calls)==98
        copies.append((places1,places2))
    assert copies.count(copies[0])==4
    return copies[0]


def sources(collection,pdf):
    source=read("movement/words.csv")
    for paper in ("print","ink"):
        for c in (0,1):
            sub=[r for r in source if r["source"]==paper and r["clear"]==str(c)]
            assert len(sub)==96
            for field in ("head","triple"):
                w=[r[field]for r in sub]
                yield paper,c,field,w
                if paper=="ink" and c==0 and field=="head":
                    for label,pos in zip(["raw_qul","raw_min"],raw_positions()):
                        v=[""]*98
                        for i,j in enumerate(pos):v[j-1]=w[i]
                        yield label,c,field,v
    for nm,t in stem_crossing.data(collection,pdf,lambda s,t,n:t):
        if nm not in ("PI","Ocean"):
            continue
        full=[clean(row)for row in t[0]]
        yield nm,0,"head",[s[0]for s in full]
        yield nm,0,"triple",[" ".join(s)if all(s)else ""for s in full]


def rules(n,doubles):
    tests=[];rulelist=[]
    for b in range(2,21):
        for back in [False,True]:
            for origin in (0,1):
                mask=edges(n,b,origin,back)
                dist=matchings(n,len(doubles),len(mask))
                t=tuple(sum(dist[j:])for j in range(len(dist)))
                k=len(mask&doubles)
                tests.append(dict(base=b,start=origin,back=int(back),possible=len(mask),hits=k,
                                  tail=float(t[k]),hits_at=" ".join("%s-%s"%(i+1,j+1)for i,j in sorted(mask&doubles))))
                rulelist.append((mask,t))
    return tests,rulelist


def stress(n,doubles):
    # Preserve joint dependence between all 76 numbering rules on every draw.
    tests,rulelist=rules(n,doubles)
    N=99999;seed=691957
    rng=random.Random(seed)
    threshold=min(t[len(mask&doubles)]for mask,t in rulelist)
    proposed=next(t[len(mask&doubles)]for mask,t in rulelist if mask==edges(n))
    peredge=defaultdict(list)
    for j,(mask,t)in enumerate(rulelist):
        for pair in mask:peredge[pair].append(j)
    many=family=best=individual=0
    original=len(doubles&edges(n))
    for _ in range(N):
        loc=rng.sample(range(n),2*len(doubles))
        scores=Counter()
        digits=0
        for a,b in zip(loc[::2],loc[1::2]):
            e=(a,b)if a<b else(b,a)
            scores.update(peredge.get(e,()))
            digits+=int(e in edges(n))
        low=min((rulelist[j][1][v]for j,v in scores.items()),default=F(1))
        best+=int(low<=threshold)
        family+=int(low<=proposed)
        individual+=int(digits>=original)
        many+=int(max(scores.values(),default=0)>=original)
    result=[]
    for desc,q,h in [("decimal_fixed",proposed,individual),("any_matching_tail",proposed,family),
                     ("any_best_tail",threshold,best),("any_equal_count",original,many)]:
        result.append(dict(statistic=desc,threshold=float(q),trials=N,hits=h,estimate=(h+1)/(N+1),seed=seed))
    return tests,result


def conditional(n,doubles):
    """Exact short enumeration under local shuffles.

    Compute the intersection probability of each subset of reversal events.
    Only draw positions of the actual doubled words. Within a block use
    sampling without replacement. Obtain the tail by binomial inversion.
    """
    from itertools import combinations
    from math import comb,perm
    def exact(block,mask):
        pairs=sorted(doubles)
        bins=defaultdict(list)
        for i in range(n):bins[block(i)].append(i)
        def event(required):
            how=Counter(block(z)for pair in required for z in pair)
            total=1
            for a,k in how.items():total*=perm(len(bins[a]),k)
            def count(s,taken):
                if not s:return 1
                a,b=s[0]
                return sum(count(s[1:],taken|{x,y})for x in bins[block(a)]for y in bins[block(b)]
                           if x not in taken and y not in taken and (min(x,y),max(x,y))in mask)
            return F(count(required,set()),total)
        m=[sum(event(c)for c in combinations(pairs,j))for j in range(len(pairs)+1)]
        tail=sum((-1)**(j-2)*(j-1)*m[j]for j in range(2,len(m)))
        return tail,m[1]
    out=[]
    for desc,block in [
        ("all",lambda i:0),("decades",lambda i:i//10),
        ("final_pair_held",lambda i:0 if i<n-2 else i),("last_six_held",lambda i:0 if i<n-6 else i),
        ("first_18_held",lambda i:0 if i>=18 else i+1),
        ("three_phase",lambda i:i%3),("nine_phase",lambda i:i%9),("nineteen_phase",lambda i:i%19),
        ("groups_of_3",lambda i:i//3),("groups_of_9",lambda i:i//9),("groups_of_19",lambda i:i//19)]:
        tail,mu=exact(block,edges(n))
        if desc=="all":assert tail==sum(matchings(n,len(doubles),len(edges(n)))[2:])
        out.append(dict(control=desc,exact_tail=str(tail),p=float(tail),mean=float(mu)))
    return out


def run(collection,pdf,dest):
    dest.mkdir()
    trials=[];pairs=[];positions=[]
    for label,c,kind,w in sources(collection,pdf):
        loc,d,M,hits,a,b,shifts=parts(w)
        meta=dict(source=label,clear=c,kind=kind)
        trials.append(dict(**meta,**assess(w)))
        for i,j in sorted(d):
            pairs.append(dict(**meta,first=i+1,second=j+1,phrase=w[i],hit=int((i,j)in M)))
        if (label,c,kind)==("print",0,"head"):
            assert len(hits)==2 and len(d)==3
            tests,v=stress(len(w),d)
            write(dest,"bases",tests)
            write(dest,"search",v)
            write(dest,"local",conditional(len(w),d))
            for back in (False,True):
                for origin in range(len(w)):
                    r=w[::-1]if back else w[:]
                    r=r[-origin:]+r[:-origin]
                    h=sorted(parts(r)[3])
                    positions.append(dict(back=int(back),shift=origin,hits=len(h),
                        pairs=" ".join("%d-%d"%(a+1,b+1)for a,b in h)))
    write(dest,"shifts",positions)
    write(dest,"witnesses",trials)
    write(dest,"doubles",pairs)
    for z in trials:print(z["source"],z["clear"],z["kind"],z["doubles"],z["successes"],z["shifts"])


if __name__=="__main__":
    run(*(Path(s)for s in sys.argv[1:]))
