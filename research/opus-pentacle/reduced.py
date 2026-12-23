"""Census of explicit number frames, formulae and independent contexts.

See reduced-plan.md and reduced-counting.md. Run with no arguments for the
invented tests. Source coordinates retain decimal numbers. A digit, paragraph
end, ellipsis or end marker prevents forming a new phrase across that point.
"""
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import permutations
from pathlib import Path
import argparse
import json
import random
import re

from same import save,WEIGHT
from waw import inclusion,tokenize,parts

VALUE = {**WEIGHT, "ئ":10,"ؤ":6,"ة":5,"ء":0,"گ":20,"پ":2,"چ":3,"ژ":7}
NUM = re.compile("(?:[وفبل]|[وف][بل])?(?:ال)?عدد")
PRIMARY = re.compile("[وف]?ب?نقص")
ADDITIONAL = re.compile("[وف]?ب?نقصان")
TWO = ("اغفر","هو")
YS = re.compile("[وف]?(?:ال)?(?:غرس|غريس|يس)")
EXPANDED = tuple(sorted({v + d for v in (1260,1270,1281) for d in [-11,-10,-1,0,1,10,11]}))
FOCUS = {1260,1270,1281}
SEED = 127011
DRAWS = 99999


@lru_cache(maxsize=200000)
def value(x):
    try:
        return sum(VALUE[c] for c in x)
    except KeyError:
        return None


def short(x):
    return x[2:] if len(x)>2 and x.startswith("ال") else x


def operations(w,i):
    j=i+1
    if j<len(w) and w[j]=="عدد":
        j+=1
    if j<len(w) and w[j]=="اسم":
        j+=1
    if j>=len(w):
        return
    # Enumerate every marker pair. One primary assignment per occurrence.
    m = [k for k in range(max(0,i-12),i-1) if w[k] in ("اسم","عدد","اسمي","عددي")]
    for k in reversed(m):
        x=k+1
        if w[x] in ("و","ف") or k<i-6 or w[k] not in ("عدد","اسم"):
            continue
        if x!=i-1 and not (x==i-2 and w[i-1]=="شد"):
            continue
        if PRIMARY.fullmatch(w[i]):
            prefix="عدد اسم" if k>0 and w[k]=="اسم" and w[k-1]=="عدد" else w[k]
            yield "primary",prefix,x,j
        break
    for k in m:
        yield "secondary",w[k],k+1,j


def counts(records):
    return {"tokens":len(records),"words":len({r[3] for r in records}),
            "pins":len({r[0] for r in records}),"families":len({r[1] for r in records})}


def rates(pairs,targets):
    valid=[(p,q) for p,q in pairs if p is not None and q is not None and
           (p,q)!=(1281,11) and p-q not in (1260,1270)]
    choices=targets-{1260,1270,0}
    n=len(valid)
    if not valid:
        return {"n":0,"permutations":0}
    left,right=zip(*valid)
    def score(rhs):
        return sum(x>y and x-y in choices for x,y in zip(left,rhs))
    observed=score(right)
    alt = dict(add=sum(p+q in choices for p,q in valid),
               reverse=sum(q>p and q-p in choices for p,q in valid),
               first=sum(p in choices for p,q in valid))
    rng=random.Random(SEED)
    seq=permutations(right) if n<=8 else (rng.sample(right,n) for _ in range(DRAWS))
    freq=Counter(score(y) for y in seq)
    b=sum(total for hits,total in freq.items() if hits>=observed)
    m=sum(freq.values())
    return dict(n=n,distinct_subtrahends=len(set(right)),observed=observed,controls=alt,
                permutations=m,exact=n<=8,distribution=dict(sorted(freq.items())),
                rate=(b+int(n>8))/(m+int(n>8)))


def chunks(p):
    for group in parts(tokenize(p,digits=True),False):
        current=[]
        for item in group:
            if item[-1].isdigit():
                if current:
                    yield current
                current=[]
            else:
                current.append(item)
        if current:
            yield current


def check():
    assert value("اغفر")-value("هو")==value("غريس")==1270
    assert value("غرس")==1260 and value("الغرسي")==1301
    assert value("ئءؤة")==21 and value("ء")==0 and value("ڕ") is None
    assert short("ال")==short("الال")=="ال" and short("الغريس")=="غريس"
    a="در اسم اغفر شد بنقص عدد اسم هو".split()
    assert list(operations(a,4))[0]==("primary","اسم",2,7)
    b="عدد اسم البدر بنقص نورك".split()
    assert list(operations(b,3))[0]==("primary","عدد اسم",2,4)
    assert not any(t[0]=="primary" for t in operations("اسم زين حق بنقص نور".split(),3))
    assert not list(operations("بنقص".split(),0))
    assert not any(t[0]=="primary" for t in operations("اسم زيد بنقصان عمر".split(),2))
    assert not any(t[0]=="primary" for t in operations("عدد و بنقص نور".split(),2))
    assert len(list(chunks([(1,"بالعدد … مد ۶ سطر"),(2,"نص انتهى كلم")])) )==5
    assert all(NUM.fullmatch(w) for w in "عدد بالعدد ولعدد فبالعدد العدد".split())
    assert not NUM.fullmatch("عددهم")
    demo=rates([(1281,11),(51,1),(120,2)],{50,118,1270})
    assert demo["n"]==2 and demo["rate"]==.5 and demo["observed"]==2
    assert rates([],{1})=={"n":0,"permutations":0}

def run(base,dest):
    dest.mkdir(exist_ok=True,parents=True)
    numbers=[]
    subs=[]
    raw=[]
    refs=[]
    other=[]
    replacements=defaultdict(list)
    stats=defaultdict(Counter)
    bad=defaultdict(Counter)
    for pin,fam,paragraphs in inclusion.readings(base):
        side=pin[:2]
        st=stats[side]
        st["records"]+=1
        for grp in chunks(paragraphs):
            w=[word for _,_,word in grp]
            p=grp[0][0]
            def pos(i):
                return str(p)+"."+str(grp[i][1])
            for i,x in enumerate(w):
                st["words"]+=1
                v=value(x)
                if v is None:
                    st["unvalued"]+=1
                    bad[side].update(c for c in x if c not in VALUE)
                if x=="ء":
                    st["hamza_alone"]+=1
                if "ء" in x:
                    st["hamza_words"]+=1
                before=w[i-1] if i else ""
                if len(x)==2 and before=="اسم" and side=="BB":
                    replacements[x].append((pin,fam,pos(i)))
                t=short(x)
                u=value(t)
                if NUM.fullmatch(before):
                    numbers.append([pin,fam,pos(i),x,before,v,t,u,
                                    (v+x.count("ء")) if v is not None else None,
                                    (u+t.count("ء")) if u is not None else None])
                elif v in FOCUS or u in FOCUS or (v is not None and "ء" in x and
                                                (v+x.count("ء") in FOCUS or u+t.count("ء") in FOCUS)):
                    other.append([pin,fam,pos(i),x,before,v,t,u])
                if PRIMARY.fullmatch(x) or ADDITIONAL.fullmatch(x):
                    span=w[max(0,i-12):i+13]
                    raw.append([pin,fam,pos(i),x," ".join(span)])
                    for typ,mark,j,k in operations(w,i):
                        subs.append([pin,fam,pos(i),x,typ,mark,pos(j),w[j],value(w[j]),
                                     pos(k),w[k],value(w[k])])
                if x=="اغفر" or YS.fullmatch(x) or w[i:i+4]==["بنقص","عدد","اسم","هو"]:
                    lo=max(0,i-40)
                    hi=min(len(w),i+41)
                    loc=[pos(j) for j in range(lo,hi) if j!=i and
                         ((x=="اغفر" and YS.fullmatch(w[j])) or
                          (x!="اغفر" and w[j]=="اغفر"))]
                    refs.append([pin,fam,pos(i),x," ".join(loc)])
    save(dest,"reduced-frame.csv","pin family word form mark full bare value full_alt bare_alt",numbers)
    save(dest,"reduced-outside.csv","pin family word form prev full bare value",other)
    save(dest,"reduced-operators.csv","pin family word form context",raw)
    save(dest,"reduced-nearby.csv","pin family word form near",refs)
    out={"coverage":stats,"unknown_letters":bad}
    controls=[]
    for side,opp in [("BB","BH"),("BH","BB")]:
        d=out[side]={}
        eligible=[r for r in numbers if r[0].startswith(opp)]
        targets=defaultdict(set)
        src=defaultdict(set)
        effects=[]
        for r in eligible:
            for t,u in ((r[3],r[5]),(r[6],r[7])):
                if u is not None:
                    targets[u].add(t)
                    src[u].add(f"{r[0]}.{r[2]}")
        for policy,k in (("literal",5),("bare",7),("hamza_full",8),("hamza_bare",9)):
            d[policy]={v:counts([r for r in eligible if r[k]==v]) for v in EXPANDED}
        d["source_operator_counts"]=dict(Counter(r[4] for r in subs if r[0].startswith(side)))
        d["outside_target"]={v:counts([r for r in other if r[0].startswith(opp) and v in (r[5],r[7])]) for v in FOCUS}
        d["target_words"]={v:sorted(targets.get(v,[])) for v in EXPANDED}
        d["eligible_values"]=len(targets)
        d["eligible_frame"]=counts(eligible)
        defs=[]
        for rec in subs:
            if not rec[0].startswith(side):
                continue
            a,b=rec[8],rec[11]
            if rec[4]=="primary":
                defs.append((a,b))
            if a is None or b is None:
                effects.append(rec+["unvalued","","",""])
                continue
            for name,n in [("difference",a-b),("sum",a+b),("reverse",b-a),("first",a)]:
                effects.append(rec+[name,n," ".join(sorted(targets.get(n,[]))),
                                    " ".join(sorted(src.get(n,[])))])
        save(dest,"reduced-"+side+".csv",
             "pin family operator form group marker a_word a av b_word b bv test value terms locations",effects)
        d["assignment_test"]=rates(defs,set(targets))
        if side=="BB":
            for x,rows in sorted(replacements.items()):
                v=value(x)
                n=1281-v if v is not None else None
                controls.append([x,v,len(rows),len({p[1] for p in rows}),n,
                                 " ".join(sorted(targets.get(n,[]))),
                                 " ".join(f"{p}.{z}" for p,f,z in rows)])
    save(dest,"reduced-controls.csv","form value tokens families residual terms sources",controls)
    (dest/"reduced.json").write_text(json.dumps(out,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf8")
    print("Checked",[(k,v["words"],v["records"]) for k,v in stats.items()])
    for k in ("BB","BH"):
        print(k,out[k]["assignment_test"])


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("collection",nargs="?",type=Path)
    ap.add_argument("out",nargs="?",type=Path)
    args=ap.parse_args()
    check()
    if args.collection:
        if not args.out:
            ap.error("supply an output folder")
        run(args.collection,args.out)
