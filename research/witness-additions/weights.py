"""Transfer fixed word and value scores to the alternative Arabic orders.
python3 -B weights.py OFFICIAL_XHTML OUTPUT   (after concordance.py)
"""
from collections import Counter
from itertools import combinations
from pathlib import Path
from math import log
import sys

import numpy as np
from gather_sites import HERE, read, write
sys.path.insert(0,str(HERE.parent/'hidden-words-order'))
from score import parse_source,read_parts,similarities,METHODS

N=99999
SEED=760602
ORDERS=['Standard','INBA36','Princeton22','Columbia']
METRICS=list(METHODS)+['address']


def matrices(source):
    ar=read_parts(parse_source('hidden_words',source))['ar']
    docs=[{w for w in body if len(w)>=4} for _,body in ar]
    freq=Counter(w for d in docs for w in d)
    weights={w:1+log((1+len(docs))/(1+df)) for w,df in freq.items()}
    mat={k:np.zeros((72,72)) for k in METRICS}
    for i,j in combinations(range(1,72),2):
        results=similarities(docs[i-1],docs[j-1],weights)
        results['address']=int(ar[i-1][0]==ar[j-1][0])
        for k,score in results.items():
            mat[k][i,j]=mat[k][j,i]=score
    return mat


def test(mats,name,order,section):
    a,b,c,d=order
    r=dict(witness=name,section=section,items=' '.join(map(str,order)))
    for key,mat in mats.items():
        value=mat[a,b]+mat[c,d]-mat[a,c]-mat[b,d]
        r[key]=round(float(value),10)
        r[key+'_choice']='tie' if abs(value)<1e-12 else 'observed' if value>0 else 'exchanged'
    return r


def compare(orders,mats):
    common=set.intersection(*(set(x) for x in orders.values()))
    rng=np.random.default_rng(SEED)
    for name,order in orders.items():
        x=np.asarray([i for i in order if i in common],dtype=int)
        trials=np.broadcast_to(x,(N,len(x))).copy()
        trials[:,1:-1]=rng.permuted(trials[:,1:-1],axis=1)
        assert np.all(np.sort(trials,axis=1)==np.sort(x)) and np.all(trials[:,[0,-1]]==x[[0,-1]])
        for k,m in mats.items():
            # Integer for address. Mean transition score for word statistics.
            f=1 if k=='address' else (len(x)-1)
            actual=m[x[:-1],x[1:]].sum()/f
            null=m[trials[:,:-1],trials[:,1:]].sum(1)/f
            worse=int(np.count_nonzero(null>=actual-1e-12))
            yield dict(witness=name,measure=k,common=len(x),first=int(x[0]),last=int(x[-1]),
                       links=len(x)-1,actual=round(float(actual),10),mean_null=round(float(null.mean()),10),
                       at_least=worse,permutations=N,p=(worse+1)/(N+1))


def main(path,out):
    mats=matrices(path)
    ranks=read(out/'ranks.csv')
    orders={k:[int(x['item']) for x in sorted((r for r in ranks if r[k]),key=lambda t:int(t[k]))]
            for k in ORDERS}
    tests=[]
    pairs=[]
    for k,x in orders.items():
        for i in range(0,len(x)-3,4):
            tests.append(test(mats,k,x[i:i+4],i+1))
        if k in ('INBA36','Princeton22'):
            for i in [10,34]:
                pairs.append(test(mats,k,x[i-1:i+3],i))
    for k in orders:
        results=[Counter(t[m+'_choice'] for t in tests if t['witness']==k) for m in METHODS]
        if k=='Standard':
            assert results[0]==Counter(observed=10,exchanged=3,tie=4)
        print(k,results)
    scores=list(compare(orders,mats))
    running=0
    for i,r in enumerate(sorted(scores,key=lambda r:r['p'])):
        running=max(running,min(1,r['p']*(len(scores)-i)))
        r['holm']=round(running,8)
    for name,rows in [('quartets',tests),('swaps',pairs),('weights',scores)]:
        write(out/(name+'.csv'),' '.join(rows[0]),rows)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
