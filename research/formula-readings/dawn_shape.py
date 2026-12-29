"""Word comparison on Berlin 3655. Physical pixel coordinates only, no generated images.
python3 -B research/formula-readings/dawn_shape.py IMAGE_DIR OUT
Name each unmodified JPEG by canvas number (172.jpg, 238.jpg, 323.jpg).
"""
import hashlib
from itertools import product
from pathlib import Path
import sys
from functools import lru_cache

import numpy as np
from PIL import Image
from numeral_advice import write

PANEL = {238:(100,440,900,1860), 323:(390,440,1200,1910), 172:(110,445,890,1890)}
DIGEST = {
  238:'c685b0b99d990074cc68a6c66f07be4b0a6391072f1c8a9c04a49939c7defdd9',
  323:'cf6b7bf7d27eb22c151c4f5081be97c8d0a84a4f53b70787e0fe76a770c8130e',
  172:'2908c61058efb6a034d4912970ba8571e6c82b1571b7622f268b2e88430b0db1',
}
WORD = (238,236,1697)
TESTS = [
  ('fajr', (323,1008,1616), WORD, 56,62),
  ('fajr-back',WORD,(323,1008,1616),56,62),
  ('qabl',(238,211,516),(238,291,1697),54,62),
  ('yawm',(238,418,833),(238,646,1708),76,68),
  ('idda',(238,716,1486),(238,710,1705),54,62),
  ('verse',(172,266,1341),WORD,56,62),
  ('gloss',(172,549,1632),WORD,56,62),
  ('verse-back',WORD,(172,266,1341),56,62),
  ('gloss-back',WORD,(172,549,1632),56,62),
]

def panel(path, n):
    path = path/f'{n}.jpg'
    assert hashlib.sha256(path.read_bytes()).hexdigest()==DIGEST[n]
    # Linear darkness up to 180, clipping pale background and ruling.
    return np.maximum(180.-np.asarray(Image.open(path).convert('L'),dtype=np.float64),0.)

def area(a,h,w):
    return a[h:,w:]-a[:-h,w:]-a[h:,:-w]+a[:-h,:-w]

def integral(a):
    return np.pad(a.cumsum(axis=0).cumsum(axis=1),((1,0),(1,0)))

def compare(path):
    files={n:panel(path,n)for n in PANEL}
    @lru_cache(None)
    def scan(n):
        x0,y0,x1,y1=PANEL[n]
        a=files[n][y0:y1,x0:x1]
        return a,integral(a),integral(a*a),np.fft.rfft2(a)
    @lru_cache(8)
    def template(src, dest, w0,h0):
        n,x,y=src
        a,j,k,fft=scan(dest)
        # For one scale use the photographed rectangle as is. For others
        # sample it at a regular grid of pixel centers by linear interpolation.
        data=files[n][y-h0//2:y+h0//2,x-w0//2:x+w0//2]
        multi=np.full(a.shape,-1.)
        for factor_x,factor_y in product((1.,.85,1.15),repeat=2):
            w,h=round(factor_x*w0),round(factor_y*h0)
            def sample(o,v):
                z=(np.arange(v)+.5)*o/v-.5
                return np.clip(z,0,o-1)
            ix,iy=sample(w0,w),sample(h0,h)
            t=np.stack([np.interp(ix,np.arange(w0),row)for row in data])
            t=np.stack([np.interp(iy,np.arange(h0),row)for row in t.T]).T
            t-=t.mean()
            signal=np.fft.irfft2(fft*np.fft.rfft2(t,s=a.shape,axes=(0,1)).conj(),s=a.shape,axes=(0,1))
            power=area(k,h,w)-area(j,h,w)**2/(h*w)
            score=signal[:power.shape[0],:power.shape[1]]/np.sqrt(np.maximum(1,power)*(t*t).sum())
            frame=multi[h//2:h//2+len(power),w//2:w//2+power.shape[1]]
            np.maximum(frame,score,out=frame)
            if factor_x==1. and factor_y==1.:
                main=multi.copy()
        return main,multi
    for label,src,dst,w,h in TESTS:
        n,x,y=dst
        x0,y0,*_=PANEL[n]
        for mode,score in zip(('fixed','scaled'),template(src,n,w,h)):
            if src[0]==n:
                score=score.copy()
                _,sx,sy=src
                score[max(0,sy-y0-h):sy-y0+h+1,max(0,sx-x0-w):sx-x0+w+1]=-1.
            yield label,src,dst,mode,w,h,score

def rank(score,w,h,dst):
    n,x,y=dst
    x0,y0,*_=PANEL[n]
    a,b=x-x0,y-y0
    # 29 x 29 pixel target, with zero-based pixel centers.
    target=score[b-14:b+15,a-14:a+15]
    i,j=np.unravel_index(target.argmax(),target.shape)
    q=target[i,j]
    # Use the same threshold (the maximum in the target) for both ranks.
    # Keep higher peaks in descending order. A peak suppresses other centers
    # within half the original width AND half its height (Chebyshev box).
    pos=np.flatnonzero(score>=q)
    pos=pos[np.argsort(-score.ravel()[pos],kind='stable')]
    rows,cols=np.unravel_index(pos,score.shape)
    skip=np.zeros_like(score,dtype=bool)
    kept=[]
    for r,c in zip(rows,cols):
        if skip[r,c]:continue
        skip[max(0,r-h//2):r+h//2+1,max(0,c-w//2):c+w//2+1]=True
        kept.append((x0+c,y0+r,score[r,c]))
    def calc(line):
        a=[(u,v,s)for u,v,s in kept if s>q and (not line or abs(v-y)<=32)]
        best=(a+[(x+j-14,y+i-14,q)])[0]
        return [len(a)+1,*best[:2],round(best[2],6)]
    return [x+j-14,y+i-14,round(q,6),*calc(False),*calc(True)]

def run(path,out):
    out.mkdir(parents=True,exist_ok=True)
    rows=[]
    for label,src,dst,mode,w,h,score in compare(path):
        row=[label,*src,*dst,mode,w,h,*rank(score,w,h,dst)]
        print(label,mode,*row[10:],flush=True)
        rows.append(row)
    write(out,'dawn-shape','query from x0 y0 to x1 y1 mode width height x y target rank top_x top_y top row_rank row_x row_y row_score',rows)

if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
