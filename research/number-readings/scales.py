"""Use the two smaller ways of counting from BB00075 on the frozen directions."""
from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache
from random import Random
import sys
from reverse import (rawbook,wanted,apply,complete,picks,coord,load,save,starts,h,HERE,
                     string,N,PAIRFILE)
from reverse_next import aq_text
from capacity import runs
from audit_one import scan,TYPES
from prepare import ab

METHODS=("middle","small")


def root(x):
    return 1+(x-1)%9 if x>0 else 0


@lru_cache(maxsize=300000)
def middle(w):
    return sum(root(ab[c])for c in w) if all(c in ab for c in w)else 0


def generate(v,w):
    yield "small",[root(q)for q in v]
    yield "middle",[middle(t)for t in w]


def main(src,out):
    forms=dict(picks(load(PAIRFILE)))
    forms["example"]=(5,11,15,25)
    patt={lab:wanted(p,"sum")for lab,p in forms.items()}
    levels=Counter()
    trials=Counter()
    upto=Counter()
    found=[];diff=[];extension=[]
    groups=defaultdict(set)
    target=aq_text(src)
    for k,f,ends,w,v in rawbook(src):
        for m,nums in generate(v,w):
            s=bytes(min(q,255)for q in nums)
            assert all(bool(u)==bool(y)and root(u)==root(y)for u,y in zip(nums,v))
            levels[m,"maximum"]=max(levels[m,"maximum"],max(nums,default=0))
            levels[m,"ones"]=max(levels[m,"ones"],runs(nums))
            groups[m].update(nums)
            for label,p in patt.items():
                j=upto[m,label]
                while j<len(p)and p[:j+1]in s:j+=1
                upto[m,label]=j
                if label!="example":
                    for i,d,sites in scan(s,p):
                        a,b,_=coord(w,ends,i,False)
                        diff.append(dict(method=m,label=label,source=k,start=i+1,
                            paragraph=a,word=b,kind=TYPES[d],sites=string(z+1 for z in sites),
                            observed=string(nums[i:i+len(p)+d])))
                        trials[m,label,"one"]+=1
                if j==len(p):
                    for i in starts(s,p):
                        a,b,_=coord(w,ends,i,False)
                        base=dict(method=m,label=label,source=k,family=f,start=i+1,paragraph=a,word=b)
                        z,cursor,why=apply(nums,i,N,"sum")
                        assert z[:len(p)]==forms[label]
                        valid=z==forms[label]and complete(why)
                        trials[m,label,"prefixes"]+=1
                        if valid:trials[m,label,"natural"]+=1
                        found.append(dict(**base,selected=string(z),consumed=cursor-i,
                            reason=why,natural=int(valid)))
                        if not valid:continue
                        for sec in (4,5):
                            q=cursor
                            z,cursor,why=apply(nums,q,len(target[sec]),"sum")
                            order=list(z)
                            Random(int(h(f"smaller-v1/{m}/{k}/{i+1}/{label}/{sec}"),16)).shuffle(order)
                            extension.append(dict(**base,section=sec,first=q+1,
                                consumed=cursor-q,reason=why,positions=string(z),shuffled=string(order)))
                            if not complete(why)or cursor==len(nums):break
    summary=[]
    for m in METHODS:
        print(m,"max",levels[m,"maximum"],"longest ones",levels[m,"ones"])
        for lab,p in patt.items():
            summary.append(dict(method=m,label=lab,size=len(p),maximum=levels[m,"maximum"],
               ones_limit=levels[m,"ones"],range_ok=int(set(p)<=groups[m]),
               ones_possible=int(runs(p)<=levels[m,"ones"]),longest_prefix=upto[m,lab],
               prefixes=trials[m,lab,"prefixes"],natural=trials[m,lab,"natural"],one=trials[m,lab,"one"]))
        print("Example",summary[-1])
        for arm in ("e","c"):
            choice=[r for r in summary if r["method"]==m and r["label"]!="example"and r["label"][-1]==arm]
            print(arm,"within range/ones/both/prefix/natural/one",sum(r["range_ok"]for r in choice),
                  sum(r["ones_possible"]for r in choice),sum(r["range_ok"]*r["ones_possible"]for r in choice),
                  sum(r["prefixes"] for r in choice),sum(r["natural"]for r in choice),
                  sum(r["one"]for r in choice),"longest",max(r["longest_prefix"]for r in choice))
    out.mkdir()
    base="method label source family start paragraph word "
    save(out/"summary.csv",summary)
    save(out/"starts.csv",found,(base+"selected consumed reason natural").split())
    save(out/"continuations.csv",extension,(base+"section first consumed reason positions shuffled").split())
    save(out/"near.csv",diff,"method label source start paragraph word kind sites observed".split())


if __name__=="__main__":
    for word,big,mid,tiny in (("الله",66,12,3),("صمد",134,17,8),("احد",13,13,4)):
        assert sum(ab[c]for c in word)==big and middle(word)==mid and root(mid)==root(big)==tiny
    assert root(0)==0 and root(18)==9 and middle("اھ")==0
    main(*map(Path,sys.argv[1:]))
