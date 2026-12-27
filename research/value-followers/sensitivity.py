"""Measure detection among all eligible competitors, on the original fixed site graph.
python3 -B sensitivity.py RAW PRIVATE OUT [--claude]
"""
from collections import defaultdict
from bisect import bisect_right
from functools import lru_cache
from random import Random
from math import sqrt,fsum
from pathlib import Path
import numpy as np
import sys

from coverage import save, GROUPS
from specific import prepare, SCALE, matrix
from assign import ALPHA,ALIAS
from long import dataset
from transfer import tables,stats
from pair_ids import slices

class TooLong(Exception):pass

def sample(books):
    @lru_cache(maxsize=3000)
    def options(n):
        ix=[];total=0
        for z in books:
            total+=max(0,len(z)-n+1)
            ix.append(total)
        return ix
    def draw(n,rng):
        ends=options(n)
        if not ends[-1]:raise TooLong(n)
        p=rng.randrange(ends[-1])
        i=bisect_right(ends,p)
        start=p-(ends[i-1]if i else 0)
        out=books[i][start:start+n].tolist()
        assert len(out)==n
        return out
    return draw

def ranks(delta,w,z,starts=None):
    if starts is None:starts=matrix(z,w)
    widths=np.diff(np.r_[starts,len(z)])
    values=np.add.reduceat(delta,starts)/(4*SCALE*widths)
    grouped=defaultdict(list)
    for e,a in zip(z[starts],values):
        for i in e:grouped[w[i]].append(a)
    total=fsum(values)
    smallest=min((total-fsum(part))/(len(values)-len(part)) for part in grouped.values())
    return total/sqrt(len(values)),smallest

def plant(r,vals,edges,baseline,info,w,score,draw,rng,ends):
    _,g,n,offset,size,count=map(int,r[:6])
    z=edges[offset:offset+size]
    starts=matrix(z,w)
    assert len(starts)==count
    base=baseline[offset:offset+size].astype(np.int64)
    original,low=ranks(base,w,z,starts)
    assert abs(original-r[10])<1e-8 and abs(low-r[11])<1e-8
    altered=base.copy();partial=base.copy();scrambled=base.copy()
    change={};supplied=0;used=0
    for q,(i,j) in enumerate(z):
        key=bisect_right(ends,i)
        if key not in change:
            group,p,f,s,t=info[key]
            assert group==GROUPS[g] and s<=i<j<t
            pos=np.flatnonzero(vals[w[s:t]]==n)+s
            actual=draw(len(pos),rng)
            other=actual.copy();rng.shuffle(other)
            flag=rng.random()<.25
            used+=flag;supplied+=len(pos)
            change[key]=(dict(zip(pos,actual)),dict(zip(pos,other)),flag)
        y,z2,take=change[key]
        old=score(int(w[i+1]),int(w[j+1]))
        diff=4*(score(y[i],y[j])-old)
        altered[q]+=diff
        if take:partial[q]+=diff
        scrambled[q]+=4*(score(z2[i],z2[j])-old)
    assert len(change)==r[6]
    return [ranks(a,w,z,starts)for a in (altered,partial,scrambled)],supplied,len(change),used

def power(root,lang,group,data,inventory,score,books,mode):
    v,f,w,info,site,b=inventory
    ends=[t for _,_,_,s,t in info]
    idx,edges=slices(root)
    adj=np.memmap(root/'adj.i32',dtype='<i4',mode='r')
    assert len(adj)==len(edges)
    codes=np.fromfile(root/'assign.u32','<u4').reshape(-1,28)
    # Count only current word forms with valid initial assignments.
    where={c:i for i,c in enumerate(ALPHA)}
    chars=[[where[c] for c in t.translate(ALIAS)]if v[i]>=0 else []for i,t in enumerate(f)]
    letters=np.zeros((len(f),28),np.int16)
    for i,row in enumerate(chars):
        for j in row:letters[i,j]+=1
    ref=[];trials=[]
    for k,x,y in stats(data,group):
        ref.append(y[np.argmax(x[:,10]),10])
        if 0<k<=100:trials.append((k,x,y))
    ref=np.array(ref)
    assert len(ref)==1000 and len(trials)==100
    draw=sample(books)
    for k,x,y in trials:
        rng=Random(48107+group*7001+k)
        p=rng.randrange(len(x))
        n=int(x[p,2])
        vals=letters@codes[k].astype(np.int16)
        try:
            xx,lx,nx,ux=plant(x[p],vals,edges,adj,info,w,score,draw,rng,ends)
            yy,ly,ny,uy=plant(y[p],vals,edges,adj,info,w,score,draw,rng,ends)
        except TooLong as e:
            for condition in ('all','quarter','scramble'):
                yield dict(language=lang,reference=mode,trial=k,value=n,plant=condition,
                           competing=len(x),words_src='',words_test='',works_src='',works_test='',
                           changed_src='',changed_test='',selected='',discover='',transfer='',
                           minimum='',rank='',success='',unavailable_length=e.args[0])
            continue
        for condition,(a,low_a),(b,low_b) in zip(('all','quarter','scramble'),xx,yy):
            first=x[:,10].copy()
            first[p]=a
            selected=np.argmax(first)==p
            rank=1+int(np.sum(np.delete(ref,k)>=b-1e-12))
            success=selected and a>0 and b>0 and low_b>0 and rank<=5
            yield dict(language=lang,reference=mode,trial=k,value=n,plant=condition,
                       competing=len(x),words_src=lx,words_test=ly,works_src=nx,works_test=ny,
                       changed_src=ux if condition=='quarter'else nx,
                       changed_test=uy if condition=='quarter'else ny,
                       selected=int(selected),discover=round(a,8),transfer=round(b,8),
                       minimum=round(low_b,8),rank=rank,success=int(success),unavailable_length='')

def main(raw,tmp,out):
    inventory=dataset(raw,tmp)
    rows=[];totals=[]
    for g,lang in ((0,'ar'),(2,'fa')):
        score,books=prepare(raw,tmp,lang)
        for r,mode in ((tmp,'grouped'),(tmp/'fixed','fixed')):
            data=tables(r)
            z=list(power(r,lang,g,data,inventory,score,books,mode))
            for c in ('all','quarter','scramble'):
                m=[x for x in z if x['plant']==c]
                assert len(m)==100
                totals.append(dict(language=lang,reference=mode,plant=c,n=len(m),
                   unavailable=sum(x['success']=='' for x in m),
                   selected=sum(x['selected'] or 0 for x in m),passed=sum(x['success'] or 0 for x in m)))
                print(totals[-1],flush=True)
            rows.extend(z)
    save(out/'sensitivity.csv',rows)
    save(out/'power.csv',totals)

if __name__=='__main__':
    main(*map(Path,sys.argv[1:4]))
