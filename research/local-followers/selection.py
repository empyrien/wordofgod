"""Summarize the maximum search over every work per map.
Keep text in temporary storage. Use coordinates in public tables.
"""
import sys,csv,math
from pathlib import Path
import numpy as np
from maps import read,COUNT,save
from rebuild import FAMILIES,LANG,index
from calibration import SCALE

def measure(tmp,which,kind):
    x,a=index(tmp,kind)
    both=np.memmap(tmp/which/(kind+'-scores.i32'),dtype='<i4',mode='r').reshape(-1,2)
    bound=144 if which=='sequence'else 60
    assert len(a)==len(both) and both.max()<=bound*SCALE and both.min()>=-bound*SCALE
    pick=np.argmax(both,axis=1)
    n=np.bitwise_count(a[:,2])
    assert n.max()<=15 and n.min()>=12
    score=both.max(axis=1)/(np.sqrt(n.astype('f8'))*SCALE)
    return x,a,both,pick,score

def champions(doc,scores,a,begin,end,every=False):
    top={}
    if every:
        for i in range(begin,end):
            j,n=int(a[i,0]),int(a[i,1])
            r=(-scores[i],doc[j][0],n,int(a[i,3]),i)
            if j not in top or r<top[j]:top[j]=r
        return [r[-1]for r in sorted(top.values())]
    seg=scores[begin:end]
    mx=seg.max()
    t=np.flatnonzero(abs(seg-mx)<1e-12)+begin
    return [min(t.tolist(),key=lambda i:(doc[int(a[i,0])][0],int(a[i,1]),int(a[i,3])))]

def entry(z,i,value,which,meta,lang,both):
    p,kind,k,label,s,t=meta[int(z[0])]
    assert kind=='BH'and s<=z[3]<z[-1]<t-1
    return dict(work=p,catalogue=label,number=int(z[1]),start=int(z[3])+1-s,
                qualified=int(z[2]).bit_count(),ar=int(both[i,0]),fa=int(both[i,1]),
                model=LANG[int(lang[i])],score=round(float(value),10))

def main(raw,tmp,which):
    v,f,w,b,end,meta=read(raw,tmp)
    d=tmp/which
    ranks=[];selected=[];stats=[]
    for kind in FAMILIES:
        x,a,both,pick,score=measure(tmp,which,kind)
        maxima=[]
        for k,start,n,h in x:
            ids=champions(meta,score,a,start,start+n,k==0)
            if k==0:
                assert len(ids)==h
                if selected:
                    assert all(r['i']==i for r,i in zip(selected[:5],ids[:5]))
            for rank,i in enumerate(ids[:5 if k==0 else 1],1):
                r=entry(a[i],i,score[i],which,meta,pick,both)
                if rank==1:
                    maxima.append(score[i])
                    ranks.append(dict(family=kind,map=k,i=i,**r))
                if (kind==FAMILIES[0]and k==0)or 1<=k<=5:
                    selected.append(dict(family=kind,map=k,rank=rank,i=i,**r))
        assert len(maxima)==COUNT
        high=sum(p>=maxima[0]-1e-12 for p in maxima)
        stats.append(dict(family=kind,best=round(float(maxima[0]),10),
                         median=round(float(np.median(maxima)),10),rank=high,
                         out_of=COUNT,p=high/COUNT,passes=int(high<=COUNT//100 and maxima[0]>0)))
    assert len(selected)==15
    save(d/'maxima.csv',ranks)
    save(d/'selected.csv',selected)
    save(d/'test.csv',stats)
    print(*stats,sep='\n')

if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])
