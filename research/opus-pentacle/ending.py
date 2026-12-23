"""Recheck the periods and the words in the closing runs. See ending-method.md."""
import csv
import json
import random
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import groupby
from math import comb
from functools import lru_cache
from pathlib import Path
import sys

from marks import HEADER, normalize, inclusion
from orders import other_texts
from fard import admin, devotional

H = tuple(HEADER.split())
R = H + ("قل", "كل", "به")
PIN = "BB00312"
PAIRS = (("العزيز","المحبوب"),("المهيمن","المحبوب"),("المهيمن","القيوم"))
SEQ = PAIRS * 3 + PAIRS[:2]
norm=lru_cache(maxsize=80000)(normalize)
CHANGES = ("و", "ف")


def stream(root):
    for pin, fam, paras in inclusion.readings(root/"collection"):
        yield pin[:2], pin, fam, paras
    for pin, fam, paras in admin(root/"collection"):
        yield "AB", pin, fam, paras
    for pin, rows in groupby(devotional(root/"prayers"), key=lambda t:t[0]):
        yield "prayers", pin, pin, [(n,s) for _,n,s in rows]
    for panel, pin, fam, paras in other_texts(root/"plates"):
        yield panel, pin, str(panel)+":"+fam, paras


def attach(words):
    pre = ""
    out = []
    for j,w in enumerate(words):
        if w in CHANGES and j+1 < len(words):
            pre += w
        else:
            out.append(pre + w)
            pre = ""
    return tuple(out)


def modes(paras):
    first = [n for n,s in paras]
    raw = [tuple(map(norm,s.split())) for n,s in paras]
    yield 'surface', list(zip(first,raw))
    del raw
    ordinary = [tuple(normalize(s).split()) for n,s in paras]
    yield 'fold', list(zip(first,ordinary))
    yield 'attach', [(n,attach(ws)) for n,ws in zip(first,ordinary)]


def code(data):
    table = {}
    return " ".join(str(table.setdefault(x,len(table)+1)) for x in data)


def span(a,i):
    """Length of initial stretch that repeats three distinct pairs."""
    if len(a)-i<3 or len(set(a[i:i+3])) != 3:
        return 0
    j=i+3
    while j<len(a) and a[j]==a[j-3]:
        j+=1
    return j-i


def longest(a):
    best=0
    tall=0
    for i in range(len(a)-5):
        if len(set(a[i:i+3]))<3 or a[i:i+3]!=a[i+3:i+6]:
            continue
        if i and a[i-1]==a[i+2]:
            continue
        n=span(a,i)
        best=max(best,n)
        tall+=n-5
    return best,tall


def unique(counts,n):
    if not n:
        yield []
    else:
        for v,c in counts.items():
            if c:
                counts[v]-=1
                for rest in unique(counts,n-1):
                    yield [v]+rest
                counts[v]+=1


def chance(seq,m,seed):
    if not m:
        return "none",1,1
    c=Counter(seq)
    n,total=0,1
    for freq in c.values():
        total*=comb(n+freq,freq)
        n+=freq
        if total>200000:
            break
    if n==len(seq) and n<=100 and total<=200000:
        k=sum(longest(z)[0]>=m for z in unique(c,n))
        return "exact", k, total
    rng=random.Random(int(sha256(seed.encode()).hexdigest(),16))
    a=list(seq)
    k=1
    for _ in range(9999):
        rng.shuffle(a)
        k+=longest(a)[0]>=m
    return "sample",k,10000


def guess(seq,i):
    x=seq[i:i+6]
    a,b,c=x[:3]
    assert len(set(x))==3 and x[:3]==x[3:]
    modal=Counter(zip(x,x[1:])).most_common(1)[0][0]
    actual=seq[i+6:i+8]
    return [len(actual),code(tuple(x)+tuple(actual))]+[
        int(tuple(actual)==p) for p in ((a,b),(c,c),(b,c),modal)]


def detect(rows):
    """Return every H, every broader start and the concatenation without breaks."""
    w=[]
    at=[]
    for n,v in rows:
        for j,a in enumerate(v,1):
            if a=="شهد":
                at.append((len(w),str(n)+"."+str(j)))
            w.append(a)
    broad=[(i,x) for i,x in at if w[i:i+2]==["شهد","الله"]]
    strict=[(i,x) for i,x in broad if tuple(w[i:i+7])==H]
    return strict,broad,w


def tag(v,other):
    if len(v)==9 and (other or tuple(v[:7])==H):
        return "P" if tuple(v[:7])==H else "O",tuple(v[:7])
    if len(v)==11 and tuple(v[:10])==R:
        return "R",R
    return "",()


def units(rows,strict,w):
    base=[(str(n)+".1",v) for n,v in rows]
    yield "para",base
    b=[i for i,loc in strict]+[len(w)]
    yield "next", [(loc,tuple(w[i:b[t+1]])) for t,(i,loc) in enumerate(strict)]


def spaced(w,at):
    loc=dict(at)
    for kind,step,head in (("P",9,H),("R",11,R)):
        ok={i for i in loc if i+step<=len(w) and tuple(w[i:i+len(head)])==head}
        for i in sorted(ok):
            if i-step in ok:
                continue
            j=i
            a=[]
            while j in ok:
                a.append(tuple(w[j+7:j+step]))
                j+=step
            yield kind,loc[i],loc[j-step],len(a),j==len(w) or j in loc,code(a)


def inspect(buf,entry,src):
    rows=[(i,x,v,*tag(v,src=="para")) for i,(x,v) in enumerate(buf)]
    offsets=[0]
    for i,x,v,k,s in rows:
        offsets.append(offsets[-1]+len(v))
    prev=None
    for (k,s),g in groupby(rows, key=lambda row:row[3:]):
        if not k:
            continue
        t=list(g)
        if k=="O" and len(t)<2:
            continue
        i,loc=t[0][:2]
        u,last=t[-1][:2]
        a=[v[7:] for j,x,v,_,_ in t]
        common=entry+[src,k,loc,last,len(a)]
        exact=tuple(a)==SEQ
        yield "runs",common+[len(set(a)),int(exact),code(a)]
        if k!="R" and len(a)>=6:
            best,qty=longest(a)
            seed=" ".join(map(str,common))
            how,hit,n=chance(a,best,seed)
            yield "cycles",common+[best,qty,how,hit,n]
            seen=False
            for j in range(len(a)-5):
                m=span(a,j)
                if m>=6:
                    yield "trials",common+[t[j][1],int(not seen),m]+guess(a,j)
                    seen=True
        if k!="O":
            if prev and k!=prev[0]:
                old,from_,until,end,size,seq,pattern=prev
                p,r=(size,len(a)) if old=="P" else (len(a),size)
                pair=seq if old=="P" else exact
                cyclic=pattern if old=="P" else span(a,0)==11 and len(a)==11
                gap=offsets[i]-offsets[end+1]
                gaprows=i-end-1
                place=prev[1] if old=="P" else loc
                design=(p==11 and r==18 and gaprows==3 and old=="R" and src=="para")
                yield "alternations",entry+[src,old+k,from_,until,loc,last,r,p,
                    gaprows,gap,int(pair),int(design),int(cyclic),place]
            prev=k,loc,last,u,len(a),exact,span(a,0)==11 and len(a)==11

META="panel pin family mode "
RUN=META+"unit type first last count "
FIELDS={
    "runs":RUN+"distinct specific signature",
    "cycles":RUN+"longest windows method ge total",
    "trials":RUN+"start primary length present signature period3 repeat period2 popular",
    "alternations":META+"unit order first last next_first next_last R P gap_rows gap_words specific sizes cycle P_first",
    "spaced":META+"type first last count closed signature",
    "positions":META+"position exact",
    "details":"paragraph raw fold attach isolated_waw isolated_fa strict broad kind suffix",
    "blocks":"first last raw fold attach isolated_waw isolated_fa",
}
SEGMENTS=[(1,18),(19,19),(20,39),(40,40),(41,58),(59,61),(62,72),(1,72)]


def details(ms):
    rows=[]
    assert [list(dict(p)) for k,p in ms]==[list(range(1,73))]*3
    for (n,a),(_,b),(_,c) in zip(*(p for k,p in ms)):
        k,s=tag(b,False)
        end=b[7:] if k in ("P","R") else ()
        # Include short endings only for the inspected work.
        rows.append([n,len(a),len(b),len(c),b.count("و"),b.count("ف"),
                     int(b[:7]==H),int(b[:2]==H[:2]),k," ".join(end)])
        yield "details",rows[-1]
    for i,j in SEGMENTS:
        yield "blocks",[i,j]+[sum(r[h] for r in rows[i-1:j]) for h in range(1,6)]


def main(root,out):
    counts=defaultdict(Counter)
    tables={k:[] for k in FIELDS}
    for panel,pin,fam,paras in stream(root):
        modes_=list(modes(paras))
        if pin==PIN:
            for key,row in details(modes_):
                tables[key].append(row)
        for mode,rows in modes_:
            entry=[panel,pin,fam,mode]
            exact,broad,w=detect(rows)
            c=counts[panel,mode]
            c["texts"]+=1
            c["words"]+=len(w)
            c["paragraphs"]+=len(rows)
            c["exact"]+=len(exact)
            c["broader"]+=len(broad)
            c["with_H"]+=bool(exact)
            places=dict(exact)
            for i,loc in broad:
                tables["positions"].append(entry+[loc,int(i in places)])
            for chain in spaced(w,exact):
                tables["spaced"].append(entry+list(chain))
            for src,buf in units(rows,exact,w):
                for key,row in inspect(buf,entry,src):
                    tables[key].append(row)
    assert len(tables["details"])==72
    out.mkdir(exist_ok=False,parents=True)
    for key,rows in tables.items():
        names=FIELDS[key].split()
        with (out/("ending-"+key+".csv")).open("w",encoding="utf8",newline="") as f:
            z=csv.writer(f,lineterminator="\n")
            z.writerow(names)
            for r in sorted(rows):
                assert len(r)==len(names),(key,len(r),len(names))
                z.writerow(r)
    report={k[0]+"-"+k[1]:dict(c) for k,c in counts.items()}
    (out/"ending-counts.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")


def tests():
    assert attach(("و","ف","م","ي","و"))==("وفم","ي","و")
    assert longest(SEQ)==(11,6)
    assert longest(SEQ[1:7])==(6,1)
    assert longest(SEQ+SEQ)==(11,12)
    assert chance(SEQ,11,"a")==("exact",2,11550)
    assert guess(SEQ,0)[2:]==[1,0,0,1]
    assert guess(SEQ[:7],0)[2:]==[0,0,0,0]
    assert longest("ababab")==longest("aab"*2)==(0,0)
    assert not longest("abcdeabc")[0]
    v=[R+(str(j),) for j in range(18)]+[("و",)*33]*3+[H+t for t in SEQ]
    rows=list(enumerate(v,1))
    a,b,w=detect(rows)
    assert len(a)==29 and a==b
    assert [row[3:5] for row in spaced(w,a) if row[3]>=2]==[(11,True),(18,False)]
    z={src:list(inspect(buf,[],src)) for src,buf in units(rows,a,w)}
    assert [r[-7:-1] for k,r in z["para"] if k=="alternations"]==[[11,3,99,1,1,1]]
    assert [(r[1],r[4]) for k,r in z["next"] if k=="runs"]==[("R",17),("P",11)]
    assert sum(r[6] for k,r in z["para"] if k=="trials")==1
    split=[(1,H[:3]),(2,H[3:]+PAIRS[0])]
    assert detect(split)[0]==[(0,"1.1")]
    v=[("شهد",)*7+t for t in SEQ]
    assert sum(k=="trials" for k,_ in inspect(list(enumerate(v)),[],"para"))==6


if __name__=="__main__":
    tests()
    if len(sys.argv)==3:
        main(*map(Path,sys.argv[1:]))
    elif len(sys.argv)!=1:
        raise SystemExit("usage: python3 -B ending.py [root out]")
