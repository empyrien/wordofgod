"""Verify notice order from the introductions only. Exact 24-letter seed.
python3 -B anchors.py SLOTS RAW DOCS MORE OUT
"""
from material import table,words,store,scan,extra,U,Path,Counter,defaultdict,accumulate,sys
from bisect import bisect_right

K=24


def ends(q,t,d):
    """Cost and all best prefix lengths within the edit budget."""
    if t.startswith(q):return 0,(len(q),)
    if len(t)+d<len(q):return d+1,()
    old=list(range(len(t)+1))
    for i,c in enumerate(q,1):
        row=[i]+[d+1]*len(t)
        for j in range(max(1,i-d),min(len(t)+1,i+d+1)):
            row[j]=min(row[j-1]+1,old[j]+1,old[j-1]+(c!=t[j-1]))
        if min(row)>d:return d+1,()
        old=row
    best=min(old)
    return best,tuple(i for i,x in enumerate(old) if x==best)


def anchored(text,index,queries):
    raw=defaultdict(set)
    for j in range(len(text)-K+1):
        for k,i in index.get(text[j:j+K],()):
            raw[k].add((j-i,i))
    for key,offsets in sorted(raw.items()):
        q=queries[key]
        n=len(q)
        budget=12*n//100
        exact={(a,a+n,0) for a in {a for a,i in offsets} if a>=0 and text.startswith(q,a)}
        if exact:
            yield key,sorted(exact)
            continue
        hits=set()
        best=budget
        for a in sorted({a for a,i in offsets}):
            lo=max(0,a-budget)
            hi=min(len(text),a+n+budget)
            if hi-lo<n-budget:continue
            dist,end=U.least(q,text[lo:hi])
            if dist>best:continue
            for i in sorted(i for u,i in offsets if u==a):
                j=i+a
                cost,before=ends(q[:i][::-1],text[max(0,j-i-best):j][::-1],best)
                if cost>best:continue
                other,after=ends(q[i+K:],text[j+K:j+n-i+best-cost],best-cost)
                if cost+other>best:continue
                if cost+other<best:
                    hits.clear()
                    best=cost+other
                for b in before:
                    for z in after:hits.add((j-b,j+K+z,best))
        if hits:yield key,sorted(hits)


def make(queries):
    idx=defaultdict(list)
    for k,q in queries.items():
        for i in range(len(q)-K+1):
            idx[q[i:i+K]].append((k,i))
    return idx


def check():
    from random import Random
    gen=Random(153)
    q=''.join(gen.choices('abcdefg',k=100))
    changed='x'*12+q[12:]
    for mark,num in [(q,1),(q+'!'+q,2),(changed,13),('x'+changed[:-1],0),('x'*5+q[5:]+q,1)]:
        hits=list(anchored(mark,make({1:q}),{1:q}))
        assert len(hits[0][1] if hits else [])==num,(mark,hits)
    for t in ('xxx','ab','abc','bca','xabc'):
        for u in ('ab','bca','abcd',''):
            cost,values=ends(u,t,5)
            old=list(range(len(t)+1))
            for i,c in enumerate(u,1):
                now=[i]
                for j,s in enumerate(t,1):
                    now.append(min(old[j]+1,now[-1]+1,old[j-1]+(c!=s)))
                old=now
            assert (cost,values)==(min(old),tuple(j for j,n in enumerate(old) if n==min(old)))


def compare(slots,raw,docs,more,out):
    check()
    seq,_=words(raw)
    queries={}
    groups=set()
    for r in table(slots/'slots.csv'):
        h=r['host']
        key=(r['panel'],h,int(r['slot']))
        if key[2]>2:continue
        groups.add(key[:2])
        s=''.join(seq[h][int(r['from_word']):int(r['gap_start'])])[-100:]
        if len(s)>=40:queries[key]=s
    del seq
    idx=make(queries)
    hits=[]
    pairs=[]
    volumes=[]
    ranks=defaultdict(set)
    for sources in (scan.sources(docs),extra(more)):
        for v,z in sources:
            t=''.join(q for q,p,n in z)
            ends=list(accumulate(len(q) for q,p,n in z))
            def page(i):return z[bisect_right(ends,i)][1]
            loc={}
            for key,choices in anchored(t,idx,queries):
                for a,b,d in choices:
                    hits.append([*key,v,a,b,page(a),page(b-1),d,len(queries[key]),len(choices)])
                if len(choices)==1:loc[key]=choices[0]
            for k in sorted(groups):
                first,second=loc.get(k+(1,)),loc.get(k+(2,))
                if first and second:
                    a,b,_=first
                    c,d,_=second
                    direction='forward' if b<=c else 'reversed' if d<=a else 'overlap'
                    pairs.append([*k,v,page(b-1),page(d-1),direction])
                    if direction!='overlap':ranks[k].add(direction)
            volumes.append(v)
    assert len(set(volumes))==len(volumes)==49
    result=[]
    for k in sorted(groups):
        r=ranks[k]
        label='conflict' if len(r)>1 else next(iter(r),'unverified')
        result.append([*k,label])
    summary=Counter(p+'_'+s for p,h,s in result)
    out.mkdir()
    U.write(out,'anchors.csv','panel host slot volume start stop page1 page2 cost letters ties',hits)
    U.write(out,'volumes.csv','panel host volume p1 p2 order',pairs)
    U.write(out,'sequence.csv','panel host evidence',result)
    store(out/'counts.json',dict(summary,queries=len(queries),volumes=len(volumes)))
    print('Groups by direction',summary)


if __name__=='__main__':
    if not __debug__:raise ValueError('Keep assertions enabled.')
    compare(*(Path(p) for p in sys.argv[1:]))
