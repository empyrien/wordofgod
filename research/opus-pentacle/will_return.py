"""Compare the choices at their frozen positions. See will-method.md."""
from pathlib import Path
import csv
from math import comb
from collections import Counter,defaultdict
from fractions import Fraction
import sys

from will_forecast import ORDER, CAL, FIELDS, sha256, record, stream, schemes, guess, frame

SEALED="0d6e86dd21f3d321c1ce1a911594be3bc7b5fa0482d68b216a1473e3bcc01f00"


def read(a,text,d):
    pos=tuple(int(z)-1 for z in a["positions"].split())
    k=int(a["slot"])
    key=record(text,int(a["part"]),a["lex"],d,a["order"],k,pos)
    assert {i:str(v) for i,v in key.items()}==a
    _,l,r,_=pos
    words=text.words
    loc=text.locations
    between=[(j,words[j]) for j in range(l+1,r) if d.get(words[j])==k]
    how,move,cue=frame(text,pos)
    middle=[]
    if cue:
        for j in range(l+1,r):
            # A framed word cannot borrow one of its two neighbors for its frame.
            offsets=[j+move*t for t in range(1,len(cue)+1)]
            if (all(l<u<r and loc[j][0]==loc[u][0] for u in offsets)
                and [words[u] for u in offsets]==cue):
                middle.append((j,words[j]))
    if not cue:
        state="unframed"
    elif not middle:
        state="shift" if between else "gap"
    elif len(middle)>1:
        state="extra"
    else:
        state="present" if d.get(middle[0][1])==k else "other"
    def cells(rows):
        return " ".join("{}.{}={}".format(*loc[j],w) for j,w in rows)
    filtered="present" if between else "gap"
    return dict(**a,d1=l-pos[0],d2=r-l,d3=pos[3]-r,
                frames=cells(middle),anywhere=cells(between),state=state,filtered=filtered,
                verbresult=int(state==a["verbguess"]) if k==11 and a["verbguess"]!="abstain" else "",
                sameresult=int(state==a["sameguess"]) if a["sameguess"]!="abstain" else "")


def reveal(source):
    b=Path("will-guards.csv")
    assert sha256(b.read_bytes()).hexdigest()==SEALED
    with b.open(encoding="utf8") as f:
        pinned=list(csv.DictReader(f))
    by=defaultdict(list)
    for x in pinned:
        by[x["pin"],int(x["part"])].append(x)
    maps=schemes()
    out=[]
    for pin,part,t in stream(source):
        for a in by.pop((pin,part),[]):
            out.append(read(a,t,maps[a["lex"]]))
    assert len(out)==len(pinned) and not by
    return out


def first(rows):
    order=lambda x:(x["pin"],tuple(map(int,x["places"].split()[0].split("."))),int(x["slot"]),int(x["part"]),x["positions"])
    seen=set()
    for r in sorted(rows,key=order):
        if r["family"] not in seen:
            seen.add(r["family"])
            yield r


def fisher(n,h,m,k):
    # Of n exposed, h have a gap. Of m unexposed, k have a gap.
    if not(n and m and h+k and h+k<n+m):
        return None
    return Fraction(sum(comb(n,i)*comb(m,h+k-i) for i in range(h,min(h+k,n)+1)),comb(n+m,h+k))


def correct(raw):
    final={}
    top=Fraction(0)
    for j,(i,p)in enumerate(sorted(raw.items(),key=lambda x:x[1] if x[1] is not None else 1)):
        if p is None:
            final[i]=None
        else:
            top=max(top,min(Fraction(1),p*(len(raw)-j)))
            final[i]=top
    return final


def score(rows,field,answer):
    pred=[(x[field],x[answer]) for x in rows if x[field]!="abstain"]
    prior=Counter(p for p,r in pred)
    got=Counter(r for p,r in pred)
    n,m=prior["gap"],prior["present"]
    h=sum(p==r=="gap" for p,r in pred)
    k=got["gap"]-h
    return dict(all=len(rows),eligible=len(pred),silent=len(rows)-len(pred),
                exposed=n,gaps_seen=h,absent=m,gaps_unexposed=k,correct=sum(p==r for p,r in pred),
                constant_present=got["present"],constant_gap=got["gap"],
                other=len(pred)-got["gap"]-got["present"]),fisher(n,h,m,k)


def summary(out,dest):
    groups=defaultdict(list)
    for r in out:
        if r["seen"]=="1":
            continue
        for what in (["verb","general","slot"+r["slot"]] if r["slot"]=="11" else ["general","slot"+r["slot"]]):
            groups[r["panel"],r["lex"],r["order"],r["kind"],what].append(r)
    table=[]
    raw={}
    detail=[]
    wrong=[]
    fmt=lambda p: "" if p is None else "{:.8g}".format(float(p))
    for author in ("BB","BH"):
        for scheme in schemes():
            for order in ORDER:
                for frame in ("prefix","suffix","none"):
                    for test in ["verb","general"]+["slot"+str(k)for k in sorted(CAL[2:-2])]:
                        key=author,scheme,order,frame,test
                        field="verbguess" if test=="verb" else "sameguess"
                        rows=groups[key]
                        family=list(first(rows))
                        target=scheme=="related" and order=="calendar" and frame=="prefix" and test in {"verb","general"}
                        if not rows and not target:
                            continue
                        if target:
                            detail.extend(dict(test=test,**r) for r in family)
                            for offset in range(1,19):
                                alternative=[dict(r,wrong=guess(int(r["counts"].split()[(int(r["slot"])-1+offset)%19]))) for r in family]
                                stats,p=score(alternative,"wrong","state")
                                wrong.append(dict(panel=author,question=test,shift=offset,**stats))
                        for subset,items in (("first",family),("every",rows)):
                            for answer in (("filtered",) if frame=="none" else ("state","filtered")):
                                stats,p=score(items,field,answer)
                                main=target and subset=="first" and answer=="state"
                                data=dict(panel=author,lex=scheme,order=order,kind=frame,question=test,
                                          subset=subset,outcome=answer,primary=int(main),**stats,p=fmt(p),holm="")
                                if main:
                                    raw[len(table)]=p
                                table.append(data)
    assert len(raw)==4
    for n,q in correct(raw).items():
        table[n]["holm"]=fmt(q)
        print(table[n]["panel"],table[n]["question"],"cases, exposed, correct",
              *(table[n][x] for x in ("eligible","exposed","correct")))
    for name,data in (("reference",out),("first",detail),("score",table),("wrong",wrong)):
        with (dest/(name+".csv")).open("x",encoding="utf8",newline="") as f:
            tab=csv.DictWriter(f,list(data[0]),lineterminator="\n")
            tab.writeheader()
            tab.writerows(data)

def tests():
    from will_forecast import flanks,epithet
    d=schemes()["related"]
    def example(x):
        w=("من ذلك الكبر من ذلك العزز "+x+" من ذلك العلم من ذلك القدر").split()
        rec=epithet.Data(("BB","main","BB00003","BB00003"),w,[(1,j+1) for j in range(len(w))])
        a=next(ix for k,ix in flanks([(j,d.get(v))for j,v in enumerate(w)],CAL) if k==11)
        b=record(rec,1,"related",d,"calendar",11,a)
        return read({key:str(v)for key,v in b.items()},rec,d)["state"]
    assert example("")=="gap" and example("من ذلك المشية")=="present"
    assert example("من ذلك النور")=="other" and example("المشية")=="shift"
    assert example("من ذلك المشية من ذلك النور")=="extra"
    assert fisher(10,7,10,0)==Fraction(120,77520)
    assert fisher(1,0,5,0) is None and fisher(5,3,0,0) is None
    assert correct({"a":Fraction(1,10),"b":Fraction(1,8),"c":None})=={"a":Fraction(3,10),"b":Fraction(3,10),"c":None}


if __name__=="__main__":
    tests()
    if len(sys.argv)>1:
        dest=Path(sys.argv[2])
        dest.mkdir()
        summary(reveal(Path(sys.argv[1])),dest)
