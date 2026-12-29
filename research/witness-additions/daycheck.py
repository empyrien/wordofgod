"""Post-hoc denominator and preserved-join checks. Run after dervish.py."""
from collections import Counter
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path
import random
import sys

from dervish import P, documents, classify, sample
from gather_sites import read, write
from retained import evaluate, np


def edges(seq):
    return list(zip(seq,seq[1:]))


def main(raw,out):
    inputs = {i:classify(t,True)[1] for i,t in documents(raw).items()}
    order = tuple(int(r['i']) for r in sorted(read(out/'offsets.csv'),key=lambda r:int(r['alkan'])))
    counts = Counter(w for words in inputs.values() for w in set(words))
    bags = {i:{w for w in words if counts[w]<=5} for i,words in inputs.items()}
    shared = {i:len(bags[i]&bags[i+1]) for i in P[:-1]}
    possible, matched, frac = {},{},{}
    for row in read(out/'links.csv'):
        i,j = int(row['i']),int(row['j'])
        k = len(bags[i])*len(bags[j]) - int(row['same'])
        m = int(row['length'])
        assert k>0 and 0<=m<=k
        possible[i,j]=possible[j,i]=k
        matched[i,j]=matched[j,i]=m
        frac[i,j]=frac[j,i]=Fraction(m,k)
    def stats(perm):
        links=edges(perm)
        n=sum(possible[t] for t in links)
        m=sum(matched[t] for t in links)
        return n,m/n,sum(float(frac[t]) for t in links)/len(links)
    def overlap(q):
        return [shared[i] for i,j in edges(q) if j==i+1]
    g = random.Random(261211)
    obs=stats(order)
    assert sum(matched[t] for t in edges(order))==1087
    pools,subset=[],[]
    for _ in range(9999):
        q=sample(g,44)
        pools.append(stats(q))
        s=overlap(q)
        if len(s)==2:subset.append(sum(s))
    ref=[a+b for a,b in combinations(shared.values(),2)]
    goal=sum(overlap(order))
    ge=lambda p:sum(x>=goal for x in p)
    data=dict(labels=['available','pooled_fraction','per_join_fraction'],
              observed=obs, means=[sum(v)/len(v) for v in zip(*pools)],
              p=[(1+sum(x>=y-1e-12 for x in v))/10000 for v,y in zip(zip(*pools),obs)],
              shared_terms=goal,unconditional=[ge(ref),len(ref),ge(ref)/len(ref)],
              conditional=[ge(subset),len(subset),(ge(subset)+1)/(len(subset)+1)])
    decisions=[]
    for z,(i,j) in enumerate(edges(order)):
        choices=order[z+1:]
        best=max(frac[i,x] for x in choices)
        tied=[x for x in choices if frac[i,x]==best]
        decisions.append(dict(left=i,right=j,options=len(choices),
          correct_score=str(frac[i,j]),best_score=str(best),
          predictions=' '.join(str(x) for x in tied), credit=int(j in tied)/len(tied)))
    data['credit']=sum(r['credit'] for r in decisions)
    data['uniform_expected']=sum(1/r['options'] for r in decisions)
    write(out/'next.csv','left right options correct_score best_score predictions credit',decisions)
    rows=[]
    script={i:[s.replace('ي','ی').replace('ك','ک') for s in t] for i,t in inputs.items()}
    results=evaluate([('daystar',P,order,script)],np.random.default_rng(981478),rows)
    write(out/'retention.csv','study left right kept lexical abjad end_lexical end_abjad phrase',rows)
    write(out/'enrichment.csv','study total kept measure kept_mean broken_mean difference method draws at_least p holm',results)
    (out/'diagnosis.json').write_text(json.dumps(data,indent=2)+'\n')


if __name__=='__main__':main(*map(Path,sys.argv[1:]))
