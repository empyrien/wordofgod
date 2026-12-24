"""One closing word or an ordered list? See closing-predictions.md.
python3 -B closing_names.py COLLECTION NEW_DIRECTORY
"""
from collections import defaultdict,Counter
from itertools import combinations
from bisect import bisect_left
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from math import factorial
import sys
from returns import FIRST
from evaluate_forms import read,changed,put
from next_forms import inclusion,normalize

REFERENCE=Path("../two-names/names.csv")
COLUMNS="opening noun closing_1 closing_2 closing_3".split()
DIGEST="216a50d18593dc81fc6e56a1bec45a9ecdd973a4e8a2d4fafa36c3360221d502"


def form(word):
    return "ال"+(word[:-1]+"ئ" if word.endswith("ء")else word)+"ين" if word else ""


def bare(word):
    return word[2:]if word.startswith("ال")else word


def serial(nums):
    return " ".join(map(str,nums))


def labels(mode):
    for k in read("invocation-checks/agreement.csv"):
        if k["series"]!="names"or k["mode"]!="first":continue
        w=k["catalogue"].split() if mode=="PI"else [k["head"],k["particle"],k["last"]]
        assert all(w)
        yield dict(source=mode,item=int(k["item"]),head=w[0],stem=bare(w[0]),particle=w[1],last=w[2])


@lru_cache(None)
def inversions(n):
    a=[1]
    for k in range(2,n+1):
        b=[0]*(len(a)+k-1)
        for i,p in enumerate(a):
            for j in range(k):
                b[i+j]+=p
        a=b
    assert sum(a)==factorial(n) and a==a[::-1]
    return tuple(a)


def lis(seq):
    a=[]
    for q in seq:
        j=bisect_left(a,q)
        if j==len(a):a.append(q)
        else:a[j]=q
    return len(a)


def order(terms):
    n=len(terms)
    good=sum(a<b for a,b in combinations(terms,2))
    total=n*(n-1)//2
    rank=total-good
    a=inversions(n)
    num=sum(a[:rank+1])
    den=factorial(n)
    run=best=1 if n else 0
    for x,y in zip(terms,terms[1:]):
        run=run+1 if x<y else 1
        best=max(best,run)
    return dict(n=n,good=good,pairs=total,reverse=rank,lis=lis(terms),reverse_lis=lis(terms[::-1]),
                increasing=best,consecutive=sum(y==x+1 for x,y in zip(terms,terms[1:])),
                tail=num,permutations=den,p=round(num/den,10),qualifies=int(n>=10 and 100*num<den))


def collation(rows,d):
    entry={int(k["row"]):k for k in rows}
    assert list(entry)==list(range(1,362))
    open_by=defaultdict(list)
    close_by={c:defaultdict(list)for c in COLUMNS}
    for i,k in entry.items():
        open_by[k["opening"]].append(i)
        for c in COLUMNS:close_by[c][form(k[c])].append(i)
    lookup=[];overall=[];movements=[];units=[]
    for label in ("PI","page"):
        src=list(labels(label))
        assert len(src)==46
        for c in COLUMNS:
            data=[];pairs=[]
            seen=set()
            for k in src:
                op="ا"+k["stem"]
                candidates=open_by[op]
                proposed={form(entry[q][c])for q in candidates}
                target=next(iter(proposed)) if len(proposed)==1 else ""
                tr=close_by[c][k["last"]]
                h=changed(k["head"])
                r=dict(**k,column=c,search=op,rows=serial(candidates),forecast=target,hit=int(target==k["last"]),
                       plain=h,plain_hit=int(h==k["last"]),particle_hit=int(k["particle"]=="ذي"),inverse=serial(tr),
                       unique=int(len(candidates)==1),fresh=int(bool(candidates)and min(candidates)>10),same=int(bool(target)))
                data.append(r)
                if len(tr)==1 and k["last"]not in seen:
                    pairs.append((k,tr[0]))
                    seen.add(k["last"])
            lookup+=data
            for group,use in [("all",data),("unique",[t for t in data if t["unique"]]),
                              ("later",[t for t in data if t["unique"]and t["fresh"]]),
                              ("consensus",[t for t in data if t["same"]])]:
                n=len(use)
                hits=sum(t["hit"]for t in use)
                overall.append(dict(source=label,column=c,group=group,n=n,hits=hits,particle=sum(t["particle_hit"]for t in use),
                                    simple=sum(t["plain_hit"]for t in use),
                                    gain=sum(t["hit"]>t["plain_hit"]for t in use),loss=sum(t["hit"]<t["plain_hit"]for t in use),
                                    threshold=int(n>=10 and 5*hits>=4*n)))
            for group,test in [("all",pairs),("early",[(q,j)for q,j in pairs if j<=10]),
                               ("later",[(q,j)for q,j in pairs if j>10]),
                               ("restricted",[(q,j)for q,j in pairs if j>10 and q["stem"]not in FIRST])]:
                indices=[j for q,j in test]
                movements.append(dict(source=label,column=c,group=group,**order(indices),
                                      positions=serial(q["item"]for q,j in test),book=serial(indices)))
                for kind in ("unit","gate"):
                    for g in range(1,20):
                        gg=[j for j in indices if int(entry[j][kind])==g]
                        if len(gg)>=2:
                            units.append(dict(source=label,column=c,scope=group,kind=kind,number=g,
                                              positions=serial(gg),**order(gg)))
    for name,v in (("lookup",lookup),("forecast",overall),("order",movements),("subgroups",units)):put(d,name,v)


def nearby(collection,d):
    win=next(dict(q) for tag,_,q in inclusion.readings(collection)if tag=="BB00116")
    detail=[];out=[]
    for s in ("PI","page"):
        raw=list(labels(s))
        for kind in ("exact","bare","stems"):
            lookup=defaultdict(set)
            for r in raw:
                head,last=r["head"],r["last"]
                if kind=="exact":keys={head,last}
                else:keys={bare(head),bare(last)}
                if kind=="stems"and last.endswith("ين"):
                    core=bare(last[:-2])
                    keys.update([core,core+"ا"])
                for w in keys:
                    if w:lookup[w].add(r["item"])
            ranks=[]
            for j in (4,5):
                for pos,w in enumerate(normalize(win[j]).split(),1):
                    matches=lookup[w if kind=="exact"else bare(w)]
                    if not matches:continue
                    detail.append(dict(source=s,kind=kind,paragraph=j,index=pos,word=w,matches=serial(sorted(matches))))
                    ranks.append(matches)
            for direction in (1,-1):
                for start in range(1,47):
                    # Descending alternatives prevent one observed word being used twice.
                    ordered=[j for roll in ranks for j in sorted(((i-start)*direction%46 for i in roll),reverse=True)]
                    common=set().union(*ranks)
                    out.append(dict(source=s,kind=kind,start=start,direction=direction,occurrences=len(ranks),distinct=len(common),
                                    outside=sum(raw[t-1]["stem"]not in FIRST for t in common),longest=lis(ordered)))
    if detail:put(d,"tokens",detail)
    put(d,"nearby",out)


def main(collection,d):
    d.mkdir()
    assert sha256(REFERENCE.read_bytes()).hexdigest()==DIGEST
    collation(read(REFERENCE),d)
    nearby(collection,d)


if __name__=="__main__":main(*map(Path,sys.argv[1:]))
