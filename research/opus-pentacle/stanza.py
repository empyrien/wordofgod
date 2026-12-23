"""Run stanza-method.md. No corpus is bundled or copied to the reports."""
from collections import Counter, defaultdict
from itertools import groupby
from pathlib import Path
from bisect import bisect_right
import sys, csv

from double_nine import marks, tag
from five_numbers import digest, write, SPELLINGS, TARGETS, TAGS
from five_compare import holm
from ending import inclusion, stream, attach, normalize
from f20 import classified, MOTIVE, SKY

ID = "panel pin family spelling label seen"
SIGNS = "ABXHE"
SCHEMES = ("whole", "second", "four")
PROFILE = "n widths repeat sky seven mirror sky_mirror same_frame tail19"
MEASURES = ("heading letters body_letters body_words types words all_letters "
            "body_signs total total_extra")
SECT = (ID+" scheme paragraph word start end ordinal eligible heading marks "
        "letters body_letters body_words types words all_letters A B X H E "
        "body_signs total total_extra "+PROFILE+" target ordinal9").split()
WD = (ID+" scan paragraph word last word_end original length offset "+PROFILE).split()
LOCAL = (ID+" paragraph word offset reason pairs width").split()
SHIFT = "panel spelling test families informative hits hit_groups positive left right reverse trials favorable raw guarded"
CASES = "panel spelling test family pin size score min max left right reverse"


def letters(words):
    return sum(c.isalpha() for w in words for c in w)


def maxima(ws, ends):
    """A row must end with the two answer words and nothing else."""
    signals = sorted((i,k) for k,locs in marks(ws).items() for i in locs)
    start = 0
    acc = []
    for j,(a,k) in enumerate(signals):
        if k!="A":
            continue
        if j+1==len(signals) or signals[j+1][1]!="B":
            yield "no-B",a,0,()
            continue
        b = signals[j+1][0]
        end = b+3
        nxt = signals[j+2] if j+2<len(signals) else (len(ws),"")
        if end>len(ws) or nxt[0]<end:
            yield "missing",a,0,()
            continue
        if nxt!=(end,"A") and end not in ends:
            yield "residue",a,end,()
            continue
        row = ws[a:end]
        if acc and a!=start+sum_w:
            yield "stretch",start,start+sum_w,acc
            acc=[]
        if not acc:
            start,sum_w=a,0
        acc.append(row)
        sum_w+=len(row)
        yield "pair",a,end,()
    if acc:
        yield "stretch",start,start+sum_w,acc


def whole(ws):
    """Exactly AB AB ... AB, first A at 0. No failed edge or intervening words."""
    if not ws or ws[0] not in ("لله","ولله"):
        return []
    m = marks(ws)
    if any(m[x] for x in "XHE") or len(m["A"])!=len(m["B"]):
        return []
    rows = []
    for a,b,e in zip(m["A"],m["B"],m["A"][1:]+[len(ws)]):
        if a>=b or e!=b+3:
            return []
        rows.append(ws[a:e])
    return rows


def profile(rows):
    widths = [len(x) for x in rows]
    echo = [r[-2]==r[-1] for r in rows]
    sky = [len(r)==10 and r[2:6]==SKY and r[6] in ("كان","وكان") for r in rows]
    first = len(rows)==9 and widths[:7]==[10]*7 and 10 not in widths[7:]
    mirror = first and echo==[False]*2+[True]*7
    bright = mirror and all(sky[:7])
    shared = bright and len({(x[0],x[6]) for x in rows[:7]})==1
    return [len(rows)," ".join(map(str,widths)), "".join("1" if x else "0" for x in echo),
            sum(sky),int(first),int(mirror),int(bright),int(shared),
            int(len(rows)==9 and sum(widths[7:])==19)]


def ordered_headers(paras,scheme):
    heads=[]
    offset=0
    for i,(n,row) in enumerate(paras):
        if row[:1]==["بسم"] and (scheme!="second" or row[1:2]==["الله"]):
            heads.append((n,offset,len(row)))
        offset+=len(row)
    for j,(n,start,width) in enumerate(heads):
        end=heads[j+1][1] if j+1<len(heads) else offset
        cut=start+(min(width,4) if scheme=="four" else width)
        ok=bool((width>=4 if scheme=="four" else 2<=width<=8) and end>cut)
        yield j+1,n,start,cut,end,ok


def sections(meta,paragraphs,ws,scheme):
    for ordinal,p,i,j,e,ok in ordered_headers(paragraphs,scheme):
        h,b=ws[i:j],ws[j:e]
        head="".join(k for a,k in sorted((a,k) for k,ls in marks(h).items() for a in ls))
        m=marks(b)
        t=sum(len(m[k]) for k in "ABX")
        s=t+sum(k in "ABX" for k in head)
        z=len(head)+sum(len(m[k]) for k in SIGNS)
        L=letters(h)
        body=letters(b)
        data=[scheme,p,i+1,(j+1 if j<e else ""),e,ordinal,int(ok),len(h),head,
              L,body,len(b),len(set(b)),e-i,L+body]+[len(m[k]) for k in SIGNS]+[t,s,z]
        prof=profile(whole(b) if ok else [])
        hit=ok and prof[0]==9 and head=="X" and L==19
        row=meta+data+prof+[int(hit),int(hit and ordinal==9)]
        assert len(row)==len(SECT)
        yield dict(zip(SECT,row))


def bare(meta,paragraphs,ws):
    ends=[]
    offset=0
    for n,row in paragraphs:
        e=offset+len(row)
        r=whole(row)
        if r:
            yield "hit", meta+["paragraph",n,1,n,len(row),offset+1,len(r),1]+profile(r)
        offset=e
        ends.append(e)
    def point(i):
        pos=bisect_right(ends,i)
        return [paragraphs[pos][0],i+1-(ends[pos-1] if pos else 0)]
    for cls,a,e,r in maxima(ws,set(ends)):
        yield "local",meta+point(a)+[a+1,cls,len(r),e-a if e else ""]
        if cls!="stretch":
            continue
        yield "hit",meta+["stretch"]+point(a)+point(e-1)+[a+1,len(r),1]+profile(r)
        if len(r)>9:
            b=a
            for j in range(len(r)-8):
                sub=r[j:j+9]
                d=b+sum(map(len,sub))
                pr=profile(sub)
                if pr[5]:
                    yield "hit",meta+["inside"]+point(b)+point(d-1)+[b+1,len(r),j+1]+pr
                b+=len(r[j])


def align(sections,kind):
    """Count all cyclic shifts, including zero. Compare reversal on the same list."""
    width=len(sections)
    expected=defaultdict(list)
    for j,c in enumerate(sections):
        if kind=="ordinal":
            goal=c["ordinal"]
        elif c["letters"]%2==1:
            goal=(c["letters"]-1)//2
        else:
            continue
        expected[goal].append(j)
    scores=[0]*width
    rev=0
    for i,row in enumerate(sections):
        if row["n"]<3:
            continue
        for j in expected.get(row["n"],()):
            scores[(j-i)%width]+=1
            rev+=(j==width-i-1)
    return scores,rev


def compare(groups):
    result=[]
    details=[]
    for panel in ("BB","BH"):
        for sp in SPELLINGS:
            for t in ("ordinal","length"):
                dist={0:1}
                n=effect=hits=contributing=pos=le=ri=re=0
                for (p,s,f),(pin,r) in sorted(groups.items()):
                    if (p,s)!=(panel,sp):
                        continue
                    score,reverse=align(r,t)
                    flag=len(set(score))>1
                    n+=1
                    effect+=flag
                    hits+=score[0]
                    contributing+=score[0]>0
                    pos+=int(flag and score[0]>0)
                    le+=score[-1]
                    ri+=score[1]
                    re+=reverse
                    details.append([panel,sp,t,f,pin,len(r),score[0],min(score),max(score),
                                    score[-1],score[1],reverse])
                    nxt=Counter()
                    for y,m in Counter(score).items():
                        for x,k in dist.items():
                            nxt[x+y]+=m*k
                    dist=nxt
                total=sum(dist.values())
                ge=sum(v for k,v in dist.items() if k>=hits)
                raw=ge/total
                guarded=raw if effect>=12 and pos>=4 else 1.
                result.append([panel,sp,t,n,effect,hits,contributing,pos,le,ri,re,total,ge,raw,guarded])
    axes=[(p,t) for p in ("BB","BH") for t in ("ordinal","length")]
    both=[max(v[-1] for v in result if (v[0],v[2])==k) for k in axes]
    final=[[*a,b,q] for a,b,q in zip(axes,both,holm(both))]
    return result,details,final


def prior(base):
    names=set(MOTIVE)|{"BB00184"}|set(TAGS)
    _,_,f20=classified(inclusion.inv.catalog(base/"collection"))
    names.update(f20)
    with (base/"double-nine"/"double-nine-positions.csv").open(encoding="utf8") as f:
        for r in csv.DictReader(f):
            if r["kind"]=="near" or (r["kind"]=="offset" and int(r["n"])==9):
                names.add(r["pin"])
    return names,{inclusion.GROUPS[k]["main"] for k in names if k in inclusion.GROUPS}


def run(base,out):
    out.mkdir(exist_ok=False)
    names,seen=prior(base)
    compact,examples,totals=[],[],[]
    groups={}
    tab=Counter()
    family=defaultdict(set)
    dist=Counter()
    pos=Counter()
    paths={}
    def emit(name,columns):
        file=(out/("stanza-"+name+"-local.csv"))
        handle=file.open("w",encoding="utf8",newline="")
        paths[file]=handle
        wr=csv.writer(handle,lineterminator="\n")
        wr.writerow(columns)
        def add(rec):
            assert len(rec)==len(columns)
            wr.writerow(rec)
        return add
    record=emit("sections",SECT)
    pairs=emit("pairs",LOCAL)
    scans=emit("bare",WD)
    for panel,pin,fam,source in stream(base):
        normal=[(n,normalize(s).split()) for n,s in source]
        label=TAGS.get(pin,"")
        skip=int(pin in names or fam in seen)
        for s in SPELLINGS:
            rows=normal if s=="fold" else [(n,list(attach(row))) for n,row in normal]
            words=[w for n,q in rows for w in q]
            meta=[panel,pin,fam,s,label,skip]
            l=Counter()
            for k,data in bare(meta,rows,words):
                if k=="local":
                    pairs(data)
                    l[data[-3]]+=1
                else:
                    scans(data)
                    v=dict(zip(WD,data))
                    scope=(panel,s,"bare-"+v["scan"])
                    l["seq-"+v["scan"]]+=1
                    tab[scope+("length",v["n"])]+=1
                    family[scope+("length",v["n"])].add(fam)
                    if v["n"]>=3 or pin=="BB00184":
                        examples.append(data)
            for scheme in SCHEMES:
                sect=[]
                for r in sections(meta,rows,words,scheme):
                    record([r[x] for x in SECT])
                    l[scheme+"-all"]+=1
                    if pin in names or r["n"]>=2 or (r["eligible"] and r["total"]==19):
                        compact.append([r[x] for x in SECT])
                    if not r["eligible"]:
                        continue
                    l[scheme]+=1
                    sect.append(r)
                    key=(panel,s,scheme)
                    for measure in MEASURES.split():
                        # Keep the five target counts and both neighbors, all lengths locally.
                        value=r[measure]
                        dist[key+(measure,value)]+=1
                    for name in ("n","target","ordinal9","mirror","sky_mirror","tail19"):
                        k=key+(name,r[name])
                        tab[k]+=1
                        family[k].add(fam)
                    if r["n"]>0:
                        length=r["n"]
                        pos[key+(length,"all")]+=1
                        pos[key+(length,"ordinal")]+=int(length==r["ordinal"])
                        pos[key+(length,"length")]+=int(2*length+1==r["letters"])
                        pos[key+(length,"both")]+=int(length==r["ordinal"] and 2*length+1==r["letters"])
                if (scheme!="whole" or skip or len(sect)<2 or panel not in ("BB","BH")
                        or not any(x["n"]>=3 for x in sect)):
                    continue
                key=(panel,s,fam)
                if key not in groups or groups[key][0]>pin:
                    groups[key]=pin,sect
            totals.append(meta+[len(words),len(rows)]+[l[x] for x in COUNTS.split()])
    for f in paths.values():
        f.close()
    write(out/"stanza-opportunities-local.csv",(ID+" words paragraphs "+COUNTS).split(),sorted(totals))
    by={}
    for v in totals:
        k=(v[0],v[3])
        val=by.setdefault(k,[0]*(len(v)-5))
        val[0]+=1
        for i,x in enumerate(v[6:]):
            val[i+1]+=x
    write(out/"stanza-panels.csv",("panel spelling works words paragraphs "+COUNTS).split(),
          [[*k,*v] for k,v in sorted(by.items())])
    write(out/"stanza-section.csv",SECT,sorted(compact))
    write(out/"stanza-parallels.csv",WD,sorted(examples))
    write(out/"stanza-counts.csv","panel spelling scheme test value sections families".split(),
          [[*k,v,len(family[k])] for k,v in sorted(tab.items())])
    write(out/"stanza-coincide.csv","panel spelling scheme n test sections".split(),
          [[*k,v] for k,v in sorted(pos.items())])
    axes=sorted({k[:4] for k in dist})
    write(out/"stanza-neighbors.csv","panel spelling scheme measure value below hits above".split(),
          [[*k,t,*[dist[k+(t+j,)] for j in [-1,0,1]]] for k in axes for t in TARGETS])
    write(out/"stanza-hist-local.csv","panel spelling scheme measure value sections".split(),
          [[*k,v] for k,v in sorted(dist.items())])
    tests,rows,decisions=compare(groups)
    write(out/"stanza-shifts.csv",SHIFT.split(),tests)
    write(out/"stanza-cases.csv",CASES.split(),rows)
    write(out/"stanza-decisions.csv","panel test larger holm".split(),decisions)
    write(out/"stanza-hashes.csv","file sha256".split(),
          [[p.name,digest(p)] for p in sorted(out.glob("*-local.csv"))])


COUNTS=("no-B missing residue pair stretch seq-paragraph seq-stretch seq-inside "
        "whole-all whole second-all second four-all four")


def check():
    a="ولله"
    b="وكان الله".split()
    # Invented rows, including a positive for the two overlapping constraints.
    row=lambda j:[a,str(j)]+(SKY if j<7 else (["س"]*6 if j==7 else ["ص"]))+b+["ق","ف" if j<2 else "ق"]
    example=[row(j) for j in range(9)]
    ws=sum(example,[])
    assert len(ws)==89
    assert whole(ws)==example
    assert profile(example)[3:]==[7,1,1,1,1,1]
    assert profile(example[::-1])[5:7]==[0,0]
    assert profile([example[2]]+example[1:])[5]==0
    assert not whole(ws+["ع"]) and not whole(["ع"]+ws)
    assert not whole(ws[:13]+["الله"]+ws[13:])
    assert not whole(ws[:4]+["اللهم"]+ws[4:])
    assert not whole(ws[:4]+["بالله"]+ws[4:])
    assert not whole(ws[:-1])
    assert profile(whole(sum(example[:2],[])))[0]==2
    x=["قل"]+ws+["خاتمة"]
    pulls=[v for v in maxima(x,{len(x)-1,len(x)}) if v[0]=="stretch"]
    assert pulls==[("stretch",1,90,example)]
    assert [len(v[-1]) for v in maxima(x,{len(x)}) if v[0]=="stretch"]==[8]
    assert [len(v[-1]) for v in maxima(ws+["ص"]+ws,{89,179}) if v[0]=="stretch"]==[9,9]
    h="بسم الله الزرقاء الاسم".split()
    assert letters(h)==19
    meta=["X","D","F","fold","",0]
    paras=[(n+1,["بسم","يا"]) for n in range(8)]+[(9,h),(10,ws)]
    w=sum([v for n,v in paras],[])
    sect=list(sections(meta,paras,w,"whole"))
    assert len(sect)==9 and sect[-1]["ordinal9"] and sum(c["eligible"] for c in sect)==1
    alt=list(sections(meta,paras,w,"second"))
    assert len(alt)==1 and alt[0]["target"] and not alt[0]["ordinal9"]
    assert list(sections(meta,[(1,h+ws)],h+ws,"four"))[0]["target"]
    assert not list(sections(meta,[(1,h+ws)],h+ws,"whole"))[0]["target"]
    long=ws+ws
    audit=[dict(zip(WD,v)) for k,v in bare(meta,[(1,long)],long) if k=="hit"]
    assert [v["offset"] for v in audit if v["scan"]=="inside"]==[1,10]
    z=[dict(ordinal=j+1,letters=x,n=y) for j,(x,y) in enumerate([(9,4),(5,0),(7,3)])]
    assert align(z,"length")==([2,0,0],0)
    assert align(z,"ordinal")==([1,0,0],0)
    assert align([z[1],z[0],z[2]],"ordinal")==([1,0,0],0)
    tests,d,r=compare({("BB",s,str(i)):(str(i),z) for i in range(12) for s in SPELLINGS})
    assert tests[0][-1]==1/3**12 and tests[1][-1]==1/3**12
    assert r[0][-1]==4/3**12 and r[3][-1]==1.
    print("Constructed examples OK.")


if __name__=="__main__":
    check()
    if len(sys.argv)>1:
        assert len(sys.argv)==3
        run(*map(Path,sys.argv[1:]))
