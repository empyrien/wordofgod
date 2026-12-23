"""Compare previously specified passages after removal of the arithmetic words.

Reference implementation with no vector index. Two passes per collection, no
crossing a word boundary. Score the query in each candidate feature space.
"""
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import combinations
from math import fsum,log,sqrt
from pathlib import Path
import argparse
import csv
import re

from mim import normalize
from reduced import inclusion,save,short,value,tokenize,NUM
HERE=Path(__file__).resolve().parent
PAIRS=(("period","BB00001.1278","BH00004.346"),("witr","BB00242.9","BH00001.21"),
       ("ra","BB00001.1278","BH01964.2"))
SEEDS="اغفر هو غرس غريس وتر دال مقت را فرض عدد اسم نقص شد".split()
CORE=re.compile("استعداد|ظهور|بيان|حقيقت|شمس")
EXACT=re.compile("[وف]?ب?(?:ال)?(?:"+"|".join(SEEDS)+")")
PART=re.compile("|".join(SEEDS))
MODES=("four","words","compound","binary","attribution")


def table(file):
    with file.open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def identify(pin,word):
    return f"{pin}.{word.split('.')[0]}"


def grid(frames):
    pairs=list(PAIRS)
    place={identify(r["pin"],r["word"]) for r in frames if r["pin"].startswith("BH") and r["bare"]=="فرض"}
    assert len(place)==1
    assert pairs[2][2]==next(iter(place))
    return pairs


def inventory(frames):
    words=defaultdict(list)
    for r in frames:
        if r["pin"].startswith("BH") and r["value"]:
            words[r["bare"]].append((identify(r["pin"],r["word"]),r["word"]))
    reported=defaultdict(set)
    for row in table(HERE.parent/"number-objects"/"checks.csv"):
        sense=short(normalize(row["object"]))
        if sense in words and row["number"]==str(value(sense)):
            reported[sense].add(row["place_id"])
    for p,q in combinations(sorted(words),2):
        a,b=value(p),value(q)
        if a<b:
            p,q=q,p
            a,b=b,a
        for op,v in [("sum",a+b),("difference",a-b)]:
            if op=="difference" and v<=0:
                continue
            yield [p,q,a,b,op,v,len(words[p])*len(words[q]),
                   " ".join(sorted(reported[p]))," ".join(sorted(reported[q])),
                   " ".join(f"{i}.{j.split('.')[-1]}" for i,j in words[p]),
                   " ".join(f"{i}.{j.split('.')[-1]}" for i,j in words[q])]


@lru_cache(maxsize=160000)
def features(w):
    if NUM.fullmatch(w) or EXACT.fullmatch(w):
        return ((),(),(),())
    gs=tuple(w[i:i+4] for i in range(len(w)-3))
    return gs,(w,) if len(w)>=3 else (),() if PART.search(w) else gs,() if CORE.search(w) else gs


def channels(items):
    c,g,r,s=Counter(),Counter(),Counter(),Counter()
    for w in items:
        z,u,v,t=features(w)
        c.update(z)
        g.update(u)
        r.update(v)
        s.update(t)
    return {"four":c,"words":g,"compound":r,"binary":c,"attribution":s}


def paragraph(base,discard):
    for pin,fam,paras in inclusion.readings(base):
        for p,raw in paras:
            key=f"{pin}.{p}"
            # All number-marker followers are excluded at their exact coordinates.
            words=[w for t in tokenize([(p,raw)],digits=True) if t
                   for _,j,w in [t] if not w.isdigit() and j not in discard.get(key,())]
            if words:
                yield key,fam,channels(words)


def vector(c,weight,binary):
    raw={t:(1 if binary else 1+log(n))*weight.get(t,weight[None]) for t,n in c.items()}
    norm=sqrt(fsum(x*x for x in raw.values()))
    return {w:a/norm for w,a in raw.items()}


def product(a,b):
    if len(a)>len(b):
        a,b=b,a
    return fsum(x*b[t] for t,x in a.items() if t in b)


def rank(results,b,scope):
    score=results[b]
    better=sum(results[i]>score+1e-12 for i in scope)
    ties=sum(abs(results[i]-score)<=1e-12 for i in scope)
    return better+ties,ties,len(scope),score


def trial():
    seq=channels("قوة اغفر غريس عدد هو هوش مردمان حقیقت".split())
    assert "اغفر" not in seq["four"] and "هو" not in seq["words"]
    assert "قوة" in seq["words"] and "مردم" in seq["binary"]
    assert not features("والمقت")[0] and not features("بالغرس")[0]
    assert not features("اسمهو")[2] and features("اسمهو")[0]
    assert not features("الشمس")[3] and features("الشمس")[0]
    assert not features("فبالعدد")[1]
    a=vector({"u":1,"v":1},{None:1},False)
    b=vector({"v":3,"w":3},{None:1},False)
    assert abs(product(a,b)-.5)<1e-12
    assert vector({}, {None:1},False)=={}
    assert rank({1:.8,2:.9,3:.8},1,[1,2,3])[:3]==(3,2,3)

def run(base,input_path,dest):
    dest.mkdir(parents=True,exist_ok=True)
    frames=table(input_path/"reduced-frame.csv")
    pairs=grid(frames)
    masked=defaultdict(set)
    number_keys=set()
    for r in frames:
        i=identify(r["pin"],r["word"])
        masked[i].add(int(r["word"].split(".")[1]))
        number_keys.add(i)
    for row in table(input_path/"reduced-BB.csv"):
        if row["group"]=="primary":
            number_keys.add(identify(row["pin"],row["operator"]))
    lex={identify(r["pin"],r["word"]) for r in table(input_path/"reduced-nearby.csv")
         if "غرس" in r["form"] or "غريس" in r["form"]}
    tests=[(name,a,b) for name,p,q in pairs for a,b in ((p,q),(q,p))]
    queries={i for _,i,_ in tests}
    n=Counter()
    fams={}
    dfs=defaultdict(Counter)
    saved={}
    for key,fam,m in paragraph(base,masked):
        group=key[:2]
        if key in queries:
            saved[key]=m
        assert key not in fams
        fams[key]=fam
        n[group]+=1
        for ch in MODES:
            if ch!="binary":
                dfs[group,ch].update(m[ch].keys())
    assert set(saved)==queries and number_keys<=set(fams)
    weights={}
    for (side,mode),ct in dfs.items():
        w={t:1+log((1+n[side])/(1+k)) for t,k in ct.items()}
        w[None]=1+log(1+n[side])
        weights[side,mode]=w
        if mode=="four":
            weights[side,"binary"]=w
    del dfs
    index=defaultdict(set)
    for _,a,b in tests:
        index[b[:2]].add(a)
    scores=defaultdict(dict)
    qvec={}
    for side,qs in index.items():
        for a in qs:
            for mode in MODES:
                qvec[a,mode]=vector(saved[a][mode],weights[side,mode],mode=="binary")
    for key,fam,m in paragraph(base,masked):
        side=key[:2]
        for mode in MODES:
            vv=vector(m[mode],weights[side,mode],mode=="binary")
            for a in index[side]:
                scores[a,mode][key]=product(qvec[a,mode],vv)
    rows=[]
    near=[]
    contrib=[]
    for name,a,b in tests:
        for mode in MODES:
            s=scores[a,mode]
            for window,keys in (("all",s.keys()),("number",number_keys&s.keys())):
                assert b in keys
                r,t,z,x=rank(s,b,keys)
                rows.append([name,a,b,mode,window,r,t,z,round(x,10),int(100*r<=z)])
                if mode=="four":
                    best=sorted(keys,key=lambda k:(-s[k],k))[:10]
                    for order,i in enumerate(best,1):
                        near.append([name,a,window,order,i,fams[i],round(s[i],10),int(i in lex),int(i in number_keys)])
            u=qvec[a,mode]
            v=vector(saved[b][mode],weights[b[:2],mode],mode=="binary")
            for f in sorted(u.keys() & v.keys(),key=lambda f:(-u[f]*v[f],f)):
                contrib.append([name,a,b,mode,f,saved[a][mode][f],saved[b][mode][f],round(u[f]*v[f],10)])
    spelling=[]
    for (a,mode),res in sorted(scores.items()):
        if mode=="four":
            for x in sorted(lex&res.keys()):
                r,t,z,y=rank(res,x,res.keys())
                spelling.append([a,x,fams[x],r,t,z,round(y,10)])
    save(dest,"prose-scores.csv","case query candidate mode panel rank ties size cosine top_percent",rows)
    save(dest,"prose-top.csv","case query panel order candidate family cosine spelling frame",near)
    save(dest,"prose-contributions.csv","case query candidate mode fragment count_q count_c contribution",contrib)
    save(dest,"prose-spellings.csv","query candidate family rank ties size cosine",spelling)
    combined=list(inventory(frames))
    save(dest,"prose-pairs.csv","a b av bv op result frequency known_a known_b a_source b_source",
         [r for r in combined if r[5]==1281])
    totals=Counter((r[4],r[5]) for r in combined)
    masses=Counter()
    for r in combined:
        masses[r[4],r[5]]+=r[6]
    save(dest,"prose-sums.csv","op result spellings frequency",
         [[k,v,c,masses[k,v]] for (k,v),c in sorted(totals.items())])
    print(n)
    for r in rows:
        if r[3]=="four":
            print(r[:6],r[7:])
    print("Pairs",len(combined),"eligible",sum(r[5]==1281 for r in combined))


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    for name in ("collection","inputs","dest"):
        ap.add_argument(name,type=Path,nargs="?")
    opt=ap.parse_args()
    trial()
    if opt.collection:
        if not opt.inputs or not opt.dest:
            ap.error("need a folder of prior results and output path")
        run(opt.collection,opt.inputs,opt.dest)
