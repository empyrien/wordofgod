"""Conditional comparison for the three covered prior tests. Run with or without --claude."""
from collections import Counter,defaultdict
from functools import lru_cache
from pathlib import Path
import sys
import numpy as np
from coverage import GROUPS,save
from calibrate import divide,SCALE,make_direction
from long import dataset
from pair_ids import slices

def prepare(raw,tmp,lang):
    forms,train,_,books=divide(raw,tmp,lang)
    d=make_direction(train)
    @lru_cache(maxsize=500000)
    def score(i,j):
        return round(SCALE*d(forms[i],forms[j]))
    return score,books

def matrix(edges,w):
    a,b=edges.T
    begin=np.r_[True,(w[a[1:]]!=w[a[:-1]]) | (w[b[1:]]!=w[b[:-1]])]
    return np.flatnonzero(begin)

def compare(side,n,edges,d,site,info,w,observed):
    rng=np.random.Generator(np.random.PCG64(272806+side*1000+n))
    # Shuffle all eligible spellings, not just sites in selected pairs.
    relevant=set(map(int,w[edges.flat]))
    group=GROUPS[side]
    slots=defaultdict(list)
    for g,p,h,s,t in info:
        if g!=group:continue
        for i in np.flatnonzero(site[s:t])+s:
            if w[i] in relevant:slots[w[i],(int(i)-s)*3//(t-s)].append(int(i))
    starts=matrix(edges,w)
    widths=np.diff(np.r_[starts,len(edges)])
    assert len(starts)==int(observed[5])
    positions,loc=np.unique(edges.ravel(),return_inverse=True)
    x,y=loc.reshape(-1,2).T
    card={p:i for i,p in enumerate(positions)}
    # Partial output table, but each draw comes from a full random permutation.
    draws=np.zeros((5000,len(positions)),np.int32)
    draws[0]=w[positions+1]
    for ids in slots.values():
        keep=[i for i in ids if i in card]
        if not keep:continue
        rows=[card[i]for i in keep]
        pool=w[np.array(ids)+1]
        for j in range(1,len(draws)):
            draws[j,rows]=rng.permutation(pool)[:len(keep)]
    assert draws.min()>0
    z=np.zeros(len(draws),np.float64)
    for j,row in enumerate(draws):
        values=np.fromiter((d(a,b) for a,b in zip(row[x].tolist(),row[y].tolist())),
                           dtype=np.int64,count=len(x))
        z[j]=(np.add.reduceat(values,starts)/widths).mean()/SCALE
    assert abs(z[0]-observed[7])<1e-10
    rank=int(np.sum(z>=z[0]-1e-13))
    return dict(side=group,value=n,links=len(edges),ordered_pairs=len(starts),
                marker_sites=len(positions),site_pool=sum(map(len,slots.values())),
                raw=round(z[0],8),shuffled_mean=round(z[1:].mean(),8),rank=rank,
                out_of=len(z),p=rank/len(z),passes=int(rank/len(z)<=.01/3 and z[0]>0))

def main(raw,tmp,out):
    vals,f,w,info,site,b=dataset(raw,tmp)
    scores=np.loadtxt(tmp/'tested.csv',delimiter=',',skiprows=1,max_rows=364)
    assert set(scores[:,0])=={0}
    idx,spans=slices(tmp)
    result=[]
    for lang,select in [('ar',[(0,19),(1,19),(0,95),(1,95)]),('fa',[(2,95),(3,95)])]:
        d,books=prepare(raw,tmp,lang)
        for side,n in select:
            r,=scores[(scores[:,1]==side)&(scores[:,2]==n)]
            offset,count=map(int,r[3:5])
            v=compare(side,n,spans[offset:offset+count],d,site,info,w,r)
            print(v,flush=True)
            result.append(v)
    save(out/'specific.csv',result)

if __name__=='__main__':
    main(*map(Path,sys.argv[1:4]))
