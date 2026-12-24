"""Locate runs of invocations by formula alone (twenties-plan.md).
python3 -B twenty_find.py [WORK_DIRECTORY NEW_OUTPUT]
"""
from pathlib import Path
from collections import defaultdict,Counter
from functools import lru_cache
from itertools import groupby
import csv,hashlib,sys
# Resolve the local transfer module before other imports change the search path.
import score
from transfer import chunks,text_units
from ending import stream,normalize
from eye import writed,KNOWN

FORMS=["بسم الله","بالله الله","سبحان الله","الحمد لله","لا اله الا","بعز الله","بعدل الله",
       "بمحمد الله","بنور الله","بظهر الله","بهاء الله","بجلال الله"]
MORE={"باله الله":FORMS[1],"بالله ا لله":FORMS[1],"بهاءالله":FORMS[10]}
FORWARD={tuple(t.split()):k for t,k in list(zip(FORMS,FORMS))+list(MORE.items())}
INDEX=defaultdict(list)
for w,k in FORWARD.items():INDEX[w[0]].append((w[1:],k))
HEADS=set(INDEX)|{x+w for w in INDEX for x in ("و","ف")}
COLUMNS="panel pin family section first last formula starts shortlong context next_end terms positions original".split()


def blocks(raw):
    units,_=chunks(text_units(raw))
    w=[];loc=[]
    for _,n,start,t,stop in units:
        for i,z in enumerate(t):
            if z!="انتهي":
                w.append(z);loc.append(f"{n}.{start+i+1}")
        if stop and w:
            yield w,loc
            w=[];loc=[]
    if w:yield w,loc


def openings(w):
    for j,z in enumerate(w):
        if z not in HEADS:continue
        stem=z if z in INDEX else z[1:]
        for tail,kind in INDEX[stem]:
            k=j+1+len(tail)
            if tuple(w[j+1:k])==tail:
                yield kind,j,k
                break


def back(w,k):
    return k-1 if k and w[k-1] in ("و","ف")else k


def split(w,ops):
    """Starts are grouped per formula. A different formula within the gap is flagged."""
    per=defaultdict(list)
    for kind,a,b in ops:per[kind].append((a,b))
    for kind,sites in per.items():
        group=[]
        for i,j in sites:
            if group and not 1<=back(w,i)-group[-1][1]<=6:
                if len(group)>=10:yield kind,group
                group=[]
            group.append((i,j))
        if len(group)>=10:yield kind,group


def final(w,j,ops):
    # Close an otherwise unbounded last item only at a recorded boundary.
    nxt={a for _,a,b in ops}
    for k in range(j+1,min(len(w),j+8)):
        if k in nxt or w[k]=="تلك":
            q=back(w,k)
            if 1<=q-j<=6:return q
            return
    return None


def row(info,w,loc,ops,kind,sites):
    a,b=sites[0][0],sites[-1][1]
    last=final(w,b,ops)
    return dict(**info,first=loc[a],last=loc[sites[-1][0]],formula=kind,starts=len(sites),
                shortlong="long"if len(sites)>=40 else "short",
                context=int(any(t!=kind and a<=j<b for t,j,k in ops)),
                next_end=loc[last-1]if last is not None else "",terms=len(sites)-int(last is None),
                positions=" ".join(loc[p]for p,e in sites),
                original=" / ".join(" ".join(w[p:e])for p,e in sites))


def feeds(base,den):
    for p,pin,family,paras in stream(base):
        if family==KNOWN:p="calibration"
        counts=den[p]
        counts["records"]+=1
        for ix,(w,loc)in enumerate(blocks(paras),1):
            ops=list(openings(w));counts["words"]+=len(w)
            counts.update(t for t,j,k in ops)
            for kind,sites in split(w,ops):
                q=row(dict(panel=p,pin=pin,family=family,section=ix),w,loc,ops,kind,sites)
                counts[q["shortlong"]]+=1
                yield q,w,loc,ops,sites


def prep(base,d):
    counts=defaultdict(Counter)
    records=[q for q,*_ in feeds(base,counts)]
    d.mkdir()
    writed(d,"starts",COLUMNS,records)
    fields=["records","words","long","short"]+FORMS
    writed(d,"coverage",["panel"]+fields,[dict(panel=k,**{f:v[f]for f in fields})for k,v in sorted(counts.items())])
    known=[r for r in records if r["pin"]=="BB00005" and r["first"].split(".")[0] in ("1194","1196")]
    print(len(records),"lists",Counter((r["panel"],r["shortlong"])for r in records))
    print("Calibration",[(z["first"],z["last"],z["starts"],z["terms"],z["context"])for z in known])
    print(hashlib.sha256((d/"starts.csv").read_bytes()).hexdigest())
    assert sorted(z["starts"]for z in known)==[59,60]


def check():
    w=normalize("وبسم الله شيء و بسم الله ا بالله الله ب بالله ا لله ج باله الله د الحمد لله")
    a=list(openings(w.split()))
    assert [FORMS.index(k)for k,i,j in a]==[0,0,1,1,1,3]
    assert final(w.split(),a[-2][-1],a)==a[-1][1]
    w="بسم الله ذلك و ".split()*10+["تلك"]
    kind,seq=next(split(w,list(openings(w))))
    assert len(seq)==10 and final(w,seq[-1][1],list(openings(w)))==39
    w[-1]="ثم"
    assert final(w,seq[-1][1],list(openings(w)))==None
    assert len(list(blocks([(1,"بسم الله ... بسم الله"),(2,"تلك انتهى شيء")])))==3
    print("Checks passed")


if __name__=="__main__":
    check()
    if len(sys.argv)>1:prep(*map(Path,sys.argv[1:]))
