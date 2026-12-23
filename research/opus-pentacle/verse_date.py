"""See nine-history-plan.md. No inputs runs the synthetic checks.
With inputs give the directory of collection and prayers, and a new output path.
"""
from collections import Counter,defaultdict
from itertools import accumulate,product
from bisect import bisect_right
from pathlib import Path
import re
import argparse

from fard import tokenize,parts,corpus,save,PREFIX
from reduced import value
from gold import example,loc
from second_year import arabic,persian,alternate
from switch import hits,forms


DATE="ومائتين بعد الف"
VERB="تجد امرا امره"
RHYME="لا في السلف"
END="اولاد الخلف"
WORDS={"date":DATE,"verb":VERB,"date_verb":DATE+" "+VERB,
       "rhyme":RHYME,"end":END,"whole":DATE+" "+VERB+" "+RHYME}
AFTER=r"بعد(?:ال)?الف"
BEFORE=r"و?ما?[ئيء]?تين"
LOOSE={"date":BEFORE+AFTER,"verb":r"تجد(?:ن)?امرا?امره",
       "rhyme":r"لاف[يى](?:ال)?سلف","end":r"(?:او)?لاد(?:ال)?خلف"}
LOOSE.update(date_verb=LOOSE["date"]+LOOSE["verb"],
             whole=LOOSE["date"]+LOOSE["verb"]+LOOSE["rhyme"])
ANCHOR={k:re.compile(v) for k,v in LOOSE.items()}
GATE=re.compile("|".join(LOOSE.values())+"|"+AFTER)
SECONDARY=re.compile(AFTER)
CUES=re.compile(PREFIX+r"(?:سال|سنه|عامي?|سنوات|شهر|يوم)")
SMALL={n:sorted(set(form.replace(" ","").replace("ة","ه")
                    for side in ("ar","fa") for form in forms(n,side)))
       for n in range(1,20)}
HUNDRED={n:re.compile(alternate([arabic(n),persian(n),str(n)])) for n in range(100,1000,100)}
TERM=re.compile(r"([وف]?)(ال)?(اغفر|هو)")
PHRASE=(r"(?P<a>"+alternate([w for vs in SMALL.values() for w in vs])+r")"
        +r"(?:(?P<and>و?)(?P<article>ال)?(?P<b>"+alternate([w for vs in SMALL.values() for w in vs])+r"))?")
UNITS=re.compile(PHRASE+r"و?(?:ال)?$")
SEED=5


def body(a):
    x=[w.replace("ة","ه") for n,i,w in a]
    return "".join(x),list(accumulate([0]+[len(w) for w in x]))


def pos(text,o,start,end):
    i=bisect_right(o,start)-1
    j=bisect_right(o,end-1)-1
    return i,j,text[o[i]:start],text[end:o[j+1]]


def quotes(a,t,o):
    for key,p in ANCHOR.items():
        for m in p.finditer(t):
            i,j,l,r=pos(t,o,*m.span())
            raw=example(a,i,j,0)
            tag="exact" if raw==WORDS[key] else "joined" if m[0]==WORDS[key].replace(" ","") else "variant"
            yield key,i,j,l,r,tag,raw


def nearest(a,t,o):
    # Exact prefix of each fixed phrase at every possible start in joined text.
    # The separate exact and variant scan includes all complete anchors.
    for key,s in WORDS.items():
        x=s.replace(" ","")
        start=t.find(x[:SEED])
        while start!=-1:
            k=SEED
            while k<len(x) and start+k<len(t) and x[k]==t[start+k]:
                k+=1
            i,j,l,r=pos(t,o,start,start+k)
            yield key,k,len(x),loc(a,i),loc(a,j),l,r,example(a,i,j,4)
            start=t.find(x[:SEED],start+1)


def marker(a,i,j,pad=12):
    w=range(max(0,i-pad),min(j+pad+1,len(a)))
    return " ".join(loc(a,k)+"="+a[k][2] for k in w if CUES.fullmatch(a[k][2].replace("ة","ه")))


def units(text,lo,stop,offs):
    # Start at any word boundary (allow a short prefix), never the middle
    # of another numeral. Include a possible fused conjunction/article.
    for j in range(lo,stop):
        b=offs[j]
        for k in range(b,min(offs[j+1],b+4)):
            pre=text[b:k]
            if not re.fullmatch(r"[وف]?(?:ال)?",pre):
                continue
            m=UNITS.fullmatch(text,k,offs[stop])
            if m:
                yield j,pre,m


def frames(a,t,o):
    for m in SECONDARY.finditer(t):
        start,end,pre,post=pos(t,o,*m.span())
        cue=marker(a,start,end)
        yield "base",[loc(a,start),loc(a,end),pre,post,cue,example(a,start,end,14)]
        # Any amount of 100..900 in the twelve words on either side.
        # Include amounts fused with the immediate edge of the landmark.
        lo=max(start-12,0)
        hi=min(end+13,len(a))
        found=set()
        for n,p in HUNDRED.items():
            for side,u,v in [("left",o[lo],m.start()),("right",m.end(),o[hi])]:
                for mt in p.finditer(t,u,v):
                    i,j,l,r=pos(t,o,*mt.span())
                    delta=(start-j if side=="left" else i-end)
                    sig=(side,n,mt.start(),mt.end())
                    if sig in found:
                        continue
                    found.add(sig)
                    contiguous=(mt.end()==m.start() if side=="left" else mt.start()==m.end())
                    yield "hundred",[loc(a,start),loc(a,end),side,n,loc(a,i),loc(a,j),l,r,delta,
                                     int(contiguous),cue,example(a,min(i,start),max(j,end),5)]
                    stop=i if side=="left" else start
                    for z,initial,ma in units(t,lo,stop,o):
                        if side=="left" and not re.fullmatch("[وف]?(?:ال)?",l):
                            continue
                        x,y=ma["a"],ma["b"] or ""
                        # A rare fusion of N and the hundreds component may
                        # leave extra characters on the left, traced below.
                        for first in sorted(k for k,S in SMALL.items() if x in S):
                            for last in sorted(k for k,S in SMALL.items() if y in S) if y else [0]:
                                yield "name",[loc(a,start),side,n,loc(a,i),loc(a,z),initial,x,
                                              ma["and"] or "",ma["article"] or "",y,first,last,delta,
                                              int(contiguous),l,r,cue,example(a,z,max(j,end),6)]
        u=a[lo:hi]
        items=sorted(hits(u),key=lambda x:x[2])
        for ib,(n,s,i,j,b) in enumerate(items):
            for q,d,k,h,c in items[ib+1:]:
                if k<=j or n!=q:
                    continue
                yield "repeat",[loc(a,start),loc(a,end),n,s,d,loc(u,i),loc(u,j),loc(u,k),loc(u,h),
                                int(b and c),k-j,cue,example(u,i,h,6)]


def tight(a,t,o):
    # Exhaust possible splits, including absent spaces between numbers.
    for m in SECONDARY.finditer(t):
        i,j,pre,post=pos(t,o,*m.span())
        for h,pat in HUNDRED.items():
            for b in range(max(0,m.start()-20),m.start()):
                if not pat.fullmatch(t,b,m.start()):
                    continue
                # A full unit expression has at most two digit names.
                for x in range(max(0,b-36),b):
                    if not (u:=UNITS.fullmatch(t,x,b)):
                        continue
                    z,last,left,right=pos(t,o,x,m.end())
                    a1,a2=u["a"],u["b"] or ""
                    for n in sorted(k for k,S in SMALL.items() if a1 in S):
                        for q in sorted(k for k,S in SMALL.items() if a2 in S) if a2 else [0]:
                            plausible=not right and bool(re.fullmatch("[وف]?(?:ال)?",left))
                            yield [loc(a,z),loc(a,i),loc(a,last),int(plausible),left,right,a1,a2,n,q,
                                   u["and"] or "",u["article"] or "",t[u.end("b") if a2 else u.end("a"):b],
                                   h,marker(a,i,j),example(a,z,j,7)]


def totals(n,x,y,h):
    mains={"letters":value(x)+value(y),
           "shortened":value(x.removesuffix("ه"))+value(y.removesuffix("ه")),
           "once":n,"sum":2*n,"square":n*n}
    return [(which,alf,v+alf+h) for (which,v),alf in product(mains.items(),[1,1000,111,0])]


def checks():
    def seq(x):
        return list(tokenize([(1,x)],digits=True))
    def test(x):
        a=seq(x)
        return list(quotes(a,*body(a))),list(frames(a,*body(a))),list(tight(a,*body(a)))
    full="هذا تسع تسع ومائتين بعد الف تجد أمرا أمره لا في السلف"
    q,f,r=test(full)
    assert all(t[5]=="exact" for t in q) and len(q)==5
    assert any(key=="repeat" and t[2]==9 for key,t in f)
    assert any(key=="name" and t[10:12]==[9,9] and t[2]==200 for key,t in f)
    assert [t[8:10] for t in r if t[3]]==[[9,9],[9,0]]
    assert any(t[3] and t[8:10]==[9,9] for t in test("تسعة وتسع مأتين بعد الألف")[2])
    assert any(t[3] and t[8:10]==[3,3] and t[13]==700 for t in test("ثلاثثلاثوسبعمائةبعدالف")[2])
    assert all(not t[3] for t in test("وزعتسعتسعومأتين بعد الفين")[2])
    assert any(k=="hundred" and t[2:4]==["right",300] for k,t in test("يوم بعد ألف وثلاثمائة")[1])
    assert "joined" in {t[5] for t in test("ومائتينبعدالف")[0]}
    assert "variant" in {t[5] for t in test("ماتین بعد الالف")[0]}
    assert not any(t[0]=="date" for t in test("مائتين بعد العيد")[0])
    assert ("letters",1,1261) in totals(9,"تسع","تسع",200)
    assert ("shortened",1,1261) in totals(9,"تسعه","تسع",200)
    assert ("square",1000,1281) in totals(9,"تسع","تسع",200)
    a=seq("تجد أمرا أمرك ربك")
    assert max(x[1] for x in nearest(a,*body(a)))==10


COLUMNS={
    "base":"after last left right times context",
    "hundred":"after last side hundred first_hundred last_hundred left right distance contiguous times context",
    "name":"after side hundred hundred_start start prefix a conjunction article b n q distance contiguous left right times context",
    "repeat":"after last number lang1 lang2 first f_end second s_end strict distance times context",
    "tight":"start after last plausible left right a b n q conjunction article joining hundred times context",
    "forecast":"start after end a b n hundred method alf total",
    "anchor":"start end part left right kind text local50 book50 times context",
    "nearest":"part match possible begin end left right context",
    "joint":"start end part left right kind text",
    "census":"segments tokens anchors after tight questions",
}


def track(a,i,j,pad=50):
    return " ".join(loc(a,h)+"="+a[h][-1] for h in range(max(0,i-pad),min(j+pad+1,len(a)))
                    if TERM.fullmatch(a[h][2]))


def run(root,out):
    out.mkdir(parents=True,exist_ok=True)
    rows=defaultdict(list)
    extent=Counter()
    for pin,fam,raw in corpus(root):
        size=frequency=land=questions=kept=0
        series=list(parts(tokenize(raw,digits=True),False))
        all_words=[w for a in series for w in a]
        top={}
        offset=0
        previous=[]
        for a in series:
            t,o=body(a)
            size+=len(a)
            for row in nearest(a,t,o):
                if row[0] not in top or top[row[0]][1]<row[1]:
                    top[row[0]]=row
            if previous:
                xs=previous[-20:]+a[:20]
                count=min(20,len(previous))
                st,so=body(xs)
                if GATE.search(st):
                    for k,i,j,l,r,z,w in quotes(xs,st,so):
                        if i<count<=j:
                            rows["joint"].append([pin,fam,loc(xs,i),loc(xs,j),k,l,r,z,w])
            previous=a
            if GATE.search(t):
                for k,i,j,l,r,z,w in quotes(a,t,o):
                    rows["anchor"].append([pin,fam,loc(a,i),loc(a,j),k,l,r,z,w,track(a,i,j),
                                           track(all_words,offset+i,offset+j),marker(a,i,j),example(a,i,j,9)])
                    frequency+=1
                for label,line in frames(a,t,o):
                    rows[label].append([pin,fam,*line])
                    land+=label=="base"
                for line in tight(a,t,o):
                    rows["tight"].append([pin,fam,*line])
                    kept+=1
                    if line[3] and line[8]==line[9]:
                        questions+=1
                        for mode,alf,v in totals(line[8],line[6],line[7],line[13]):
                            rows["forecast"].append([pin,fam,*line[:3],*line[6:9],line[13],mode,alf,v])
            offset+=len(a)
        for key in top:
            rows["nearest"].append([pin,fam,*top[key]])
        assert offset==size
        rows["census"].append([pin,fam,len(series),size,frequency,land,kept,questions])
        extent[pin[:2]]+=1
    for name,fields in COLUMNS.items():
        if name=="nearest":
            # Retain the longest 20 work scores per phrase including all ties.
            minima={k:sorted((x[3] for x in rows[name] if x[2]==k),reverse=True)[:20][-1]
                    for k in WORDS if any(x[2]==k for x in rows[name])}
            rows[name]=[x for x in rows[name] if x[3]>=minima[x[2]]]
        assert all(len(x)==len(fields.split())+2 for x in rows[name]),name
        save(out,"history-"+name+".csv","id family "+fields,rows[name])
    print(extent,{name:len(val) for name,val in rows.items()})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path,nargs="?")
    parser.add_argument("out",type=Path,nargs="?")
    args=parser.parse_args()
    checks()
    if args.root and args.out:
        run(args.root,args.out)
    elif args.root or args.out:
        parser.error("supply both directories")
