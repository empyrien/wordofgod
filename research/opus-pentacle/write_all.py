"""What might the basmalas of the command denote? See write-all-plan.md.
python3 -B write_all.py WORK_DIRECTORY NEW_OUTPUT [PRIVATE_CONTEXT_DIR]
The final argument is optional. It retains local snippets to review, not for Git.
"""
from collections import defaultdict,Counter
from pathlib import Path
from itertools import product
from hashlib import sha256
from bisect import bisect_left
import sys,csv,re
from closing_names import REFERENCE,DIGEST,read,put
from twenty_find import stream,blocks,writed

RANGES=[(1,1,129),(2,130,240),(3,241,366),(4,367,466),(5,467,579),(6,580,710),
        (7,711,836),(9,837,967),(11,968,1087),(12,1088,1193),(14,1194,1410),(17,1411,1566),
        (0,1567,1584)]
FIRST={"بسم","باسم"}
SECOND={"بالله"}
LEFT={p+k+a:(k,int(bool(a)))for p,k,a in product(("","و","ف"),FIRST|SECOND,("","الله"))}
KEYS="literal expanded second combined".split()
NAMES=("BB00005","BB00016","BB00003")
PLURAL=re.compile("بسملات|بسمل(?:ة|ه)ات")
SHAY=re.compile(r"^(?:[وف]?[بلك]?كلشي|شي[ئءي]*$)")


def starts(w):
    for i,u in enumerate(w):
        if u not in LEFT:continue
        s,joined=LEFT[u]
        if not joined and (i+1==len(w)or w[i+1]!="الله"):continue
        j=i+2-joined
        first=w[j]if j<len(w)else ""
        second=w[j+1]if j+1<len(w)else ""
        yield dict(i=i,j=j,literal=int(u=="بسم"),expanded=int(s in FIRST),second=int(s in SECOND),
                   combined=1,prefix=" ".join(w[i:j]),head=first,tail=second)


def report(terms):
    q={}
    for k in KEYS:
        y=[t for t in terms if t[k]]
        pairs={(r["head"],r["tail"])for r in y if r["head"] and r["tail"]}
        q[k]=len(y)
        q[k+"_initial"]=sum(r["initial"]for r in y)
        q[k+"_full"]=sum(bool(r["head"]and r["tail"])for r in y)
        q[k+"_types"]=len(pairs)
    return q


def approach(w):
    # Accept affixes on كل. Keep the component spelling for manual inspection.
    for i,u in enumerate(w):
        if re.fullmatch("[وف]?[بلك]?كل",u)and i+1<len(w) and w[i+1].startswith("شي"):
            yield i,i+1+int(i+2<len(w)and w[i+2]=="ء")
        elif re.match("^[وف]?[بلك]?كلشي",u):
            yield i,i+int(i+1<len(w)and w[i+1]=="ء")


def passages(w,loc,meta,context):
    # The first pass is deliberately broad. كِتاب and كَتَبَ are different.
    for i,u in enumerate(w):
        if PLURAL.search(u):
            r=dict(**meta,category="plural",first=loc[i],last=loc[i],obj=u,write="",number="")
            if context is not None:context.append(dict(**r,words=" ".join(w[max(0,i-19):i+21])))
            yield r
    write=[i for i,u in enumerate(w)if "كتب"in u]
    num=[i for i,u in enumerate(w)if "عدد"in u]
    if not write or not num:return
    for k,l in approach(w):
        ws=write[bisect_left(write,l-39):bisect_left(write,k+40)]
        ns=num[bisect_left(num,l-39):bisect_left(num,k+40)]
        for i,j in product(ws,ns):
            a=min(i,j,k);b=max(i,j,l)
            if b-a>=40:continue
            r=dict(**meta,category="window",first=loc[a],last=loc[b],obj=" ".join(w[k:l+1]),
                   write=w[i],number=w[j])
            if context is not None:context.append(dict(**r,words=" ".join(w[max(0,a-8):b+10])))
            yield r


def index_table(ps,d):
    assert sha256(REFERENCE.read_bytes()).hexdigest()==DIGEST
    by=dict(ps);out=[]
    for source in read(REFERENCE):
        t=int(source["BB00016_paragraph"])
        wloc=list(blocks([(t,by[t])]))
        candidates={source["opening"],"ال"+source["opening"]}
        q=[(r,loc[r["i"]])for w,loc in wloc for r in starts(w) if r["literal"]]
        numbers=[int(p["head"]in candidates)+int(p["tail"]in candidates)for p,z in q]
        direct=[(p,z)for p,z in q if p["head"]in candidates]
        out.append(dict(item=source["row"],unit=source["unit"],gate=source["gate"],paragraph=t,
                        target=source["opening"],literal=len(q),before=len(direct),
                        doubled=sum(n==2 for n in numbers),single=sum(n==1 for n in numbers),
                        best=max(numbers,default=0),order=" ".join(z for p,z in q),
                        observed=" / ".join(p["head"]+" "+p["tail"]for p,z in q)))
    assert len(out)==361
    put(d,"index",out)


def main(base,d,local=None):
    d.mkdir()
    if local:local.mkdir()
    context=[]if local else None
    totals=[];by_name=[];samples=[];hits=[];objects=[];windows=[];summary=defaultdict(Counter)
    for panel,pin,family,ps in stream(base):
        meta=dict(panel=panel,pin=pin,family=family)
        if pin in NAMES:ps=list(ps)
        if pin=="BB00016":index_table(ps,d)
        terms=[];nw=nb=0
        for w,loc in blocks(ps):
            nw+=len(w);nb+=1
            if w and any(("بسمل"in u or "عدد"in u)for u in w):
                windows.extend(passages(w,loc,meta,context))
            for z in starts(w):
                i=z.pop("i");j=z.pop("j")
                lab=loc[i];par=int(lab.split(".")[0])
                z.update(position=lab,initial=int(lab.endswith(".1")),paragraph=par,
                         crosses=int(any(loc[q].split(".")[0]!=str(par)for q in range(i+1,j))))
                terms.append(z)
        a=summary[panel]
        a.update(records=1,blocks=nb,words=nw)
        row=report(terms)
        for k in KEYS:a[k]+=row[k]
        if terms:totals.append(dict(**meta,**row))
        for k in KEYS:
            if row[k]>0 and row[k]%361==0:
                hits.append(dict(**meta,kind=k,amount=row[k]))
        if pin in NAMES or any(row[k]and row[k]%361==0 for k in KEYS):
            objects.extend(dict(**meta,**r) for r in terms)
        if pin in NAMES:
            samples.append(dict(name=pin,**row))
            if pin=="BB00005":
                for key,start,end in [( "before",1,999),("light",968,999)]:
                    samples.append(dict(name=key,**report([r for r in terms if start<=r["paragraph"]<=end])))
                for day,l,h in RANGES:
                    by_name.append(dict(day=day,first=l,last=h,**report([r for r in terms if l<=r["paragraph"]<=h])))
                assert sum(v["combined"]for v in by_name)==row["combined"]
    put(d,"works-with-starts",totals)
    put(d,"coverage",[dict(panel=k,**v)for k,v in sorted(summary.items())])
    put(d,"fixed",samples);put(d,"days",by_name);put(d,"positions",objects)
    put(d,"contexts",windows)
    writed(d,"multiples","panel pin family kind amount".split(),hits)
    if local:put(local,"inspect",context)


if __name__=="__main__":
    assert report([dict(**q,initial=0)for q in starts("بسم الله ج د وبسم الله فباللهالله بالله الله باسم الله".split())])["combined"]==5
    main(*map(Path,sys.argv[1:]))
