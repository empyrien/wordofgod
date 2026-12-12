"""Test ordering of names against morphology v0.4 from the Quranic Arabic Corpus."""
from collections import defaultdict
from itertools import product
from orders import HERE,save,load,normalize,Path,re,hashlib,argparse
import numpy as np


CHECK='a1d12923815341face765083805d2148ed2d9f5cc3f7d6665219d887675d8c46'
AR=dict(zip('AbtvjHxd*rzs$SDTZEgfqklmnhwy','ابتثجحخدذرزسشصضطظعغفقكلمنهوي'))
FOLD=str.maketrans('ؤئء','ااا')
N=99999


def triples(folder):
    short=dict(load(folder,['BB00016']))['BB00016']
    table=[]
    for u in range(1,20):
        for g in range(1,20):
            n=46+20*(u-1)+g
            word,=re.findall(r'(?<!\S)قل الله (\S+) فوق(?= |$)',normalize(short[n-1]))
            w=word.translate(FOLD)
            table.append((u,g,n,word,w[1:]if len(w)==4 and w[0]=='ا'else ''))
    return table


def index(path):
    raw=path.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==CHECK
    loc=defaultdict(list)
    allverses=set()
    for line in raw.decode().splitlines():
        if not line.startswith('('):continue
        u,v,i,z=map(int,line.split(')')[0][1:].split(':'))
        allverses.add((u,v))
        m=re.search(r'ROOT:([^|\s]+)',line)
        if m:
            token=''.join(AR[x]for x in m[1])
            loc[u,v].append((i,token))
    assert len(allverses)==6236
    return loc


def database(records,table):
    keys={v[-1]for v in table}-{''}
    obs=[defaultdict(list)for _ in range(3)]
    for (u,v),row in records.items():
        for i,x in row:
            if x not in keys:continue
            for j,y in row:
                if j<=i or y==x or y not in keys:continue
                obs[1][x,y].append([u,v,i,j])
                if j==i+1:
                    obs[0][x,y].append([u,v,i,j])
                    for p,z in row:
                        if p==i+2 and z in keys and z!=y:obs[2][x,y,z].append([u,v,i,j,i+2])
    return obs


def evaluate(table,obs):
    idx={k:i for i,k in enumerate(sorted(set(t[-1]for t in table)))}
    n=len(idx)
    matrix=np.array([idx[t[-1]]for t in table]).reshape(19,19)
    look=[np.zeros((n,)*(2+(k==2)),dtype=bool)for k in range(3)]
    sites=[]
    for k,d in enumerate(obs):
        for event in d:look[k][tuple(idx[x]for x in event)]=True
    def counts(t):
        a,b=t[...,:-1],t[...,1:]
        return np.stack([look[0][a,b].sum(-1),look[1][a,b].sum(-1),
                         look[2][a[...,:-1],b[...,:-1],b[...,1:]].sum(-1)],axis=-1)
    for u in range(19):
        for g in range(18):
            for k,d in enumerate(obs):
                if k==2 and g==17:continue
                roots=tuple(t[-1]for t in table[19*u+g:19*u+g+2+(k==2)])
                if roots in d:sites.append([u+1,g+1,k,list(roots),d[roots]])
    f=counts(matrix)
    r=counts(matrix[:,::-1])
    x=np.delete(matrix,9,axis=0)
    base=counts(x).sum(0)
    rev=counts(x[:,::-1]).sum(0)
    diff=counts(x) - counts(x[:,::-1])
    flips=np.array(list(product((-1,1),repeat=len(x))),dtype=np.int8)
    ties=(flips@diff>=diff.sum(0)).sum(0)
    controls={}
    rng=np.random.default_rng(43355)
    for common in (False,True):
        runs=[]
        for start in range(0,N,500):
            z=min(500,N-start)
            perms=rng.random((z,1 if common else len(x),19)).argsort(axis=2)
            sim=np.take_along_axis(x[None,:,:],perms,axis=2)
            runs.append(counts(sim).sum(axis=1))
        runs=np.concatenate(runs)
        num=(runs>=base).sum(0)
        controls['common'if common else 'independent']=dict(n=N,at_least=num.tolist(),sums=runs.sum(0).tolist(),
                                                    rank=((num+1)/(N+1)).tolist())
    return dict(table=table,sites=sites,per_unit=f.tolist(),reverse_by_unit=r.tolist(),
                actual=base.tolist(),reverse=rev.tolist(),flips=[len(flips),ties.tolist()],nulls=controls)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('collection',type=Path)
    p.add_argument('morphology',type=Path)
    p.add_argument('--write',action='store_true')
    a=p.parse_args()
    table=triples(a.collection)
    results=evaluate(table,database(index(a.morphology),table))
    print({k:v for k,v in results.items()if k not in ('sites','table')})
    save('roots.json',results,a.write)
