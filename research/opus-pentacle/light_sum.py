"""Transfer the position sum without changing the sequence. See same-transfer-plan.md."""
import argparse
from collections import Counter
from itertools import combinations,product
import json
from pathlib import Path
from random import Random

from same import LETTERS, VALUES, HERE, inclusion, save, join, total, matches
from predict import normalize,LETTER_NAMES,GLYPHS

PANEL=("BB00227","BB00181","BB00212","BB00254")
SEED=28141000
DRAWS=99999
SOURCE=HERE.parent/"nineteen"
NAMES={}
for name,c in zip([v for v in LETTER_NAMES if v!="زاي"],GLYPHS):
    for stem in set([name]+([name[:-1]] if name.endswith("اء") else [])+(["زاي"] if c=="ز" else [])):
        for prefix in ("","ال"):
            NAMES[prefix+stem]=c


def extract(pp):
    t=[(i,j,w) for i,q in pp for j,w in enumerate(normalize(q).split(),1)]
    loc=[t[k-1] for k,(_,_,v) in enumerate(t) if k and v in ("كله","كلها")]
    assert len(loc)>=28
    return loc[:28],len(loc)


def other(pp):
    names=[]
    rows=[]
    for i,t in pp:
        w=normalize(t).split()
        at=next((j for j,v in enumerate(w[:-1]) if v=="ذات" and w[j+1] in NAMES),None)
        if at is None:
            continue
        rel=next((j for j in range(at) if w[j] in ("التي","الذي")),None)
        names.append([i,w[at+1]])
        rows.append((i,rel or 0,w[rel-1] if rel else ""))
    return rows,names


def collect(base,out):
    expected=json.loads((SOURCE/"anchor.json").read_text())["controls"]
    expected={v["id"]:v["words"] for v in expected.values()}
    assert set(expected)==set(PANEL)
    tests=json.loads((SOURCE/"affirmation.json").read_text())
    data={}
    log=[]
    positions=[]
    for key,f,pp in inclusion.readings(base,"BB"):
        if key in PANEL:
            found,n=extract(pp)
            assert [w for p,j,w in found]==expected[key]
            panel="light"
        elif key in tests:
            rec=tests[key]
            labels=rec["strict"]
            ready=len(labels["names"])==28 and labels["forward"]>=26
            found,names=other(pp)
            n=len(names)
            if ready:
                assert names[:28]==labels["names"],key
            log.append([key,f,rec["direction"],len(labels["names"]),labels["forward"],n,
                        sum(bool(w) for p,j,w in found),int(ready and n==28)])
            if not ready or n!=28:
                continue
            panel="forward" if rec["direction"]=="forward" else "negation"
        else:
            continue
        assert len(found)==28
        for i,(p,j,w) in enumerate(found,1):
            positions.append([key,f,panel,i,p,j,w,LETTERS[i-1],n])
        data[key]=(f,panel,[w for p,j,w in found])
    assert set(PANEL)<=set(data)
    save(out,"light-words.csv","pin family panel slot paragraph word text expected repetitions",positions)
    save(out,"light-eligibility.csv","pin family prediction reported abjad actual with_word order_ok",log)
    return data


def equal(a,b,kaf=False):
    return tuple(i for i,(x,y) in enumerate(zip(a,b),1)
                 if x and x==y and (not kaf or x.endswith("ك")))


def repair(m):
    """All one- and two-place changes of equality giving the proposed joint hit."""
    s=set(m)
    out=[]
    for n in (1,2):
        for p in combinations(range(1,29),n):
            r=s.symmetric_difference(p)
            if len(r)==14 and total(r)==1000:
                out.append(join(p))
    return " / ".join(out)


def pairs(data):
    for p,q in combinations(list(PANEL)+sorted(set(data)-set(PANEL)),2):
        f,one,a=data[p]
        g,two,b=data[q]
        if f==g:
            panel="related"
        elif not all(a) or not all(b):
            panel="incomplete"
        elif p in PANEL and q in PANEL:
            panel="light"
        else:
            panel="other"
        yield panel,p,q,a,b


def offsets(a,b):
    import same
    for direction,v in (("forward",b),("reverse",b[::-1])):
        for k in range(28):
            m=equal(a,v[k:]+v[:k])
            for order,letters in same.VECTORS.items():
                cost=sum(same.WEIGHT[letters[j-1]] for j in m)
                yield [direction,k,order,len(m),cost,int(len(m)==14 and cost==1000),join(m)]


def joint(matrix,costs):
    """One score per family, not the count of correlated pairs that passed."""
    pairs=[(len(mask),sum(costs[j] for j in mask)) for mask in matrix]
    hit=lambda a,b:any(abs(n-14)<=a and abs(v-1000)<=b for n,v in pairs)
    return tuple(int(hit(a,b)) for a,b in ((0,0),(0,5),(1,5),(2,5)))


def sample(masks,n=DRAWS):
    matrix=[[i-1 for i in m] for m in masks]
    real=joint(matrix,VALUES)
    rows=[]
    for start in (0,6):
        acc=[0]*4
        rng=Random(SEED)
        for _ in range(n):
            tail=list(VALUES[start:])
            rng.shuffle(tail)
            y=joint(matrix,VALUES[:start]+tuple(tail))
            for k,val in enumerate(y):
                acc[k]+=val
        for code,x,v in zip(("exact","within5","one_within5","two_within5"),real,acc):
            rows.append([start,code,x,v,n,(v+1)/(n+1) if x else 1.0])
    return rows


def run(base,out):
    out.mkdir(exist_ok=True,parents=True)
    data=collect(base,out)
    observed=[]
    masks=[]
    shifts=[]
    for panel,p,q,a,b in pairs(data):
        for mode,kaf in (("word",False),("final_k",True)):
            m=equal(a,b,kaf)
            s=total(m)
            if not kaf and panel=="light":
                assert m==matches(a,b)
                masks.append(m)
                shifts.extend([p,q,*o] for o in offsets(a,b))
            observed.append([panel,p,q,mode,len(m),s,join(m),int(len(m)==14 and s==1000),repair(m)])
    assert len(masks)==6
    save(out,"light-pairs.csv","set a b policy count sum places joint possible_flips",observed)
    save(out,"light-offsets.csv","a b orientation shift vector count sum joint places",shifts)
    save(out,"light-null.csv","fixed_first test observed any shuffles tail_plus_one",sample(masks))
    print("Primary",[(len(x),total(x)) for x in masks])
    print("Other",Counter(r[0] for r in observed if r[3]=="word"))


def check():
    m=(1,2,3,4,5,6,9,10,14,15,16,17,21,22)
    assert joint([[i-1 for i in m]],VALUES)==(1,1,1,1)
    assert repair(m[:-1])=="22"
    assert equal(["كتابك","","نور"],["كتابك","","نور"],True)==(1,)
    assert equal(["كتابك","","نور"],["كتابك","","نور"])==(1,3)
    x,n=extract([(j,"بك كله") for j in range(1,30)])
    assert n==29 and x[-1]==(28,1,"بك")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("collection",type=Path,nargs="?")
    cli.add_argument("dest",type=Path,nargs="?")
    args=cli.parse_args()
    check()
    if args.collection:
        run(args.collection,args.dest)
