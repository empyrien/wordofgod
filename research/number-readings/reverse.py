"""Do the fifty position lists occur as numbers anywhere else?

Run only after fixing aqdas-review/fifty-pairs.csv. Use the pinned local cache.
Coordinates in the public results are one-based. A source never wraps or
continues in a different record. The first 52 target words are not searched.
"""
from collections import defaultdict, Counter
from itertools import groupby
from pathlib import Path
from time import monotonic
import csv, sys, json
from positions import HERE, h, load, save, small
from prepare import GROUPS, ab
from aqdas_pool import lengths, N

PAIRFILE=HERE/"aqdas-review/fifty-pairs.csv"
DIRECT=("sum","letter","length","sum19","address")
RUN=("spanlen","span19","spanletter")
RULES=(*DIRECT,*RUN,"odd","limits")
LETTERS=("letter","spanletter")


def string(seq):
    return " ".join(map(str,seq))


def listnums(s):
    return tuple(map(int,s.split()))


def wanted(p,method):
    """Numbers that would describe this position list. No choice of aliases."""
    if method=="address":
        return bytes(p)
    if method in DIRECT:
        return bytes(b-a for a,b in zip((0,*p),p))
    if method in RUN:
        return bytes(lengths(p)) # also need a polarity word just before the match
    if method=="odd":
        return bytes(1 if i in p else 2 for i in range(1,N+1))
    if method=="limits":
        intervals=[]
        for i in p:
            if not intervals or i!=intervals[-1]+1:
                intervals.extend([i,i])
            else:
                intervals[-1]=i
        return bytes(intervals)
    raise ValueError(method)


def apply(v,start,n,method):
    """Unedited output of a complete forward application, including any stop."""
    p=[]
    i=start
    if method in DIRECT:
        last=0
        while i<len(v):
            size=v[i]
            i+=1
            if size<=0:
                return tuple(p),i,"unvalued"
            if method=="sum19":
                size=small(size)
            x=size if method=="address" else last+size
            if x>n:
                return tuple(p),i,"past"
            p.append(x)
            if x==n:
                return tuple(p),i,"end"
            last=x
        return tuple(p),i,"exhausted"
    if method in RUN:
        if i>=len(v):
            return (),i,"short"
        if v[i]<=0:
            return (),i+1,"unvalued"
        take=v[i]%2==1
        i+=1
        next_word=1
        while i<len(v):
            x=v[i]
            i+=1
            if x<=0:
                return tuple(p),i,"unvalued"
            size=small(x) if method=="span19" else x
            if next_word+size-1>n:
                return tuple(p),i,"overrun"
            if take:
                p.extend(range(next_word,next_word+size))
            next_word+=size
            if next_word==n+1:
                return tuple(p),i,"end"
            take=not take
        return tuple(p),i,"short"
    if method=="odd":
        for j in range(1,n+1):
            if i>=len(v):
                return tuple(p),i,"short"
            x=v[i]
            i+=1
            if x<=0:return tuple(p),i,"unvalued"
            if x%2:p.append(j)
        return tuple(p),i,"end"
    assert method=="limits"
    while i+1<len(v):
        x,y=v[i],v[i+1]
        i+=2
        if min(x,y)<=0:return tuple(p),i,"unvalued"
        a,b=(x-1)%n+1,(y-1)%n+1
        if a>b or (p and a<=p[-1]+1):
            return tuple(p),i,"delimiter"
        p.extend(range(a,b+1))
        if b==n:
            return tuple(p),i,"end"
    return tuple(p),i,"exhausted"


def complete(reason):
    return reason in ("end","delimiter","past","exhausted")


def rawbook(path):
    """Keep every BB and BH original except the Aqdas and main-family parallels."""
    form,values={},{}
    with (path/"forms-index.tsv").open(encoding="utf8") as f:
        for row in f:
            i,v,w=row.rstrip().split("\t")
            form[int(i)]=w
            values[int(i)]=max(0,int(v))
    exclude=GROUPS["BH00001"]["main"]
    with (path/"records.tsv").open() as f:
        for row in f:
            if not row.startswith(("BB","BH")):continue
            a=row.split()
            k,family=a[:2]
            if family==exclude:continue
            ends=list(map(int,a[5:5+int(a[4])]))
            u=list(map(int,a[6+int(a[4]):]))
            assert len(u)==int(a[5+int(a[4])])
            yield k,family,ends,[form[t]for t in u],[values[t]for t in u]


def rawvals(method,w,v):
    if method in LETTERS:
        return [ab.get(c,0) for t in w for c in t]
    if method in ("length","spanlen"):
        return [len(t) for t in w]
    return v


def bytecode(method,v):
    if method in ("sum19","span19"):
        return bytes(1+(x-1)%19 if x else 0 for x in v)
    if method=="odd":
        return bytes(2-x%2 if x else 0 for x in v)
    if method=="limits":
        return bytes(1+(x-1)%N if x else 0 for x in v)
    return bytes(min(x,255) for x in v)


def starts(s,pattern):
    i=s.find(pattern)
    while i>=0:
        yield i
        i=s.find(pattern,i+1)


def coord(w,ends,index,letters):
    """1-based paragraph, word in paragraph and letter in word."""
    from bisect import bisect_right
    if letters:
        wi=0
        while index>=len(w[wi]):
            index-=len(w[wi])
            wi+=1
        letter=index+1
    else:
        wi=index
        letter=""
    para=bisect_right(ends,wi)
    base=0 if not para else ends[para-1]
    return para+1,wi+1-base,letter


def picks(rows):
    return [(x["id"]+x["arm"][0],listnums(x["positions"])) for x in rows]


def format_patterns(rows):
    return {m:[(lab,p,wanted(p,m))for lab,p in picks(rows)] for m in RULES}


H_FIELDS="method label source family unit start description consumed reason natural paragraph word letter".split()


def occurrence(k,family,w,ends,m,s,v,lab,p,pat):
    for off in starts(s,pat):
        i=off
        if m in RUN:
            if off==0 or not v[off-1]or (v[off-1]%2==1)!=(p[0]==1):
                continue
            i-=1
        size=len(pat)+int(m in RUN)
        # Require forward reproduction including the independent stopping rule.
        exact,stop,why=apply(v,i,N,m)
        assert exact[:len(p)]==p,(k,m,i,lab,why)
        ok=exact==p and complete(why)
        a,b,c=coord(w,ends,i,m in LETTERS)
        yield dict(method=m,label=lab,source=k,family=family,unit="letter" if m in LETTERS else "word",
                   start=i+1,description=size,consumed=stop-i if ok else "",
                   reason=why if len(exact)==len(p) else "continues",natural=int(ok),paragraph=a,word=b,letter=c)

def compile_streams(w,v,methods):
    # The same instruction stream is reused for several descriptions.
    cache={}
    for m in methods:
        unit="letter" if m in LETTERS else ("length"if m in ("length","spanlen")else "word")
        if unit not in cache:
            raw=rawvals(m,w,v)
            cache[unit]=raw,bytes(min(x,255)for x in raw)
        nums,plain=cache[unit]
        seq=bytecode(m,nums) if m in ("limits","odd","sum19","span19") else plain
        yield m,nums,seq


def selected_hits(hits):
    for m in RULES:
        for arm in ("e","c"):
            seen=set();used=set()
            rows=[x for x in hits if x["natural"]and x["method"]==m and x["label"][-1]==arm]
            def priority(r):
                return (-r["description"],h("aq3-next-v1/{label}/{source}/{start}".format(**r)))
            for x in sorted(rows,key=priority):
                if x["family"] in used or x["label"] in seen:continue
                seen.add(x["label"]);used.add(x["family"])
                yield dict(rank=len(used),**x)
                if len(used)==8:break


def mask_table(hits,pats):
    groups=defaultdict(list)
    for r in hits:groups[r["method"],r["label"]].append(r)
    for m in RULES:
        for lab,p,pat in pats[m]:
            d=groups[m,lab]
            yes=[r for r in d if r["natural"]]
            yield dict(method=m,label=lab,units=len(pat)+int(m in RUN),
                       values=string(pat),first=("odd" if p[0]==1 else "even")if m in RUN else "",
                       all_prefixes=len(d),hits=len(yes),BB=sum(r["source"].startswith("BB")for r in yes),
                       BH=sum(r["source"].startswith("BH")for r in yes),records=len({r["source"]for r in yes}),
                       families=len({r["family"]for r in yes}))


def find_all(root,dst):
    dst.mkdir()
    start=monotonic()
    pairs=load(PAIRFILE)
    patterns=format_patterns(pairs)
    longest=Counter()
    hits=[]
    n=Counter()
    for count,(k,f,ends,w,v)in enumerate(rawbook(root),1):
        n[k[:2]+"_records"]+=1
        n[k[:2]+"_words"]+=len(w)
        n[k[:2]+"_letters"]+=sum(map(len,w))
        for m,raw,s in compile_streams(w,v,RULES):
            for lab,p,pat in patterns[m]:
                if m in DIRECT:
                    x=longest[m,lab]
                    while x<len(pat)and pat[:x+1] in s:x+=1
                    longest[m,lab]=x
                    if x<len(pat):continue
                hits.extend(occurrence(k,f,w,ends,m,s,raw,lab,p,pat))
        if count%2500==0:
            print("books",count,round(monotonic()-start),"s",flush=True)
    hits.sort(key=lambda x:(x["method"],x["label"],x["source"],x["start"]))
    save(dst/"occurrences.csv",hits,H_FIELDS)
    save(dst/"to-read.csv",selected_hits(hits),["rank"]+H_FIELDS)
    save(dst/"matches.csv",mask_table(hits,patterns))
    (dst/"extent.json").write_text(json.dumps(n,sort_keys=True,indent=1)+"\n")
    save(dst/"best.csv",[dict(method=m,label=lab,best=longest[m,lab],required=len(pat),
        prefix=string(pat[:longest[m,lab]]),needed=pat[longest[m,lab]]if longest[m,lab]<len(pat) else "")
        for m in DIRECT for lab,p,pat in patterns[m]])
    print(n,"elapsed",round(monotonic()-start),flush=True)


def ties(root,out,trace=None):
    """Count all ties, and optionally emit every source position for one requested row."""
    data=load(out/"best.csv")
    codes=defaultdict(set)
    for r in data:
        if not trace or trace==(r["method"],r["label"]):
            pattern=bytes(listnums(r["prefix"]))
            if pattern:codes[r["method"]].add(pattern)
    c=Counter();docs=Counter();first={};following=defaultdict(Counter)
    fam=defaultdict(set)
    for k,f,ends,w,v in rawbook(root):
        for m,nums,s in compile_streams(w,v,codes):
            for p in codes[m]:
                u=m,p
                found=False
                for offset in starts(s,p):
                    found=True
                    c[u]+=1
                    j=offset+len(p)
                    if j==len(nums):y="end"
                    elif not nums[j]:y="unvalued"
                    else:y=str(small(nums[j])if m=="sum19"else nums[j])
                    following[u][y]+=1
                    loc=(k,offset+1)
                    if u not in first or loc<first[u]:first[u]=loc
                    if trace:print(k,offset+1,y,sep=",")
                if found:
                    docs[u]+=1
                    fam[u].add(f)
    if trace:return
    rows=[]
    for r in data:
        u=r["method"],bytes(listnums(r["prefix"]))
        pos=first.get(u,("",""))
        if r["needed"]:
            assert following[u][r["needed"]]==0
        rows.append(dict(**r,tied_starts=c[u],records=docs[u],families=len(fam[u]),
                         first_source=pos[0],first_position=pos[1],
                         common_next=" ".join(x+":"+str(z)for x,z in sorted(following[u].items(),key=lambda t:(-t[1],t[0]))[:5])))
    save(out/"ties.csv",rows)


def exercise_tests():
    for m in DIRECT:
        p=(5,11,15,25)
        got,end,why=apply([*wanted(p,m),81],0,52,m)
        if m!="sum19":
            assert got==p and end==5 and why=="past"
    for m in RULES:
        p=(1,3,4,5,8,10,11)
        pat=wanted(p,m)
        if m=="odd":
            v=[1 if t==1 else 2 for t in pat]
        else:v=list(pat)
        if m in RUN:v=[1]+v
        got,end,why=apply(v,0,52,m)
        if m=="span19":assert why=="short"
        else:assert got==p and end==len(v)and complete(why),(m,got,end,why)
    assert apply([5,6,4,10],0,52,"sum")[:2]==((5,11,15,25),4)
    assert apply([2,5,6,1,1,10],0,52,"limits")==((2,3,4,5),4,"delimiter")
    print("Exercise checks passed")


if __name__=="__main__":
    if len(sys.argv)==1:exercise_tests()
    elif sys.argv[1]=="trace":ties(Path(sys.argv[2]),Path(sys.argv[3]),tuple(sys.argv[4:]))
    elif sys.argv[1]=="ties":ties(Path(sys.argv[2]),Path(sys.argv[3]))
    else:find_all(Path(sys.argv[1]),Path(sys.argv[2]))
