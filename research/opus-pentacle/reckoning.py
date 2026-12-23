"""See reckoning-method.md. A close applies only to the four registered rows."""
from collections import Counter, defaultdict
from pathlib import Path
from itertools import groupby
from bisect import bisect_right
import sys, csv

from double_nine import marks, flatten
from five_numbers import SPELLINGS, write, TAGS, digest
from ending import stream, normalize
from f20 import SKY, occurrences

STEMS="لاهوت جبروت ملكوت ياقوت ناسوت".split()
BOOK="BB00004"
WHO="panel pin family spelling tag"
RUN="scope p1 w1 raw1 p2 w2 raw2 n widths offsets paragraph_starts returns target"
POS="reading mode from_term through_term p1 w1 raw1 p2 w2 raw2 words"
BOARD="row p1 w1 raw1 pB wB rawB words after sky_offset will noun_at dha echo prefix_echo frame"
SWITCH="scope p1 w1 raw1 index left high low shorter right target"


def pairs(w):
    signs=sorted((i,k) for k,ls in marks(w).items() for i in ls)
    acc=[]
    for j,(a,k) in enumerate(signs):
        if k!="A" or j+1>=len(signs):
            continue
        b,code=signs[j+1]
        if code!="B" or b-a>45:
            continue
        if acc and (signs[j-1][0]!=acc[-1][1] or a-acc[-1][1]>45):
            yield acc
            acc=[]
        sky=occurrences(w[a:b],SKY)
        acc.append((a,b,1+sky[0] if len(sky)==1 else 0))
    if acc:
        yield acc


def consecutive(r):
    yield "all",r
    for good,group in groupby(r,key=lambda t:t[2]>0):
        if good:
            yield "sky",list(group)


def heights(g):
    lines=[]
    i=1
    for k,ls in groupby(g):
        n=len(list(ls))
        lines.append((i,n,k))
        i+=n
    for left,mid,right in zip(lines,lines[1:],lines[2:]):
        if left[2]==right[2]>mid[2]:
            match=int((left[2],mid[2],mid[1])==(12,10,5))
            yield [left[0],left[1],left[2],mid[2],mid[1],right[1],match]


def strip(w):
    return w[2:] if w.startswith("ال") else w


def form(v,b):
    size=len(v)
    if not size:
        return [""]*9
    sky=occurrences(v[:b],SKY)
    offset=1+sky[0] if len(sky)==1 else 0
    suffix=v[b+1:]
    echo=suffix[1] if len(suffix)>=2 else ""
    w=v[1]
    baseline=(size==12 and v[0]=="ولله" and w.endswith("ات")
              and v[2:6]==SKY and b==7 and v[6:9]==["وكان","الله","ذا"]
              and w==echo)
    return [size,size-b-1,offset,int(v[0]=="ولله"),int(w.endswith("ات")),
            int(suffix[:1]==["ذا"]),int(w==echo),int(strip(w)==strip(echo)),int(baseline)]


def forecast(ws,at):
    a=sorted(i for i in marks(ws)["A"] if 426<=at(i)[0]<=430)
    bs=marks(ws)["B"]
    for j,i in enumerate(a):
        k=bisect_right(bs,i)
        b=bs[k]
        if j+1<len(a):
            end=a[j+1]
        elif k+1<len(bs) and at(bs[k+1])[0]==430:
            end=bs[k+1]-1
            if ws[end-1]=="و":
                end-=1
        else:
            end=i
        yield [j+1,*at(i),*at(b),*form(ws[i:end],b-i)]


def world_terms(ws):
    vocab={}
    for j,stem in enumerate(STEMS):
        for c in ("","ف","و"):
            for y in ("","ال"):
                vocab[c+y+stem]=j
    return [(i,vocab[w],w) for i,w in enumerate(ws) if w in vocab]


def readings(found,at):
    for label,prefix in (("literal",""),("article","ال"),("both",None)):
        useful=[(i,j) for i,j,w in found if prefix is None or prefix+STEMS[j]==w]
        by=defaultdict(list)
        for i,j in useful:
            by[j].append(i)
        for mode,gap in (("next",1),("order",45)):
            for p,j in useful:
                # An earlier partial match may be too far from the next item.
                yield from grow(by,at,p,p,j,j+1,gap,label,mode)


def grow(by,at,start,p,j,k,gap,label,mode):
    if k>=len(STEMS):
        return
    q=by.get(k,[])
    a=bisect_right(q,p)
    b=bisect_right(q,p+gap)
    for v in q[a:b]:
        yield [label,mode,j+1,k+1,*at(start),*at(v),v-start+1]
        yield from grow(by,at,start,v,j,k+1,gap,label,mode)


def spaced(values,lag):
    return (sum(x==y and x!=0 for x,y in zip(values,values[lag:])),
            sum(x>0 and y>0 for x,y in zip(values,values[lag:])))


def encode(seq):
    return " ".join(map(str,seq))


def run(base,out):
    out.mkdir(exist_ok=False)
    keep=[]
    returns=[]
    worlds=[]
    area=[]
    near=[]
    lengths=Counter()
    count=Counter()
    single=Counter()
    family=defaultdict(set)
    trials=Counter()
    raw=out/"reckoning-runs-local.csv"
    with raw.open("w",encoding="utf8",newline="") as h:
        emit=csv.writer(h,lineterminator="\n")
        emit.writerow((WHO+" "+RUN).split())
        for panel,pin,fam,pp in stream(base):
            numbered=[(i,normalize(t).split()) for i,t in pp]
            for sp in SPELLINGS:
                meta=[panel,pin,fam,sp,TAGS.get(pin,"")]
                w,at=flatten(numbered,sp)
                if pin==BOOK:
                    area.extend([meta+v for v in forecast(w,at)])
                found=world_terms(w)
                for i,j,t in found:
                    for label in (["both"]+(["literal"] if t==STEMS[j] else [])+
                                  (["article"] if t=="ال"+STEMS[j] else [])):
                        single[panel,sp,label,j+1]+=1
                for row in readings(found,at):
                    worlds.append(meta+row)
                for block in pairs(w):
                    for scope,r in consecutive(block):
                        n=len(r)
                        k=(panel,sp,scope,n)
                        lengths[k]+=1
                        family[k].add(fam)
                        if n<2:
                            continue
                        g=[y[0]-x[0] for x,y in zip(r,r[1:])]
                        p=at(r[0][0])
                        q=at(r[-1][1])
                        jumps=[i+1 for i,(a,b,sk) in enumerate(r) if at(a)[1]==1]
                        offsets=[x[2] for x in r]
                        zz=list(heights(g))
                        v=meta+[scope,*p,*q,n,encode(g),encode(offsets),encode(jumps),len(zz),
                                sum(u[-1] for u in zz)]
                        emit.writerow(v)
                        if n>=5 or zz:
                            keep.append(v)
                        for pos in zz:
                            count[k]+=pos[-1]
                            returns.append(meta+[scope,*p,*pos])
                        if 23<=n<=27:
                            for lag in range(1,10):
                                close=[i for i in jumps if i>1 and (i-1)%lag==0]
                                near.append(meta+[scope,*p,n,lag,*spaced(g,lag),*spaced(offsets,lag),
                                                  len(close),(n-1)//lag,len(jumps)-int(1 in jumps)])
                        for (a,b,_),(e,_,_) in zip(r,r[1:]):
                            values=form(w[a:e],b-a)
                            for j,key in enumerate(("all","width12","ends4","echo","echo_and_4","frame")):
                                trials[panel,sp,scope,key]+=int([1,values[0]==12,values[1]==4,
                                                               values[6],values[6] and values[1]==4,
                                                               values[-1]][j])
    def put(name,head,data):
        items=sorted(data)
        assert all(len(row)==len(head.split()) for row in items),head
        write(out/("reckoning-"+name+".csv"),head.split(),items)
    put("inventory",WHO+" "+RUN,keep)
    put("returns",WHO+" "+SWITCH,returns)
    put("cadence",WHO+" "+BOARD,area)
    put("worlds",WHO+" "+POS,worlds)
    put("single","panel spelling form term count",[[*k,v] for k,v in single.items()])
    put("compare","panel spelling scope feature count",[[*k,v] for k,v in trials.items()])
    put("lengths","panel spelling scope size runs families target",
        [[*k,v,len(family[k]),count[k]] for k,v in lengths.items()])
    put("lags",WHO+" scope p1 w1 raw1 size lag equal_width both_width equal_sky both_sky "
        "edge_hits edge_possible breaks",near)
    put("hash","file sha256",[[raw.name,digest(raw)]])


def tests():
    u="ولله شعبات السموات والارض وما بينهما وكان الله ذا شعبات عز عزيزا".split()
    v=u[:8]+u[10:]
    q=u*2+v*5+u*3
    series=list(pairs(q))
    assert len(series)==1 and len(series[0])==10
    gate=[b[0]-a[0] for a,b in zip(series[0],series[0][1:])]
    assert list(heights(gate))==[[1,2,12,10,5,2,1]]
    assert list(heights([12,10,10,12]))==[[1,1,12,10,2,1,0]]
    assert list(heights([12,10,10]))==[]
    assert form(u,7)==[12,4,3,1,1,1,1,1,1]
    assert form(v,7)[-1]==0
    assert len(list(pairs(u+["الله"]+u)))==2
    assert form(u[:9]+["الشعبات"]+u[10:],7)[-3:]==[0,1,0]
    x=(u+["وكان","الله","سميعا","بصيرا"])
    assert next(forecast(x,lambda j:[430,j+1,j+1]))[-1]==1
    assert spaced([0,3,0,3],2)==(1,1)
    r=list(readings(world_terms(STEMS),lambda j:[1,j+1,j+1]))
    assert len(r)==40 and sum(1 for v in r if v[2:4]==[1,5])==4
    assert len(list(readings(world_terms(["و"+s for s in STEMS]),lambda j:[1,2,3])))==20
    print("Constructed controls OK.")


if __name__=="__main__":
    tests()
    if len(sys.argv)>1:
        assert len(sys.argv)==3
        run(*map(Path,sys.argv[1:]))
