"""Whole-clause predictions rather than one changing word. See next-blessings.md.
python3 -B next_blessings.py WORK_DIRECTORY NEW_DIRECTORY
"""
from collections import Counter,defaultdict
from pathlib import Path
import sys
from twenty_find import stream,blocks,writed
from epithet import BASE,NOUN
from evaluate_forms import put
from ending import inclusion

FIXED="انما النور من الله علي الذينهم امنوا بالله و اياته و هم بلقاء ربهم موقنون".split()
MONTH=["ال"+s for s in BASE]
SWAP=MONTH[:11]+[MONTH[12],MONTH[11]]+MONTH[13:]
OTHER=["ال"+NOUN.get(i,s).split()[0]for i,s in enumerate(BASE,1)]
MARK={"انما","وانما","فانما"}
assert len(FIXED)==15


def fold(w):
    v=[];u=""
    for z in w:
        if z in ("و","ف"):u+=z
        else:v.append(u+z);u=""
    return v


def line(name):
    return [FIXED[0],name]+FIXED[2:]


def names(words):
    if not words or words[0]not in MARK:return []
    return ["انما"]+words[1:]


def orig(w):
    return w[1]if len(w)>1 else ""


def fit(w,q,alt=False):
    wanted=line(q)
    if alt:
        if len(w)<3 or w[:3]!=wanted[:3]:return False
        wanted=fold(wanted)
        w=fold(w)
    return w[:len(wanted)]==wanted


def local(paras,d):
    chunks=list(blocks([(n,z)for n,z in paras if 4994<=n<=4996]))
    w,loc=next((w,l)for w,l in chunks if any(k in MARK for k in w))
    m=[i for i,t in enumerate(w) if t in MARK]
    assert orig(names(w[m[0]:]))==MONTH[0]
    tr=[];evidence=[]
    for j in range(20):
        i=m[j]if j<len(m)else len(w)
        end=m[j+1]if j+1<len(m)else len(w)
        section=names(w[i:end])
        q=MONTH[j]if j<19 else ""
        tr.append(section)
        v=section[:15]
        evidence.append(dict(item=j+1,place=loc[i] if i<len(loc)else "",visible=int(j<4),
                     expected=q,subject=orig(section),n=len(section),prefix=" ".join(v[:3]),
                     suffix=" ".join(v[12:]),scaffold=int(fit(v,orig(v))),phrase=" ".join(v),
                     head=int(bool(q)and q==orig(v)),match=int(bool(q)and fit(v,q)),
                     joined=int(bool(q)and fit(section,q,True))))
    put(d,"clauses",evidence)
    rows=[]
    for label,template in (("calendar",MONTH),("power first",SWAP),("other",OTHER)):
        a=template[4:]
        for offset in range(15):
            b=a[offset:]+a[:offset]
            v=list(zip(tr[4:19],b))
            rows.append(dict(lexicon=label,shift=offset,head=sum(orig(u)==title for u,title in v),
                full=sum(fit(u,title)for u,title in v),joined=sum(fit(u,title,True)for u,title in v),
                scaffold=sum(fit(u,orig(u))for u,title in v)))
    put(d,"rotations",rows)


def region(panel,pin,loc):
    if pin!="BB00003":return panel
    n=int(loc.split(".")[0])
    return "target" if n in (4994,4995,4996)else "book"


def external(base,d):
    tally=defaultdict(Counter);hits=[];shorter=[]
    for panel,pin,fam,ps in stream(base):
        if pin=="BB00003":
            ps=list(ps)
            local(ps,d)
        tally[panel]["records"]+=1
        for w,loc in blocks(ps):
            tally[panel].update(words=len(w),blocks=1)
            for i,t in enumerate(w):
                if t not in MARK and t!="من":continue
                g=region(panel,pin,loc[i])
                if t=="من":
                    if i==0 or w[i:i+4]!=FIXED[2:6]:continue
                    name=w[i-1]
                    shorter.append(dict(panel=g,pin=pin,family=fam,place=loc[i],head=name,month=MONTH.index(name)+1 if name in MONTH else 0,preceded=int(i>=2 and w[i-2]in MARK)))
                    continue
                tally[panel]["markers"]+=1
                u=names(w[i:i+15])
                if not fit(u,orig(u)):continue
                name=u[1]
                k=MONTH.index(name)+1 if name in MONTH else 0
                j=i+len(FIXED)
                if j<len(w)and w[j]in ("و","ف"):j+=1
                a=names(w[j:j+15]);b=orig(a)
                good=fit(a,b)
                hits.append(dict(panel=g,pin=pin,family=fam,place=loc[i],head=name,month=k,
                            next=int(good),next_head=b if good else "",correct=int(good and 0<k<19 and MONTH[k]==b)))
    put(d,"coverage",[dict(panel=g,**{k:q[k]for k in ("records","blocks","words","markers")})for g,q in sorted(tally.items())])
    writed(d,"scaffold","panel pin family place head month next next_head correct".split(),hits)
    writed(d,"shorter","panel pin family place head month preceded".split(),shorter)


if __name__=="__main__":
    base,d=map(Path,sys.argv[1:]);d.mkdir()
    external(base,d)
