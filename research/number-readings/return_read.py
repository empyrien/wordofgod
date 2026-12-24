"""Choose a fixed sample for reading, paired with two controls per route."""
from collections import Counter,defaultdict
from itertools import permutations
from pathlib import Path
import sys

from after import (readzip, save, savezip, h, inv, string, listnums, phrase, shuffled)
from first_cards import pack
from land_read import near, samples
from return_select import groups

LIMIT = dict(primary=20,secondary=6,free=10)
NAMES=("kestrel","heron","sparrow","falcon","egret","osprey")


def arrange(book,steps,n=5):
    """Reorder in equal-sum blocks without gaining adjacent pairs."""
    dx = steps[:n]
    tests=[]
    for j in range(n,len(steps),6):
        chunk=steps[j:j+6]
        p,_,s,_=book.read("letter",dx+chunk)
        assert s==j+len(chunk)
        desired=near(p[j-1],tuple(p[j:]))
        eligible=[]
        for perm in sorted(set(permutations(chunk))):
            t,_,stable,_=book.read("letter",dx+perm)
            if stable==s and near(t[j-1],tuple(t[j:]))==desired:
                assert t[-1]==p[-1]
                eligible.append((sum(x==y for x,y in zip(t[j:],p[j:])),perm))
        same,perm=min(eligible)
        if same==len(chunk):perm=chunk
        tests.append(len(eligible))
        dx+=perm
    t,_,s,_=book.read("letter",dx)
    assert s==len(steps)==len(dx)
    return dx,tuple(t),tests


def choose(lookup):
    bins=defaultdict(dict)
    for r in sorted(readzip(lookup/"sites.csv.gz"),key=lambda t:(t["source"],int(t["start"]))):
        code,kind=r["code"],r["kind"]
        p=listnums(r["positions"])
        rank=h("/".join([kind,*code.split("-"),string(p)]))
        bins[code,kind].setdefault(p,dict(original=r,count=0,rank=rank))["count"]+=1
    for code,kind in sorted(bins):
        a=sorted(bins[code,kind].values(),key=lambda u:u["rank"])
        for j,v in enumerate(a,1):
            yield v,int(j<=LIMIT[kind])


def make(raw,lookup,out,private):
    books={r["code"]:b for r,b in groups(raw)}
    paths=[];cards=[]
    for i,(x,take) in enumerate(choose(lookup),1):
        r=x["original"]
        c=r["code"]
        b=books[c];seed=r["seed"] or "0"
        kind=r["kind"]
        steps=listnums(r["steps"])
        p=listnums(r["positions"])
        assert p[0]==1 and p[-1]==1+b.v[0].index(b.v[0][0],1)
        entry=dict(path=i,code=c,seed=seed,method=kind,first=r["site"],
                   sites=x["count"],n=5,more=len(p)-5,positions=string(p),steps=string(steps),
                   rank=x["rank"],review=take,rival_steps="",rival="",mix="",
                   permutations="",difference="",same_words="")
        paths.append(entry)
        if not take:continue
        trial,t,efforts=arrange(b,steps)
        mix=p[:5]+shuffled(p[5:-1],"return-mix/"+str(i))+p[-1:]
        assert p[:5]==t[:5] and t[-1]==p[-1]
        entry.update(rival_steps=string(trial),rival=string(t),mix=string(mix),
                     permutations=string(efforts),difference=sum(a!=b for a,b in zip(p,t)),
                     same_words=int(inv.normalize(phrase(b.w[0],p))==inv.normalize(phrase(b.w[0],t))))
        for arm,positions in (("actual",p),("rival",t),("mix",mix)):
            cards.append(dict(code=c,path=i,seed=seed,n=5,method=kind,
                              more=len(p)-5,arm=arm,positions=string(positions)))
    sizes=Counter((r["code"],r["more"]) for r in cards if r["arm"]=="actual")
    for (c,m),qty in sorted(sizes.items()):
        cards.extend(samples(books[c],c,5,m,max(1,(qty+8)//9),"return"))
    k=min(len(NAMES),max(2,(2*len(cards)+134)//135))
    if k%2==1:k+=1
    pack(raw,cards,2,NAMES[:k],out,private,"know-return-v1",True,
         {c:b.w[0] for c,b in books.items()})
    savezip(out/"paths.csv.gz",paths)
    print("selected",Counter(r["method"] for r in paths if r["review"]))


if __name__=="__main__":
    make(*map(Path,sys.argv[1:]))
