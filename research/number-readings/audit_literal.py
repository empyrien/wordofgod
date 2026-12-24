"""Recompute the distances from the pinned archives without using the search cache."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import accumulate
from pathlib import Path
import csv, re, sys, unicodedata

from positions import HERE, load, save
from prepare import GROUPS, inv

ABC="ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
TABLE=dict(zip(ABC,[*range(1,10),*range(10,100,10),*range(100,1001,100)]))
TABLE.update(dict(zip("ءةپچژگؤئٴ",(1,5,2,3,7,20,6,10,1))))
FOLDS=str.maketrans("آأإٱیکىۀ","اااايكيه")
AUX=(5,6,4,10)
BIG=10308


@lru_cache(maxsize=4096)
def char(c):
    if c in "\u0640\u200c\u200d" or unicodedata.category(c)[0]=="M":
        return ""
    return c if c.isalpha() and "ARABIC" in unicodedata.name(c,"") else " "


def normalize(raw):
    s=unicodedata.normalize("NFKC",raw.decode("utf-8-sig")).translate(FOLDS)
    return "".join(map(char,s)).split()


@lru_cache(maxsize=1000000)
def total(w):
    try:return sum(TABLE[k] for k in w)
    except KeyError:return 0


def requested():
    for r in load(HERE/"aqdas-review/fifty-pairs.csv"):
        v=list(map(int,r["positions"].split()))
        assert v==sorted(set(v)) and len(v)==int(r["words"])
        yield r["id"]+r["arm"][0],tuple(x-y for x,y in zip(v,[0]+v))
    yield "example",AUX


def verify(root,dest):
    patterns=dict(requested())
    need=defaultdict(set)
    for pat in patterns.values():
        for j in range(1,len(pat)+1):
            need[pat[:j-1]].add(pat[j-1])
    allowed={k for k,t in GROUPS.items() if k.startswith(("BB","BH"))
             and t["main"]!=GROUPS["BH00001"]["main"]}
    remaining=allowed.copy()
    extent=Counter()
    freq=Counter()
    nexts=Counter()
    room=Counter()
    illustrations=[]
    locations={}
    lengths=Counter()
    library={t["source"]:int(t["eligible"])for t in load(HERE/"whole/books.csv")}
    # A zero/unknown is costlier than both budgets. It cannot be crossed.
    for archive in inv.SNAPSHOT["sha256"]:
        if not archive.startswith("original-"): continue
        for name,b in inv.contents(root,archive):
            k=name.removesuffix(".txt")
            if k not in allowed:continue
            remaining.remove(k)
            words=normalize(b)
            numbers=[total(w) for w in words]
            n=len(words)
            extent[k[:2],"words"]+=n
            extent[k[:2],"records"]+=1
            extent[k[:2],"unavailable"]+=numbers.count(0)
            S=[0,*accumulate(q or BIG for q in numbers)]
            valid=0
            for i,v in enumerate(numbers):
                for limit in (52,10307):
                    span=bisect_right(S,S[i]+limit,lo=i+1)-i-1
                    room[k[:2],limit,span]+=1
                    if limit==10307:
                        valid+=int(span>=38)
                    elif span>=5:
                        lengths[k,i+1]=span
                if v not in need[()]:continue
                p=(v,)
                j=i+1
                while True:
                    freq[p]+=1
                    if p not in locations or (k,i+1)<locations[p]:
                        locations[p]=(k,i+1)
                    if p==(5,6):
                        q=["end" if u>=n else numbers[u] for u in (j,j+1)]
                        nexts[q[0]]+=1
                        illustrations.append(dict(source=k,family=GROUPS[k]["main"],
                           word=i+1,third=q[0],fourth=q[1]))
                    if j==n or numbers[j] not in need.get(p,()):break
                    p+=numbers[j],
                    j+=1
            assert valid==library.get(k,0),(k,valid,library.get(k))
    assert not remaining
    stretches={(r["source"],int(r["word"])):int(r["length"]) for r in load(HERE/"capacity/five-or-more.csv")}
    assert lengths==stretches
    for t in load(HERE/"capacity/sources.csv"):
        for key in ("positions","unavailable","records"):
            assert int(t[key])==extent[t["author"],key if key!="positions"else"words"]
    r={(t["author"],int(t["room"]),int(t["length"])):int(t["starts"])for t in load(HERE/"capacity/room.csv")}
    assert dict(room)==r
    prev={t["label"]:t for t in load(HERE/"reverse-results/ties.csv")if t["method"]=="sum"}
    summary=[]
    for key,a in patterns.items():
        for t in range(1,len(a)+1):
            p=a[:t]
            k,off=locations.get(p,("",""))
            summary.append(dict(label=key,through=t,last=p[-1],starts=freq[p],first_source=k,word=off))
        if key=="example":continue
        best=max((t for t in range(1,len(a)+1)if freq[a[:t]]),default=0)
        assert best==int(prev[key]["best"])
        assert freq[a[:best]]==int(prev[key]["tied_starts"])
        assert freq[a]==0
    dest.mkdir()
    save(dest/"steps.csv",summary)
    save(dest/"example.csv",sorted(illustrations,key=lambda t:(t["source"],t["word"])),
        ["source","family","word","third","fourth"])
    print("Verified",len(allowed),"records",sum(r.values())//2,"instructions",
        len(stretches),"longest starts",len(prev),"patterns")
    print("Example:",[freq[AUX[:t]]for t in range(1,5)],nexts.most_common(10))


if __name__=="__main__":
    assert len(ABC)==28 and total("الله")==66 and total("باب")==5 and total("بهاء")==9
    assert total("كلشيء")==361 and total("جبل")==35
    verify(*map(Path,sys.argv[1:]))
