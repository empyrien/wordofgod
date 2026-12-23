"""Count openings and closings on both sides. See sufficiency-plan.md."""
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
from bisect import bisect_left as left
from math import comb
import csv,sys

from double_nine import EXACT, protected, flatten, marks, split
from f20 import classified, MOTIVE
from ending import normalize,stream,inclusion
from five_compare import holm
from five_numbers import SPELLINGS, write

G="الله"
S="حسبي"
SAY="قل"
WIDTHS=(135,45,270)
ORDERS=("first","last")
BEFORE=EXACT
AFTER="X"+"AB"*9
ORIGINS={"BB00592","BB00490"}
META="panel pin family spelling role form order words position gap third p w raw final_p final_w final_raw"
PROFILE=("length before after open_before open_after close_before close_after direction outcome density "
         "nine_A nine_AB before_form after_form before_relaxed after_relaxed exact reverse")
FIELDS=(META+" "+PROFILE).split()


def flag(t):
    if t in (G,S,SAY):
        return t
    if t[:1] in ("و","ف") and t[1:] in (G,S,SAY):
        return t[1:]
    return ""


def cues(w):
    for j,value in enumerate(w):
        f=flag(value)
        if f==SAY:
            if j+2>=len(w) or w[j+1] not in (G,S):
                continue
            order = int(w[j+1]==S)
            for d in range(7):
                if j+2+d==len(w):
                    break
                if w[j+2+d]!=(G if order else S):
                    continue
                if not d:
                    yield ("strict" if value==SAY else "conjunction"),ORDERS[order],j,j+3,d
                if value==SAY:
                    yield "loose",ORDERS[order],j,j+3+d,d
        if f in (G,S) and j+1<len(w) and w[j+1]==(G if f==S else S):
            if value==f:
                yield "pair",ORDERS[int(f==S)],j,j+2,0
            yield "pair_plus",ORDERS[int(f==S)],j,j+2,0


def stamp(marks0):
    signs=sorted((p,kind) for kind in ("A","B","X") for p in marks0[kind])
    return [j for j,s in signs],"".join(s for j,s in signs)


def linkage(index,phrase,a,b,limit):
    pts,signs=index
    x=left(pts,a)
    u=x-phrase.index("X")
    v=u+len(phrase)
    if u<0 or v>len(signs) or pts[x]!=a or signs[u:v]!=phrase:
        return 0
    if pts[u]<b[0] or pts[v-1]>=b[1]:
        return 0
    gaps=[q-p for p,q in zip(pts[u:v],pts[u+1:v])]
    if not limit and phrase==AFTER:
        gaps=gaps[1:]
    if max(gaps,default=0)>45:
        return 0
    lo,hi=u,v
    while lo>0 and pts[lo]-pts[lo-1]<=45:
        lo-=1
    while hi<len(pts) and pts[hi]-pts[hi-1]<=45:
        hi+=1
    return protected(signs[lo:hi],u-lo,v-lo)


def profile(w,signals,index,cue,n):
    kind,order,a,b,gap=cue
    lo=max(0,a-n)
    hi=min(len(w),b+n)
    aa=a-lo
    bb=hi-b
    def side(t):
        return left(t,a)-left(t,lo),left(t,hi)-left(t,b)
    al,ar=side(signals["A"])
    bl,br=side(signals["B"])
    direction=int(ar>al)-int(al>ar)
    sense=1 if order=="first" else -1
    out=direction*sense
    rate=(int(ar*aa>al*bb)-int(ar*aa<al*bb))*sense if aa and bb else ""
    # The nearest independent divine name in the literal cue, never one
    # inserted by normalizing an unrelated word.
    gx=a+int(kind not in ("pair","pair_plus")) if order=="first" else b-1
    if w[gx]==G:
        answer=[linkage(index,z,gx,(lo,hi),limit) for limit in (True,False) for z in (BEFORE,AFTER)]
    else:
        answer=[0]*4
    A,B=(ar,br) if order=="first" else (al,bl)
    return [n,aa,bb,al,ar,bl,br,direction,out,rate,int(A==9),int(A==B==9),*answer,
            answer[int(order=="first")],answer[int(order=="last")]]


def scan(base):
    fm,spans,checks=classified(inclusion.inv.catalog(base/"collection"))
    labels=inclusion.GROUPS
    origin={labels[k]["main"] for k in ORIGINS}
    known={labels[k]["main"] for k in MOTIVE|set(checks)}
    for panel,pin,fam,paras in stream(base):
        role=("source" if fam in origin else "seen" if fam in known else "other")
        vals=[(n,normalize(s).split()) for n,s in paras]
        for t in SPELLINGS:
            w,at=flatten(vals,t)
            hits=list(cues(w))
            if not hits:
                continue
            signs=marks(w)
            index=stamp(signs)
            for cue in hits:
                kind,order,a,b,gap=cue
                loc=[panel,pin,fam,t,role,kind,order,len(w),a+1,gap,1+(3*a)//len(w),*at(a),*at(b-1)]
                for n in WIDTHS:
                    yield dict(zip(FIELDS,loc+profile(w,signs,index,cue,n)))


def label_distribution(directions,nfirst):
    """Count assignments by wins. Ties count as zero for either order."""
    pool=Counter(directions)
    r,l,z=pool[1],pool[-1],pool[0]
    h=Counter()
    for i in range(max(0,nfirst-l-z),min(r,nfirst)+1):
        for j in range(max(0,nfirst-i-z),min(l,nfirst-i)+1):
            h[i+(l-j)]+=comb(r,i)*comb(l,j)*comb(z,nfirst-i-j)
    assert sum(h.values())==comb(len(directions),nfirst)
    return h


def test_distribution(rows):
    by=defaultdict(list)
    for r in rows:
        by[r["third"]].append(r)
    total=Counter({0:1})
    for values in by.values():
        part=label_distribution([r["direction"] for r in values],sum(r["order"]=="first" for r in values))
        combine=Counter()
        for i,p in total.items():
            for j,q in part.items():
                combine[i+j]+=p*q
        total=combine
    wins=sum(r["outcome"]==1 for r in rows)
    tail=sum(q for n,q in total.items() if n>=wins)
    return wins,tail,sum(total.values())


def place(r):
    return tuple(r[k] for k in ("panel","pin","form","order","p","raw","final_p","final_raw","length"))


def both(data):
    ps={place(r) for r in data if r["spelling"]=="fold"}
    qs={place(r) for r in data if r["spelling"]=="attach"}
    return ps&qs


def table(data):
    common=both(data)
    picked={}
    for r in sorted(data,key=lambda s:(s["pin"],s["position"],s["final_p"],s["final_raw"])):
        if r["length"]!=135 or r["form"]!="strict" or r["role"]=="source":
            continue
        if place(r) in common:
            picked.setdefault((r["panel"],r["spelling"],r["family"]),r)
    verdicts=[]
    for g in ("BB","BH"):
        for cohort in ("main","other","full","both"):
            for s in SPELLINGS:
                raw=[r for (panel,spell,f),r in picked.items() if g==panel and s==spell]
                rows=[r for r in raw if (r["role"]=="other" or cohort in ("main","full")) and
                      (r["before"]==r["after"]==135 or cohort in ("main","other"))]
                wins,num,den=test_distribution(rows)
                left0=sum(r["outcome"]<0 for r in rows)
                n=Counter(r["order"] for r in rows if r["outcome"])
                eligible=n["first"]+n["last"]>=12 and min(n["first"],n["last"])>=4
                verdicts.append(dict(author=g,group=cohort,spelling=s,families=len(rows),wins=wins,
                            losses=left0,ties=len(rows)-wins-left0,first=n["first"],last=n["last"],
                            tail=num,trials=den,raw=num/den,adequate=int(eligible)))
    out=[]
    for r in verdicts:
        if r["author"] in out:
            continue
        out.append(r["author"])
    for cohort in ("main","other","full","both"):
        pairs=[[r for r in verdicts if r["author"]==g and r["group"]==cohort] for g in out]
        p=[max(r["raw"] if r["adequate"] else 1. for r in rows) for rows in pairs]
        for rows,q in zip(pairs,holm(p)):
            for r in rows:
                r["adjusted"]=q
    return verdicts,list(picked.values())

def summarize(data):
    grouped=defaultdict(list)
    for r in data:
        k=tuple(r[t] for t in "panel role spelling form length order".split())
        grouped[k].append(r)
    for key,rows in sorted(grouped.items()):
        cases=Counter(r["outcome"] for r in rows)
        aligned=len({r["family"] for r in rows})
        yield [*key,len(rows),aligned,cases[1],cases[-1],cases[0],
               sum(r["before"]==r["after"]==key[4] for r in rows),
               *[sum(r[k] for r in rows) for k in ("nine_A","nine_AB","exact","reverse","before_relaxed","after_relaxed")]]


def save(path,records):
    if not records:
        raise ValueError("no rows")
    cols=list(records[0])
    assert all(set(cols)==set(r) for r in records)
    write(path,cols,([r[k] for k in cols] for r in records))


def run(source,dest):
    dest.mkdir(exist_ok=False)
    data=list(scan(source))
    save(dest/"sufficiency-positions.csv",data)
    v,r=table(data)
    save(dest/"sufficiency-decisions.csv",v)
    if r:
        save(dest/"sufficiency-families.csv",r)
    write(dest/"sufficiency-groups.csv",
          ("panel role spelling form length order occurrences families wins losses ties full "
           "nine_A nine_AB exact reverse before_relaxed after_relaxed").split(),summarize(data))


def test():
    assert list(cues(["فقل",S,G]))==[("conjunction","last",0,3,0),
        ("pair","last",1,3,0),("pair_plus","last",1,3,0)]
    assert set(t[0] for t in cues([SAY,G,"علي",S]))=={"loose"}
    assert not list(cues([SAY,G]+["ما"]*7+[S]))
    for shape,order in ((BEFORE,"last"),(AFTER,"first")):
        def trial(shape,order,gap):
            vocab={"A":"لله علم حق","B":"وكان الله عظيما",
                   "X":("قل الله حسبي" if order=="first" else "قل حسبي الله")+" يا"*gap}
            w=" ".join(vocab[c] for c in shape).split()
            c=next(t for t in cues(w) if t[0]=="strict")
            m=marks(w)
            i=profile(w,m,stamp(m),c,135)
            return dict(zip(PROFILE.split(),i))
        t=trial(shape,order,0)
        assert t["outcome"]==1 and t["nine_A"]==1 and t["exact"]==1 and not t["reverse"]
        opp=trial(shape,ORDERS[1-ORDERS.index(order)],0)
        assert opp["outcome"]==-1 and opp["reverse"]==1 and not opp["exact"]
        far=trial(shape,order,46)
        assert not far["exact"]
        if shape==AFTER:
            assert far["after_relaxed"]
    for size in range(6):
        for signs in product((-1,0,1),repeat=size):
            for n in range(size+1):
                q=Counter()
                for yes in combinations(range(size),n):
                    q[sum(u==(1 if i in yes else -1) for i,u in enumerate(signs))]+=1
                assert label_distribution(signs,n)==q
    assert test_distribution([])==(0,1,1)
    print("Direction, order, cues and exhaustive label test passed")


if __name__=="__main__":
    test()
    if len(sys.argv)==3:
        run(*map(Path,sys.argv[1:]))
    elif len(sys.argv)!=1:
        raise SystemExit("Use python3 -B sufficiency.py SOURCE NEW_OUTPUT")
