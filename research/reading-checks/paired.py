"""A search for two regular columns, one conserved and one permuted.
Requires numpy. The built-in small tests use a separate exhaustive algorithm.
"""
from collections import Counter,defaultdict
from itertools import permutations
import json
import gzip
from pathlib import Path
import random
import sys
import numpy as np

sys.dont_write_bytecode = True
from mirrors import HERE, inv
from alternation import attach

PERMS = [''.join(x) for x in permutations('1234')]


def simple(words, fold):
    if not fold:
        return words
    return [x[1:] if x.startswith('وال') else x for x in attach(words)]


def candidates(words):
    # Words used in these two disjoint phrases must occur at least twice.
    # Each list has four different words. Ignore uniqueness only between
    # the two phrases, where exact recurrence is required.
    counts=Counter(words)
    index={w:j for j,w in enumerate((w for w,n in counts.items() if n>1 and len(w)>=3),1)}
    if len(index)<8:
        return
    nums=np.fromiter((index.get(w,0) for w in words),dtype=np.int32)
    slabs=[]
    for d in range(2,min(16,(len(words)-2)//3)+1):
        n=len(words)-3*d
        four=np.stack([nums[t*d:t*d+n] for t in range(4)],axis=1)
        four.sort(axis=1)
        mask=(four[:,0]!=0)&(four[:,1]!=four[:,0])&(four[:,2]!=four[:,1])&(four[:,3]!=four[:,2])
        loc=np.nonzero(mask)[0]
        if len(loc):
            slabs.append(np.column_stack((four[mask],loc.astype(np.int32),np.full(len(loc),d,dtype=np.int32))))
    if not slabs:
        return
    allrows=np.concatenate(slabs)
    del slabs
    # Sort by the exact integer quadruples. No probabilistic equality.
    order=np.lexsort(allrows[:,:4].T)
    a=allrows[order]
    eq=(a[1:,:4]==a[:-1,:4]).all(axis=1)
    hits=np.flatnonzero(eq)
    if hits.size==0:
        return
    breaks=np.flatnonzero(np.diff(hits)>1)
    for j,k in zip(np.r_[hits[0],hits[breaks+1]],np.r_[hits[breaks]+2,hits[-1]+2]):
        group=sorted(a[j:k,4:6].tolist())
        if group[-1][0] > min(i+3*d for i,d in group):
            yield group


def col(ws,i,d):
    return tuple(ws[i:i+3*d+1:d])


def search(ws):
    for group in candidates(ws):
        # Inverted index of companion columns. The enumeration of fixed
        # columns refers to their own order, never to a sorted set.
        seen=defaultdict(list)
        for i,d in group:
            moving=col(ws,i,d)
            for delta in range(-min(d-1,8),min(d-1,8)+1):
                if not delta or i+delta<0 or i+delta+3*d>=len(ws):
                    continue
                fixed=col(ws,i+delta,d)
                if any(len(x)<3 for x in fixed) or len(set(fixed+moving))!=8:
                    continue
                left=min(i,i+delta)
                for j,e,off,previous in seen[fixed]:
                    if max(j,j+off)+3*e>=left:
                        continue
                    perm=''.join(str(previous.index(w)+1) for w in moving)
                    yield (j,e,off,i,d,delta,perm)
                seen[fixed].append((i,d,delta,moving))


def brute(ws):
    pairs=[]
    for i in range(len(ws)):
        for d in range(2,17):
            for off in range(-8,9):
                if not 0<abs(off)<d or min(i,i+off)<0 or max(i,i+off)+3*d>=len(ws):
                    continue
                a=col(ws,i,d)
                b=col(ws,i+off,d)
                if min(map(len,a+b))<3 or len(set(a+b))!=8:
                    continue
                pairs.append((i,d,off,a,b))
    for x,(i,d,off,a,b) in enumerate(pairs):
        for j,e,delta,c,f in pairs[x+1:]:
            if max(i,i+off)+3*d<min(j,j+delta) and sorted(a)==sorted(c) and b==f:
                yield i,d,off,j,e,delta,''.join(str(a.index(w)+1) for w in c)


def check():
    a,b='بيت نور ارض روح'.split(),'شمس قمر نهر بحر'.split()
    rng=random.Random(20261219)
    for order in permutations(range(4)):
        first=[v for x in zip(a,b) for v in x]
        second=[v for i in order for v in (a[i],b[order.index(i)])]
        built=first+second
        assert (0,2,1,8,2,1,''.join(str(t+1) for t in order)) in set(search(built))
        assert set(search(built))==set(brute(built))
    sample=first+['س']+[v for j in range(4) for v in (b[j],'س',a[3-j])]
    assert (0,2,1,11,3,-2,'4321') in set(search(sample))
    for s in [sample,first[:],first+first[::-1]]+[[rng.choice(a+b+['س']) for _ in range(30)] for _ in range(12)]:
        assert sorted(search(s))==sorted(brute(s))


def details(ws,paragraphs,i,d,x,j,e,y):
    """Post hoc controls on a copied core and a nested verbatim span."""
    a,b=i+min(x,0),i+3*d+max(x,0)
    c,z=j+min(y,0),j+3*e+max(y,0)
    shift=j+y-i-x
    l,r=max(a,c-shift),min(b,z-shift)
    overlap=ws[l:r+1]==ws[l+shift:r+1+shift] if d==e else None
    short,longer=sorted((ws[a:b+1],ws[c:z+1]),key=len)
    nested=any(short==longer[n:n+len(short)] for n in range(len(longer)-len(short)+1))
    return dict(at=[paragraphs[i],paragraphs[j]],first=[i+1,d,x],second=[j+1,e,y],
                first_column=col(ws,i,d),second_column=col(ws,j,e),fixed=col(ws,i+x,d),
                aligned_core_equal=overlap,aligned_length=r-l+1 if d==e else None,
                exact_substring=nested)


def run(folder):
    check()
    results={}
    locs=['PIN,pass,order,start_a,stride_a,offset_a,start_b,stride_b,offset_b']

    for pin,_,raw in sorted(inv.records(folder),key=lambda r:r[0]):
        ps=[inv.normalize(p).split() for p in inv.paragraphs(raw)]
        original=[w for p in ps for w in p]
        for fold in (False,True):
            key=pin[:2]+('/joined' if fold else '/plain')
            if key not in results:
                results[key]={'works':0,'by_order':{o:{} for o in PERMS},'examples':[]}
            info=results[key]
            info['works']+=1
            ws=simple(original,fold)
            paragraphs=None
            for i,d,x,j,e,y,order in search(ws):
                counts=info['by_order'][order]
                counts[pin]=counts.get(pin,0)+1
                if order!='1234':
                    locs.append(','.join(map(str,[pin,'joined' if fold else 'plain',order,i+1,d,x,j+1,e,y])))
                    if order=='4321' or pin.startswith('BH'):
                        if paragraphs is None:
                            paragraphs=[t for t,p in enumerate(ps,1) for w in p if not fold or w!='و']
                            if len(paragraphs)<len(ws):
                                paragraphs.append(len(ps))
                            assert len(paragraphs)==len(ws)
                        info['examples'].append(dict(PIN=pin,order=order,**details(ws,paragraphs,i,d,x,j,e,y)))
    with (HERE/'paired-changes.csv.gz').open('wb') as f:
        with gzip.GzipFile(fileobj=f,filename='',mtime=0,mode='wb') as g:
            g.write(('\n'.join(locs)+'\n').encode())
    for k,v in results.items():
        print(k,v['works'],{o:(len(ns),sum(ns.values())) for o,ns in v['by_order'].items() if ns})
    (HERE/'paired.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    run(Path(sys.argv[1]))
