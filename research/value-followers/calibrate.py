"""Separate AB by family and verify language discrimination before using the numerically chosen links.
python3 -B calibrate.py RAW PRIVATE OUT
python3 -B calibrate.py RAW PRIVATE OUT --score
"""
from collections import Counter
from functools import lru_cache
from itertools import pairwise
from math import isfinite
from pathlib import Path
import random,sys,time
import numpy as np

from assign import held
from coverage import save
from long import dataset
from pair_ids import MASK
if '--claude' in sys.argv[4:]:
    from direction_claude import make_direction
else:
    from direction import make_direction

SCALE=10**6

def divide(raw,tmp,lang):
    v,f,w,info,site,b=dataset(raw,tmp)
    train=[];test=[];books=[]
    for g,p,k,s,t in info:
        if g!='AB-'+lang:continue
        split=held(k)
        x=s
        if split:
            books.append(w[s:t])
        for end in b[np.searchsorted(b,s,'right'):np.searchsorted(b,t,'right')]:
            row=[f[i]for i in w[x:end]]
            if split:test.append(row)
            else:train.append(' '.join(row))
            x=end
        assert x==t
    return f,train,test,books

def calibration(d,lang,test,train):
    fwd=Counter();fake=Counter()
    rng=random.Random(272101+(lang=='fa'))
    obs=0
    @lru_cache(maxsize=150000)
    def eval_pair(a,b):
        x=d(a,b)
        assert isfinite(x) and -1<=x<=1
        assert abs(x+d(b,a))<1e-10
        if a==b:assert x==0
        n=round(x*SCALE)
        return (n>0)-(n<0)
    for line in test:
        fwd.update(eval_pair(a,b)for a,b in pairwise(line))
        other=line.copy()
        rng.shuffle(other)
        fake.update(eval_pair(a,b)for a,b in pairwise(other))
        obs+=len(line)
    row=dict(language=lang,train_words=sum(q.count(' ')+1 for q in train),
             held_words=obs,held_paragraphs=len(test))
    for desc,z in [('real',fwd),('shuffled',fake)]:
        for name,j in [('forward',1),('ties',0),('reverse',-1)]:
            row[desc+'_'+name]=z[j]
        row[desc+'_share']=round(z[1]/(z[1]+z[-1]),6)
    assert sum(fwd.values())==sum(fake.values())==obs-len(test)
    row['valid']=int(5*fwd[1]>=3*(fwd[1]+fwd[-1]) and 20*fake[1]<=11*(fake[1]+fake[-1]))
    return row

def cached(d,f,tmp,lang):
    codes=np.memmap(tmp/f'pairs-{lang}.u64',dtype='<u8',mode='r')
    start=time.monotonic()
    with (tmp/f'dir-{lang}.i32').open('wb')as result:
        for off in range(0,len(codes),200000):
            chunk=codes[off:off+200000].tolist()
            z=np.fromiter((round(SCALE*d(f[key>>18],f[key&MASK]))for key in chunk),
                          count=len(chunk),dtype='<i4')
            assert max(z.max(),-z.min())<=SCALE
            z.tofile(result)
            if not off%2000000:
                print(lang,off+len(z),len(codes),int(time.monotonic()-start),flush=True)
    assert (tmp/f'dir-{lang}.i32').stat().st_size==4*len(codes)

def run(raw,tmp,out,score=False):
    rows=[]
    for lang in ('ar','fa'):
        f,train,test,_=divide(raw,tmp,lang)
        d=make_direction(train)
        row=calibration(d,lang,test,train)
        print(row,flush=True)
        rows.append(row)
        if score:cached(d,f,tmp,lang)
        del d
    save(out/'calibration.csv',rows)

if __name__=='__main__':
    run(*map(Path,sys.argv[1:4]),score='--score' in sys.argv[4:])
