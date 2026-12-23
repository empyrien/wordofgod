"""Independently recover written consonants from the words that follow two lists' subjects.

python3 -B stem_crossing.py COLLECTION NEW_FOLDER [panjOOL.pdf]
See stem-crossing-plan.md. The optional PDF step requires pypdfium2.
"""
from collections import Counter,defaultdict
from itertools import permutations
from pathlib import Path
import csv,json,re,sys
from tempfile import TemporaryDirectory
import random
# Resolve local score before importing the other study’s search path.
import score
from will_forecast import schemes,inclusion,ONE,TWO,MONTH
from star_ink import confident,normalize,parse,sha
from pen_review import places,save,PAPER
from early_compare import PAIR,verify
from math import factorial

PAST=[22,84,0,21,1,2,3,4,5,9,8,7,10,11,12,13,14,16,0,15,18,0,0,0]
FORMS=[re.compile(x)for x in (r"الم(.)(.)و(.)",r"الم(.)ت(.)(.)",r"المت(.)ا(.)(.)")]
KIND="head both eighth sixth".split()
LABEL=schemes()


def invert(w,k):
    if not w or "#" in w:
        return ""
    m=FORMS[k].fullmatch(w)
    return "".join(m.groups()) if m else ""


def vote(v,n):
    return next((k for k,votes in Counter(v).most_common() if k and "#" not in k and votes>=n),"")


def read(x,short,n):
    # The two long inversions must agree within one response BEFORE voting.
    a=[w[0] for w in x]
    b=[invert(w[1],0 if short else 1)for w in x]
    c=b if short else [invert(w[2],2)for w in x]
    cols=[a,[v if v==u else "" for v,u in zip(b,c)],b,c]
    return {k:vote(v,n)for k,v in zip(KIND,cols)}


def entries(w,short):
    starts=places(w,PAIR)
    assert len(starts)==(24 if short else 96)
    out=[]
    for p in starts:
        # A missing derivative is allowed to fall on قل. The inverse then fails.
        row=w[p+2:p+(4 if short else 5)]
        if len(row)<(2 if short else 3):
            row+=[""]*(3-len(row))
        out.append(row)
    return out


def channel(s,t,n):
    assert len(s)==len(t)==(1 if n==1 else 4)
    assert all(len(x)==24 for x in s) and all(len(x)==96 for x in t)
    return [[read(x,short,n)for x in zip(*side)] for side,short in ((s,True),(t,False))]


def print_data(read_channel=channel):
    folder=Path("pen-readings")
    book=json.loads((folder/"sheet.json").read_text())
    parts=defaultdict(list)
    for group,items in book["batches"].items():
        receipt=json.loads((folder/(group+".json")).read_text())
        for role,spec in items.items():
            tag=group+"-"+role
            f=folder/(tag+".tsv")
            assert sha(f.read_bytes())==receipt[role]["response"]
            for row in parse(f):
                pin=spec["items"][row["id"]]["pin"]
                if 1<=pin<=5:
                    parts[pin].append((tag,row["text"]))
    with TemporaryDirectory()as wd:
        part=verify(Path(wd))
    for j,ch in ((1,"print"),(2,"certain")):
        s=[];t=[]
        for k in range(4):
            s.append([x.split()for i in range(2)for x in sorted(part[i])[k][j]])
            text=" ".join(sorted(parts[i])[k][1]for i in range(1,6))
            w=normalize(text).split() if j==1 else [v for v in confident(text) if v]
            t.append(entries(w,False))
        yield ch,read_channel(s,t,3)


def other(path,read_channel=channel):
    import pypdfium2 as pdf
    assert sha(path.read_bytes())==PAPER
    def words(doc,pg):
        return [normalize(v) for i in pg for r in doc[i-1].get_textpage().get_text_range().splitlines()[1:]
                for v in reversed(r.split())]
    with pdf.PdfDocument(path)as doc:
        return read_channel([entries(words(doc,[114,115]),True)],[entries(words(doc,range(291,295)),False)],1)


def data(src,f,read_channel=channel):
    d=next(dict(x)for pin,_,x in inclusion.readings(src)if pin=="BB00005")
    s=entries(normalize(d[488]+" "+d[489]).split(),True)
    t=entries(normalize(" ".join(d[n]for n in range(1205,1301))).split(),False)
    yield "PI",read_channel([s],[t],1)
    yield from print_data(read_channel)
    if f:
        yield "Ocean",other(f,read_channel)


def adjacent(a):
    return sum(bool(j and k and abs(j-k)==1)for j,k in zip(a,a[1:]))


def residual(a,fixed):
    slots=[i for i,v in enumerate(a) if v and not fixed[i]]
    q=[a[i]for i in slots]
    assert len(set(q))==len(q)
    x=list(a)
    count=adjacent(x)
    rng=random.Random(240096)
    exact=len(q)<=10
    perm=permutations(q) if exact else (rng.sample(q,len(q)) for _ in range(100000))
    h=Counter()
    for y in perm:
        for i,w in zip(slots,y):
            x[i]=w
        h[adjacent(x)]+=1
    size=sum(h.values())
    assert size==(factorial(len(q)) if exact else 100000)
    strong=sum(v for k,v in h.items()if k>=count)
    return dict(movable=len(slots),free=" ".join(str(i+1)for i in slots),adjacent=count,
                possibilities=size,at_least=strong,numerator=strong+int(not exact),denominator=size+int(not exact),
                distribution=" ".join(str(k)+":"+str(h[k])for k in sorted(h)))


def label(x,k):
    return LABEL["print"].get(x if k=="head" else "ال"+x) or ""


def profile(name,early,late):
    rows=[dict(source=name,item=i+1,predicted=PAST[i] or "",subject=w["head"],stem=w["both"],
               calendar=label(w["head"],"head"))for i,w in enumerate(early)]
    totals=[]
    for k in KIND:
        loc=defaultdict(list)
        for j,r in enumerate(late,1):
            if r[k]:
                loc[r[k]].append(j)
        indices=[]
        flags=[]
        for item,short in zip(rows,early):
            options=loc[short[k]]
            j=options[0]if len(options)==1 else 0
            indices.append(j)
            item[k+"_all"]=" ".join(map(str,options))
            item[k+"_unique"]=j or ""
            item[k+"_late"]=late[j-1]["head"] if j else ""
            flags.append(bool(label(short[k],k)))
        assert len(set(indices)-{0})==sum(map(bool,indices))
        agreed=sum(x==y and x>0 for x,y in zip(indices,PAST))
        totals.append(dict(source=name,selector=k,read_short=sum(bool(r[k])for r in early),
                           read_long=sum(bool(r[k])for r in late),unique=sum(map(bool,indices)),agreed=agreed,
                           forwards=sum(bool(i and j and j==i+1)for i,j in zip(indices,indices[1:])),
                           reverse=sum(bool(i and j and i==j+1)for i,j in zip(indices,indices[1:])),
                           **residual(indices,flags)))
    for x in rows:
        x["same_short"]=int("ال"+x["stem"]==x["subject"]) if x["stem"] and x["subject"] else ""
        x["same_long"]=int("ال"+x["stem"]==x["both_late"]) if x["stem"] and x["both_late"] else ""
    return rows,totals


def run(src,dest,f=None):
    dest.mkdir()
    pairs=[]
    long=[]
    out=[]
    names=[]
    for name,(a,b) in data(src,f):
        rows,totals=profile(name,a,b)
        pairs+=rows
        out+=totals
        for j,r in enumerate(b,1):
            m=label(r["head"],"head")
            long.append(dict(source=name,item=j,**r,calendar=m))
            if j<=19:
                i=j+(j>=11)
                w=r["head"]
                names.append(dict(source=name,item=j,subject=w,assigned=m,
                             narrow=LABEL["narrow"].get(w,""),direct=LABEL["literal"].get(w,""),
                             no_gap=int(j==m),slot=i if i<=19 else "",calendar=MONTH[i-1] if i<=19 else "",
                             first=ONE[i-1]if i<=19 else "",second=TWO[i-1]if i<=19 else "",
                             hits=int(i==m),form1=int(i<=19 and w=="ال"+normalize(ONE[i-1])),
                             form2=int(i<=19 and w=="ال"+normalize(TWO[i-1]))))
        for x in totals:
            print(name,x["selector"],*(x[k]for k in ("read_short","read_long","unique","agreed","adjacent","movable","distribution")))
    for k,v in (("links",pairs),("long",long),("totals",out),("names",names)):
        save(dest,k,v)


if __name__=="__main__":
    assert invert("المعلوم",0)==invert("المعتلم",1)==invert("المتعالم",2)=="علم"
    assert invert("المجهور",0)=="جهر"
    assert invert("الناقص",1)==invert("#",1)==vote(["#","#","#","شيء"],3)==""
    assert not read([["س","المعتلم","المتفاهم"]],False,1)["both"]
    assert adjacent([1,2,3,0,5,4])==3
    assert residual([1,2,3,0,5,4],[True,True,True,False,False,False])["at_least"]==2
    run(*(Path(x)for x in sys.argv[1:]))
