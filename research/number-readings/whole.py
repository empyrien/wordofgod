"""All contiguous 38-word instruction windows into the entire numbered Kitáb-i-Aqdas."""
from pathlib import Path
from collections import Counter
from positions import (HERE,h,corpus,lex,load,save,score,edges,train)
from itertools import accumulate
import sys

WIDTH=38
SOURCE_GROUP="BH00001"
ROOM=10307


def variants():
    yield "real",0,list(range(WIDTH))
    for tag,seed in (("singles","outside-38-v1"),("pairs","outside-pairs-v1")):
        for j in range(1,200):
            n=38 if tag=="singles"else 19
            a=sorted(range(n),key=lambda i:h(f"{seed}/{j}/{i}"))
            if n==19:a=[2*i+k for i in a for k in (0,1)]
            yield tag,j,a


def make(root,local):
    local.mkdir()
    vv=list(variants())
    assert len(set(tuple(p)for _,_,p in vv))==399
    with (local/"orders.tsv").open("w")as f:
        for tag,j,p in vv:print(tag,j,*p,file=f)
    _,values=lex(root)
    held=[]
    for b in corpus(root,values,lambda p:p.startswith("AB")):
        if b.split==0 and len(b.words)>=WIDTH:
            start=int(h("plain-control-38/"+b.pin),16)%(len(b.words)-WIDTH+1)
            held.append((b.pin,b.lang,start+1,b.words[start:start+WIDTH]))
    with (local/"controls.tsv").open("w")as f:
        for k,language,i,w in sorted(held,key=lambda t:h("insert-38/"+t[0])):
            print(k,language,i,*w,file=f)
    print("Trials",len(vv),"reserved paragraphs",len(held))


def direct(numbers,n=ROOM):
    path=[]
    for v in numbers:
        if v<=0:break
        p=(path[-1]if path else 0)+v
        if p>n:break
        path.append(p)
    return path


def records(root,cases):
    codes,values=lex(root)
    keep={r["source"]for r in cases}|{SOURCE_GROUP}
    d={b.pin:b for b in corpus(root,values,keep.__contains__)}
    a=d[SOURCE_GROUP]
    assert a.ends[0]==8 and len(a.ends)==191 and len(a.words)==ROOM+8
    return d,a.words[8:]


def inspect(root,where):
    """Before any readings or next words, reproduce every selected score."""
    a=load(where/"leaders.csv")
    lookup={(tag,str(i)):p for tag,i,p in variants()}
    codes,values=lex(root)
    books,aq=records(root,a)
    pairs=set()
    trace=[];allwords=[]
    for r in a:
        b=books[r["source"]]
        i=int(r["start"])-1
        assert b.fam==r["family"] and b.fam!=SOURCE_GROUP
        p=lookup[r["tag"],r["trial"]]
        v=[b.v[i+j]for j in p]
        hits=direct(v)
        assert len(hits)==38 and hits[-1]==int(r["last"])
        words=tuple(aq[j-1]for j in hits)
        pairs.update(edges(words))
        allwords.append((r,words,hits,v))
    link=train(root,codes,values,pairs)
    for r,ws,addr,vals in allwords:
        assert score(ws,link)==int(r["score"]),(r,score(ws,link))
        if r["tag"]=="real"or (r["tag"]=="singles" and r["trial"]=="1"):
            trace.append(dict(**r,first19=score(ws[:19],link),last19=score(ws[19:],link),
                          values=" ".join(map(str,vals)),positions=" ".join(map(str,addr))))
    assert len(trace)==16
    save(where/"fixed.csv",trace)
    print("Verified all",len(a),"leaders and",len(pairs),"different ordered joins")
    best=[r for r in a if int(r["rank"])==1]
    obs=int(best[0]["score"])
    print("Best reference ranks out of 200",[(tag,1+sum(int(r["score"])>=obs for r in best if r["tag"]==tag))for tag in ("singles","pairs")])


if __name__=="__main__":
    {"make":make,"inspect":inspect}[sys.argv[1]](*map(Path,sys.argv[2:]))
