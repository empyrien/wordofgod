"""Robustness of comparisons between complete arrangements of the same units.
python3 -B neighbors.py OFFICIAL_XHTML OUTPUT
"""
from collections import Counter,defaultdict
from itertools import combinations
from math import log
from pathlib import Path
import sys

from weights import ORDERS,N,read_parts,parse_source,matrices,similarities,read,write,np


def orders(out):
    ranks=read(out/'ranks.csv')
    keep=[r for r in ranks if all(r[k] for k in ORDERS)]
    return {k:[int(x['item']) for x in sorted(keep,key=lambda t:int(t[k]))] for k in ORDERS}


def avg(ids,mat):
    return mat[ids[:-1],ids[1:]].mean()


def remove(labels,mat,mat_drop):
    results=[]
    standard=labels['Standard']
    tests=[('complete',[]),('frequent-words',[]),('prior-example',[9,10,11,12])]
    tests.extend(('omit-one',[j]) for j in standard)
    tests.extend(('omit-five',standard[j:j+5]) for j in range(len(standard)-4))
    for name,removed in tests:
        m=mat_drop if name=='frequent-words' else mat
        x={k:avg([j for j in z if j not in removed],m) for k,z in labels.items()}
        diff=x['Standard']-max(x[k] for k in ORDERS[1:])
        results.append(dict(removal=name,skip=' '.join(map(str,removed)),
                            **{k:round(float(v),10) for k,v in x.items()},gap=round(float(diff),10)))
    return results


def relabel(labels,mats,bands):
    standard=labels['Standard']
    rng=np.random.default_rng(760604)
    rows=[]
    for scheme in ['any','address-size']:
        pools=defaultdict(list)
        for j in standard:
            if j in (1,2,71):continue
            key=bands[j] if scheme!='any' else 'all'
            pools[key].append(j)
        fixed=len(standard)-sum(len(p) for p in pools.values() if len(p)>1)
        outcomes=defaultdict(list)
        for i in range(0,N,5000):
            take=min(5000,N-i)
            schedule=np.broadcast_to(np.arange(72),(take,72)).copy()
            for a in pools.values():
                schedule[:,a]=rng.permuted(schedule[:,a],axis=1)
            assert np.all(np.sort(schedule[:,standard],axis=1)==standard)
            for k in ['lexical','abjad']:
                m=mats[k]
                draws=[]
                for ids in labels.values():
                    z=schedule[:,ids]
                    draws.append(m[z[:,:-1],z[:,1:]].mean(axis=1))
                outcomes[k].append(draws[0]-np.max(draws[1:],axis=0))
        for k,values in outcomes.items():
            m=mats[k]
            observed=avg(standard,m)-max(avg(labels[x],m) for x in ORDERS[1:])
            null=np.concatenate(values)
            assert len(null)==N
            count=int((null>=observed-1e-12).sum())
            rows.append(dict(metric=k,scheme=scheme,fixed=fixed,sets=len(pools),
                             observed=round(float(observed),10),mean=round(float(null.mean()),10),
                             above=count,trials=N,p=(count+1)/(N+1)))
    last=0
    for j,r in enumerate(sorted(rows,key=lambda r:r['p'])):
        last=max(last,min(1,(len(rows)-j)*r['p']))
        r['holm']=round(last,8)
    return rows


def reverse_exact(labels,m):
    # Compare only the links which can change. Within-block links do not
    # change because the metric is symmetric. The last complete block links
    # to the FIRST unused word, not the last endpoint of the work.
    out=[]
    for name,a in labels.items():
        groups=[a[j:j+3] for j in range(1,len(a)-3,3)]
        assert len(groups)==21 and len(a)==67 and len(groups[-1])==3
        stop=a[1+3*len(groups)]
        left=np.array([[g[0],g[-1]] for g in groups])
        right=left[:,::-1]
        def run(bits):
            value=m[a[0],left[0,bits[:,0]]]
            for i in range(len(groups)-1):
                value+=m[right[i,bits[:,i]],left[i+1,bits[:,i+1]]]
            value+=m[right[-1,bits[:,-1]],stop]
            return value
        observed=run(np.zeros((1,len(groups)),dtype=int))[0]
        assert abs(observed-sum(m[a[j],a[j+1]] for j in range(0,64,3)))<1e-12
        z=1<<len(groups)
        ties=greater=0
        for j in range(0,z,32768):
            v=run((np.arange(j,j+32768)[:,None]>>np.arange(len(groups)))&1)
            greater+=int(np.count_nonzero(v>observed+1e-12))
            ties+=int(np.count_nonzero(np.abs(v-observed)<=1e-12))
        out.append(dict(witness=name,blocks=len(groups),boundaries=len(groups)+1,
                        actual_sum=round(float(observed),10),trials=z,greater=greater,ties=ties,
                        tail=round((greater+ties)/z,9)))
    return out


def main(path,out):
    ar=read_parts(parse_source('hidden_words',path))['ar']
    labels=orders(out)
    mats=matrices(path)
    m=mats['lexical']
    links=[]
    docs={i:{w for w in b if len(w)>=4} for i,(a,b) in enumerate(ar,1)}
    freq=Counter(w for t in docs.values() for w in t)
    weights={w:1+log((1+len(docs))/(1+n)) for w,n in freq.items()}
    omit=set(sorted(freq,key=lambda w:(-freq[w],w))[:10])
    drop=m.copy()
    for i,j in combinations(docs,2):
        drop[i,j]=drop[j,i]=similarities(docs[i]-omit,docs[j]-omit,weights)['lexical']
    for k,a in dict(**labels,Published71=list(docs)).items():
        for i,j in zip(a,a[1:]):
            links.append(dict(witness=k,first=i,second=j,shared=len(docs[i]&docs[j]),
                              lexical=round(float(m[i,j]),10),abjad=round(float(mats['abjad'][i,j]),10),
                              no_top_ten=round(float(drop[i,j]),10)))
    buckets=defaultdict(list)
    for i in labels['Standard']:
        buckets[tuple(ar[i-1][0])].append(i)
    bands={}
    for h,ids in buckets.items():
        for n,i in enumerate(sorted(ids,key=lambda t:(len(docs[t]),t))):
            bands[i]=(h,int(n>=len(ids)//2))
    deletions=remove(labels,m,drop)
    contrast=relabel(labels,mats,bands)
    flips=reverse_exact(labels,m)
    for key in ['omit-one','omit-five','frequent-words','prior-example']:
        a=[r['gap'] for r in deletions if r['removal']==key]
        print(key,min(a),max(a))
    for name,rows in [('links',links),('deletions',deletions),('contrast',contrast),('flips',flips)]:
        write(out/(name+'.csv'),' '.join(rows[0]),rows)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
