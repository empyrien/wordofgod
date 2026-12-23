"""Check the numeral together with what follows and all one-letter alternatives.

The minute study is primary. Here the unit of reading is a continuous letter
string with decimal numerals, ellipses and work endings as barriers. Keep
all internal joins, even when an exact hit is embedded in a longer word.
"""
import argparse
from pathlib import Path
from bisect import bisect_right
import re

from minute import MINUTE,occurrence,TIME
from reduced import inclusion,tokenize,save

FORM=MINUTE.replace(" ","")
TARGET=FORM+"دقيقه"


def patterns(t):
    cases={"drop":[],"add":[],"sub":[],"transpose":[]}
    for i,c in enumerate(t):
        cases["drop"].append(t[:i]+t[i+1:])
        cases["add"].append(t[:i]+"."+t[i:])
        cases["sub"].append(t[:i]+"[^"+c+"]"+t[i+1:])
        if i+1<len(t) and t[i+1]!=c:
            cases["transpose"].append(t[:i]+t[i+1]+c+t[i+2:])
    cases["add"].append(t+".")
    return [(mode,re.compile("(?=("+"|".join(options)+"))")) for mode,options in cases.items()]


def details(s,rules):
    exact=[(m.start(),m.end(),"exact") for m in re.finditer(TARGET,s)]
    out=exact.copy()
    for name,pat in rules:
        for match in pat.finditer(s):
            a,b=match.span(1)
            if any(i<b and a<j for i,j,_ in exact):
                continue
            out.append((a,b,name))
    seen=[]
    for a,b,name in sorted(out,key=lambda p:(p[0],p[1],p[2])):
        if any(r<b and a<t for r,t,_ in seen):
            continue
        seen.append((a,b,name))
    return seen


def segments(entries):
    sub=[]
    for item in tokenize(entries,digits=True):
        if item is None or item[2].isdigit():
            if sub:
                yield sub
            sub=[]
        else:
            sub.append(item)
    if sub:
        yield sub


def point(t):
    return f"{t[0]}.{t[1]}"


def scan(items,rules):
    offsets=[0]
    w=[]
    for _,_,x in items:
        w.append(x.replace("ة","ه"))
        offsets.append(offsets[-1]+len(x))
    s="".join(w)
    if not ("تسع" in s and "عشر" in s):
        return
    for a,b,kind in details(s,rules):
        i=bisect_right(offsets,a)-1
        j=bisect_right(offsets,b-1)-1
        yield ["minute",kind,point(items[i]),a-offsets[i],point(items[j]),offsets[j+1]-b,
               int(a in offsets[i:i+1] and b==offsets[j+1]),s[a:b],
               s[max(0,a-14):a],s[b:b+16]]
    for match in re.finditer(FORM,s):
        a,b=match.span()
        i=bisect_right(offsets,a)-1
        j=bisect_right(offsets,b-1)-1
        last=offsets[j+1]
        strict=(offsets[i]==a and (last==b or s[a:last]==TARGET))
        if strict:
            assert (occurrence(w,i,FORM) is not None or occurrence(w,i,TARGET) is not None)
        unit=(s[b:last] if last>b else w[j+1] if j+1<len(w) else "")
        yield ["open","strict" if strict else "attached",point(items[i]),a-offsets[i],point(items[j]),last-b,
               int(last==b and a==offsets[i]),unit,
               int(TIME.fullmatch(unit) is not None)," ".join(w[j+1:j+6])]


def check():
    rules=patterns(TARGET)
    assert details(TARGET,rules)==[(0,len(TARGET),"exact")]
    for mode,s in [("drop",TARGET[1:]),("add",TARGET[:6]+"ك"+TARGET[6:]),
                   ("sub","ق"+TARGET[1:]),("transpose",TARGET[1]+TARGET[0]+TARGET[2:])]:
        assert details(s,rules)[0][2]==mode
    for i,c in enumerate(TARGET):
        for s in (TARGET[:i]+TARGET[i+1:],TARGET[:i]+"ك"+TARGET[i:],TARGET[:i]+"ك"+TARGET[i+1:]):
            assert len(details(s,rules))==1
    assert list(scan([(1,1,"وتسع"),(1,2,"تسععشرعشردقيقةت")],rules))[0][6]==0
    assert list(scan([(1,1,FORM),(1,2,"دقيقة")],rules))[0][1]=="exact"
    assert list(scan([(1,1,FORM),(1,2,"دقيقة")],rules))[1][7]=="دقيقه"
    assert len(list(segments([(1,"تسع ۷ تسع … عشر"),(2,"عشر")])))==3


def run(base,out):
    out.mkdir(exist_ok=True,parents=True)
    rules=patterns(TARGET)
    complete=[]
    starts=[]
    for pin,fam,pp in inclusion.readings(base):
        for part in segments(pp):
            for row in scan(part,rules):
                (complete if row[0]=="minute" else starts).append([pin,fam,*row[1:]])
    save(out,"minute-edits.csv","pin family type start preceding end trailing at_boundaries letters left right",complete)
    save(out,"minute-units.csv","pin family type start preceding end trailing at_boundaries after literal_time next",starts)
    print("by original rule",sum(x[2]=="strict" for x in starts),"exact plus edits",len(complete),"starts",len(starts))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("base",type=Path,nargs="?")
    p.add_argument("out",type=Path,nargs="?")
    args=p.parse_args()
    check()
    if args.base:
        if not args.out:
            p.error("supply output path")
        run(args.base,args.out)
