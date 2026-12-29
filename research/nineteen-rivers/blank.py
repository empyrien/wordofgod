"""Measure empty columns between visible words in three images. See blank-plan.md.
python3 -B blank.py IMAGES OUTPUT
Requires NumPy and Pillow.
"""
import csv,sys,hashlib
from pathlib import Path
from PIL import Image
import numpy as np


def peaks(a,page):
    # Use integer sums to avoid floating point discontinuities on plateaus.
    total=np.convolve(a.sum(axis=1),np.ones(29,dtype=np.int64),mode='same')
    ym=[]
    for y in np.argsort(-total,kind='stable'):
        if y>(950 if page==45 else 0) and total[y]>25*29 and all(abs(m-y)>=47 for m in ym):
            ym.append(int(y))
    n={45:4,46:17,47:16}[page]
    assert len(ym)>=n
    return sorted(ym)[:n]


def gaps(ink,y,h,pixels):
    xs=ink[y-h//2:y+h//2+1,:].sum(axis=0)>=pixels
    xx=np.flatnonzero(xs)
    for x1,x2 in zip(xx[:-1],xx[1:]):
        if x2<=x1+1:continue
        a,b=int(x1+1),int(x2)
        left=int(xs[max(0,a-25):a].sum())
        right=int(xs[b:b+25].sum())
        yield a,b,left,right


def measure(images):
    for page in (45,46,47):
        f=images/f'athar{page:03}.gif'
        print(page,hashlib.sha256(f.read_bytes()).hexdigest())
        a=np.asarray(Image.open(f).convert('L'))<127
        width=a.shape[1]
        for n,y in enumerate(peaks(a,page),1):
            for h,pixels in ((45,1),(33,1),(55,1),(45,2)):
                for x1,x2,l,r in gaps(a,y,h,pixels):
                    yield dict(page=page,line_in_sample=n,center=y,band=h,minimum=pixels,
                         start=x1,stop=x2,gap=x2-x1,width=width,fraction=round((x2-x1)/width,7),
                         left=l,right=r,eligible=int(min(l,r)>=10),
                         target=int(page==46 and n==4 and x1<=350<x2))


def main(images,out):
    tab=list(measure(images))
    out.mkdir(exist_ok=True,parents=True)
    with (out/'blanks.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=tab[0],lineterminator='\n')
        w.writeheader()
        w.writerows(tab)
    for h,pixels in ((45,1),(33,1),(55,1),(45,2)):
        rows=[b for b in tab if b['band']==h and b['minimum']==pixels and b['eligible']]
        obs=[b for b in rows if b['target']]
        print(h,pixels,len(rows),'targets',[(x['start'],x['stop'],x['gap']) for x in obs])
        for z in sorted(rows,key=lambda r:-r['fraction'])[:6]:
            print(*(z[x] for x in ['page','line_in_sample','center','start','stop','gap','fraction']))


if __name__=='__main__':main(*map(Path,sys.argv[1:]))
