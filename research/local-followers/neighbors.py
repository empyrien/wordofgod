"""Codex comparator. Empirical log odds of neighbors against a one-word omission.

Every triple a b c contributes its two natural edges as positives and two copies
of a c as negatives. The classes only back off the exact-pair estimate. The
program measures local compatibility, not truth, novelty, or meaning.
"""
from collections import Counter
from math import log
from functools import cache

def make_join(train):
    freq=Counter(x for row in train for x in row.split())
    top={t for t,n in freq.most_common(400)}
    def edge(x):
        if x in top:return ('common',x)
        return x[:1],x[-1:],min(5,len(x))
    def start(x):
        return ('common',x)if x in top else ('begin',x[:2],len(x)>4)
    def end(x):
        return ('common',x)if x in top else ('end',x[-2:],len(x)>4)
    tables=[{}, {}, {}, {}]
    @cache
    def encode(x):
        assert x
        key=[x,edge(x),start(x),end(x)]
        ids=[d.setdefault(t,len(d))for t,d in zip(key,tables)]
        assert max(ids)<(1<<21)
        return tuple(i<<21 for i in ids),tuple(ids)
    exact=(0,0)
    different=((1,1),(2,3),(3,2))
    registers=[]
    for l,r in (exact,*different):
        plus=Counter();minus=Counter()
        for sentence in train:
            a=[encode(x)for x in sentence.split()]
            if len(a)<3:continue
            left=[x[0][l]for x in a]
            right=[x[1][r]for x in a]
            plus.update(x|y for x,y in zip(left[:-2],right[1:-1]))
            plus.update(x|y for x,y in zip(left[1:-1],right[2:]))
            minus.update(x|y for x,y in zip(left[:-2],right[2:]))
        if (l,r)!=exact:
            # Store deviations from 1/2, with six neutral pairs per class.
            vals={}
            for k in plus.keys()|minus.keys():
                yes=plus[k];no=2*minus[k]
                if yes!=no:vals[k]=(yes-no)/(yes+no+6)
            registers.append(vals)
        else:
            hits=plus;misses=minus
    a1,a2,a3=registers
    def score(a,b):
        x=encode(a)[0];y=encode(b)[1]
        key=x[0]|y[0]
        avg=.5*a1.get(x[1]|y[1],0)+.25*a2.get(x[2]|y[3],0)+.25*a3.get(x[3]|y[2],0)
        # Four pseudo-observations from the class mixture.
        pos=hits.get(key,0)+2*(1+avg)
        neg=2*misses.get(key,0)+2*(1-avg)
        return max(-4.,min(4.,log(pos/neg)))
    return score

if __name__=='__main__':
    d=make_join(['الف باء جيم']*40)
    assert d('الف','باء')>0>d('الف','جيم')
    assert d('نامشخص','غيرمتوقع')==0
