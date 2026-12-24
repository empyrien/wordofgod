"""Small, independent reference. Uses no English text or inferred meanings."""
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path
import csv
from math import floor, ceil, log
from layout import orders, h

HERE=Path(__file__).resolve().parent
METHODS=("address","sum","sum19","paragraph","exact","class","choice","parallel")
SLOTS=("all","ar","fa","names")
VIEWS=((0,0,4),(0,1,2),(2,0,2),(1,1,1),(2,1,1),(2,2,1))


def load(f):
    with Path(f).open(encoding="utf8",newline="") as src:
        return list(csv.DictReader(src))


def save(f,rows,fields=None):
    rows=list(rows)
    with Path(f).open("w",encoding="utf8",newline="") as out:
        w=csv.DictWriter(out,fields or list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


class Book:
    def __init__(self,row,values):
        data=row.split()
        self.pin,self.fam,self.lang=data[:3]
        self.split=int(data[3])
        m=int(data[4])
        self.ends=tuple(map(int,data[5:5+m]))
        self.words=tuple(map(int,data[m+6:]))
        assert len(self.words)==int(data[5+m])
        self.v=tuple(values[w] for w in self.words)
        self.shelf=defaultdict(list)
        for i,b in enumerate(self.v):
            if b>0:
                self.shelf[small(b)].append(i)


def small(v):
    return 1+(v-1)%19 if v>0 else -1


def lex(root):
    codes={}
    values={}
    for line in (root/"codes.tsv").open():
        i,num,p,s=map(int,line.split())
        codes[i]=(i,p,s)
        values[i]=num
    return codes,values


def corpus(root,values,accept=lambda pin:True):
    with (root/"records.tsv").open() as f:
        for row in f:
            if accept(row.partition(" ")[0]):
                yield Book(row,values)


def names(root):
    return tuple(map(int,(root/"names.tsv").read_text().split()))


def stream(values,permutation,choice=False):
    if choice:
        elements=list(zip(values[::2],values[1::2]))
    else:
        elements=values
    for a in range(0,len(elements),12):
        block=elements[a:a+12]
        for i in permutation:
            if i<len(block):
                yield block[i]


def positions(method,numbers,d,upto=24,start=0,previous=-1):
    """Yield (0-based destination position, 1-based number of units consumed).
    start is the number of instruction units already consumed.
    previous is the last destination address before this segment.
    """
    pos=previous
    done=0
    for i,n in enumerate(numbers,start):
        v,u=n if method=="choice" else (n,1)
        if v<1 or u<1:
            return
        if method=="address":
            pos=v-1
        elif method=="sum":
            pos+=v
        elif method=="sum19":
            pos+=small(v)
        elif method=="paragraph":
            if i>=len(d.ends):
                return
            p=d.ends[i-1] if i>0 else 0
            size=d.ends[i]-p
            if size==0:
                return
            pos=p+(v-1)%size
        elif method in ("exact","class"):
            same=(lambda x:x) if method=="exact" else small
            pos+=1
            while pos<len(d.v) and same(d.v[pos])!=same(v):
                pos+=1
        elif method=="choice":
            options=d.shelf.get(small(v))
            if not options:
                return
            pos=options[(u-1)%len(options)]
        elif method=="parallel":
            if i>=len(d.v):
                return
            if small(d.v[i])!=small(v):
                continue
            pos=i
        else:
            raise ValueError(method)
        if pos>=len(d.v):
            return
        yield pos,i+1
        done+=1
        if done==upto:
            return


def eligible(path):
    if len(path)<24:
        return False
    a,b=path[:12],path[12:24]
    return (len(set(a))>=8 and len(set(b)-set(a))>=8 and
            all(sum(y!=x+1 for x,y in zip(half,half[1:]))>=8 for half in (a,b)))


def points(observed,expected12):
    v=100*log((12*observed+6)/(expected12+6))
    return max(-240,min(240,floor(v+0.5) if v>0 else ceil(v-0.5)))


def aggregate(joins):
    assert len(joins)>=3
    trimmed=sum(joins)-sum(sorted([0,0,*joins])[-2:])
    return trimmed+min(sum(joins[i:i+3]) for i in range(len(joins)-2))


def edges(ws):
    return zip(ws,ws[1:])


def train(root,codes,values,requested=None):
    """Compute just the requested edge weights by independent counts.
    This can be slow. Training entire models in Python is for the toy data only.
    """
    result={}
    for left,right,factor in VIEWS:
        need=None
        if requested is not None:
            need=defaultdict(set)
            for x,y in requested:
                need[codes[x][left]].add(codes[y][right])
        observed,expected=Counter(),Counter()
        for b in corpus(root,values,lambda p:p.startswith("AB")):
            if b.split==0:
                continue
            for a in range(0,len(b.words)-11,12):
                z=b.words[a:a+12]
                u=[codes[w][left]for w in z]
                v=[codes[w][right]for w in z]
                for i,x in enumerate(u):
                    if need is not None and x not in need:
                        continue
                    if i<11 and (need is None or v[i+1] in need[x]):
                        observed[x,v[i+1]]+=1
                    for j,y in enumerate(v):
                        if i!=j and (need is None or y in need[x]):
                            expected[x,y]+=1
        result[left,right]={k:points(observed[k],n)for k,n in expected.items()}

    def link(x,y):
        return sum(factor*result[a,b].get((codes[x][a],codes[y][b]),0)for a,b,factor in VIEWS)

    return link


def score(words,link):
    return aggregate([link(x,y) for x,y in edges(words)])


def check_openings(root,out,dst,verify_weights=True):
    candidates=load(out/"shortlist.csv")
    codes,values=lex(root)
    need={r[k] for r in candidates for k in ("source","destination") if r[k]}
    data={b.pin:b for b in corpus(root,values,need.__contains__)}
    N=names(root)
    orders_all=list(orders())
    requests=set()
    traces=[]
    tocheck=[]
    for c in candidates:
        if not c["source"]:
            assert not c["destination"] and not c["opening_score"]
            continue
        s=c["source"]
        d=data[c["destination"]]
        assert d.pin==d.fam and (s=="names" or s==data[s].fam)
        if c["slot"] in ("ar","fa"):
            assert c["slot"]==d.lang
        v=N if s=="names" else data[s].v
        order=orders_all[int(c["order"])]
        steps=stream(v,order,c["method"]=="choice")
        path,used=zip(*positions(c["method"],steps,d))
        assert eligible(path)
        if int(c["order"])<2:
            traces.append(dict(**c,positions=" ".join(str(j+1)for j in path),
                         consumed=" ".join(map(str,used))))
        opening=tuple(d.words[i]for i in path[:12])
        requests.update(edges(opening))
        tocheck.append((c,opening))
    if verify_weights:
        link=train(root,codes,values,requests)
        for c,t in tocheck:
            assert score(t,link)==int(c["opening_score"]),c
    save(dst/"choices.csv",traces)
    print("Replayed",len(tocheck),"eligible selections,",len(requests),"different ordered joins.",flush=True)


if __name__=="__main__":
    import sys
    check_openings(*map(Path,sys.argv[1:]))
