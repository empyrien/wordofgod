"""Measure gaps by abjad mass rather than numbers of words. See mass-plan.md."""
from collections import Counter,defaultdict
from pathlib import Path
from itertools import accumulate
from bisect import bisect_left
from random import Random
from tempfile import TemporaryDirectory
import csv,sys,subprocess
from reverse import (rawbook, load, save, HERE, PAIRFILE, picks,string, h,
                     complete,listnums)
from reverse_next import aq_text,join_counts
from prepare import inv,val

WAYS=("exact","crossing","fresh")
SPELLINGS=("inventory","reference2")


def scales(root):
    text=aq_text(root)[3]
    assert text[1]=="ملاء"
    a=tuple(val(inv.normalize(w)) for w in text)
    b=(a[0],val(inv.normalize("ملأ")),*a[2:])
    assert len(a)==len(b)==52 and a[1]==b[1]+1 and min(a+b)>0
    return [a,b]


def walk(v,i,weights,mode):
    """Python reference. A first word ends at exactly its assigned cost."""
    ends=list(accumulate(weights))
    assert all(x>0 for x in weights)
    reading=[]
    old=0
    while i<len(v):
        step=v[i]
        i+=1
        if step<=0:
            return tuple(reading),i,"unvalued"
        x=old+step
        if x>ends[-1]:
            return tuple(reading),i,"past"
        j=bisect_left(ends,x)
        if mode=="exact" and x!=ends[j]:
            return tuple(reading),i,"partial"
        reading.append(j+1)
        old=ends[j] if mode=="fresh"else x
        if old==ends[-1]:
            return tuple(reading),i,"end"
    return tuple(reading),i,"exhausted"


def prepare(root,out,toy=False):
    d=scales(root)
    rows=picks(load(PAIRFILE))
    out.mkdir()
    with (out/"paragraph.tsv").open("w") as f:
        for s,words in zip(SPELLINGS,d):print(s,*words,file=f)
        for name,p in rows:print(name,len(p),*p,file=f)
    if toy:
        rng=Random(5112)
        books={}
        k=0
        for weights in d:
            c=[0,*accumulate(weights)]
            for name,p in rows:
                k+=1
                # A deliberately supplied numerical stream, not words or data.
                v=[c[y]-c[x]for x,y in zip((0,*p),p)]+[c[-1]+1]
                books[f"Z{k:05}"]=v
        for k in range(40):
            books[f"R{k:05}"]=rng.choices([0,1,9,12,63,71,72,77,405,557,1091,1622,291],k=70)
        with (out/"synthetic.tsv").open("w")as f:
            for pin,v in sorted(books.items()):print(pin,len(v),*v,file=f)
        return books
    print("paragraph mass",*[sum(t) for t in d])


def verify(root,executable):
    with TemporaryDirectory()as tmp:
        d=Path(tmp)/"v"
        books=prepare(root,d,True)
        subprocess.run([executable,root,d,"1","toy"],check=True)
        rows=dict(picks(load(PAIRFILE)))
        by_p={p:k for k,p in rows.items()}
        assert len(by_p)==100
        tests={}
        seen=Counter()
        for sid,weights in enumerate(scales(root)):
            for m in WAYS:
                for pin,v in books.items():
                    for j in range(len(v)):
                        p,i,status=walk(v,j,weights,m)
                        for t in range(1,len(p)+1):
                            if p[:t]in by_p:
                                seen[SPELLINGS[sid],m,by_p[p[:t]]]+=1
                        if p in by_p and complete(status):
                            tests[SPELLINGS[sid],m,by_p[p],pin,j+1]=i-j
        native=load(d/"mass-hits.csv")
        reported={(r["spelling"],r["method"],r["label"],r["source"],int(r["start"])):int(r["consumed"])for r in native}
        assert len(native)==len(tests) and reported==tests
        for row in load(d/"mass-counts.csv"):
            assert int(row["prefixes"])==seen[row["spelling"],row["method"],row["label"]]
            assert int(row["natural"])>=1
        print("Exhaustive synthetic verification",len(tests),"actual stops",sum(seen.values()),"prefixes")


def follow(root,where):
    z=load(where/"mass-hits.csv")
    patterns=dict(picks(load(PAIRFILE)))
    weights=scales(root)
    target=aq_text(root)
    known={}
    raw=defaultdict(list)
    for r in z:raw[r["source"]].append(r)
    for k,f,ends,w,v in rawbook(root):
        if k not in raw:continue
        known[k]=(f,v)
        for r in raw[k]:
            i=int(r["start"])-1
            mask,j,status=walk(v,i,weights[SPELLINGS.index(r["spelling"])],r["method"])
            assert complete(status) and mask==patterns[r["label"]] and j-i==int(r["consumed"])
    for m in WAYS:
        for arm in "ec":
            pool=[r for r in z if r["method"]==m and r["spelling"]==SPELLINGS[0] and r["label"][-1]==arm]
            order=sorted(pool,key=lambda r:(-len(patterns[r["label"]]),h("aq3-mass-v1/{label}/{source}/{start}".format(**r))))
            masks=set();sources=set()
            for r in order:
                fam,v=known[r["source"]]
                if r["label"] in masks or fam in sources:continue
                masks.add(r["label"]);sources.add(fam)
                r["rank"]=len(sources)
                if len(sources)==8:break
    fields="method label source start consumed rank section valid reason selected new_joins longest_copy positions".split()
    out=[]
    for r in z:
        if r["spelling"]!=SPELLINGS[0]:continue
        f,v=known[r["source"]]
        cursor=int(r["start"])-1+int(r["consumed"])
        good=True
        for section in (4,5):
            mass=tuple(val(inv.normalize(w))for w in target[section])
            if good and cursor<len(v):
                p,cursor,status=walk(v,cursor,mass,r["method"])
            else:p,status=(),"prior_stop"
            good=complete(status)
            n,longest=join_counts(p)
            out.append({k:r.get(k,"")for k in fields[:6]} |dict(section=section,valid=int(good),
                       reason=status,selected=len(p),new_joins=n,longest_copy=longest,positions=string(p)))
    save(where/"mass-next.csv",out,fields)
    print("Hits, checked continuations",len(z),len(out))


if __name__=="__main__":
    action=sys.argv[1]
    {"prepare":prepare,"verify":verify,"follow":follow}[action](*map(Path,sys.argv[2:]))
