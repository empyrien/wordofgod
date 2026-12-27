"""Rebuild sampled link graphs and scores directly, then cross-read the two nominations.
python3 -B audit.py RAW PRIVATE OUT [--claude]
python3 -B audit.py --cross OUT
"""
from collections import Counter,defaultdict
from functools import cache
from fractions import Fraction
from itertools import pairwise
from pathlib import Path
import math,csv,sys
import numpy as np
from assign import ALPHA,ALIAS,WEIGHTS
from coverage import GROUPS,save
from long import dataset
from pair_ids import slices
from specific import prepare
from transfer import tables

def rebuild(vals,forms,w,site,info):
    @cache
    def distinct(x,y):
        a,b=Counter(forms[x]),Counter(forms[y])
        return a!=b and sum((a&b).values())<3
    edges=defaultdict(list)
    works=defaultdict(set)
    for g,pin,k,s,t in info:
        if g not in GROUPS:continue
        side=GROUPS.index(g)
        bins=defaultdict(list)
        for i,x in enumerate(w[s:t].tolist(),s):
            n=vals[x]
            if 0<n<=361:bins[n].append(i)
        for n,ids in bins.items():
            for a,b in pairwise(ids):
                if b-a>=10 and site[a] and site[b] and distinct(w[a],w[b]):
                    edges[side,n].append((a,b))
                    works[side,n].add(pin)
    ok=set()
    for key,p in edges.items():
        pairs={(w[i],w[j])for i,j in p}
        if len(pairs)<20 or len(works[key])<5:continue
        if 2*max(Counter(z for pair in pairs for z in pair).values())<=len(pairs):
            ok.add(key)
    return {k:p for k,p in edges.items()if k in ok and (k[0]^1,k[1])in ok}

def evaluate(p,w,other,d):
    # Independent arithmetic on integer scores. Unite the four alternatives per site pair.
    tally=defaultdict(list)
    def at(i,j):return d(int(w[i+1]),int(w[j+1]))
    for i,j in p:
        score=4*at(i,j)-sum(at(a,b)for a,b in zip(other[i],other[j]))
        tally[w[i],w[j]].append(score)
    votes={k:Fraction(sum(r),4000000*len(r))for k,r in tally.items()}
    def remaining(x):
        sub=[q for pair,q in votes.items()if x not in pair]
        return sum(sub)/len(sub)
    return (len(votes),sum(votes.values())/math.sqrt(len(votes)),
            float(min(remaining(x)for x in set(t for pair in votes for t in pair))))

def check(raw,tmp,out):
    v,f,w,info,site,b=dataset(raw,tmp)
    other=np.memmap(tmp/'other.u32','<u4','r').reshape(-1,4)
    docs=np.empty(len(w),'i')
    for m,(_,_,_,s,t)in enumerate(info):docs[s:t]=m
    for side in GROUPS:
        dest=np.flatnonzero(site & np.array([g==side for g,*_ in info])[docs])
        pool=other[dest]
        assert np.all(w[dest,None]==w[pool])
        assert np.all(docs[dest,None]!=docs[pool])
        assert np.all(site[pool]) and np.all(np.isin(pool,dest))
    entries=[]
    for name,base in (('grouped',tmp),('fixed',tmp/'fixed')):
        weights=np.fromfile(base/'assign.u32','<u4').reshape(-1,28)
        assert len(set(map(tuple,weights)))==len(weights)==1000
        assert np.all(np.sort(weights)==WEIGHTS)
        idx,span=slices(base)
        data=tables(base)
        for key in (0,137,999):
            mapping=dict(zip(ALPHA,weights[key].tolist()))
            vals=[sum(mapping[c]for c in t.translate(ALIAS))if v[x]>=0 else 0
                  for x,t in enumerate(f)]
            if not key:assert all(a==max(0,b)for a,b in zip(vals,v))
            p=rebuild(vals,f,w,site,info)
            rows={(int(r[1]),int(r[2])):r for r in data[data[:,0]==key]}
            assert set(p)==set(rows)
            for k,links in p.items():
                off,n=map(int,rows[k][3:5])
                assert n==len(links)
                assert set(links)==set(map(tuple,span[off:off+n].tolist()))
                if key or name=='grouped':entries.append((name,key,k,links,rows[k]))
            print(name,key,len(p),'cells confirmed',flush=True)
    scores=[]
    for g,lang in ((0,'ar'),(2,'fa')):
        d,_=prepare(raw,tmp,lang)
        for name,key,(side,n),links,row in entries:
            if side not in (g,g+1):continue
            count,a,b=evaluate(links,w,other,d)
            assert count==row[5] and abs(a-row[10])<1e-10 and abs(b-row[11])<1e-10
            if not key:
                scores.append(dict(language=lang,side=GROUPS[side],number=n,statistic=a,low=b))
        print(lang,'scores confirmed',flush=True)
    assert len(scores)==364
    save(out/'audit.csv',scores)

def cross(out):
    rows=[]
    for name,folder in [('primary',out),('replica',out/'replica')]:
        for r in csv.DictReader((folder/'transfer.csv').open()):
            if r['condition']!='grouped':continue
            lang=r['language']
            for judge,d in [('primary',out),('replica',out/'replica')]:
                a,b=[v for v in csv.DictReader((d/'audit.csv').open())
                     if v['language']==lang and v['number']==r['number']]
                if judge==name:assert abs(float(r['transfer'])-float(b['statistic']))<1e-10
                rows.append(dict(language=lang,number=r['number'],chosen_by=name,
                          scored_by=judge,first=round(float(a['statistic']),8),
                          test=round(float(b['statistic']),8),drop=round(float(b['low']),8)))
    save(out/'cross.csv',rows)

if __name__=='__main__':
    if sys.argv[1]=='--cross':cross(Path(sys.argv[2]))
    else:check(*map(Path,sys.argv[1:4]))
