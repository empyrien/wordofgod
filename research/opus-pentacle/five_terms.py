"""Clause comparisons proposed in reckoning-follow.md. Run in this directory."""
from collections import Counter, defaultdict
from pathlib import Path
from bisect import bisect_left, bisect_right
from itertools import groupby
import csv,sys

from reckoning import pairs, consecutive, world_terms, STEMS, BOOK, SKY, encode, readings
from ending import normalize, attach, stream
from double_nine import marks,flatten
from five_numbers import write,SPELLINGS

ENDINGS=["سميعا بصيرا","لطيفا خبيرا","عليما قديرا","عزيزا حكيما","قويا منيعا"]
MODEL=[["ولله",t]+SKY+["وكان","الله"]+y.split() for t,y in zip(STEMS,ENDINGS)]
STEPS=tuple(range(5))
DOUBLE=("كلشي","كلشئ","كلشيء","كلشىء")
SEPARATE=("شئ","شيء","شي","شىء")
COLS="panel pin family spelling"


def fold(x):
    return normalize(x).split()


def compare(w,indices):
    rows=[]
    for j,k in enumerate(indices):
        a=k-1
        q=w[max(a,0):a+10] if a>=0 else []
        v=MODEL[j]
        bits=[int(s==t) for s,t in zip(q,v)]+[0]*(10-len(q))
        rows.append([j+1,sum(bits),int(all(bits[:8])),int(all(bits[8:])),int(all(bits)),
                     "".join(map(str,bits))])
    return rows


def sets(found):
    """Every window with five distinct terms in one unbroken cluster."""
    for i in range(len(found)-4):
        win=found[i:i+5]
        order=tuple(y[1] for y in win)
        if len(set(order))!=5:
            continue
        p=[v[0] for v in win]
        gaps=[y-x for x,y in zip(p,p[1:])]
        if max(gaps)>45:
            continue
        left=bool(i and p[0]-found[i-1][0]<=45)
        right=bool(i+5<len(found) and found[i+5][0]-p[-1]<=45)
        bare=sum(t==STEMS[j] for _,j,t in win)
        yield order,p,gaps,int(left or right),bare


def getpaths(found):
    """Keep every path, including cases skipping another candidate term."""
    by=defaultdict(list)
    for i,j,u in found:
        by[j].append(i)
    def deeper(prefix):
        if len(prefix)==5:
            yield prefix
            return
        q=by[len(prefix)]
        j=bisect_right(q,prefix[-1])
        k=bisect_right(q,prefix[-1]+45)
        for p in q[j:k]:
            yield from deeper(prefix+[p])
    for p in by[0]:
        yield from deeper([p])


def variants(w):
    joined=split=0
    for i,v in enumerate(w):
        joined+=int(v in DOUBLE)
        split+=int(v=="كل" and i+1<len(w) and w[i+1] in SEPARATE)
    return [len(w),joined,split,len(w)+joined,len(w)-split]


def closes(w,s,ends):
    m=marks(w)
    all_marks=sorted((i,k) for k,v in m.items() for i in v)
    for block in pairs(w):
        for scope,r in consecutive(block):
            if scope!="sky" or len(r)<3:
                continue
            a,b,_=r[-1]
            end=ends[bisect_right(ends,b)]
            rest=all_marks[bisect_right(all_marks,(b,"B")):]
            follow=rest[0] if rest else None
            direct=bool(follow and follow[1]=="B" and follow[0]-b<=45)
            q=ends[bisect_right(ends,follow[0])] if direct else None
            good=int(all(a>b and k=="B" for a,k in rest if a<end) and end-b>=3)
            extra=int(direct and q-follow[0]>=3 and not any(j<q for j,_ in rest[1:]))
            claim=" ".join(k for p,k in rest if p<end)
            for kind,last,allowed in [("paired",end,good),("added",q,extra)]:
                yield [len(r),r[0][0]+1,a+1,b+1,kind,claim,int(allowed),last if last else "",
                       *(variants(w[a:last]) if last else [""]*5)]


def run(base,out):
    out.mkdir(exist_ok=False)
    checks,profiles,neighbors,summary,rs=[],[],[],Counter(),[]
    for panel,pin,fam,pp in stream(base):
        src=[(j,fold(t)) for j,t in pp]
        for sp in SPELLINGS:
            meta=[panel,pin,fam,sp]
            w,at=flatten(src,sp)
            ends=[]
            for n,t in src:
                ends.append(len(t if sp=="fold" else attach(t))+(ends[-1] if ends else 0))
            assert ends[-1]==len(w) if ends else not w
            for v in closes(w,sp,ends):
                rs.append(meta+at(v[1]-1)+at(v[2]-1)+v)
            found=world_terms(w)
            for path in getpaths(found):
                gaps=[y-x for x,y in zip(path,path[1:])]
                records=compare(w,path)
                points=sum(r[1] for r in records)
                heads=sum(r[2] for r in records)
                tails=sum(r[3] for r in records)
                perfect=sum(r[4] for r in records)
                start=path[0]-1
                seq=sum(MODEL,[])
                exact=sum(int(i+start>=0 and w[i+start]==t) for i,t in enumerate(seq)
                          if i+start<len(w))
                profiles.append(meta+at(path[0])+at(path[-1])+[encode([j+1 for j in path]),
                    encode(gaps),points,heads,tails,perfect,exact])
                checks.extend([meta+[path[0]+1,path[-1]+1]+at(path[r[0]-1])+r for r in records])
            for order,p,gaps,longer,bare in sets(found):
                o="".join(str(j+1) for j in order)
                e=[i for _,i in sorted(zip(order,p))]
                c=compare(w,e)
                head=sum(r[2] for r in c)
                tail=sum(r[3] for r in c)
                ok=sum(r[4] for r in c)
                neighbors.append(meta+at(p[0])+at(p[-1])+[o,encode(gaps),p[-1]-p[0]+1,bare,
                                 longer,head,tail,ok,int(gaps==[10]*4)])
                summary[panel,sp,o,head,tail,ok,int(gaps==[10]*4)]+=1
    def put(name,h,v):
        fields=h.split()
        assert all(len(r)==len(fields) for r in v),name
        write(out/("five-terms-"+name+".csv"),fields,sorted(v))
    pos=COLS+" p1 w1 raw1 p2 w2 raw2 "
    put("terms",COLS+" start end p w raw term points frame ending row flags",checks)
    put("paths",pos+"positions gaps points frame ending rows consecutive",profiles)
    put("orders",pos+"order gaps span bare longer frame ending rows tens",neighbors)
    put("counts","panel spelling order frame ending rows tens count",[[*k,v] for k,v in summary.items()])
    put("closing",pos+"n first last_open last_close cut intervening eligible until words joined split apart together",rs)


def test():
    words=sum(MODEL,[])
    loc=world_terms(words)
    assert len(loc)==5
    assert next(sets(loc))==(STEPS,[1,11,21,31,41],[10]*4,0,5)
    paths=list(getpaths(loc))
    assert paths==[[1,11,21,31,41]]
    assert sum(v[1] for v in compare(words,paths[0]))==50
    assert sum(v[1] for v in compare(words,paths[0][::-1]))<50
    assert len(list(getpaths(world_terms([STEMS[0]]+words))))==2
    assert not list(getpaths(world_terms(words[::-1])))
    w=words+"وكان الله علي كلشئ قديرا".split()
    a,b=list(closes(w,"attach",[len(w)]))
    assert b[-5:]==a[-5:]==[15,1,0,16,15] and a[6] and b[6]
    w=words+"ولله رب".split()
    assert next(closes(w,"fold",[len(w)]))[6]==0
    assert variants(fold("كل شيء"))==[2,0,1,2,1]
    print("Synthetic cases OK.")


if __name__=="__main__":
    test()
    if len(sys.argv)>1:
        assert len(sys.argv)==3
        run(*map(Path,sys.argv[1:]))
