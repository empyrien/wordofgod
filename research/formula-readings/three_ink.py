"""Word discrimination on seven scanned pages from the same volume.
python3 -B research/formula-readings/three_ink.py IMAGE_DIR OUT
Seven original JPEGs named by canvas, no digitized text needed.
"""
from pathlib import Path
from itertools import product
from statistics import mean
import sys

import numpy as np
import dawn_shape as ds
from numeral_advice import write

ds.DIGEST.update({
  31:'dd0588e87823e4721b4590b935b33290949db9763426370c941ba736440bd513',
  80:'f7775b2db8b08ec77c703cbd15742fe966c574be000a83bbc268e59a2257faf8',
  202:'528029f03e6866b4bc24dd5e72eefefa82c41c369a9ff55023b9f6de0ab1b698',
  278:'a4ef8c7fd6517eb0f5a1294eada60f48efd9f2e60980c114b7546f113cdf4f51',
})
X = {172:(266,1341),323:(1008,1616),31:(1129,830),202:(833,1117),
     80:(579,1745),278:(382,967),238:ds.WORD[1:]}
KEY = {172:'fajr',323:'fajr',31:'faraj',202:'faraj',80:'jafr',278:'jafr'}
CLASSES = ('fajr','faraj','jafr')
W,H = 56,62
R = 14
M = 54

def window(path,n):
    x,y = X[n]
    # View only pixels in the immediate neighborhood. No interpolation of
    # the target, no recentering on a favorable reading.
    return ds.panel(path,n)[y-M:y+M,x-M:x+M].copy()

def scales(view):
    a = view[M-H//2:M+H//2,M-W//2:M+W//2]
    def linear(a,size):
        j=a.shape[1]
        xi=np.clip((np.arange(size)+.5)*j/size-.5,0,j-1)
        return np.stack([np.interp(xi,np.arange(j),row) for row in a])
    for fx,fy in product((1.,.85,1.15),repeat=2):
        w,h = round(W*fx), round(H*fy)
        t=linear(linear(a,w).T,h).T
        t-=t.mean()
        yield w,h,t/np.sqrt((t*t).sum())

def best(view, templates):
    fft = np.fft.rfft2(view)
    integral1=ds.integral(view)
    integral2=ds.integral(view*view)
    scores=[]
    for w,h,t in templates:
        value=np.fft.irfft2(fft*np.fft.rfft2(t,s=view.shape,axes=(0,1)).conj(),
                           s=view.shape,axes=(0,1))
        power=ds.area(integral2,h,w)-ds.area(integral1,h,w)**2/(h*w)
        s=value[:power.shape[0],:power.shape[1]]/np.sqrt(np.maximum(1,power))
        x0,y0=M-R-w//2,M-R-h//2
        z=s[y0:y0+2*R+1,x0:x0+2*R+1]
        assert z.shape==(2*R+1,2*R+1)
        i,j=np.unravel_index(z.argmax(),z.shape)
        scores.append((float(z[i,j]),j-R,i-R,w,h))
    yield 'fixed', scores[0]
    yield 'scaled', max(scores,key=lambda t:t[0])

def run(path,out):
    out.mkdir(parents=True,exist_ok=True)
    book={n:window(path,n) for n in X}
    rows=[]
    scores={}
    for n,src in book.items():
        templates=list(scales(src))
        for k,view in book.items():
            if n==k:continue
            for mode,(s,dx,dy,w,h) in best(view,templates):
                scores[mode,n,k]=s
                rows.append((mode,n,*X[n],k,*X[k],w,h,dx,dy,round(s,6)))
    write(out,'three-pairs','mode from_page x0 y0 to_page x1 y1 width height dx dy similarity',rows)
    summary=[]
    for mode,direction in product(('fixed','scaled'),('in','out','average')):
        for n in X:
            def score(k):
                a,b=scores[mode,k,n],scores[mode,n,k]
                return {'in':a,'out':b,'average':(a+b)/2}[direction]
            u=[mean(score(k) for k,v in KEY.items() if k!=n and v==label)for label in CLASSES]
            pick=CLASSES[u.index(max(u))] if u.count(max(u))==1 else 'tie'
            summary.append([mode,direction,n,KEY.get(n,'?'),*[round(x,6)for x in u],pick])
        total=sum(t[3]==t[-1] for t in summary[-7:-1])
        print(mode,direction,total,'of 6, unknown',*summary[-1][4:])
    write(out,'three-class','mode direction page known fajr faraj jafr closest',summary)

if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
