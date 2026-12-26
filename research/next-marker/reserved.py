"""One prefix-selected route per family, openings before continuations.
Usage: python3 -B reserved.py RAW OUT
"""
from collections import defaultdict,Counter
from zlib import crc32
import csv,json,sys,hashlib,itertools
from pathlib import Path
import numpy as np
from refrain import Model,N,L,HELD,GAP,BLOCK
from study import primary,value,s

DRAWS=49999
TOL=1e-9
SEED=2601
ALL=np.asarray(list(itertools.permutations(range(HELD))),dtype=np.int16)


def choose(word,same,abj,mode):
    # Work-relative, zero-based positions of markers. A word read after a
    # marker is always skipped on the search for the next marker.
    n=len(word)
    if n//4<2 or n-n//4<(L-1)*GAP+2:return None
    p=n//4
    counts=Counter()
    last={}
    for j in range(p-1):
        if not same[j]:continue
        z=word[j]if mode=='word' else abj[word[j]]
        if last.get(z,-GAP)<=j-GAP:
            last[z]=j
            counts[z]+=1
    if not counts:return None
    key=counts.most_common(1)[0][0]
    row=[]
    while p+1<n:
        t=word[p]if mode=='word'else abj[word[p]]
        if same[p]and t==key:
            row.append(p)
            if len(row)==L:return np.array(row)
            p+=GAP
        else:p+=1
    return None


def prepare(T,fold=2):
    w=T.work
    edges=np.r_[0,np.flatnonzero(np.diff(w))+1,len(w)]
    longest={}
    for a,b in zip(edges,edges[1:]):
        if T.fold[a]!=fold:continue
        f=T.fam[a]
        if f not in longest or longest[f][1]-longest[f][0]<b-a:longest[f]=(a,b)
    count=Counter()
    viable=[];data=hashlib.sha256()
    for f,(lo,hi) in sorted(longest.items()):
        name=T.names[w[lo]]
        mode='value' if crc32(name.encode())%2 else 'word'
        cell=name[:2]+'_'+mode
        count[cell]+=1
        t=T.tok[lo:hi];same=T.same[lo:hi]
        a=choose(t,same,T.abj,mode)
        if a is None:continue
        # If all 25 follower words are replaced, not one route may move.
        v=t.copy()
        v[a+1]=t[a]
        assert np.array_equal(a,choose(v,same,T.abj,mode))
        v[a+1]=(v[a+1]+1)%len(T.words)
        assert np.array_equal(a,choose(v,same,T.abj,mode))
        assert (np.diff(a)>=GAP).all() and same[a].all() and np.all(T.fold[a+lo]==fold)
        data.update((name+' '+','.join(map(str,a.tolist()))+'\n').encode())
        viable.append((cell,name,a+lo))
    return viable,count,data.hexdigest()


def scores(m,y,o):
    # A table of edge weights for every possible permutation.
    q=np.arange(len(y))
    v=m.ev(np.repeat(y,len(q)),np.tile(y,len(q))).reshape(len(q),-1)
    forward=v[o[:,:-1],o[:,1:]].sum(1)
    reverse=v[o[:,1:],o[:,:-1]].sum(1)
    return np.stack([forward-np.maximum(0,reverse),reverse-np.maximum(0,forward)],axis=1)


def orders(markers,rng,D):
    op=np.broadcast_to(np.arange(N,dtype=np.int16),(D+1,N)).copy()
    parts=defaultdict(list)
    for i,m in enumerate(markers):
        parts[i//BLOCK,m].append(i)
    for p in parts.values():
        if len(p)>1:
            op[1:,p]=np.array(p)[rng.permuted(np.broadcast_to(np.arange(len(p)),(D,len(p))),axis=1)]
    return op


def pval(x):
    # Index zero holds the observation. All ties count.
    return (x>=x[0]-TOL).mean(0)


def screen(m,y,markers,rng,D):
    assert len(y)==N and len(markers)==N
    o=orders(markers,rng,D)
    z=scores(m,y,o)
    u=len(set(zip(y[:-1].tolist(),y[1:].tolist())))
    return z,u


def extension(m,y,markers):
    assert len(y)==HELD+1 and len(markers)==HELD
    o=np.column_stack([np.zeros(len(ALL),int),ALL+1])
    ok=(markers[ALL]==markers).all(1)
    assert ok[0]
    z=scores(m,y,o)[:,0]
    return int(ok.sum()),float(pval(z[ok])),float(pval(z))


def opening(m,T,V,D=DRAWS):
    rng=np.random.default_rng(SEED)
    cells=defaultdict(lambda:np.zeros((D+1,2),float))
    rows=[]
    for cell,h,a in V:
        # No access to any held words here, including in the controls.
        p=a[:N]
        z,u=screen(m,T.tok[p+1],T.tok[p],rng,D)
        cells[cell]+=z
        l,r=pval(z)
        rows.append(dict(cell=cell,work=h,distinct=int(u),score=round(float(z[0,0]),8),
            p=float(l),rev=float(r),adj=min(1,float(l)*len(V)),adj_rev=min(1,float(r)*len(V))))
    assert len(rows)==len(V)
    stats=[]
    for tag,z in sorted(cells.items()):
        p,q=pval(z)
        rr=[r for r in rows if r['cell']==tag]
        stats.append(dict(cell=tag,works=len(rr),nominal=sum(t['p']<=.05 for t in rr),
              reverse_nominal=sum(t['rev']<=.05 for t in rr),p=float(p),reverse_p=float(q),
              adj=min(1,12*float(p)),reverse_adj=min(1,12*float(q))))
    return rows,stats


def test():
    rng=np.random.default_rng(717)
    m=np.array([1,2,2,2,1,0,1,3,3,1,2,1,4,1,2,1,2])
    perm=orders(m,rng,1000)
    assert (np.sort(perm,axis=1)==np.arange(N)).all()
    assert (m[perm]==m).all()and(perm//BLOCK==np.arange(N)//BLOCK).all()
    assert len(set(map(tuple,perm)))>50
    class Check:
        def ev(self,a,b):return np.where(b==a+1,2.,0.)
    n,p,d=extension(Check(),np.arange(9),np.ones(8))
    assert n==40320 and abs(1/p-40320)<.0001 and d==p
    assert extension(Check(),np.arange(9),np.arange(8))[:2]==(1,1.)
    t=np.arange(1200)%19
    for mode in ['word','value']:
        a=choose(t,np.ones(len(t),bool),np.arange(19),mode)
        assert a[0]==304 and a[-1]==304+19*24
    print('Permutation, spacing, ties and endpoint tests passed',flush=True)


def write(out,name,rows):
    with (out/(name+'.csv')).open('w')as f:
        g=csv.DictWriter(f,rows[0].keys(),lineterminator='\n')
        g.writeheader();g.writerows(rows)


def main(raw,out):
    T=s.load(primary(raw),value)
    V,cnt,digest=prepare(T)
    m=Model(T,T.fold!=2)
    meta=dict(choices=dict(sorted(cnt.items())),digest=digest,eligible=len(V),draws=DRAWS)
    print(meta,flush=True)
    if not V:raise RuntimeError('No eligible routes')
    heads,stats=opening(m,T,V)
    write(out,'reserved-open',heads);write(out,'reserved-groups',stats)
    (out/'reserved-design.json').write_text(json.dumps(meta,indent=2,sort_keys=True)+'\n')
    print('openings',sum(t['adj']<=.05 for t in heads),'reversed',sum(t['adj_rev']<=.05 for t in heads),flush=True)
    print(stats,flush=True)


if __name__=='__main__':
    test()
    if len(sys.argv)>1:main(*map(Path,sys.argv[1:]))
