"""Search the exact numerical opening. Retain every source and continuation."""
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate, chain, permutations
from pathlib import Path
import json
import sys
from prepare import inv, ab, GROUPS
from library import volume, phrase, SLOTS
from paragraphs import readzip, savezip
from positions import HERE, h, load, save
from reverse import listnums, string

SEARCH = (30, 30, 5, 1, 30, 1)
P = tuple(accumulate(SEARCH))
assert P == SLOTS[:6]
FOCUS = "BH00031"
LIMITS = (318, 802, 5779)


def targets(root, src):
    with (root/"forms.tsv").open(encoding="utf8") as f:
        pi = [row.rstrip().split("\t")[2:] for row in f if row.startswith(FOCUS+"\t")][15:]
    data = list(volume(src))
    lib = [w for x, (s, j, w) in data if s == "AT512" and j >= 8]
    assert next(x for x, (s, j, w) in data if s=="AT512" and j==8) == "765819249"
    books = dict(lib=list(chain(*lib)), pi=list(chain(*pi)))
    assert [len(pi[0]), len(lib[0]), len(books["pi"]), len(books["lib"])] == [318,802,5778,5779]
    assert phrase(books["lib"], P)==phrase(books["pi"], P)
    return books


def record(text, ends, site):
    """Locations counted from one. 'start' indexes letters in the entire record."""
    raw = [inv.normalize(w) for w in text]
    stop = list(accumulate(map(len,raw)))
    para = [stop[e-1] if e else 0 for e in ends]
    s = "".join(raw)
    v = [ab.get(c,0) for c in s]
    flat = bytes(x if x in SEARCH else 0 for x in v)
    i = flat.find(bytes(SEARCH))
    while i >= 0:
        j = bisect_right(stop,i)
        li = i - (stop[j-1] if j else 0)
        k = bisect_right(ends,j)
        wi = j - (ends[k-1] if k else 0)
        jumps=[]; last=97
        for x in v[i+6:]:
            if x <= 0 or last+x > LIMITS[-1]:
                break
            jumps.append(x)
            last+=x
        off = i+6+len(jumps)
        par = lambda n: bisect_right(para,i+n-1)+1 if i+n<=len(v) else ""
        yield dict(source=site, family=GROUPS[site]["main"], start=i+1,
                   paragraph=k+1, word=wi+1, letter=li+1, end6=par(6), end12=par(12), end18=par(18),
                   anchor=s[i:i+6], from_allah=int(li==1 and raw[j]=="الله"),
                   separated=int(all(len(t)==1 for t in raw[j:j+6]) and j+6<=len(raw)),
                   next6=s[i+6:i+12], next12=s[i+6:i+18],
                   steps=string(jumps), positions=string(land(jumps)),
                   stop="end" if off==len(v) else "unvalued" if not v[off] else "past",
                   unused=v[off] if off<len(v) else "")
        i=flat.find(bytes(SEARCH),i+1)


def sources(root, want):
    # Restrict detailed extraction to records known to contain occurrences
    # and the excluded target. audit_after.py counts directly from the archives.
    with (root/"forms.tsv").open(encoding="utf8") as f:
        old=None; text=[]; ends=[]
        for row in f:
            pin=row.partition("\t")[0]
            if pin not in want: continue
            if pin!=old:
                if old: yield from record(text, ends, old)
                text=[];ends=[];old=pin
            pin,q,*w=row.rstrip("\n").split("\t")
            assert int(q)==len(ends)+1
            text.extend(w);ends.append(len(text))
        if old:yield from record(text, ends, old)


def land(dx):
    return tuple(i+P[-1] for i in accumulate(dx))


def competitor(dx):
    """Maximize changed positions, keeping every step of one in its slot."""
    assert len(dx)==6
    p=land(dx)
    def candidates():
        for choice in set(permutations(x for x in dx if x!=1)):
            it=iter(choice)
            yield land([next(it) if x!=1 else x for x in dx])
    z=min(candidates(), key=lambda t:(sum(x==y for x,y in zip(t,p)),h("other-97-v1/"+string(t))))
    assert z[-1]==p[-1]
    return z


def shuffled(p, seed):
    return tuple(sorted(p,key=lambda i:h(f"after-mix-v1/{seed}/{i}")))


def rows(hits, n):
    by=defaultdict(list)
    for j,g in enumerate(hits,1):
        dx=listnums(g["steps"])
        if g["source"]!=FOCUS and len(dx)>=n:by[dx[:n]].append(j)
    for i,(dx,ids) in enumerate(sorted(by.items()),1):
        p=land(dx)
        z=[hits[k-1] for k in ids]
        rival=competitor(dx[:6])+p[6:]
        mixed=shuffled(p[:6],string(dx[:6]))+p[6:]
        # For the extended panel, every version sees the identical next six.
        yield dict(id=i, cases=len(ids), bb=sum(t["source"].startswith("BB") for t in z),
                   families=len({t["family"]for t in z}),
                   same_para=sum(t["end"+str(n+6)]==t["paragraph"]for t in z),
                   name=sum(t["from_allah"]for t in z), source_ids=string(ids),
                   steps=string(dx), last=p[-1], actual=string(p),
                   rival=string(rival), mix=string(mixed),
                   previous=int(p[:6]==SLOTS[6:]))


def build(root,out):
    out.mkdir()
    manifest=json.loads((HERE/"prepared.json").read_text())
    assert sha256((root/"forms.tsv").read_bytes()).hexdigest()==manifest["sha256"]["forms.tsv"]
    old={(r["source"],int(r["start"])):r for r in readzip(HERE/"provenance/locations.csv.gz") if r["unit"]=="letter"}
    hits=list(sources(root,{k for k,i in old}|{FOCUS}))
    assert len(old)==3571
    assert set(old)=={(r["source"],r["start"]) for r in hits if r["source"]!=FOCUS}
    for i,t in enumerate(hits,1):
        t["id"]=i
        if t["source"]==FOCUS:continue
        a=old[t["source"],t["start"]]
        assert all(str(t[x])==a[x] for x in ["family","paragraph","word","letter","from_allah"])
        assert listnums(a["next_steps"])==listnums(t["steps"])[:6]
    savezip(out/"sites.csv.gz",hits)
    totals=[]
    for n in (6,12):
        group=list(rows(hits,n))
        savezip(out/f"paths{n+6}.csv.gz",group)
        for size in LIMITS:
            for panel in ["all","BB","BH"]:
                use=[x for x in group if x["last"]<=size and
                     (panel=="all" or (x["bb"] if panel=="BB" else x["cases"]-x["bb"]))]
                total=sum(a["cases"] if panel=="all" else
                          a["bb"] if panel=="BB" else a["cases"]-a["bb"] for a in use)
                totals.append(dict(n=n+6,size=size,source=panel,occurrences=total,paths=len(use),
                                   invariant=sum(a["actual"]==a["rival"]for a in use),
                                   unique_sources=sum(a["cases"]==1 for a in use),
                                   old_prefixes=sum(a["previous"]for a in use)))
    save(out/"counts.csv",totals)
    print("Reconciled",len(old),"hits and",len(hits)-len(old),"in the target")
    print([(x["n"],x["size"],x["occurrences"],x["paths"]) for x in totals if x["source"]=="all"])


if __name__=="__main__":build(*map(Path,sys.argv[1:]))
