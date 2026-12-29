"""A comparison that keeps the most frequent letters at their historical weights.
python3 -B fixed.py DATA PRIVATE
cd "$PRIVATE/fixed" && ../links 1000
"""
from itertools import permutations,product
from random import Random
from assign import *
import math, shutil

def assignments(data):
    info=list(csv.DictReader((data/'assignment-groups.csv').open()))
    top=set(r['letter'] for r in sorted(info,key=lambda r:-int(r['count']))[:8])
    idx=[i for i,c in enumerate(ALPHA) if c not in top and WEIGHTS[i]<=361]
    sets=[[i for i in idx if WEIGHTS[i]<10],[i for i in idx if WEIGHTS[i]>=10]]
    total=math.prod(math.factorial(len(z))for z in sets)
    print('fixed',''.join(c for i,c in enumerate(ALPHA) if i not in idx),
          'groups',[''.join(ALPHA[i] for i in g)for g in sets],total)
    rng=Random(27184409)
    def draws():
        if total<=1000:
            yield from product(*(permutations(z) for z in sets))
        else:
            while True:yield [rng.sample(z,len(z))for z in sets]
    keys=[tuple(WEIGHTS)]
    seen=set(keys)
    for draw in draws():
        m=WEIGHTS.copy()
        for z,y in zip(sets,draw):
            for i,j in zip(z,y):m[i]=WEIGHTS[j]
        rule=tuple(m)
        if rule not in seen:
            keys.append(rule);seen.add(rule)
        if len(keys)==1000:break
    assert len(keys)==min(1000,total)
    return np.asarray(keys,dtype='<u4')

def make(data,tmp):
    p=tmp/'fixed'
    p.mkdir(exist_ok=True)
    for f in ['word.u32','encoded-forms.txt','docs.txt','site.u8']:
        shutil.copyfile(tmp/f,p/f)
    keys=assignments(data)
    assert len(keys)==1000
    keys.tofile(p/'assign.u32')

if __name__=='__main__':
    make(*map(Path,sys.argv[1:]))
