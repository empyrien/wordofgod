"""Independent, very small language model. See read-in-order-plan.md.
python3 -B sequence_cost.py COLLECTION TRIAL OUT.json
No inputs runs examples only. No scoring depends on the reader judgments.
"""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from math import log,fsum
from pathlib import Path
import sys
from read_order import sample
from order_check import VERSIONS,put,encoded
import packet as p
import study as s


@lru_cache(maxsize=300000)
def chunk_words(t):
    return tuple(p.show(w.written) if w.normal!=s.END else None for w in s.spell(t))


def runs(paragraphs):
    a=[]
    for _,line in paragraphs:
        for j,part in enumerate(s.OMISSION.split(line)):
            if j and a:
                yield a
                a=[]
            for t in part.split():
                for w in chunk_words(t):
                    if w is None:
                        if a:
                            yield a
                            a=[]
                    else:
                        a.append(w)
    if a:
        yield a


class Counts:
    def __init__(self,wanted):
        self.want2=set()
        self.want3=set()
        for words in wanted:
            self.want2.update(zip(words,words[1:]))
            self.want3.update(zip(words,words[1:],words[2:]))
        self.freq=Counter()
        self.pair=Counter()
        self.triple=Counter()
        self.one_context=Counter()
        self.two_context=Counter()
        self.size=self.runs=0

    def add(self,a):
        self.freq.update(a)
        self.one_context.update(a[:-1])
        self.size+=len(a)
        self.runs+=1
        for j,x in enumerate(zip(a,a[1:])):
            if x in self.want2:
                self.pair[x]+=1
                if j+2<len(a):
                    self.two_context[x]+=1
                    y=x+(a[j+2],)
                    if y in self.want3:
                        self.triple[y]+=1

    def score(self,a):
        v=len(self.freq)+1
        costs=[]
        numerator=Fraction(1)
        details=[]
        for j,w in enumerate(a):
            # No unknown type has been observed, so any count with it is zero.
            num=self.freq[w]
            prob=Fraction(num+1,self.size+v)
            seen=[num,None,None]
            if j:
                left=a[j-1]
                bigram=(left,w)
                assert bigram in self.want2
                seen[1]=self.pair[bigram]
                prob=(seen[1]+10*prob)/(self.one_context[left]+10)
            if j>=2:
                trigram=tuple(a[j-2:j+1])
                context=trigram[:2]
                assert trigram in self.want3
                seen[2]=self.triple[trigram]
                prob=(seen[2]+10*prob)/(self.two_context[context]+10)
            assert 0<prob<=1
            numerator*=prob
            costs.append(-log(prob))
            details.append([j+1,w if num else '<unk>',*seen,costs[-1]])
        n=len(a)
        return numerator,dict(length=n,unseen=sum(r[2]==0 for r in details),
                              pairs=sum(bool(r[3]) for r in details),triples=sum(bool(r[4]) for r in details),
                              cost=fsum(costs)/n,rows=details)


def check():
    a=['a','b','c']
    b=['b','a','c']
    c=Counts([a,b,['a','x','y']])
    c.add(a)
    c.add(['a','b'])
    c.add(['c'])
    assert c.triple['a','b','c']==1
    assert c.two_context['a','b']==1 and c.one_context['b']==1
    assert c.pair['b','c']==1 and c.pair['a','c']==0
    # Only tokens with successors contribute to a context denominator.
    pr1=Fraction(3,10)
    pr2=(2+10*pr1)/12
    pr3=(1+10*(1+10*pr1)/11)/11
    assert c.score(a)[0]==pr1*pr2*pr3
    assert c.score(b)[0]<c.score(a)[0]
    assert c.score(['a','x','y'])[1]['unseen']==2
    assert list(runs([(1,'قلم'),(2,'و كتاب')]))==[['قلم','و','كتاب']]


def run(collection,root,out):
    keys,data,seed=sample(root)
    words={(q,v):[p.show(r[2]) for r in rows] for q,versions in data.items() for v,rows in versions.items()}
    excluded=set(f for k in keys.values() for f in k['families'])
    c=s.collection(collection)
    assert excluded<=set(c.labels)
    counts=Counts(words.values())
    removed=[]
    for pin,fam,text in zip(c.pins,c.labels,c.texts):
        if fam in excluded:
            removed.append(pin)
            continue
        for a in runs(text):
            counts.add(a)
    cases={}
    for q in sorted(keys):
        results={v:counts.score(words[q,v]) for v in VERSIONS}
        assert len({(r['length'],r['unseen']) for _,r in results.values()})==1
        best=max(pr for pr,_ in results.values())
        exact=sorted(set(pr for pr,_ in results.values()),reverse=True)
        cases[q]={'kind':keys[q]['kind'],'best':[v for v,(pr,r) in results.items() if pr==best],
                  'rank':{v:1+exact.index(pr) for v,(pr,r) in results.items()},
                  'scores':{v:r for v,(pr,r) in results.items()}}
    put(out,encoded({'excluded_families':sorted(excluded),'excluded_records':removed,
                     'records':len(c.pins)-len(removed),'words':counts.size,'vocabulary':len(counts.freq),
                     'runs':counts.runs,'orders':seed,'items':cases}))


if __name__=='__main__':
    check()
    if sys.argv[1:]:
        run(*(Path(a) for a in sys.argv[1:]))
