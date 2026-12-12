"""Exact text overlap, index by collision-free integer ranks. Python 3.9+, NumPy."""
import sys,csv,json
from pathlib import Path
from collections import Counter,defaultdict
from itertools import combinations,product
from bisect import bisect_right
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"partial-inventory"))
from inventory import normalize,records,paragraphs
sys.path.insert(0,str(HERE.parent/"parallel-composition"))
from exact import compare


def corpus(folder):
    vocab={}
    data=[]
    for k,m,raw in records(folder):
        seq=[]
        starts=[]
        for s in paragraphs(raw):
            starts.append(len(seq))
            seq.extend(vocab.setdefault(t,len(vocab)+1) for t in normalize(s).split())
        data.append((k,starts,np.array(seq,dtype=np.uint32)))
    return sorted(data)


def combine(a,skip):
    # For lengths 1, 2 and 4 combine equal-length left and right substrings
    # at offsets 1, 2 and 3. The overlap at offset 3 removes one redundant word.
    v=(a[:-skip].astype(np.uint64)<<32)|a[skip:]
    _,index=np.unique(v,return_inverse=True)
    return index.ravel().astype(np.uint32)


def link_data(data,ranks,ends):
    size=len(data)
    ids=np.repeat(np.arange(size,dtype=np.uint32),np.diff(ends))
    # Rankings exist over the concatenation, but no boundary-crossing
    # substring participates in the count.
    n=len(ranks)
    valid=(ends[ids[:n]+1]-np.arange(n))>=7
    z=np.unique(ranks[valid].astype(np.uint64)*size+ids[:n][valid])
    who=(z%size).astype(np.int32)
    totals=np.bincount(who,minlength=size).tolist()
    tags=z//size
    sep=np.r_[0,np.flatnonzero(tags[1:]!=tags[:-1])+1,len(z)]
    counts=np.diff(sep)
    shared=Counter()
    for j in np.flatnonzero((counts>1)&(counts<=24)):
        shared.update(combinations(who[sep[j]:sep[j+1]].tolist(),2))
    out=[]
    for (a,b),hits in sorted(shared.items()):
        small=min(totals[a],totals[b])
        if hits>=15 and 10*hits>=3*small:
            out.append([data[a][0],data[b][0],hits,totals[a],totals[b]])
    return dict(distinct=len(counts),too_frequent=int(sum(counts>24)),pairs_contact=len(shared)),out,totals


def components(data,links):
    parent={k:k for k,_,_ in data}
    def root(k):
        while parent[k]!=k:
            parent[k]=parent[parent[k]]
            k=parent[k]
        return k
    for a,b,*rest in links:
        low,high=sorted([root(a),root(b)])
        parent[high]=low
    comps=defaultdict(list)
    for k in parent:comps[root(k)].append(k)
    fam={k:root(k) for k in parent}
    sizes=Counter(map(len,comps.values()))
    types=Counter("both" if a[:2]!=b[:2] else a[:2] for a,b,*rest in links)
    stats=dict(links=len(links),counts=types,sets=len(comps),singleton=sizes[1],
               max_size=max(sizes),size_hist=sizes,
               cross_groups=sum(len({k[:2] for k in v})==2 for v in comps.values()))
    return fam,stats


def place(rec,global_pos,ends,data):
    return [data[rec][0],bisect_right(data[rec][1],global_pos-int(ends[rec])),global_pos-int(ends[rec])+1]


def cross_runs(data,ranks,ends):
    # Exact 21-word identities as three consecutive 7-word IDs. Use the first ID
    # to locate candidates, then verify the final two before extending each run.
    letters=np.concatenate([d[2] for d in data])
    size=len(data)
    docs=np.repeat(np.arange(size,dtype=np.uint32),np.diff(ends))
    boundary=int(ends[sum(k.startswith("BB") for k,_,_ in data)])
    n=len(ranks)-14
    good=np.flatnonzero((ends[docs[:n]+1]-np.arange(n))>=21)
    # Matches across authors need the same first, middle and last IDs.
    def rank21():
        # Only sort 7-word words occurring in both groups of records.
        c=good[good<boundary]
        d=good[good>=boundary]
        common=np.intersect1d(ranks[c],ranks[d])
        ix=good[np.isin(ranks[good],common)]
        a,b,c=ranks[ix],ranks[ix+7],ranks[ix+14]
        order=np.lexsort((c,b,a))
        ordered=ix[order]
        diff=(np.diff(a[order])!=0)|(np.diff(b[order])!=0)|(np.diff(c[order])!=0)
        sep=np.r_[0,1+np.flatnonzero(diff),len(ordered)]
        for j in np.flatnonzero(np.diff(sep)>1):
            group=ordered[sep[j]:sep[j+1]].tolist()
            yield [k for k in group if k<boundary],[k for k in group if k>=boundary]
    matches=[]
    for left,right in rank21():
        for a,b in product(left,right):
            i,j=int(docs[a]),int(docs[b])
            if a>ends[i] and b>ends[j] and letters[a-1]==letters[b-1]:continue
            length=21
            while a+length<ends[i+1] and b+length<ends[j+1] and letters[a+length]==letters[b+length]:
                length+=1
            assert np.array_equal(letters[a:a+length],letters[b:b+length])
            matches.append(place(i,a,ends,data)+place(j,b,ends,data)+[length])
    return sorted(matches)


def gaps(matches):
    loc=defaultdict(list)
    for i,(a,_,x,b,_,y,n) in enumerate(matches,1):
        loc[a,b,x].append((y,i))
    out=[]
    for i,(a,_,x,b,_,y,n) in enumerate(matches,1):
        for u in range(9):
            for z,j in loc.get((a,b,x+n+u),()):
                v=z-(y+n)
                if 0<=v<=8 and u+v:out.append([i,j,a,b,x+n,u,y+n,v])
    return out


def prior(fam):
    rows={}
    for name in ("train","test"):
        with (HERE.parent/"parallel-composition"/(name+".csv")).open(encoding="utf8") as f:
            rows[name]=sorted(csv.DictReader(f),key=lambda x:x["pin"])
    train={fam[r["pin"]] for r in rows["train"]}
    seen=set()
    removed=[]
    kept=[]
    for r in rows["test"]:
        k=fam[r["pin"]]
        if k in train or k in seen:removed.append([r["pin"],k,"trained" if k in train else "earlier"])
        else:kept.append(r)
        seen.add(k)
    return dict(training_groups=len(train),test_groups=len(seen),common=len(train&seen),
                removed=removed,retained=compare(kept),unrestricted=compare(rows["test"]))


def verify():
    # Cross the paragraph boundary and recover both copies, one exact 20-word
    # non-match, two split positions around a one-word difference, no joined works.
    r=np.arange(1,51,dtype=np.uint32)
    x=np.array([998],dtype=np.uint32)
    data=[("BB00000",[0,13],r),("BH00000",[0],np.r_[r,x,r]),("BH00001",[0],r[:20]),
          ("BH00002",[0,25],np.r_[r[:24],x,r[24:]]),("BH00003",[0],r[:9]),("BH00004",[0],r[9:21])]
    ranks,ends=index(data)
    m=cross_runs(data,ranks,ends)
    assert [x[-1] for x in m].count(50)==2 and len(m)==4
    g=gaps(m)
    assert len(g)==1 and g[0][4:]==[25,0,25,1]
    assert all(r[3] not in {"BH00001","BH00003","BH00004"} for r in m)
    _,links,totals=link_data(data,ranks,ends)
    assert totals==[44,51,14,45,3,6]
    assert len(links)==3
    # One common seven-word string in 25 records is dropped.
    sample=[(f"BH{i:05d}",[0],r[:7]) for i in range(25)]
    ranks,ends=index(sample)
    assert link_data(sample,ranks,ends)[0]["too_frequent"]==1


def index(data):
    ends=np.cumsum([0]+[len(s) for k,p,s in data])
    ranks=np.concatenate([s for k,p,s in data])
    for i in (1,2,3):ranks=combine(ranks,i)
    return ranks,ends


def save(filename,buf):
    out=HERE/filename
    if "--create" in sys.argv:
        with out.open("x",encoding="utf8") as f:f.write(buf)
    else:assert out.read_text()==buf,filename


def dump(filename,cols,rows):
    save(filename,cols+"\n"+"".join(",".join(map(str,r))+"\n" for r in rows))


def main(folder):
    verify()
    data=corpus(folder)
    ranks,ends=index(data)
    info,links,totals=link_data(data,ranks,ends)
    fam,primary=components(data,links)
    assert fam["BB00257"]==fam["BB00261"] and fam["BB00233"]==fam["BB00667"]
    tests={}
    rows=[]
    allmaps={}
    for rule,edges in (("main",links),("strict",[v for v in links if 10*v[2]>=6*min(v[3:])]),
                       ("symmetric",[v for v in links if 10*v[2]>=3*max(v[3:])])):
        members,stats=components(data,edges)
        allmaps[rule]=members
        tests[rule]=dict(summary=stats,address=prior(members))
        print(rule,len(edges),stats["max_size"],stats["sets"],tests[rule]["address"]["retained"],flush=True)
    for ix,(k,_,w) in enumerate(data):
        rows.append([k,len(w),totals[ix]]+[u[k] for u in allmaps.values()])
    m=cross_runs(data,ranks,ends)
    assert any(r[0]=="BB00365" and r[3]=="BH00004" and r[-1]>=92 for r in m)
    g=gaps(m)
    print(info,len(m),len(g),flush=True)
    dump("components.csv","pin,words,distinct_sevens,main,strict,symmetric",rows)
    dump("links.csv","first,second,shared_rare,first_total,second_total",links)
    dump("cross.csv","bb,bb_paragraph,bb_start,bh,bh_paragraph,bh_start,words",m)
    dump("gaps.csv","left_row,right_row,bb,bh,bb_gap_start,bb_gap_words,bh_gap_start,bh_gap_words",g)
    save("results.json",json.dumps(dict(words=int(ends[-1]),records=len(data),index=info,tests=tests,
        cross=dict(maximal=len(m),gaps=len(g),longest=max(x[-1] for x in m),
        pairs=len(set((r[0],r[3]) for r in m)),bh=len(set(r[3] for r in m)),
        bb=len(set(r[0] for r in m)))),sort_keys=True,indent=2,ensure_ascii=False)+"\n")


if __name__=="__main__":main(Path(sys.argv[1]))
