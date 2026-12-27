"""Link a report to the next quotation, keeping intact runs out of the order score.
Shared routines for asked-order-plan.md. No access to guessed target text.
"""
import sys,random
import numpy as np
from math import log
from collections import Counter,defaultdict
from pathlib import Path
from asked_high import alt,cases,method,read,write,digest,sha256

GAP_BINS=[1,2,3,5,10,20,50,100]
SEED=27149
SHUFFLES=999


def rng(label):
    return np.random.default_rng([SEED,int(sha256(label.encode()).hexdigest()[:15],16)])


def chosen(raw,book,out):
    for r,v,a,b in cases(raw,book,out):
        assert r['one_err']==r['zero_err']==0
        tag=f"{r['panel']}.{r['pin']}.{r['id']}"
        yield tag,r,v


def train_books(raw):
    meta=read(raw/'records.csv')
    bad={r['family'] for r in meta if r['panel']in ('BB','BH')}
    keep={}
    for m in meta:
        h=m['pin'];g=m['family']
        if m['panel']=='AB' and g not in bad:
            k=-int(m['words']),h,int(m['split'])
            keep[g]=min(k,keep.get(g,k))
    want={h:i for n,h,i in keep.values()}
    with (raw/'forms.tsv').open()as f:
        for l in f:
            if l[:7]not in want:continue
            h,p,*w=l.split()
            if w:yield want[h],h,p,[t if n else ''for t,n in (alt(s,1)for s in w)]


class Model:
    def __init__(self,raw):
        self.unigram=Counter()
        self.out=defaultdict(Counter)
        self.held=[]
        books=set()
        for k,h,p,w in train_books(raw):
            if k==4:
                if len(w)>=12 and all(w):self.held.append((h,p,w))
                continue
            books.add(h)
            self.unigram.update(t for t in w if t)
            for a,b in zip(w,w[1:]):
                if a and b:self.out[a][b]+=1
        self.n=sum(self.unigram.values())
        self.denom=self.n+.5*(len(self.unigram)+1)
        self.tot={t:sum(f.values())for t,f in self.out.items()}
        self.null={t:round(log(12/(n+12))*1e6)for t,n in self.tot.items()}
        print('training',len(books),self.n,len(self.unigram),sum(self.tot.values()),
              'held',len(self.held),max(len(w)for h,p,w in self.held),flush=True)

    def value(self,a,b):
        p=(self.unigram[b]+.5)/self.denom
        return round(log((self.out.get(a,{}).get(b,0)/p+12)/(self.tot.get(a,0)+12))*1e6)

    def matrix(self,words):
        # Only words that can be in this answer are needed.
        key={s:j for j,s in enumerate(dict.fromkeys(words))}
        n=len(key)
        a=np.array([key[t]for t in words],np.int32)
        v=np.empty((n,n),np.int32)
        for t,i in key.items():
            v[i,:]=self.null.get(t,0)
            following=self.out.get(t,{})
            near=key if len(key)<len(following)else following
            for s in near:
                if s in key and s in following:v[i,key[s]]=self.value(t,s)
        return a,v


def gaps(ix):
    return np.bincount(np.searchsorted(GAP_BINS,np.diff(ix)),minlength=len(GAP_BINS)+1)


def edges(ix):
    ix=np.asarray(ix,dtype=np.int32)
    if not len(ix):return ix,ix
    b=np.where(np.diff(ix)>1)[0]
    return ix[np.r_[0,b+1]],ix[np.r_[b,len(ix)-1]]


def report_id(r):
    return r['panel']+'.'+r['pin']+'.'+str(r['id'])


def strata(groups,ix,universe):
    pools=defaultdict(list);needed=Counter(groups[i]for i in ix)
    for i in universe:pools[groups[i]].append(i)
    g=[(np.array(pools[k],np.int32),n)for k,n in needed.items()]
    assert all(len(v)>=n>0 for v,n in g)
    return g


def permuted(r,a,n):
    return r.permuted(np.broadcast_to(a,(n,len(a))),axis=1)


def markers(r,z,n):
    if not z:return np.empty((n,0),np.int32)
    a=np.column_stack([np.broadcast_to(v,(n,k)) if len(v)==k else permuted(r,v,n)[:,:k]for v,k in z])
    a.sort(axis=1)
    return a


def link(a,v,ix):
    x,y=edges(ix)
    return float(np.mean(v[a[y[:-1]],a[x[1:]]])) if len(x)>1 else 0.


def all_pairs(a,v,ix):
    if len(ix)<2:return 0.
    t=a[ix];return float(v[t[:-1],t[1:]].mean())


def joins(a,v,seq,start_only=False):
    if seq.shape[1]<2:return np.zeros(len(seq))
    # At a gap take the last word on the left and the first on the right.
    next_run=np.diff(seq,axis=1)>1
    left=seq[:,:-1]
    if start_only:
        first=np.empty_like(seq);first[:,0]=seq[:,0]
        first[:,1:]=np.where(next_run,seq[:,1:],-1)
        left=np.maximum.accumulate(first,axis=1)[:,:-1]
    data=v[a[left],a[seq[:,1:]]]
    return np.sum(data*next_run,axis=1)/np.maximum(1,next_run.sum(axis=1))


def scramble(a,v,ix,randoms,n):
    start,end=edges(ix)
    if len(start)<2:return np.zeros(n)
    p=permuted(randoms,np.arange(len(start),dtype=np.int32),n)
    return v[a[end[p[:,:-1]]],a[start[p[:,1:]]]].mean(axis=1)


def whole_shuffle(a,v,ix,randoms,n):
    if len(ix)<2:return np.zeros(n)
    z=permuted(randoms,a[ix],n)
    return v[z[:,:-1],z[:,1:]].mean(axis=1)


def direct(x):
    e=set()
    for t,_ in x:
        e.add('ال'+t)
        if t.endswith('ي'):e.add(t[:-1])
        if t.endswith('ك'):e.add(t[:-1]+'ي')
    return e


def local_checks():
    method._test()
    groups=[0,1,2,1,2,1,0,0,2,1,1,2,2]
    ix=[0,2,3,4,8,9,11];wanted=Counter(groups[i]for i in ix)
    z=strata(groups,ix,range(len(groups)))
    v=np.arange(len(groups)**2).reshape(len(groups),-1)**2
    a=np.arange(len(groups),dtype='i')
    samples=markers(rng('synthetic'),z,127)
    assert len(samples)==127 and (np.diff(samples,axis=1)>0).all()
    naive=lambda t:sum(v[i,j]for i,j in zip(t,t[1:])if j>i+1)/max(1,sum(
                      j>i+1 for i,j in zip(t,t[1:])))
    for t,b,c in zip(samples,joins(a,v,samples),joins(a,v,samples,True)):
        assert Counter(groups[i]for i in t)==wanted
        assert b==naive(t)==link(a,v,t)
        f=edges(t)[0]
        assert c==naive(f)
    assert link(a,v,[4,5,6,7])==0
    assert tuple(edges(ix)[0])==(0,2,8,11) and tuple(edges(ix)[1])==(0,4,9,11)
    assert direct([('بيت',1),('ربك',2),('حكمي',3)]) >= {'البيت','ربي','حكم'}


if __name__=='__main__':local_checks()
