"""Check trained models on ordinary passages and make a score cache after calibration."""
from pathlib import Path
from random import Random
from bisect import bisect_right
from functools import lru_cache
import math,sys,time
import numpy as np
from maps import read,save
from rebuild import LANG

SCALE=10**6
MASK=(1<<18)-1

def paragraphs(word,ends,meta,tag,lang):
    for pin,g,k,l,s,t in meta:
        if g!=tag or l!=lang:continue
        i=s
        for p in ends[np.searchsorted(ends,s,'right'):np.searchsorted(ends,t,'right')]:
            yield word[i:p].tolist()
            i=p
        assert i==t

def starts(lines,width):
    lo=[];size=0
    for x in lines:
        size+=max(0,len(x)-width+1)
        lo.append(size)
    assert size>0
    def draw(rng):
        ix=rng.randrange(size)
        row=bisect_right(lo,ix)
        a=ix-(lo[row-1] if row else 0)
        assert 0<=a<=len(lines[row])-width
        return lines[row][a:a+width]
    return draw

def tests(lines,lang):
    rng=Random(270802+(lang=='fa'))
    sample=starts(lines,31)
    for _ in range(1000):
        x=sample(rng)
        y=x[:16] if rng.choice([True,False]) else x[-16:]
        z=y.copy()
        rng.shuffle(z)
        yield [y,x[::2],z]

def train_reader(which,w,b,meta,f,lang):
    if which=='second':
        from neighbors import make_join
    else:
        assert which=='primary'
        from claude_join import make_join
    p=[' '.join(f[i]for i in row) for row in paragraphs(w,b,meta,'train',lang)]
    fn=make_join(p)
    def score(i,j):
        v=fn(f[i],f[j])
        assert math.isfinite(v)and abs(v)<=4.00000001
        return round(v*SCALE)
    return score

def calibrate(which,tmp,w,b,meta,f):
    start=time.monotonic()
    measurements={lang:list(tests(list(paragraphs(w,b,meta,'test',lang)),lang))for lang in LANG}
    controls={}
    for language in LANG:
        d=lru_cache(maxsize=180000)(train_reader(which,w,b,meta,f,language))
        for lang,samples in measurements.items():
            controls[lang,language]=np.array([[sum(map(d,x,x[1:])) for x in row]for row in samples],dtype=np.int64)
        del d
        print(which,language,'calibration',round(time.monotonic()-start),flush=True)
    summary=[];scores=[]
    for lang in LANG:
        for single in (True,False):
            a=controls[lang,lang] if single else np.maximum(controls[lang,'ar'],controls[lang,'fa'])
            x,y,z=a.T
            kind=lang if single else 'either'
            summary.append(dict(language=lang,reader=kind,n=len(a),beats_stride=int((x>y).sum()),
                              ties_stride=int((x==y).sum()),beats_shuffle=int((x>z).sum()),
                              ties_shuffle=int((x==z).sum()),
                              valid=int(min((x>y).sum(),(x>z).sum())>=800)))
            for i,(p,q,r)in enumerate(a,1):
                scores.append(dict(language=lang,reader=kind,draw=i,original=p,stride=q,shuffle=r))
    save(tmp/'calibration.csv',summary);save(tmp/'contrast.csv',scores)
    print(*summary,sep='\n',flush=True)
    return all(r['valid']for r in summary)

def cache(which,tmp,w,b,meta,f,loc):
    a=np.memmap(loc/'pairs.u64','<u8',mode='r')
    for language in LANG:
        d=train_reader(which,w,b,meta,f,language)
        t=time.monotonic()
        with (tmp/f'pair-{language}.i32').open('wb')as out:
            for start in range(0,len(a),150000):
                x=a[start:start+150000].tolist()
                scores=np.fromiter((d(key>>18,key&MASK)for key in x),'<i4',count=len(x))
                scores.tofile(out)
                if start%750000==0:print(which,language,start+len(x),len(a),int(time.monotonic()-t),flush=True)
        del d

def main(raw,tmp,which,mode):
    v,f,w,b,end,meta=read(raw,tmp)
    dest=tmp/which
    dest.mkdir(exist_ok=True)
    if mode=='calibrate':calibrate(which,dest,w,b,meta,f)
    elif mode=='cache':
        import csv
        rows=list(csv.DictReader((dest/'calibration.csv').open()))
        assert len(rows)==4 and all(x['valid']=='1'for x in rows)
        cache(which,dest,w,b,meta,f,tmp)
    else:raise ValueError(mode)

if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]),*sys.argv[3:])
