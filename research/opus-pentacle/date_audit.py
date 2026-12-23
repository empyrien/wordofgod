"""A separate sensitivity pass on the date frame. See date-audit-plan.md.
Retains the initial analysis intact, including its unfamiliar spelling miss.
"""
import argparse
from pathlib import Path
from collections import Counter
import re

from fard import tokenize,parts,corpus,save
from gold import loc,example
from verse_date import SMALL,body,HUNDRED,SECONDARY,pos,marker


def numbers():
    forms={}
    for n,vs in SMALL.items():
        for word in vs+[str(n)]:
            forms[word]=n
    for suffix in ("","ه"):
        forms["ثلث"+suffix]=3
        forms["ثلث"+suffix+"عشر"]=13
        forms["ثلث"+suffix+"عشره"]=13
    return forms


NO=numbers()
MAX=max(map(len,NO))


def names(t,end,o):
    # Retain every split and every repeated form, including combinations
    # without spaces. A subsequent filter labels complete boundaries.
    for stop in (end,end-1) if end and t[end-1]=="و" else (end,):
        for start in range(max(0,stop-MAX),stop):
            w=t[start:stop]
            if w in NO and (not w.isdigit() or
                            (start in o and stop in o)):
                yield start,w,NO[w],t[stop:end]


def inspect(a):
    t,o=body(a)
    for m in SECONDARY.finditer(t):
        j,k,prefix,suffix=pos(t,o,*m.span())
        if suffix:
            continue
        written=example(a,j,k,0)
        yield "bare",[loc(a,j),loc(a,k),prefix,written,marker(a,j,k),example(a,j,k,12)]
        for h,pat in HUNDRED.items():
            for b in range(max(0,m.start()-22),m.start()):
                if not pat.fullmatch(t,b,m.start()):
                    continue
                # Include a digit representation of the hundreds component,
                # but not 300 inside a single 1300.
                if t[b].isdigit() and b not in o:
                    continue
                i,_,head,_=pos(t,o,b,m.start())
                for s,x,n,and2 in names(t,b,o):
                    for z,y,q,and1 in [(s,"",0,""),*names(t,s,o)]:
                        u,_,left,_=pos(t,o,z,m.end())
                        ok=bool(re.fullmatch("[وف]?(?:ال)?",left))
                        yield "slots",[loc(a,u),loc(a,j),int(ok),left,y,q,and1,x,n,and2,
                                       t[b:m.start()],h,int(n==q),example(a,u,k,7)]
                before=t[o[i]:b]
                if re.fullmatch("[وف]?(?:ال)?",before):
                    yield "full",[loc(a,i),loc(a,j),before,t[b:m.start()],h,example(a,i,k,8)]


def checks():
    def test(t):
        a=list(tokenize([(1,t)],digits=True))
        return [(r[4],r[7],r[11]) for k,r in inspect(a) if k=="slots" and r[2]]
    assert ("ثلث","ثلث",100) in test("سنة ثلث و ثلثمائة بعد الألف")
    assert ("","ثلث",300) in test("سنة ثلث و ثلثمائة بعد الألف")
    assert ("تسعه","تسع",200) in test("تسعة تسع و ماتين بعد الالف")
    assert ("تسع","تسع",200) in test("تسع وتسع ماتين بعد الالف")
    assert ("9","9",200) in test("9 9 200 بعد الف")
    assert not test("9200 بعد الف")
    assert not test("خمس مائة بعد الفجر")


def run(root,out):
    out.mkdir(parents=True,exist_ok=True)
    cols={"bare":"from to prefix after cue context",
          "slots":"start after possible prefix a n and1 b q and2 hundred_form hundred same context",
          "full":"start after prefix hundred_form hundred context"}
    rows={k:[] for k in cols}
    counts=Counter()
    for pin,fam,raw in corpus(root):
        counts[pin[:2]]+=1
        for a in parts(tokenize(raw,digits=True),False):
            if not any("بع" in w or w.endswith("ب") for n,i,w in a):
                continue
            for k,r in inspect(a):
                assert len(r)==len(cols[k].split())
                rows[k].append([pin,fam,*r])
    for k,c in cols.items():
        save(out,"date-"+k+".csv","id family "+c,rows[k])
    print(counts,{k:len(v) for k,v in rows.items()})


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",nargs="?",type=Path)
    p.add_argument("out",nargs="?",type=Path)
    args=p.parse_args()
    checks()
    if args.root and args.out:
        run(args.root,args.out)
