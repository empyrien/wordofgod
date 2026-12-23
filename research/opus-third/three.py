"""Three sources, same seven, one real continuation per beginning.
See absent-plan.md. Selection knows no scores. Printed words and locations stay.
python3 -B three.py
python3 -B three.py make COLLECTION QURAN_JSON trial NEW_DIRECTORY
python3 -B three.py check COLLECTION DIRECTORY NEW.json
"""
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import combinations,permutations,product
from pathlib import Path
from zlib import crc32
import sys

import both_sides as b
import study
from prior_verse import blocked,Reference,inclusion
from case_sources import inventory
from check_context import direct
from double import LABELS,show
from two_sources import letters,independent
from order_check import load,put,digest,encoded

PROBE=set(study.normalize("است نيست كه را اين آن از در بود باشد شده شود نمود فرمود ميشود هستند").split())
LETTERS="ABC"
RIGHT="XYZ"
ARMS=tuple(a+x for a,x in product(LETTERS,RIGHT))


def rank(mid):
    return digest(("three-open-1/"+" ".join(mid)).encode("utf8"))


def previous(trial):
    exclude,seen=blocked(trial)
    for pin in ("BH00176","BH00775","BH00002","BH02632"):
        exclude.add(inclusion.GROUPS[pin]["main"])
    for row in load(trial/"double1"/"cases.json").values():
        exclude.update(s["family"] for s in row["sources"])
        for route in LABELS:
            seen.update(b.windows(show(row["pieces"],route),7))
    return exclude,seen


def triples(t,counts):
    assert t.seq.itemsize==4
    data=t.seq.tobytes()
    runs=[]
    offset=0
    for i,n in enumerate(t.seq):
        if not n:
            if i-offset>=7:
                runs.append((offset,i-6))
            offset=i+1
    counts["positions"]=sum(end-start for start,end in runs)
    # A hash only chooses a memory partition. Test all 28 bytes every time.
    for j in range(6):
        queue={}
        for a,e in runs:
            for start in range(a,e):
                key=data[4*start:4*start+28]
                if crc32(key)%6!=j:
                    continue
                row=queue.get(key)
                if row is None:
                    queue[key]=start
                elif isinstance(row,int):
                    queue[key]=(row,start)
                elif len(row)==2:
                    queue[key]=row+(start,)
                elif row:
                    queue[key]=()
        counts["different sevens"]+=len(queue)
        for v in queue.values():
            if isinstance(v,tuple) and len(v)==3:
                counts["exactly three"]+=1
                yield v


def parts(t,at):
    mid=t.text(at[0],7)
    assert all(t.text(a,7)==mid for a in at)
    return [t.text(a-32,32) for a in at],mid,[t.text(a+7,32) for a in at]


def shape(left,m,right):
    return [x+m for x in left]+[m+y for y in right]


def allseven(left,m,right):
    return {g for x in shape(left,m,right) for g in b.windows(x,7)}


def similar(x,y):
    a,b=letters(x),letters(y)
    assert a and b
    return 20*independent(a,b)>=7*(len(a)+len(b))


def screening(left,m,right,seen,matches_five):
    """Test three left and three right leaves, independent of their pairing."""
    if len({x[-1] for x in left})<3 or len({x[0] for x in right})<3:
        return "neighbors"
    slices=shape(left,m,right)
    pivot=tuple(m)
    used=set()
    for row in slices:
        ws=list(b.windows(row,7))
        if ws.count(pivot)!=1:
            return "middle count"
        bag=set(ws)
        if seen & bag:
            return "previous seven"
        bag.remove(pivot)
        if bag & used:
            return "additional seven"
        used.update(bag)
    flags={any(study.normalize(s) in PROBE for s in x) for x in left+right}
    if len(flags)!=1:
        return "language proxy"
    for triples in (left,right):
        if any(similar(a,b) for a,b in combinations(triples,2)):
            return "similar letters"
    for i,row in enumerate(slices):
        # In a left half, five may start at 0..31. In a right half, at 3..34.
        start=0 if i<3 else 3
        if any(matches_five(tuple(row[k:k+5])) for k in range(start,start+32)):
            return "verse"
    return ""


def local(t,points,cat):
    ixs=[t.record(a) for a in points]
    if len({t.pins[i][:2] for i in ixs})!=1:
        return "author"
    if len({t.families[i] for i in ixs})!=3:
        return "family"
    langs={cat[t.pins[i]]["Language"] for i in ixs}
    if len(langs)!=1 or not langs<={"Per","Ara","mixed"}:
        return "catalogue language"
    if any(j<32 or len(t.seq[j-32:j+39])!=71 or 0 in t.seq[j-32:j+39] for j in points):
        return "edges"
    return ""


def candidates(t,cat,seen,ref,counts):
    @lru_cache(maxsize=160000)
    def lookup(words):
        return bool(ref.lookup(words))
    kept=[]
    for points in triples(t,counts):
        why=local(t,points,cat)
        if not why:
            left,m,right=parts(t,points)
            why=screening(left,m,right,seen,lookup)
        if why:
            counts["skip "+why]+=1
            continue
        k=rank(m)
        auth=t.pins[t.record(points[0])][:2]
        counts["candidate "+auth]+=1
        kept.append((k,points))
    lookup.cache_clear()
    assert len(kept)==len(set(k for k,p in kept))
    return sorted(kept)


def complete_record(t,i):
    """Count the windows of 12 within each unbroken stretch of one whole record."""
    end=t.starts[i+1] if i+1<len(t.pins) else len(t.seq)
    j=t.starts[i]
    data=t.seq[j:end]
    raw=data.tobytes()
    return {raw[4*k:4*k+48] for k in range(len(data)-11) if 0 not in data[k:k+12]}


def unique_twelve(stretches,used):
    own=set()
    for seen in stretches:
        if own&seen:
            return "common twelve"
        own.update(seen)
    if own&used:
        return "previous twelve"
    return ""


def sample(t,cat,queue,counts,cap=24):
    selected={}
    log=[]
    used_fam=set()
    used_words=set()
    used_long=set()
    for key,points in queue:
        ix=[t.record(a) for a in points]
        names=[t.pins[i] for i in ix]
        author=names[0][:2]
        assert names==sorted(names) and len(set(names))==3
        fam={t.families[i] for i in ix}
        left,m,right=parts(t,points)
        grams=allseven(left,m,right)
        assert key==rank(m) and len(fam)==3
        if counts["kept "+author]>=cap:
            why="full "+author
        elif fam&used_fam:
            why="repeated family"
        elif used_words&grams:
            why="repeated seven"
        else:
            lengths=[complete_record(t,i) for i in ix]
            why=unique_twelve(lengths,used_long)
            if not why:
                why="kept "+author
                used_fam.update(fam)
                used_words.update(grams)
                for seq in lengths:
                    used_long.update(seq)
                source=[dict(pin=t.pins[i],family=t.families[i],
                           positions=[[t.para[j],t.nums[j]] for j in range(a-32,a+39)])
                        for a,i in zip(points,ix)]
                selected[key]=dict(author=author,language=cat[names[0]]["Language"],
                                   sources=source,left=left,middle=m,right=right)
        log.append([key,names,why])
        counts[why]+=1
    return selected,log


def make(collection,quran,trial,dest):
    assert digest(quran.read_bytes())==load(trial/"verse"/"counts.json")["quran"]
    ref=Reference(load(quran),"literal")
    exclude,seen=previous(trial)
    t=b.Tape()
    for pin,f,pars in sorted(inclusion.readings(collection),key=lambda r:r[0]):
        if f not in exclude:
            t.append(pin,f,pars)
    b.shapes.cache_clear()
    cat=inventory.catalog(collection)
    stats=Counter()
    queue=candidates(t,cat,seen,ref,stats)
    chosen,log=sample(t,cat,queue,stats)
    assert stats["exactly three"]==sum(n for k,n in stats.items() if k.startswith("skip "))+len(queue)
    size=Counter(x["author"] for x in chosen.values())
    desc=dict(counts=stats,excluded=sorted(exclude),prior=len(seen),records=len(t.pins),
              decisions=log,n=len(chosen),authors=size,by_language=Counter(
                  v["author"]+"/"+v["language"] for v in chosen.values()))
    dest.mkdir(exist_ok=False)
    put(dest/"cases.json",encoded(chosen))
    put(dest/"selection.json",encoded(desc))
    print(len(chosen),dict(size),stats)


def whole(x,i,j):
    return x["left"][i]+x["middle"]+x["right"][j]


def invariance(case):
    lx,m,rx=[case[k] for k in ("left","middle","right")]
    assert all(len(w)==32 for w in lx+rx) and len(m)==7
    for p in permutations(range(3)):
        assert screening(lx,m,[rx[j] for j in p],set(),lambda w:False)==""
    for width in range(1,10):
        bags=set()
        for p in permutations(range(3)):
            counts=Counter(gram for i,j in enumerate(p) for gram in b.windows(whole(case,i,j),width))
            bags.add(frozenset(counts.items()))
        assert len(bags)==(1 if width<=8 else 6)


def check(collection,folder,out):
    cases=load(folder/"cases.json")
    index=defaultdict(dict)
    observed={key:{r:[] for r in ARMS} for key in cases}
    for k,x in cases.items():
        invariance(x)
        for i,j in product(range(3),repeat=2):
            seq=tuple(whole(x,i,j))
            assert seq not in index[seq[0]]
            index[seq[0]][seq]=k,i,j
    assert sum(map(len,index.values()))==9*len(cases)
    count=0
    for pin,f,paras in inclusion.readings(collection):
        count+=1
        words=[]
        positions=[]
        for p,txt in paras:
            q=0
            for z,section in enumerate(study.OMISSION.split(txt)):
                if z:
                    words.append(None)
                    positions.append(None)
                for chunk in section.split():
                    for word in direct(chunk):
                        q+=1
                        words.append(word)
                        positions.append([p,q])
        for n in range(len(words)-70):
            first=words[n]
            if first in index:
                match=index[first].get(tuple(words[n:n+71]))
                if match:
                    k,i,j=match
                    if i==j and cases[k]["sources"][i]["pin"]==pin:
                        assert positions[n:n+71]==cases[k]["sources"][i]["positions"]
                    observed[k][LETTERS[i]+RIGHT[j]].append([pin,f,positions[n],positions[n+70]])
    assert count==12312
    summary=Counter()
    for k,o in observed.items():
        for r,places in o.items():
            i,j=LETTERS.index(r[0]),RIGHT.index(r[1])
            if i==j:
                assert any(t[0]==cases[k]["sources"][i]["pin"] for t in places)
            summary["recorded" if i==j else "switched"]+=int(bool(places))
    print(count,summary)
    put(out,encoded(dict(checked=count,attested=observed,totals=summary)))


def unit():
    # Invented, deliberately repetitive strings, unrelated to any source.
    l=[[c]*32 for c in "جطس"]
    r=[[c]*32 for c in "زظص"]
    m=list("بمخعغحد")
    invariance({"left":l,"middle":m,"right":r})
    t=b.Tape()
    for a,z in enumerate(r):
        t.append("BB00"+str(a+1),str(a),[(1," ".join(l[a]+m+z))])
    c=Counter()
    candidates=list(triples(t,c))
    assert len(candidates)==1 and t.text(candidates[0][0],7)==m
    cat={p:{"Language":"Ara"} for p in t.pins}
    points=candidates[0]
    assert not local(t,points,cat)
    q=[(rank(m),points)]
    result,log=sample(t,cat,q,c)
    assert result[rank(m)]["right"]==r
    assert screening(l,m,r,set(),lambda x:x==tuple(m[1:6]))==""
    assert screening(l,m,r,set(),lambda x:x==tuple(m[-4:]+r[0][:1]))=="verse"
    assert screening(l,m,r,set(),lambda x:x==tuple(l[0][-1:]+m[:4]))=="verse"
    assert screening(l,m,r,{tuple(l[2][:7])},lambda x:False)=="previous seven"
    assert screening(l,m,[r[0],r[1],r[0]],set(),lambda x:False)=="neighbors"
    assert screening(l,m,[r[0],r[1],r[2][:-1]+["است"]],set(),lambda x:False)=="language proxy"
    assert unique_twelve([{1},{2},{1}],set())=="common twelve"
    assert unique_twelve([{1},{2},{3}],{2})=="previous twelve"
    assert similar(["ب"*10],["ب"*7+"س"*3]) and not similar(["ب"*10],["ب"*6+"س"*4])
    t.append("BB004","4",[(1," ".join(m))])
    assert not list(triples(t,Counter()))


if __name__=="__main__":
    unit()
    if len(sys.argv)>1:
        {"make":make,"check":check}[sys.argv[1]](*map(Path,sys.argv[2:]))
